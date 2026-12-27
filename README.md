# Tammi 3D · 탐미 3D

**Sculpt a rigged character from one front drawing with your own coding AI.** The artist writes surfaces, paints details, places joints and checks the actual moving mesh from every side.

[한국어 안내](README.ko.md) · [Download for Windows](https://github.com/tkdguscjsgk-alt/Tammi3D/releases/latest/download/Tammi3D-Windows-x64.zip) · [Download the 3D viewer](https://github.com/tkdguscjsgk-alt/Tammi3D/releases/latest/download/Tammi3D-Pipra.html) · [MIT](LICENSE)

![Pipra's original drawing beside a greeting and turntable rendered from the rigged GLB](examples/showcase.webp)

**Pipra** was modeled especially for [this illustration](examples/sprout.png) with a coding assistant. The illustration was generated for this repository. We measured it, wrote custom surfaces in Python, inspected multiple renders and revised the model. You can [read every design module](examples/pipra), [inspect the poses](examples/pipra-inspect.png) and [rebuild this exact example](examples/README.md).

![The same character, camera scale and pose, viewed from four sides](examples/pipra-four.png)

## Make a new character

1. Extract the entire Windows x64 archive and run **Tammi3D.cmd**. Keep the terminal open. The studio opens in your browser with a working example. No AI account is needed to explore it.
2. With **Custom model** selected, drop in a front-facing, full-body PNG, JPEG or WebP. Prepare a local project. It preserves the drawing's pixel grid and creates an empty design folder, a surface library reference, a workflow guide and instructions for your assistant.
3. On Windows with [Codex CLI](https://developers.openai.com/codex/cli/) installed, choose **Open in Codex**. You can also open the project folder in [Claude Code](https://code.claude.com/docs/en/overview) or another coding agent and paste the supplied request. Use your own account. Review code and permission prompts.
4. Your agent needs to see images, write files, run trusted project code and look at the rendered results. It compares four sides, two oblique views, closed eyes and a raised hand against the reference, then revises and exports the model. Keep the studio open or return through **Recent**.
5. Check the motion, rotate the character and save the GLB, VRM, offline HTML viewer, four-view PNG or editable design ZIP. For a native Blender project, enable Blender export before preparing the project.

Hidden surfaces are inferred. The agent may need corrections and more than one pass. Character likeness, completion time and cost depend on your drawing and coding assistant. The studio cannot turn a chat-only API into an interactive coding agent.

### Pose Studio

Choose **Export → Pose Studio** on custom models. Open the downloaded HTML locally, press V to switch between the input and the rig, adjust expressions, head and arms, and inspect the wireframe or skeleton. The camera button saves your pose as a PNG. [Download Pipra in Pose Studio](https://github.com/tkdguscjsgk-alt/Tammi3D/releases/latest/download/Tammi3D-Pose.html) with Korean controls. The simpler turntable remains available separately.

## Install from source

Use Python 3.11–3.13, Chrome or Edge, and a WebGL 2 browser. Optional Blender export requires a local Blender installation. Set `TAMMI3D_BLENDER` to its executable if detection fails.

```sh
git clone https://github.com/tkdguscjsgk-alt/Tammi3D.git
cd Tammi3D
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS or Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m tammi3d studio
```

For an alternative local renderer run `python -m playwright install chromium`. On Windows the portable package already includes Python and the Python libraries.

## Use your coding agent directly

Attach your reference and point the assistant to [the Tammi 3D skill](skills/tammi3d/SKILL.md). Or prepare the folder first.

```sh
python -m tammi3d prepare drawing.png
```

Open the printed project folder in the agent. Ask it to follow the local instructions. On Windows the generated `build.cmd --preview` renders the design under `preview/`. On macOS and Linux use `sh ./build.sh --preview`. Review the images and fix the surfaces. Drop the flag to export. If the installation moved, run `python -m tammi3d finish "PROJECT_FOLDER"` from the new checkout. Only execute design modules you trust.

[Surface API and rigging guide](docs/atelier.md) · [Windows package](docs/portable.md) · [Example project](examples/README.md)

## Optional quick draft

The separate **Quick draft** tab keeps the early shared-rig JSON generator for rough studies. It uses a limited set of shapes and does not produce the custom example shown above. [Draft format](docs/recipe.md)

| Adapter | Setup |
|---|---|
| Codex CLI or Claude Code | Install the client and sign in locally. |
| Gemini API | Set `GEMINI_API_KEY` and select an image-capable model. |
| OpenAI API | Set `OPENAI_API_KEY`. API usage may be billed separately. |
| Local Ollama | Run Ollama with an installed vision model. |
| OpenAI-compatible | Set `TAMMI3D_BASE_URL` including `/v1`, `TAMMI3D_CUSTOM_MODEL` and optionally `TAMMI3D_API_KEY`. |

## Local files and permissions

- The studio serves only on `127.0.0.1`. Projects stay in `tammi3d-output` unless configured otherwise. Keep any older project folder. The new launcher recognizes the legacy output folder in the same installation.
- The studio does not send projects to GitHub or the creator. Your chosen AI service may receive images and project files. Its usage limits and charges apply. The custom workflow prepares files locally before you start your agent.
- The editable source ZIP includes the working drawing. GLBs, VRMs, HTML and Blender files can embed the drawing as a texture. Review these before sharing. VRM metadata defaults to personal use.
- The studio code is available under the [MIT license](LICENSE). You retain your rights in your inputs. Third-party licenses still apply, including [Three.js](tammi3d/vendor/three.LICENSE.txt).
- Run `python -m unittest discover -s tests -v` for local tests.

**Follow @tammi_insta** · [Instagram](https://www.instagram.com/tammi_insta/) · [Threads](https://www.threads.com/@tammi_insta) · [X @tammixxxxx](https://x.com/tammixxxxx)
