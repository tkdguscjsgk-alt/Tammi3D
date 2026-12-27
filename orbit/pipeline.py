"""One source, one rig, all exports. Provider output is never executed."""
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import os
import shutil
import tempfile
from PIL import Image, ImageOps
from . import design, providers, render, sculpt
from .vrm import save_avatar

EXAMPLES = Path(__file__).resolve().parent.parent/"examples"
FILES = {"glb":"character.glb", "source":"source.png", "four":"four.png", "html":"viewer.html",
         "recipe":"recipe.json", "vrm":"character.vrm", "blend":"character.blend"}
MAX_FILE = 16*1024*1024
MODEL_ERRORS = (TypeError, ValueError, KeyError, IndexError, OverflowError, ArithmeticError,
                AttributeError, RecursionError, AssertionError)


def prepare(source, folder):
    if not 0 < len(source) <= MAX_FILE:
        raise ValueError("Choose one image up to 16 MiB.")
    try:
        with Image.open(BytesIO(source), formats=("PNG", "WEBP", "JPEG")) as im:
            if im.width*im.height > 24_000_000 or min(im.size) < 48 or getattr(im,"is_animated",False):
                raise ValueError("Expected a still image up to 24 MP and at least 48 pixels per side.")
            im = ImageOps.exif_transpose(im).convert("RGBA")
            im.thumbnail((1500,1500), Image.Resampling.LANCZOS)
            im.info.clear()
            im.save(folder/FILES["source"], format="PNG")
    except (OSError, Image.DecompressionBombError) as e:
        raise ValueError("Could not read a still PNG, JPG or WebP.") from e


def save_json(path, obj):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False)+"\n", encoding="utf8")
    os.replace(tmp, path)


def assemble(folder, recipe):
    sculpt.build(recipe,folder/FILES["source"],folder/FILES["glb"])
    render.statistics(folder/FILES["glb"])
    save_json(folder/FILES["recipe"], recipe)


def artifacts(folder, name, warnings, provider, status, blend=False, reviewed=False, source_kind="image"):
    status("export", 93, "Binding VRM and saving local files")
    model = folder/FILES["glb"]
    vrm = folder/FILES["vrm"]
    try:
        save_avatar(model, vrm)
        render.statistics(vrm)
    except Exception:
        vrm.unlink(missing_ok=True)
        warnings.append("VRM conversion failed. The original GLB is available.")
    if blend:
        try:
            render.export_blend(folder)
        except Exception:
            (folder/FILES["blend"]).unlink(missing_ok=True)
            warnings.append("Blender export failed. Check ORBIT_BLENDER or import the GLB.")
    info = {"id":folder.name, "stage":"ready", "progress":100, "message":"Ready",
            "created":datetime.now(timezone.utc).isoformat(), "provider":provider,
            "name":str(name or "Character")[:64], "stats":render.statistics(model),
            "reviewed":reviewed, "sourceKind":source_kind, "warnings":warnings,
            "files":{k:f"/files/{folder.name}/{f}" for k,f in FILES.items() if (folder/f).is_file()}}
    save_json(folder/"result.json",info)
    return info


def demo(folder):
    folder.mkdir(parents=True,exist_ok=True)
    spec = json.loads((EXAMPLES/"courier.json").read_text(encoding="utf8"))
    assemble(folder,spec)
    render.view(folder)
    for name in ("four.png","source.png"):
        shutil.copyfile(EXAMPLES/("courier-"+name),folder/name)
    return artifacts(folder,"Sky Courier",[],"sample",lambda *args:None,source_kind="render")


def _run(folder, source, provider, model="", review=True, blend=False, *, recipe=None,
        status=lambda *args:None, ask=providers.ask):
    """Use at most two calls. Never replace a failed AI design with the demo."""
    folder = Path(folder)
    prepare(source,folder)
    first = folder/FILES["source"]
    warnings = []
    reviewed = False
    if recipe is None:
        status("design", 13, "Measuring proportions and designing individual parts")
        raw = ask(provider,model,design.prompt(),[first])
        try:
            recipe = design.check(design.decode(raw))
        except MODEL_ERRORS:
            if not review:
                raise ValueError("The vision model returned an invalid recipe. Try a larger vision model.") from None
            status("review",45,"Requesting a complete JSON design")
            recipe = design.check(design.decode(ask(provider,model,design.prompt()+
                "\nYour previous attempt was invalid. Return compact, valid JSON with at least 20 custom parts.",[first])))
            review = False
            warnings.append("The review call repaired invalid JSON. Inspect the four views manually.")
    else:
        provider,review = "recipe",False
    status("sculpt",52,"Building surfaces, skeleton, expressions and motion")
    try:
        assemble(folder,recipe)
    except MODEL_ERRORS as exc:
        if not review:
            raise ValueError("Invalid character design: "+str(exc)[:275]) from None
        status("review",60,"Fixing invalid parts")
        edits = design.decode(ask(provider,model,design.correction(recipe,str(exc)),[first]))
        recipe = design.patch(recipe,edits)
        assemble(folder,recipe)
        warnings.append("The review call repaired invalid shapes. Inspect the four views manually.")
        review = False
    status("render",65,"Rendering front, right, back and left")
    try:
        render.capture(folder)
    except Exception:
        render.view(folder)
        warnings.append("No four-view sheet. Install Chrome, Edge or Playwright Chromium with WebGL. Review skipped.")
        review=False
    if review:
        status("review",74,"Comparing the rendered character with the source")
        try:
            response = ask(provider,model,design.correction(recipe),[first,folder/FILES["four"]])
            new = design.patch(recipe,design.decode(response))
            if new != recipe:
                status("render",85,"Rebuilding and rendering revisions")
                with tempfile.TemporaryDirectory(prefix="revision-",dir=folder) as td:
                    candidate = Path(td)
                    shutil.copyfile(first,candidate/first.name)
                    assemble(candidate,new)
                    render.capture(candidate)
                    for field in ("glb","recipe","four","html"):
                        os.replace(candidate/FILES[field],folder/FILES[field])
                    recipe = new
            reviewed=True
        except Exception:
            warnings.append("Review did not produce a usable revision. Inspect the first build before use.")
    return artifacts(folder,recipe.get("name"),warnings,provider,status,blend,reviewed)



def run(folder, source, provider, model="", review=True, blend=False, *, recipe=None,
        status=lambda *args:None, ask=providers.ask):
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=False)
    try:
        return _run(folder,source,provider,model,review,blend,recipe=recipe,status=status,ask=ask)
    except Exception:
        # Only clean files in the newly created job, never the original input.
        if folder.is_dir() and not folder.is_symlink():
            for name in FILES.values():
                (folder/name).unlink(missing_ok=True)
            try:
                folder.rmdir()
            except OSError:
                pass
        raise
