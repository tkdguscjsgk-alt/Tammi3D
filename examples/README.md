# Pipra · Reproduce the custom model

[Original drawing](sprout.png) · [Design modules](pipra) · [Four angles](pipra-four.png) · [Diagonals, blink and greeting](pipra-inspect.png)

The studio's example is built directly from the included Python modules. To build it offline, run the following command from the repository root.

```sh
python -m tammi3d demo
```

To render every angle again, prepare a new folder with `python -m tammi3d prepare examples/sprout.png`. Copy the five `.py` files from [pipra](pipra) into that folder's empty `design/` directory. Only use these modules for this drawing. Inspect the code and run `python -m tammi3d finish "PROJECT_FOLDER" --preview` from the checkout. Open `preview/four.png` and `preview/inspect.png`. Remove `--preview` to export, adding `--blend` for Blender.

The portrait uses curved UV patches for the two irises. Separate surfaces reveal the skin beneath the closed eyes. The hat follows the brow and the sides of the hair, with overlapping scallops curving around the back. The belt and satchel sling are shaped against the garment. Try editing [the crown](pipra/crown.py) or [the sleeve pleats](pipra/outfit.py), then compare a new render with the original.

For any other drawing, start with a new project and follow [the custom modeling guide](../docs/atelier.md). The older JSON designs are only for the optional quick draft engine.
