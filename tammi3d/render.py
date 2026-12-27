"""Offline turntable, four-angle contact sheet and native exporters."""
from pathlib import Path
import base64
import json
import os
import shutil
import struct
import subprocess
import sys

DIR = Path(__file__).resolve().parent


def statistics(glb):
    with glb.open("rb") as f:
        magic, version, size, n, tag = struct.unpack("<4sIII4s", f.read(20))
        if (magic, version, tag) != (b"glTF", 2, b"JSON") or size != glb.stat().st_size or n > size-28:
            raise ValueError("Incomplete geometry.")
        doc = json.loads(f.read(n))
    if any("uri" in o for o in doc.get("images", []) + doc["buffers"]):
        raise ValueError("Refusing external resources in a generated model.")
    count = sum(doc["accessors"][p["indices"]]["count"] // 3 for m in doc["meshes"] for p in m["primitives"])
    return dict(triangles=count, bones=len(doc["skins"][0]["joints"]), meshes=len(doc["meshes"]))


def view(folder):
    template = (DIR/"turntable.html").read_text("utf8")
    for label, path in [("THREE",DIR/"vendor"/"three.js"), ("MODEL",folder/"character.glb")]:
        template = template.replace("@@"+label+"@@",base64.b64encode(path.read_bytes()).decode("ascii"))
    (folder/"viewer.html").write_text(template, "utf8", newline="\n")


def capture(folder, solo=False, *, inspect=False):
    """Render the exact embedded GLB. The page and browser have no network access."""
    from playwright.sync_api import sync_playwright
    view(folder)
    with sync_playwright() as pw:
        for opts in ({"channel":"chrome"},{"channel":"msedge"},{}):
            try:
                b = pw.chromium.launch(headless=True, args=["--disable-extensions","--enable-unsafe-swiftshader"],**opts)
                break
            except Exception:
                continue
        else:
            raise RuntimeError("Install Chrome, Edge or run python -m playwright install chromium.")
        try:
            page = b.new_page(offline=True)
            page.goto((folder/"viewer.html").resolve().as_uri(),timeout=60000)
            page.wait_for_function("window.captureTammi!==undefined || document.querySelector('#error').textContent.length>0",timeout=45000)
            if page.locator("#error").inner_text():
                raise RuntimeError("WebGL 2 is required for rendered previews.")
            plates = [(False,"four.png")]
            if solo:
                plates.append((True,"source.png"))
            if inspect:
                plates.append(("inspect","inspect.png"))
            for single, name in plates:
                data = page.evaluate("single=>window.captureTammi(single)",single)
                (folder/name).write_bytes(base64.b64decode(data))
        finally:
            b.close()


def blender():
    choices = [os.getenv("TAMMI3D_BLENDER") or os.getenv("ORBIT_BLENDER"),shutil.which("blender.exe" if os.name=="nt" else "blender")]
    if os.name == "nt":
        choices.extend(sorted((Path(os.getenv("PROGRAMFILES","C:/Program Files")) / "Blender Foundation").glob("Blender */blender.exe"), reverse=True))
    if sys.platform == "darwin":
        choices.append("/Applications/Blender.app/Contents/MacOS/Blender")
    return next((Path(v).resolve() for v in choices if v and Path(v).is_file()), None)


def export_blend(folder):
    exe = blender()
    if not exe:
        raise RuntimeError("Blender 4.5+ not found. Set TAMMI3D_BLENDER.")
    subprocess.run([str(exe),"--background","--factory-startup","--offline-mode","--disable-autoexec",
        "--python-exit-code","2","--python",str(DIR/"blender_export.py"),"--",str((folder/"character.glb").resolve()),
        str((folder/"character.blend").resolve())],capture_output=True,timeout=240,check=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW",0))
