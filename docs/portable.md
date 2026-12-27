# Windows portable edition

1. Download **Tammi3D-Windows-x64.zip** from the project's GitHub Releases. Choose **Extract All** to a short, writable path such as `C:\Tammi`. Open the extracted **Tammi3D** folder.
2. Double-click **Tammi3D.cmd**. Keep the console window open. If no browser opens, paste the printed local address into a browser.
3. Explore the Pipra model without an AI account. For a new design, configure a supported AI provider first. A local CLI still needs its own sign-in. AI usage and provider charges are separate.
4. Stop the studio with Ctrl+C or by closing its console window.

The ZIP includes a private Python runtime and the libraries the studio needs. It does not install Python or change your PATH. Use a 64-bit Windows 10 or 11 PC with Chrome or Microsoft Edge and WebGL 2 for rendering. Optional Blender export needs Blender. Avoid a network share or a long extraction path. Keep the folder together.

Your work is stored under `tammi3d-output` by default. Move or back up that folder before discarding an old copy. Never upload that folder with a bug report.

## Rebuild the ZIP

On Windows x64 with Python 3.11+ and pip, run from the checkout.

```powershell
python -IB tools/windows_portable.py --out ..\build\Tammi3D-Windows-x64.zip
```

The first build downloads the [official CPython 3.13.17 embeddable package](https://www.python.org/downloads/release/python-31317/) and pinned wheels from PyPI. The builder checks each archive against its pinned SHA-256 digest. Pip runs offline on those verified wheels in temporary storage. Later builds can reuse the downloads beside the ZIP. Select another download directory with `--cache`.

The launcher uses the embedded interpreter's explicit import paths and UTF-8 mode. No system site packages are imported. Third-party license terms remain with their components under `.runtime`, the package metadata folders ending in `.dist-info`, the Playwright driver directory and `tammi3d/vendor`. The project license covers Tammi3D's own code.
