# Tammi 3D · Custom surface workshop

A character is a small local Python project. The drawing determines its coordinate system, patches, shading, joint locations and review corrections. The coding assistant needs vision, file editing and a way to run local commands. A text-only API cannot do this workflow alone.

## Files and units

Keep `source.png` unchanged. The studio preserves its native pixel grid after EXIF orientation and writes a metadata-free working PNG. Choose a center X coordinate through the body and measure every height from the top of the drawing. Work in pixels with X to the viewer's right, Y down, positive Z toward the viewer. A front-facing character has their **left** hand at positive X. A 90° camera turn shows their right side. Meter scale is the desired character height divided by the distance in pixels between ground and crown.

The files in `reference/` show one finished example and the surface library. In the repository, the same files are in `examples/pipra/` and `tammi3d/atelier/`. Read the implementations. A fresh project starts with an empty `design/`. Create `design/model.py` plus any sibling modules. Use names that do not shadow installed packages.

```python
from tammi3d.atelier.weave import begin
import rigging, portrait, tailoring, accessories

def sculpt(width, height):
    # Supply these measured values in your own rigging.py.
    frame = rigging.measurements(width, height)
    begin(width, height, origin=frame.center, spine=frame.waist, hips=frame.hips)
    rigging.create()
    texture_map = portrait.create()
    tailoring.create()
    accessories.create()
    return dict(name=frame.name, floor=frame.sole,
                metres_per_pixel=frame.height_m/(frame.sole-frame.crown),
                line=frame.ink_width, art=texture_map)
```

This interface sketch needs the modules you design. For a runnable implementation inspect `reference/model.py` and its four sibling files. A new character can use different modules, surfaces and hierarchy. Do not transfer a sample's dimensions to an unrelated illustration.

## Surface vocabulary

Import from `tammi3d.atelier.weave`. The helpers came from a custom portrait and clothing workflow. Use NumPy for the surfaces that do not fit a standard loft or sweep. Do not modify the installed engine or execute the reference copy.

- `begin(width,height,origin,spine,hips)` clears the workspace and sets the texture coordinate transform and torso blend centers.
- `prof([[y,a,b,...],...])(y)` returns shape-preserving interpolated channel arrays. Use strictly increasing heights, explicitly measure changes at the cheeks, chin, ribs and garment hems.
- `u,v=uv(rows,cols,wrap=True)` returns a two-dimensional sampling grid. `xyz(x,y,z)` stacks coordinates. `roll(points)` splits them.
- `put(name,points,color,w,wrap=True,normal="out",ink=2)` emits a quad grid. Use `wrap=False` and a fixed normal such as `(0,0,1)` for an open front patch. Colors are six-digit hex or per-vertex RGB arrays in 0..255. Positions have shape (rows,cols,3). Use `faces=quads` for custom topology. Group related patches under one name. Set `ink=0` on delicate details or UV patches. `INK[name]` sets outline width in pixels for an entire group.
- `drop(name,center,radii,color,w)` builds a soft volume. `lathe(name,rows,color,w)` uses [y,centerX,centerZ,halfWidth,halfDepth]. `pipe(name,path,color,w)` sweeps [x,y,z,radius] along a spline. Keep its up vector away from the tangent. Build seams by sampling the garment surface plus a small offset.
- `mix`, `mul`, `bell`, `fade` and `sat` paint highlights, shadow bands, seams and blush directly on the geometry. Put light on both sides of the head. Hide unfinished ends inside connecting surfaces.
- `uv=tex(x,y)` maps source pixels to the moving surface. Return `art={mesh_name:"source.png"}` for all textured meshes or an empty dict for pure vertex color. Every patch with that name must have UVs. The image becomes part of exported files. Use only a clean character drawing you can share.
- `morph={"blinkLeft":closed_points}` takes absolute positions, with matching topology. The lid should cover all iris pixels on closure. Use separate neutral skin. Test a wink at an oblique angle.

## Rig and movement

Register `bone(name,parent,startXYZ,endXYZ)` with the parent before its children. The first entry is `root` with parent `None`. Use `hips → spine → chest → neck → head` and both anatomical sides with the exact joint suffixes in `reference/arms.py`. Measure the wrist crease and knuckle arc independently. The five fingers use three joints each. The default wave derives the palm basis and elbow bend from these measurements. A model can supply its own `motion` callable returning times, per-bone XYZW quaternion arrays and expression channels.

For each part pass its bone name or a dict of per-vertex weight grids summing to one. `shifts(y,[first,(second,center,radius),...])` gives a smooth transition. Index finger and sleeve cuffs need separate bindings. Contour shells follow the same weights and deformations. Test a moving hand, both blinks, smile and vowels. Check that hips, hair and the satchel do not cut through each other.

## Preview and finish

Read generated code before executing it. Python designs are executable. Use a local project you trust. On Windows run `.\build.cmd --preview` from the project, then open `preview/four.png`, `preview/inspect.png` and `preview/viewer.html`. On macOS or Linux run `sh ./build.sh --preview`. Record the observed discrepancies, change the relevant surfaces, and repeat. Finish with the same command without `--preview`. Optional `--blend` requests Blender.

If the studio moved, run `python -m tammi3d finish "PROJECT_FOLDER"` from the new checkout. On portable Windows use `.runtime\python.exe -m tammi3d finish "PROJECT_FOLDER"`. A modeling ZIP can be extracted into a fresh folder and built the same way. The ZIP contains the design modules and input drawing. The GLB, VRM, Blender file and HTML can embed the original texture as well. Check them before sharing.

The app can display ready jobs after `result.json` is written. A loaded project is never automatically executed by the web server. Other than your chosen coding assistant, this workflow requires no image upload. Review the selected AI's permissions and plan first.
