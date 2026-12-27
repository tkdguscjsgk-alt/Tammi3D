"""Build the portable Windows x64 studio. Run from the project checkout."""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit
from urllib.request import urlopen
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PYTHON = "python-3.13.17-embed-amd64.zip"
CPYTHON_URL = "https://www.python.org/ftp/python/3.13.17/" + PYTHON
# Python release page and PyPI file digests. Recheck upstream before changing.
PINS = {
    PYTHON: "9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38",
    "numpy-2.4.6-cp313-cp313-win_amd64.whl":
        "c4fc99836233ea196540b17ab0983aff60ed07941751930f5f4d05bc3b3b7359",
    "scipy-1.17.1-cp313-cp313-win_amd64.whl":
        "37425bc9175607b0268f493d79a292c39f9d001a357bebb6b88fdfaff13f6448",
    "pillow-13.0.0-cp313-cp313-win_amd64.whl":
        "9dda0788a9932776a75d8bcc020076edc308ce2508b51f6739a45e3158b3fc42",
    "playwright-1.65.2-py3-none-win_amd64.whl":
        "d0aec9e1c97b6f497f3d9f2ad6e1b7f299968e61239d71f100298b0690f3c776",
    "greenlet-3.5.6-cp313-cp313-win_amd64.whl":
        "5b602b4201b965a8354d74e232364a66ff243dd142e350d035f46169bb36e13d",
}

# Deliberate allowlist. Do not glob the working tree or any output directories.
FILES = """
LICENSE README.md README.ko.md requirements.txt docs/portable.md docs/recipe.md
tammi3d/atelier/__init__.py tammi3d/atelier/project.py tammi3d/atelier/publish.py tammi3d/atelier/weave.py
examples/pipra/arms.py examples/pipra/crown.py examples/pipra/outfit.py
examples/pipra/model.py examples/pipra/portrait.py examples/pipra-four.png examples/pipra-inspect.png examples/showcase.webp docs/atelier.md
skills/tammi3d/agents/openai.yaml examples/sprout.png examples/sprout.json
examples/courier.json examples/README.md
tammi3d/__init__.py tammi3d/__main__.py tammi3d/blender_export.py tammi3d/design.py
tammi3d/pipeline.py tammi3d/providers.py tammi3d/render.py tammi3d/server.py tammi3d/turntable.html tammi3d/pose.html
tammi3d/sculpt/__init__.py tammi3d/sculpt/body.py tammi3d/sculpt/face.py tammi3d/sculpt/glb.py
tammi3d/sculpt/guide.py tammi3d/sculpt/mesh.py tammi3d/sculpt/motion.py
tammi3d/vendor/three.js tammi3d/vendor/three.LICENSE.txt
tammi3d/vrm/__init__.py tammi3d/vrm/binary.py tammi3d/vrm/convert.py tammi3d/vrm/rig.py
tammi3d/vrm/roles.json tammi3d/web/app.js tammi3d/web/index.html tammi3d/web/style.css
""".split()

LAUNCHER = r"""@echo off
setlocal
cd /d "%~dp0" || exit /b 1
title Tammi 3D
echo Starting Tammi 3D in your browser. Keep this window open while working.
echo To stop the studio, press Ctrl+C or close this window.
".runtime\python.exe" -B -X utf8 -m tammi3d studio
if errorlevel 1 pause
"""


def get_archive(cache, filename):
    path = cache / filename
    if not path.exists():
        if filename == PYTHON:
            url = CPYTHON_URL
        else:
            package, version = filename.split("-")[:2]
            with urlopen(f"https://pypi.org/pypi/{package}/{version}/json", timeout=35) as r:
                item = next(x for x in json.load(r)["urls"] if x["filename"] == filename)
            if item["digests"]["sha256"] != PINS[filename]:
                raise RuntimeError(f"Upstream digest mismatch for {filename}")
            url = item["url"]
            if (urlsplit(url).scheme, urlsplit(url).hostname) != ("https", "files.pythonhosted.org"):
                raise RuntimeError(f"Unexpected wheel host for {filename}")
        with urlopen(url, timeout=150) as r:
            data = r.read(120 * 1024**2)
        if hashlib.sha256(data).hexdigest() != PINS[filename]:
            raise RuntimeError(f"Download digest mismatch for {filename}")
        path.write_bytes(data)
    if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != PINS[filename]:
        raise RuntimeError(f"Untrusted local dependency: {filename}")
    return path


def runtime(cache, stage):
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        sources = list(pool.map(lambda f: get_archive(cache, f), PINS))
    runtime_dir = stage / ".runtime"
    with zipfile.ZipFile(sources[0]) as z:
        z.extractall(runtime_dir)
    # Standalone import search path. No user site, ambient PYTHONPATH or system Python.
    (runtime_dir / "python313._pth").write_bytes(b"python313.zip\r\n.\r\npackages\r\n..\r\n")
    wheels = stage / "wheels"
    wheels.mkdir()
    requirements = []
    for source in sources[1:]:
        name, version = source.name.split("-")[:2]
        requirements.append(f"{name}=={version} --hash=sha256:{PINS[source.name]}")
        shutil.copyfile(source, wheels / source.name)
    lock = stage / "portable.lock"
    lock.write_text("\n".join(requirements) + "\n", encoding="ascii")
    target = runtime_dir / "packages"
    subprocess.run([
        sys.executable, "-I", "-m", "pip", "--isolated", "--disable-pip-version-check",
        "install", "--no-index", "--no-cache-dir", "--no-deps", "--ignore-installed",
        "--find-links", str(wheels), "--require-hashes", "--only-binary=:all:",
        "--platform", "win_amd64", "--python-version", "3.13", "--abi", "cp313",
        "--implementation", "cp", "--no-compile", "--target", str(target), "-r", str(lock)
    ], cwd=stage, check=True)
    return runtime_dir


def package(out, cache):
    if sys.platform != "win32":
        raise SystemExit("Build on Windows x64 using Python 3.11 or later.")
    out = out.resolve()
    if out.suffix.lower() != ".zip":
        raise SystemExit("--out must be a .zip")
    out.parent.mkdir(parents=True, exist_ok=True)
    sources = FILES + ["skills/tammi3d/SKILL.md"]
    for filename in sources:
        p = ROOT / filename
        if p.is_symlink() or not p.is_file() or not p.resolve().is_relative_to(ROOT):
            raise FileNotFoundError(filename)
    cache.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent, prefix="pack-") as temp:
        stage = Path(temp)
        binaries = runtime(cache.resolve(), stage)
        archive = stage / "package.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=4) as z:
            def add(name, data):
                meta = zipfile.ZipInfo("Tammi3D/" + name, (2026, 1, 1, 0, 0, 0))
                meta.create_system = 0
                z.writestr(meta, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=4)
            add("Tammi3D.cmd", LAUNCHER.replace("\n", "\r\n").encode("ascii"))
            for filename in sources:
                add(filename, (ROOT / filename).read_bytes())
            for p in sorted(binaries.rglob("*")):
                if not p.is_file():
                    continue
                rel = p.relative_to(binaries)
                # Console entry point stubs can have absolute paths to build-time Python.
                if rel.parts[:2] in (("packages", "bin"), ("packages", "Scripts")):
                    continue
                if "__pycache__" in rel.parts or p.name == "direct_url.json":
                    continue
                data = p.read_bytes()
                if p.name == "RECORD" and p.parent.name.endswith(".dist-info"):
                    data = b"".join(line for line in data.splitlines(True)
                                    if not line.startswith((b"..", b"/")) and b"direct_url.json" not in line)
                add(".runtime/" + rel.as_posix(), data)
        os.replace(archive, out)
    print(out, out.stat().st_size, "bytes")
    print("SHA256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    package(args.out, args.cache or args.out.parent / "downloads")
