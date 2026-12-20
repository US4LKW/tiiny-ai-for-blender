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

## Current refresh (dev-0.4.3)

- Guard alpha resampling against new unsupported transparent rings and clear RGB in fully transparent pixels after fresh segmentation.
- Provide an optional Hard alpha mask for opaque subjects, with direct access in the Hunyuan image panel and enlargement feedback after preparation.
- Improve simple and Advanced modes, independent background replacement, multi-view selection and prepared primary-image handling for Pixal3D, advanced sampling controls, export option validation and stale preview recovery.
- Refresh prepared-image caches when the preparation revision or relevant backend changes. Keep the installed private local AI environment and bundled Pillow.

## Validation

- All 24 automated regression checks passed. Blender 5.3.1 headless interface, reference management and scene import checks passed. All five platform ZIP manifests passed Blender validation.
- Live single-view testing of the image preparation implementation on TiinyOS 0.1.62 completed 90 preparation cases, 27 geometry runs and three PBR runs across all three engines. The three textured GLBs imported and rendered in Blender. Hard alpha removed the Hunyuan floor artifact in both tested opaque-mug variants.
- Multi-view request submission and workflow logic have been tested. Complete multi-view reconstruction, calibrated cameras and more extensive practical testing of advanced combinations are still in progress.

**Community preview:** follow this release for updates. The v0.2.0 installers and source will be refreshed as further practical validation is completed. Download the latest ZIP for your platform and reinstall it from disk.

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
