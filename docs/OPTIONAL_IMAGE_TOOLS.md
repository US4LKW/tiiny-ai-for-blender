# Image preparation modes - 0.2.0

The add-on uses bundled Pillow for optional mathematical image post-processing independently of the local AI environment. Local BiRefNet/rembg is installed by default in a private environment, can be disabled or removed, and can be reinstalled explicitly. Tiiny's own background stage is supported by the selected Hunyuan3D, TRELLIS.2, or Pixal3D engine.

| Background choice | Behavior |
|---|---|
| Auto | Ready local AI first, otherwise Tiiny AI |
| Local AI | Selected installed rembg segmentation model |
| Tiiny AI | Device-side background removal, independent of 3D generation |
| None / prepared input | Preserve the input image or its existing alpha |

Post-processing is separately On or Off. On can clean freshly generated alpha, crop the subject, resize and center it on the chosen canvas. Off preserves image geometry and skips mask cleanup. Choose None plus Off to transmit original bytes directly. Existing user-provided transparency is preserved by default. The optional local neural environment is not required for post-processing.

While local AI is installing or disabled, Tiiny and direct inputs remain accessible. Remove local tools deletes only the add-on's isolated environment and private model weights. Blender's extension manager handles the bundled Pillow dependency. User images, generated GLBs, prepared files and shared caches are preserved.

Use Single/Multiple for TRELLIS.2 and Pixal3D. Hunyuan3D uses a single reference for shape generation. The Advanced controls provide mask, canvas, crop, resize, center and upscaling settings for all three models. Multi-view references retain separate preparation states. See [the current workflow](WORKFLOW_v0.2.0.md).
