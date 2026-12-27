# Tammi 3D · 탐미 3D

> **Release note**  v0.1.0 is a quick draft tool. It uses a shared rig and preset shapes. It does not include the per-character surface modeling workflow.

**Turn a single front illustration into a rigged 3D character with your own AI.**

[한국어 안내](README.ko.md) · [Download for Windows](https://github.com/tkdguscjsgk-alt/Tammi3D/releases/tag/v0.1.0) · [Modeling guide](docs/recipe.md) · [MIT license](LICENSE)

Created by **@tammi_insta** · Follow on [Instagram](https://www.instagram.com/tammi_insta/) · [Threads](https://www.threads.com/@tammi_insta) · [X @tammixxxxx](https://x.com/tammixxxxx)

![Four rendered angles of Pip wearing a pilot cap and winged mailbag](examples/courier-four.png)

*Pip the Sky Courier is the hand-authored, offline example. [Edit the recipe](examples/courier.json) to see how the cap, scarf, satchel and rear closures are built.*

## A real single-image run

![Pipra generated from one front drawing, rendered from four sides](examples/sprout-four.png)

[Input drawing](examples/sprout.png) · [Generated design](examples/sprout.json) · [Rebuild instructions](examples/README.md)

We made the input illustration for this test with image generation, then submitted that single image to Codex CLI through the studio. The AI reviewed the first renders, raised the hat brim and restored the visible bangs. The sheet above is the final 3D render without hand edits. This Windows run took about 4 minutes 20 seconds including review and Blender export. The illustration's proportions, mouth and hat stitching differ in the result. Time and quality vary by provider and subject.

## What happens with a new drawing?

1. Drop or paste one upright, front-facing character. Select your vision provider and click **Generate 3D**.
2. Your AI measures proportions and designs individual surfaces, tapered curves, clothing panels and props in a bounded JSON format.
3. Orbit builds a skinned character locally. The viewer, turntable and animation share the same mesh.
4. With review enabled, the AI sees the reference and actual front, right, rear and left renders. It can revise individual parts. The second call is used for repair instead if the first response cannot be built.
5. Rotate, blink, wave and inspect the result. Download a GLB, VRM 1.0, offline HTML viewer, editable recipe, four-view PNG and optional Blender project.

**Try the included sample before connecting an account.** It uses the same geometry engine as new projects and makes zero AI calls.

## Start

**Windows x64** — Download `Orbit3D-Windows-x64.zip` from [Releases](https://github.com/tkdguscjsgk-alt/Tammi3D/releases/tag/v0.1.0), extract it completely and open `Orbit3D.cmd`. Keep the terminal open while using the studio. The app runs on your PC.

**From source on Windows, macOS or Linux** — Use Python 3.11–3.13, a WebGL 2 browser and Chrome, Edge or Playwright Chromium for still renders.

```sh
git clone https://github.com/tkdguscjsgk-alt/Tammi3D.git
cd Tammi3D
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux instead
# source .venv/bin/activate
python -m pip install -r requirements.txt
python -m orbit studio
```

If no supported browser is installed, run `python -m playwright install chromium`. For optional Blender export, install Blender 5.2 or set `ORBIT_BLENDER` to the executable path. Use `Ctrl+C` to stop the local studio.

## Connect your AI

| Provider | What to set up before launch |
|---|---|
| [Codex CLI](https://developers.openai.com/codex/cli/) | Install on your PATH and run `codex login`. Use a current version with image input and `--ignore-user-config`. |
| [Claude Code](https://code.claude.com/docs/en/cli-reference) | Install `claude` on your PATH and sign in. The adapter uses print mode, a single streamed image message and no tools. |
| [Gemini API](https://ai.google.dev/gemini-api/docs/image-understanding) | Set `GEMINI_API_KEY` and choose an image-capable model your account can access. |
| [OpenAI API](https://developers.openai.com/api/docs/guides/images-vision/) | Set `OPENAI_API_KEY`. The default is `gpt-5-mini`. API usage is billed separately. |
| [Ollama](https://docs.ollama.com/capabilities/vision) | Start Ollama on its default loopback port with an installed **local vision model**. Confirm the exact model in options. |
| OpenAI-compatible | Set `ORBIT_BASE_URL` including `/v1`, `ORBIT_CUSTOM_MODEL` and optionally `ORBIT_API_KEY`. The endpoint must accept image data URLs in Chat Completions. |

Set variables in the launching environment. Restart the app after setup. Use **Generation options** to select a model, disable visual review or request Blender export. CLI detection checks installation, not account access. The custom adapter never reuses an OpenAI key. Small models may struggle with the length and geometry of a detailed recipe.

### Use an existing AI assistant directly

Open the checkout in a vision-capable coding assistant and ask it to follow [the Orbit3D skill](skills/orbit3d/SKILL.md) with your drawing. It can author the recipe and inspect rendered views using its own tools. The skill needs the local engine and Python environment.

```sh
python -m orbit providers
python -m orbit demo
python -m orbit generate drawing.png --provider codex
python -m orbit generate drawing.png --provider ollama --model qwen2.5vl:7b --no-review
python -m orbit build examples/courier.json --blend
python -m orbit prompt
```

## What to expect

Orbit is tuned for stylized humanoids in a relaxed A-pose. Include hair, feet and both hands with clear gaps. A single drawing leaves the back and depth uncertain. The AI invents hidden details. Faces, patterns and proportions can change, and clothing can overlap. Review the four angles and play the wave before using a model. You can adjust any part in [the recipe](docs/recipe.md) and rebuild without another AI call.

The GLB carries the greeting and expression targets. The VRM is a separate T-pose export with restrictive personal-use metadata by default. Edit the metadata for your intended use and rights. The exported meshes favor detail over low polygon count. Test and optimize them for your target device.

## Where your work goes

- The studio listens on `127.0.0.1`. Completed projects stay in `orbit-output/<id>/`, including a resized PNG reference up to 1500 pixels on its long side. You can change the output parent with `ORBIT_OUTPUT`.
- Only press **Generate** with an image you can share with the selected provider. A remote service receives the working image and prompt. Review can send the reference, recipe and rendered sheet a second time. Your provider's costs, quotas and retention rules apply. Local Ollama can be used without a cloud account.
- No project is automatically sent to GitHub or the creator. No API keys are entered in the browser. Treat the project directory and generated files as private. Follow links open only when clicked.
- An unavailable AI or invalid response produces an error or warning. There is no silent switch to another provider. The renderer accepts data only, never model-authored Python or shell commands.

## Development

Run `python -m unittest discover -s tests -v`. The third-party renderer is bundled so viewers work offline. To refresh it, install `three@0.187.0` and `rolldown@1.3.4` in a disposable Node environment and run `node tools/bundle.mjs /path/to/node_modules`. The project code is [MIT](LICENSE). [Three.js](orbit/vendor/three.LICENSE.txt) retains its own notice. Your input art and provider outputs retain their own terms.
