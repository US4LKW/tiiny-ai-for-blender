# Tiiny AI for Blender

![Tiiny AI for Blender — an image-to-3D workflow inside Blender](docs/images/Layout.png)

**Turn photographs and reference images into textured 3D models in Blender, powered by your local Tiiny AI Pocket Lab.**

**Community Preview · v0.2.0 (dev-0.4.3) · Blender 4.3+ · MIT License**

[**Current Workflow Guide**](docs/WORKFLOW_v0.2.0.md) · [Release Notes](https://github.com/US4LKW/tiiny-ai-for-blender/releases/tag/v0.2.0) · [Report an Issue](https://github.com/US4LKW/tiiny-ai-for-blender/issues)

The current refresh passed all 24 automated regression checks and single-view device validation covers all three engines. Full practical multi-view reconstruction and advanced combinations remain under testing. Follow the v0.2.0 release for refreshed installers as validation progresses.

## Downloads

Choose the ZIP for your operating system and Blender's processor architecture. Each package includes the compatible Pillow wheels for supported Blender versions.

| Operating system | Download | Size |
| --- | --- | ---: |
| Windows (Intel / AMD, 64-bit) | [**Windows x64**](https://github.com/US4LKW/tiiny-ai-for-blender/releases/download/v0.2.0/tiiny_ai_for_blender-0.2.0-windows_x64.zip) | 27.8 MiB |
| Windows (ARM, 64-bit) | [**Windows ARM64**](https://github.com/US4LKW/tiiny-ai-for-blender/releases/download/v0.2.0/tiiny_ai_for_blender-0.2.0-windows_arm64.zip) | 10.4 MiB |
| Linux (Intel / AMD, 64-bit) | [**Linux x64**](https://github.com/US4LKW/tiiny-ai-for-blender/releases/download/v0.2.0/tiiny_ai_for_blender-0.2.0-linux_x64.zip) | 27.3 MiB |
| macOS (Apple silicon) | [**macOS ARM64**](https://github.com/US4LKW/tiiny-ai-for-blender/releases/download/v0.2.0/tiiny_ai_for_blender-0.2.0-macos_arm64.zip) | 18.6 MiB |
| macOS (Intel) | [**macOS x64**](https://github.com/US4LKW/tiiny-ai-for-blender/releases/download/v0.2.0/tiiny_ai_for_blender-0.2.0-macos_x64.zip) | 21.3 MiB |

Install the ZIP directly via Blender's **Install from Disk**.

> **Independent community project.** This is not an official product of Blender, Tiiny AI, Tencent, or Microsoft. A compatible Tiiny AI Pocket Lab is required for 3D generation. The extension does not itself run the 3D models on your computer, and no separate Blender MCP server is required.

## What can it do?

- Generate 3D geometry from an image with **Tencent Hunyuan3D 2.1**, **Microsoft TRELLIS.2 4B**, or **TencentARC Pixal3D** running on Tiiny.
- Optionally generate **PBR colors and materials** and automatically import the resulting **GLB** into Blender.
- Prepare an ordinary photo with optional local **background removal, alpha-mask cleanup, cropping, centering, and resizing**.
- Choose local AI, Tiiny AI, or no background removal independently of Pillow post-processing. Choose Single or Multiple reference views when supported. Load and unload engines from Blender, with NPU memory checks.
- Choose **Draft, Standard, Maximum, or Custom** quality, with model-specific controls sourced from the Tiiny API.
- View step-by-step progress, cancel local waiting, and save diagnostic information for troubleshooting.
- Save generated models to a folder of your choice.

### At a glance

| Feature | Details |
| --- | --- |
| Blender | Version **4.3 or newer** (demonstrated with Blender 5.3) |
| 3D engines | `Tencent/Hunyuan3d-2.1`, `microsoft/TRELLIS.2-4B`, `TencentARC/Pixal3D` |
| 3D computation | Runs on **Tiiny AI Pocket Lab** |
| Optional image preparation | Local BiRefNet/rembg or on-device Tiiny BiRefNet; bundled Pillow for post-processing |
| Output | GLB geometry with optional PBR materials |
| Control | Direct Tiiny API; **no external MCP bridge required** |
| License | MIT — see [LICENSE](LICENSE) and [credits](#license-credits-and-image-rights) |

## How This Project Began

The idea began when I watched a Tiiny AI video: **[Tiiny x Blender: Limit Less, Create More](https://youtu.be/zodag03kS6o)**.

I loved the idea of using a compact local AI device with Blender and wanted to try the integration myself. I asked where to find the demonstrated add-on and eventually learned that some members of the community had built their own solutions. So I decided to create one for my own Tiiny AI Pocket Lab.

### Putting Image-to-3D to a Real-World Test

While exploring other image-to-3D demonstrations, I noticed that many authors used simple, recognizable objects — often a rubber duck. A duck is a good introductory test: it has a distinctive silhouette, smooth surfaces, and bright colors. But such a simple example does not show every challenge these models face.

**I wanted to see what would happen with a real photograph that was never prepared for 3D reconstruction.**

For this experiment, I chose a photograph of my friend **Tatiana**, who gave me permission to use her image in this project and its public demonstration. The photo includes a busy background, a natural pose, a turned head, curly hair, layered clothing, and many small details. It challenges the automatic background-removal tool as well as the 3D model.

I did not isolate the subject manually in Photoshop. I loaded the original photo, let the add-on remove the background and prepare the input, and generated a model using **Hunyuan3D 2.1 on Tiiny**.

**The very first attempt surprised me:** the result was recognizable, detailed, and textured. It was not flawless — reconstructing a person from one view is inherently difficult — but it was far better than I expected.

![Tatiana rendered with PBR materials in Blender](docs/images/Shading.png)

*Hunyuan3D 2.1 result in Blender's Material Preview. Demonstration published with the subject's permission.*

### Why automatic image preparation matters

During development I discovered that small shadows, weak alpha pixels, background clutter, and framing can become unwanted geometry. I wanted to reduce the need for repetitive manual editing, so I integrated optional local image-preparation tools into the add-on.

They can remove a background, clean weak mask residues, center and crop a subject, and produce a prepared PNG. **You remain in control:** choose Background = None and disable Post-processing to send a fully prepared image unchanged. Optional local AI can be disabled or removed in Preferences; Pillow remains available.

For opaque images that produce a floor artifact in Hunyuan3D, enable **Hard alpha mask** in the main preparation panel. The controlled mug test produced a clean cup with both local and on-device segmentation using this option. Keep soft alpha for fine or translucent details. Prepared-image status also reports foreground enlargement.

## Supported 3D engines

**Hunyuan3D 2.1** has produced particularly good results for my more complex images, including this human figure. It supports geometry generation followed by optional texture creation and GLB export.

**TRELLIS.2 4B** is a fast and interesting alternative, especially worth experimenting with for simpler objects. It can also produce holes, unwanted internal surfaces, and other geometry artifacts on some inputs. Its **1024/high** path is experimental on Tiiny; the add-on includes a separate confirmation control for that mode.

**Pixal3D** provides a 1024-cascade image-to-3D pipeline with PBR materials and support for a single reference, automatic four-view input, labeled four-view input, and calibrated camera views. The extension exposes the model's own sampling, geometry, camera and export parameters. Single-view geometry and PBR generation completed in the controlled real-device tests. Multi-view reconstruction quality remains under testing. See [TencentARC Pixal3D](https://github.com/TencentARC/Pixal3D) and the [API parameter guide](docs/API_PARAMETERS.md#pixal3d).

Advanced controls remain accessible for all three engines and follow the capabilities published by the selected Tiiny model. If you find better preset combinations or a reliable way to reduce mesh artifacts, please share your results in [Issues](https://github.com/US4LKW/tiiny-ai-for-blender/issues).

## Quick installation

1. Choose the ZIP for your platform from [Downloads](#downloads). **Do not extract it.** GitHub's automatically generated repository ZIP is a source archive.
2. In Blender, open **Edit → Preferences → Get Extensions**. Open the menu and choose **Install from Disk**.
3. Select the extension ZIP and enable **Tiiny AI** if prompted.
4. Find **Tiiny AI** under **Preferences → Add-ons**. Enter the Tiiny API address (for example `http://tiinyhost.local`) and your personal API key. Never publish your key.
5. Choose an input folder and an output folder, select Hunyuan3D, TRELLIS.2 or Pixal3D, then check the connection. The extension discovers installed engines, checks NPU memory and loads the selected engine.
6. In the 3D Viewport, press **N**, open the **Tiiny AI** sidebar, choose an image and click **Generate 3D + Import GLB**.

Pillow is bundled in the installer. Optional **local AI background removal** installs BiRefNet in an isolated environment (enabled by default). While it installs or if it is disabled, Auto uses Tiiny background removal. Choose None and disable Post-processing to use an already prepared image unchanged. The local AI cache may be removed separately in Preferences. For source builds, run `python tools/build_extension.py` to build the separate platform installers with pinned Pillow wheels.

**[Follow the current workflow and installation guide](docs/WORKFLOW_v0.2.0.md)**

## Documentation

- **[Complete Illustrated User Guide](docs/USER_GUIDE.md)** — installation, API configuration, image preparation, generation, shading, updates, and uninstalling, with step-by-step screenshots.
- [Technical Installation Notes](docs/INSTALLATION.md)
- [Model API Parameters](docs/API_PARAMETERS.md)
- [Mask Cleanup](docs/IMAGE_MASK_CLEANUP.md)
- [TRELLIS Diagnostics](docs/TRELLIS_DIAGNOSTICS.md)
- [Network and Cancellation](docs/NETWORK_AND_CANCELLATION.md)
- [Troubleshooting Image Preparation](docs/PREVIEW_BACKGROUND_TROUBLESHOOTING.md)
- [Development History](docs/DEVELOPMENT_HISTORY.md)
- [v0.2.0 Release Notes](RELEASE_NOTES_v0.2.0.md)

## Community and feedback

This began as a personal experiment and grew through repeated testing. It is a **community preview**, not a promise of perfect 3D reconstruction. I would love to hear what you make with it, what fails, and which parameter combinations actually work on your device.

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). Please include your model, TiinyOS version, chosen preset, and (when possible) a sanitized diagnostic JSON in bug reports. **Never include an API key.**

## License, credits, and image rights

The source code is distributed under the **[MIT License](LICENSE)**. Use, modification, and redistribution are allowed under its terms, including preservation of copyright and license notices. An important starting point for this project was [Siddharth Ahuja's Blender MCP](https://github.com/ahujasid/mcp-for-blender); its attribution and MIT notice are retained in [LICENSE_ORIGINAL_MCP.txt](LICENSE_ORIGINAL_MCP.txt). Thanks to the Tiiny AI community and the creators of the models and image tools used here.

The code license **does not grant reuse rights to the demonstration photographs and screenshots**. The Tatiana example is published with permission for this project's documentation. See [Image Rights](docs/IMAGE_RIGHTS.md) and [Third-Party Notices](docs/THIRD_PARTY_NOTICES.md).

This project is independent and is **not affiliated with or endorsed by** Blender Foundation, Tiiny AI, Tencent, or Microsoft.
