# Quick draft · Optional JSON format

For the custom workflow used to make Pipra see [the surface workshop](atelier.md).

A recipe is a JSON description of one specific character. The renderer uses a shared rig and a parametric body, then constructs every custom lock of hair, seam, badge and rear closure from the supplied geometry. The [sky courier](../examples/courier.json) is a complete worked example. Start by measuring the new drawing. The example's proportions and equipment belong only to that character.

## Coordinates

Use an orthographic front view. Normalize the distance from the top of the silhouette to the sole line to 1000 units, with the center between the feet at `(0,1000,0)`. The top is y = 0. Positive x points right on the drawing, the character's **left** side. Positive z points toward the camera. The back has negative z. Every part uses absolute coordinates in this same rest space, including parts attached to moving joints.

The exported glTF uses meters, positive y up and positive z forward. A point becomes `[x, 1000 - y, z] × 0.00148`. A hair tip or a hat can extend above the nominal height.

## Example recipe

This small example demonstrates a beret, its stitched band, button, and two rear harness straps. For an actual character, model the particular hair, face details, clothing, tools and back individually.

```json
{
  "name": "Field artist",
  "palette": {
    "skin": "f7c798", "hair": "3d2940", "iris": "18726b",
    "top": "194f65", "sleeve": "top", "trim": "efb54e",
    "pants": "433b52", "shoe": "62382d", "sole": "332437",
    "ink": "271d34", "glove": "skin", "felt": "b74146", "strap": "915335"
  },
  "body": {
    "head": [205,152,158,143], "eyes": [222,52,23,30],
    "torso": [365,610,116,92,77], "arm": [108,398,174,512,224,622,43],
    "leg": [64,731,907,48], "hair": true, "ears": true, "face": true,
    "sleeve": 0.8, "boots": 0.3
  },
  "parts": [
    ["loft","head","felt",[[9,20,-6,2,2],[25,25,-5,86,83],[79,28,-9,154,141],[113,0,0,144,137],[137,0,0,151,143]],{"name":"Beret"}],
    ["loft","head","strap",[[114,0,0,150,142],[122,0,0,155,146],[138,0,0,157,148]],{"name":"Hat band"}],
    ["oval","head","trim",[20,7,-6,14,7,14]],
    ["pipe","chest","strap",[[69,384,-46,9],[74,409,-68,9],[47,461,-75,8],[29,528,-77,9],[38,575,-72,10]],{"mirror":true,"name":"Back straps"}]
  ]
}
```

### Body measurements

| Field | Values in order |
| --- | --- |
| head | center Y, X radius, Y radius, Z radius |
| eyes | center Y, half the distance between eyes, one eye X radius, Y radius |
| torso | neck Y, hip Y, half shoulder width, half waist width, half depth |
| arm | shoulder X, Y, elbow X, Y, wrist X, Y, arm radius |
| leg | leg center X, knee Y, ankle Y, leg radius |
| hair, ears, face | Boolean switches for the built-in features |
| sleeve | Fraction of the distance from shoulder to wrist, 0 through 1 |
| boots | Fraction of the distance from ankle to knee, 0 through 1 |

Provide positive measurements for one side. The base rig mirrors the arm and leg. Keep the wrist below the elbow and the elbow below the shoulder. Position the shoulder inside the edge of the garment. Place the neck slightly below the jaw. Resting hands extend about two arm radii beyond the wrist. Gloves use the skin color unless customized. Set `hair` to false to create a different hairstyle with lofts or sweeps. Disabling `face` removes the default expression targets.

Palette keys can refer to a six-digit RGB value, another palette key, or a point `[u,v]` on the whole original image. Coordinates run from 0 at the left or top to 1 at the right or bottom. Sampling takes the median RGB color of a small neighborhood, so select an interior area clear of outlines and highlights. No source file is embedded in the GLB.

### Authored parts

Each item in `parts` is `[shape, bone, color, parameters, options]`. Omit the final options object if unnecessary.

| Shape | Parameters | Useful for |
| --- | --- | --- |
| loft | Rows of `[y, centerX, centerZ, radiusX, radiusZ]` in strictly increasing y order | Fitted jackets, draped skirts, hats, hair locks |
| oval | `[x, y, z, radiusX, radiusY, radiusZ]` | Eyewear, ears, badges and sculpted pads |
| pipe | Rows of `[x, y, z, radius]` following the path | Laces, straps, braids, raised seams |

Use 2–64 rows per loft or sweep and 1–360 custom parts. Avoid repeated positions in a sweep. For a closed loop, let only the final point coincide with the first. A tip radius of 0.1 creates a fine taper.

| Option | Meaning |
| --- | --- |
| name | Mesh label up to 80 characters |
| mirror | Add an opposite copy with its left and right bone names swapped |
| rotate | XYZ angles in degrees about the part's center. Positive Z turns clockwise on the drawing |
| power | Loft or oval cross-section exponent, 0.2–2. Use 1 for round sections and 0.3 for rounded boxes |
| ratio | Sweep depth factor, 0.04–5 |
| outline | Ink thickness, 0–4. Zero omits the inverted hull |
| shade | Set false for flat color |

The skeleton contains 52 joints. Main attachments are `head`, `neck`, `chest`, `spine` and `hips`. Prefix limb joints with `left` or `right`, as in `leftUpperArm`, `leftLowerArm`, `leftHand`, `leftUpperLeg`, `leftLowerLeg`, `leftFoot` or `leftToes`. The positive-x shoulder in front view belongs to `leftUpperArm`. An individual accessory follows one joint. Split articulated accessories at joint boundaries. A wave raises the character's right arm on screen left.

## Check the result

Review front, both profiles, back, and two oblique views of the same GLB. Look for floating straps, face intersections, hidden equipment and mirrored asymmetry. Raise the arm and check the wrist, shoulder and collar. Compare the face, crown line and sole height to the source. Adjust the pertinent coordinates, then render those views again. Depth, hidden surfaces and the back are interpretations from a single drawing.

The renderer is designed for upright stylized bipeds. It does not infer a hidden costume exactly or simulate cloth. A recipe supplies numbers and colors only. The local renderer never evaluates model-authored code, loads a model-specified path or fetches a remote asset.
