# Tiiny AI for Blender 0.2.0 - Community Preview

- Supports three Tiiny image-to-3D engines:
  - **Hunyuan3D 2.1** — single-reference shape generation, optional conditioning renders and PBR textures.
  - **TRELLIS.2-4B** — single-reference or multiple-view shape generation, optional PBR textures and model-specific surface processing.
  - **Pixal3D** — 1024-cascade generation with single-reference, automatic four-view, labeled four-view and calibrated-camera profiles, optional PBR textures, and model-specific surface processing.
- Discovers installed models, retains selected engine, checks available NPU memory, loads the selected model, and unloads Tiiny-recommended inactive resident models when necessary. Missing engines produce a Model Store message; initial connection falls back to the first installed supported model.
- Adds optional local BiRefNet, on-device background removal, and independent Pillow post-processing. Pillow is included in the extension installer. The optional local AI environment can be disabled or removed separately.
- Adds single- and multi-view inputs, independent image preparation, Pixal3D profiles, and model-specific advanced schema controls.
- Preserves mask cleanup, existing transparency, geometry-only/PBR output, diagnostics, and cancellation safeguards.
- Adds the Hunyuan conditioning render option and expanded schema validation. Advanced parameters and multi-view paths are preview features that need real-device owner validation.

## Installer refresh (dev-0.4.1)

The v0.2.0 installer has been updated to keep prepared-image thumbnails stable when the same PNG is reused, avoid duplicate preparation requests during rapid option changes, and include the full set of reference views when determining whether preparation is up to date. Download the refreshed ZIP and reinstall it from disk. The extension version remains 0.2.0.

## Validation

- All 23 automated test scripts passed.
- Blender 5.3 headless registration, real RNA controls, installer validation and installation with Pillow 13.0.0 passed in an isolated test profile. A second test extension retained access to Pillow after removal of Tiiny AI.
- Hunyuan3D completed a live shape, texture and export run on TiinyOS 0.1.62, producing a valid GLB with one material and two textures.
- TRELLIS.2 accepted a two-view request and Pixal3D accepted a four-view request. Both test tasks were cancelled after submission and the models were unloaded. Full multi-view reconstruction quality, calibrated cameras and advanced stage combinations remain to be tested by users.
- On Blender 5.3.1, live single-view tests completed Hunyuan PBR generation and TRELLIS.2 geometry generation and imported both GLBs. Local and Tiiny background removal, independent post-processing, direct prepared input, and the local-AI-disabled fallback worked. Pixal3D prepared the image and accepted shape generation, but Tiiny reported that its model was no longer loaded during inference; a subsequent isolated retry was cancelled. Full Pixal3D generation remains unverified.
- The refreshed source passed all 23 automated tests and a separate Blender 5.3.1 registration and RNA smoke test. The preview stability regression tests cover repeated cached results, unchanged options and rapid preparation requests.

## Installation

Choose the installer for your operating system and processor architecture. Each ZIP bundles the compatible Pillow wheels.

| Platform | Installer | Size |
| --- | --- | ---: |
| Windows (Intel / AMD, 64-bit) | [Windows x64](https://github.com/US4LKW/tiiny-ai-for-blender/releases/download/v0.2.0/tiiny_ai_for_blender-0.2.0-windows_x64.zip) | 27.8 MiB |
| Windows (ARM, 64-bit) | [Windows ARM64](https://github.com/US4LKW/tiiny-ai-for-blender/releases/download/v0.2.0/tiiny_ai_for_blender-0.2.0-windows_arm64.zip) | 10.4 MiB |
| Linux (Intel / AMD, 64-bit) | [Linux x64](https://github.com/US4LKW/tiiny-ai-for-blender/releases/download/v0.2.0/tiiny_ai_for_blender-0.2.0-linux_x64.zip) | 27.3 MiB |
| macOS (Apple silicon) | [macOS ARM64](https://github.com/US4LKW/tiiny-ai-for-blender/releases/download/v0.2.0/tiiny_ai_for_blender-0.2.0-macos_arm64.zip) | 18.6 MiB |
| macOS (Intel) | [macOS x64](https://github.com/US4LKW/tiiny-ai-for-blender/releases/download/v0.2.0/tiiny_ai_for_blender-0.2.0-macos_x64.zip) | 21.3 MiB |

Install your ZIP from disk under Blender Preferences > Get Extensions. Keep existing private tools during a normal update. No extra Pillow installation is required. Local AI installation requires uv and internet access at first use; Tiiny AI and prepared images remain available independently.
