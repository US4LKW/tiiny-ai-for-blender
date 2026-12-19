# Installation and update - v0.2.0

## Install from Disk

1. Download the ZIP for your operating system and processor architecture from [Downloads](../README.md#downloads).
2. Open Blender 4.3 or newer. In Preferences > Get Extensions, choose **Install from Disk** and select the ZIP without extracting it.
3. Enable Tiiny AI. Each installer includes Pillow wheels for its selected platform and the supported Python ABIs. Blender manages this mandatory image-processing dependency as part of the extension.
4. Under Preferences > Add-ons > Tiiny AI, enter the local Tiiny address (for example `http://tiinyhost.local`) and your API key. Keep the key private. Select the input and output folders.
5. Check the connection and select Hunyuan3D 2.1, TRELLIS.2-4B, or Pixal3D. The extension discovers installed engines and checks NPU availability before loading. Download missing engines through TiinyOS or Tiiny CLI Model Store.
6. Open the N sidebar in the 3D Viewport and open Tiiny AI. See the [current workflow guide](WORKFLOW_v0.2.0.md).

## Optional local background removal

BiRefNet is the default local background remover. It is installed in a private Python environment by the optional local AI setup, which requires uv and a first-use internet connection. The extension's Pillow dependency and all mathematical image preparation remain available if you disable or remove local AI. If local AI is unavailable, Auto uses on-device Tiiny removal. You can also select None and disable Post-processing for a fully prepared input.

The original image is retained. Prepared PNGs, masks and generated GLBs are written to your selected output folder. Cleanup of a fresh segmentation mask preserves the existing mask-cleanup algorithm; alpha already supplied by the user is preserved by default.

## Update and removal

For a regular upgrade, install the new extension ZIP using Blender's extension manager. Restart Blender if it requests a restart. Existing optional AI weights and prepared images are retained. Verify the stored connection and selected engine.

### Same-version installer refresh

The latest 0.2.0 ZIP includes preview stability fixes (development build dev-0.4.1). Download it again and install it from disk even if Blender already shows version 0.2.0. If Blender does not replace the installed package, remove the extension using Blender's extension manager and install the refreshed ZIP. Keep the optional local AI environment for this update.

Use **Remove local tools** in Tiiny AI Preferences to delete only the extension's private optional segmentation environment and prevent automatic reinstallation; it leaves bundled Pillow available. **Install / Retry** enables and restores the local tools. Clean Uninstall is for removing the extension and its private optional environment. Blender manages shared wheel lifetimes; the extension never uninstalls shared Pillow or modifies another extension's packages.

## Building from source

The GitHub source ZIP is not the installable extension. Build it with:

```bash
python tools/build_extension.py
```

This downloads the pinned Pillow wheels if necessary, verifies SHA-256 checksums, and writes one ZIP per supported platform to `dist/`. Use `--platform windows-x64` to build a single platform and `--wheel-dir` to supply an existing directory of matching wheels. Each archive contains the platform-specific manifest, extension entry point, license, and compatible wheels. Do not run pip into Blender's own Python manually.
