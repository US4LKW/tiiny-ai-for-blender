# Workflow in version 0.2.0

Choose the ZIP for your platform from [Downloads](../README.md#downloads) and use **Install from Disk**. The extension supports Hunyuan3D 2.1, TRELLIS.2-4B and Pixal3D on Tiiny. This community preview uses the TiinyOS 0.1.62 image-to-3D capabilities. All three engines completed the single-view preparation, geometry and PBR validation matrix. Multi-view reconstruction quality and advanced combinations require further device testing.

## Connect and select an engine

1. Enter your Tiiny base address and API key under Preferences > Add-ons > Tiiny AI. The key stays in your local Preferences.
2. Check the connection. The installed supported engine list is read from Tiiny. The saved engine is preferred; if it is unavailable at connection time, the first installed engine in the order Hunyuan3D, TRELLIS.2, Pixal3D is selected. A missing engine selected manually displays instructions to use the Model Store in TiinyOS or Tiiny CLI.
3. Load / Refresh checks the NPU capacity and starts the selected engine if needed. If memory is insufficient, the extension unloads the inactive resident models recommended by Tiiny. Running tasks on other models are protected. Unload releases the selected engine.
4. The API key, connection, model readiness and local AI setup report separate status messages.

## Prepare references

Background is independent of Post-processing:

| Background | Result |
|---|---|
| Auto | Local AI if ready, otherwise Tiiny background removal |
| Local AI | Local BiRefNet, or another selected available rembg model |
| Tiiny AI | On-device foreground removal; does not generate a 3D object |
| None / prepared input | Preserve the original image or supplied alpha |

Post-processing On applies the selected mask cleanup, cropping, resizing and centering. Off keeps the segmentation mask without framing or resizing. With Background None and Post-processing Off the source bytes are sent directly. Transparent input normally skips segmentation. Replace existing alpha is available independently of Post-processing for AI background modes.

The prepared image status reports enlargement when the cropped foreground is scaled up. Enlargement cannot restore source detail. For opaque subjects with unwanted floor geometry in Hunyuan3D, enable **Hard alpha mask** in the main image panel. This converts the final alpha to fully opaque or transparent. Soft alpha remains the default for fine or translucent details. The workaround removed the floor in both local and Tiiny segmentation tests of an opaque mug. See [Mask cleanup](IMAGE_MASK_CLEANUP.md).

Pillow is bundled and does not require a separate install. Local AI is optional and installs in its private environment when enabled. You can disable, remove and reinstall Local AI in Preferences without deleting Pillow, your source photos or generated models. Auto uses Tiiny while Local AI is unavailable. Local setup requires uv and internet access the first time.

## Single and multiple views

Select one source photo by default. TRELLIS.2 and Pixal3D also provide a Multiple mode with a list of reference views. Add images of the same subject, preview individual images, reorder or remove views, and generate a single 3D object. Move the desired primary reference to the first position for automatic or calibrated inputs. Pixal3D four-view input uses the front role as primary regardless of list order. Prepare / Refresh can process the group before generation. Images are processed separately with the same settings.

TRELLIS.2 supports up to sixteen views. Pixal3D automatic multi-view and four-view profiles require four photos; four-view roles must be front, right, back and left. For a single automatic Pixal3D input, foreground alpha is required. The calibrated profile accepts actual camera-to-world matrices in the device convention and horizontal field of view; the add-on preserves input frame geometry for this profile. This workflow needs real-device validation. Hunyuan3D uses a single input reference for shape generation; its render option prepares conditioning views for texture generation.

## Quality and export

Choose an advertised simple preset and PBR materials or geometry only. Enable Advanced mode to access per-stage advertised parameters, Custom overrides, mesh cleanup, separate texture sampling when published, render conditioning when supported, photo projection, baking and UV settings. Nested parameters and array inputs are available as schema-aware controls. The actual API capabilities determine available settings. Switching to simple mode suspends advanced generation overrides, fixed seed, polygon budget and intermediate mesh downloads. Your advanced values are restored when you enable Advanced again. Preparation settings remain available for the selected reference. The generated GLB is imported when the pipeline completes successfully. Pause/Resume is exposed for active tasks when advertised by the engine; Stop remains available even during a connection problem.

For Hunyuan conditioning views, enable PBR and Render texture conditioning views before editing the Render stage controls. For combined Texture export, enable the Texture export override and use its nested export options. Use the separate Export stage for independent export overrides. The request preview validates conflicting settings before submission.

The TRELLIS high/1024 path remains experimental because an earlier run lost network responsiveness; enable it explicitly in Advanced. Pixal3D uses its own 1024-cascade pipeline.

## Testing and reporting

Please report your Blender version, TiinyOS, selected model, input mode, quality, and sanitized generation report through GitHub Issues. Do not share your API key or private images. The old user guide illustrations remain useful for the basic Blender installation and Material Preview workflow, but some settings labels have changed.
