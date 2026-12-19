# Tiiny AI for Blender 0.2.0 - Community Preview

- Adds Pixal3D alongside Hunyuan3D 2.1 and TRELLIS.2.
- Discovers installed models, retains selected engine, checks available NPU memory, loads the selected model, and unloads Tiiny-recommended inactive resident models when necessary. Missing engines produce a Model Store message; initial connection falls back to the first installed supported model.
- Adds optional local BiRefNet, on-device background removal, and independent Pillow post-processing. Pillow is included in the extension installer. The optional local AI environment can be disabled or removed separately.
- Adds single- and multi-view inputs, independent image preparation, Pixal3D profiles, and model-specific advanced schema controls.
- Preserves mask cleanup, existing transparency, geometry-only/PBR output, diagnostics, and cancellation safeguards.
- Adds the Hunyuan conditioning render option and expanded schema validation. Advanced parameters and multi-view paths are preview features that need real-device owner validation.

## Validation

- All 23 automated test scripts passed.
- Blender 5.3 headless registration, real RNA controls, installer validation and installation with Pillow 13.0.0 passed in an isolated test profile. A second test extension retained access to Pillow after removal of Tiiny AI.
- Hunyuan3D completed a live shape, texture and export run on TiinyOS 0.1.62, producing a valid GLB with one material and two textures.
- TRELLIS.2 accepted a two-view request and Pixal3D accepted a four-view request. Both test tasks were cancelled after submission and the models were unloaded. Full multi-view reconstruction quality, calibrated cameras and advanced stage combinations remain to be tested by users.

## Installation

Install `tiiny_ai_for_blender-0.2.0.zip` from disk under Blender Preferences > Get Extensions. The archive is a Blender Extension installer. Keep existing private tools during a normal update. No extra Pillow installation is required. Local AI installation requires uv and internet access at first use; Tiiny AI and prepared images remain available independently.
