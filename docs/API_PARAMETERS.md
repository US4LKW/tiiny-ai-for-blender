> **Version 0.2.0:** The live capability fixtures `tiiny_capabilities_*_0162.json` include updated Hunyuan3D, TRELLIS.2 and Pixal3D parameters. The add-on reads the active engine capabilities. The legacy fixtures and descriptions below remain useful for earlier device versions. See [current workflow](WORKFLOW_v0.2.0.md).

# Parameters and precedence

This guide describes the capability fixtures supplied with the add-on for Hunyuan3D 2.1, TRELLIS.2-4B and Pixal3D. The current response from the selected Tiiny device always takes precedence. A field accepted by the API is not proof that its native model implementation is identical to an upstream project.

| Engine | Shape pipeline | Reference inputs |
| --- | --- | --- |
| Hunyuan3D 2.1 | Octree precision tiers | Single image; optional conditioning renders for texture generation |
| TRELLIS.2-4B | 512 or 1024 | Single image or up to 16 views without camera poses |
| Pixal3D | 1024 cascade | Single image, automatic four-view, labeled four-view or calibrated views |

## How settings combine

1. Select a generation preset. Custom has its own selectable base.
2. Choose the independent TRELLIS or Pixal3D surface profile, if applicable.
3. A nonzero Target polygons value requests an explicit decimation budget.
4. When manual overrides are enabled, checked global and stage values replace inherited values. Boolean Inherit keeps the inherited value.
5. The add-on fetches capabilities again and validates the complete stage plan before submitting the first task. Removed explicit controls, changed bounds, unsupported enum values, and contradictory settings stop the job with an explanation.

Manual overrides and Custom bases are stored per model. Switching to Custom from Draft, Standard, or Maximum retains that preset as the Custom base. Choosing Server defaults omits the preset's quality values. In the other modes, manual settings have no effect unless Enable manual overrides is selected. Advanced mode provides independent texture seed and inference quality where the stage publishes those parameters. Those values take precedence over the shared seed and inference preset for Texture.

## TRELLIS.2

### Global quality controls

| Control | Advertised choices | Where used |
| --- | --- | --- |
| Geometry precision (`output_precision`) | `draft`, `standard`, `high` | Shape. The supplied capabilities map the first two to pipeline 512 and high to 1024. |
| Inference quality (`inference_quality`) | `fast`, `balance`, `quality` | Shape and texture sampling, filtered by each stage's controls. |
| Asset processing quality (`asset_quality`) | `fast`, `balance`, `quality` | Geometry processing and export. Internal budgets and algorithms are not exposed by these names. |
| Seed | Explicit integer, or -1 in the UI to omit it | Shape and texture when advertised. -1 is not a promise of randomization or of a fixed server seed. |

Standard explicitly requests standard/balance/balance. Draft requests draft/fast/fast. Maximum requests high/quality/quality. The server's supported choices are checked; no undocumented native sampling parameters are added.

As of development build dev-0.3.9, effective TRELLIS shape resolutions above 512 require **Allow experimental 1024** for the current session. The check uses the final shape parameters after Custom/manual precedence; it does not silently change the Maximum recipe. Unknown server-default resolution remains unknown. Hunyuan and Pixal3D use their own pipelines. Detailed stage schemas take precedence over a broader top-level quality enum.

### Stage controls

| Stage | Parameter | Published schema | Meaning and limits |
| --- | --- | --- | --- |
| Shape | `pipeline_type` | `512` or `1024`, nullable | Explicit Tiiny pipeline choice. It replaces an inherited geometry-precision alias. Conflicting explicit precision and pipeline overrides are rejected. Native cascade names are not sent. |
| Geometry | `simplify` | Boolean, default true | Whether to run mesh decimation, according to the server description. It is separate from selecting the geometry stage. |
| Geometry | `target_faces` | Integer 4-2,000,000, nullable | Mesh face/triangle budget. UI name: Target polygons. Zero is a client sentinel to omit it; zero is never sent as an explicit budget. It does not detect human faces. |
| Geometry | `remesh_resolution` | Integer 0-1024 in the 0.1.62 fixture, nullable | Device remesh-resolution control. The legacy fixture had an upper bound of 512. A nullable default represents the server's choice. |
| Geometry | `remesh_closing_iterations` | Integer 0-8, nullable | Device closing-iteration control. The client does not infer the server's internal morphology algorithm. |
| Geometry | `project_geometry` | Boolean, nullable | Controls projection in the geometry stage. Tiiny may independently enable projection during final export, as observed in T03. Its relationship to Microsoft's floating-point projection factor is unverified. |
| Export | `texture_size` | Integer 256-8192, nullable | Requested texture-map dimensions. An upper bound is not a recommended preset; large maps may cost substantial memory and time. |
| Export | `bake_projection` | `vertex_fallback` or `texel`, nullable | Advertised baking mode. Neither option is presented as a guaranteed mesh repair. |

The server also advertises a texture seed and texture inference tier; the shared controls supply these. The output filename is managed by the add-on rather than exposed as an override. Artifact identifiers are passed between stages automatically.

For a textured model with a geometry stage, export receives the shape, processed geometry, and material artifacts. The material sampler still consumes the shape artifact, as required by the device schema. Geometry processing is therefore applied before final texture baking/export.

### Surface profiles

| Profile | Decimation request | Remesh request | Projection request |
| --- | --- | --- | --- |
| Off (original) | No geometry stage unless a budget/override enables it | No explicit value | No explicit value |
| Preserve detail 512 (experimental) | False when budget is zero; true for an explicit budget | Resolution 512, closing iterations 1 | False |
| Tiiny cleanup (legacy) | True, server budget unless explicitly set | Server defaults | Server defaults |
| Remesh 256 + decimate (legacy) | True | Resolution 256, closing iterations 1 | Server defaults |
| Remesh 512 + decimate (legacy) | True | Resolution 512, closing iterations 1 | Server defaults |

The experimental profile requests different processing; it has not been validated for better geometry on Tiiny hardware. Manual overrides can change these values. The effective request display and JSON report show the final combination.

## Hunyuan3D 2.1

The TiinyOS 0.1.62 fixture exposes the same three inference/asset tiers and these geometry-precision mappings:

| Tiiny precision | Advertised octree resolution |
| --- | ---: |
| draft | 192 |
| standard | 384 |
| high | 512 |

Hunyuan Standard retains server defaults. Draft and Maximum use the advertised low/high tiers. TRELLIS-specific surface parameters are never added to Hunyuan requests.

The updated capability fixture includes detailed schemas for shape sampling, geometry simplification, conditioning renders, texture sampling and export. The legacy Hunyuan fixture advertises draft/standard/high resolutions of 192/288/384 and lacks detailed stage schemas. For that older response, the add-on provides opt-in reference controls for advertised names such as `shape.step` and `texture.paint_step`. The live device schema determines available values and ranges.

## Pixal3D

Pixal3D advertises only geometry precision `high`, mapped to the `1024_cascade` pipeline. Draft, Standard and Maximum use supported inference and asset-processing tiers within this pipeline. The 0.1.62 capability fixture advertises `fast`, `balance` and `quality` for both tiers. Pixal3D supports optional PBR textures, mesh processing and GLB export through its own stage schema.

### Reference profiles

| Profile | Reference requirements |
| --- | --- |
| Automatic | One image or four reference images, with foreground alpha |
| Four-view | Exactly four images with front, right, back and left roles |
| Calibrated | Up to 16 reference images with calibrated camera-to-world matrices and horizontal field of view |

For calibrated inputs the extension preserves the original reference framing. Automatic and calibrated inputs use the first image in the ordered reference list as primary. Four-view inputs use the front role. The selected input profile and primary reference ID are included in the shape request, and the prepared primary image is supplied for photo projection when enabled.

### Advertised stage controls

| Stage | Parameter | Published schema |
| --- | --- | --- |
| Shape | `sparse_steps`, `shape_steps` | Integer 1-1000, nullable |
| Shape | `pipeline_type` | `1024_cascade`, nullable |
| Shape | `input_profile` | `auto`, `automatic`, `calibrated`, `four_view` |
| Shape | `primary_view_id` | Reference ID, nullable |
| Shape | `camera_angle_x` | Horizontal field of view in radians, greater than 0 and less than pi, nullable |
| Shape | `distance`, `mesh_scale` | Positive number, nullable |
| Shape | `extend_pixel` | Integer 0-512, nullable |
| Geometry | `target_faces` | Integer 4-2,000,000, nullable |
| Geometry | `remesh_resolution` | Integer 0-1024, nullable |
| Geometry | `remesh_closing_iterations` | Integer 0-8, nullable |
| Texture | `texture_steps` | Integer 1-1000, nullable |
| Export | `texture_size` | Integer 256-8192, nullable |
| Export | `bake_projection` | `vertex_fallback` or `texel`, nullable |

The full published schema also includes geometry projection, smoothing, decimation, UV partitioning, photo projection and other export controls. The Advanced panel reads these capabilities from the selected model. For calibrated and multiple-reference workflows, see [the current workflow guide](WORKFLOW_v0.2.0.md#single-and-multiple-views).

Device tests confirmed single-view background preparation, geometry and PBR generation for Pixal3D. Full multi-view reconstruction and advanced combinations remain under real-device validation, as described in the [v0.2.0 release notes](../RELEASE_NOTES_v0.2.0.md).

## Image preparation controls

For all three models, background removal and image post-processing are independent of shape inference. Bundled Pillow performs optional crop, coverage, centering and resizing operations. Local BiRefNet and each engine's Tiiny background stage provide foreground removal. Input canvas size, sampling resolution, remeshing resolution and texture resolution are separate settings.

The add-on preserves the selected source, creates prepared files in the chosen output folder, and records input hashes for comparison. No face-specific detector or facial-identity reconstruction module is enabled by these controls.

## Evidence

The five files under [tests/fixtures](../tests/fixtures) include the current TiinyOS 0.1.62 capability exports for all three engines and two legacy Hunyuan/TRELLIS exports used for regression tests. Native model references are [Microsoft TRELLIS.2](https://github.com/microsoft/TRELLIS.2), [Tencent Hunyuan3D-2.1](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1), and [TencentARC Pixal3D](https://github.com/TencentARC/Pixal3D). The fixtures document specific observed API versions. Keep API support, client requests and observed server output distinct when reporting results.
