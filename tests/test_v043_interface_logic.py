"""Workflow regressions using the actual recorded TiinyOS 0.1.62 schemas."""
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace

from PIL import Image
from test_v030_profiles import addon as a, ROOT, settings, run_job, override, FINAL_GLB

HUNYUAN, TRELLIS, PIXAL = [model[0] for model in a.MODELS]
CAPS = {model: json.loads((ROOT/'fixtures'/f'tiiny_capabilities_{name}_0162.json').read_text())
        for model, name in zip((HUNYUAN, TRELLIS, PIXAL), ('hunyuan3d', 'trellis2', 'pixal3d'))}

# The stage-specific texture sampling settings are supported independently
# of the shape seed and global preset, even when absent from the top-level params list.
for model in (HUNYUAN, TRELLIS, PIXAL):
    controls = {(c['stage'], c['key']) for c in a._extract_stage_controls(CAPS[model])}
    assert ('texture', 'seed') in controls and ('texture', 'inference_quality') in controls
    cfg = settings(model=model, manual_overrides=True, custom=[override('texture', 'seed', 123),
                                                               override('texture', 'inference_quality', 'quality')])
    _, params = a._execution_plan(CAPS[model], cfg, 'STANDARD')
    assert params['shape']['seed'] == 42
    assert params['texture']['seed'] == 123 and params['texture']['inference_quality'] == 'quality'

# Invalid values in disabled PBR/render stages must not block geometry-only generation.
entry = SimpleNamespace(model_id=HUNYUAN, stage='texture', param_name='camera_azims',
                        datatype='json', enabled=True, value_text='invalid-json')
props = SimpleNamespace(texture=False, controls=[entry], render_conditioning=False)
assert a._custom_snapshot(props, HUNYUAN) == []
entry.stage = 'render'; props.texture = True
assert a._custom_snapshot(props, HUNYUAN) == []

# Texture's combined export and independent export controls are mutually exclusive.
for model in (HUNYUAN, TRELLIS, PIXAL):
    cfg = settings(model=model, manual_overrides=True, custom=[override('texture', 'export', True)])
    plan, _ = a._execution_plan(CAPS[model], cfg, 'STANDARD')
    assert plan[-1] == 'texture' and 'export' not in plan
    cfg['custom'].append(override('export', 'texture_size', 1024))
    try:
        a._execution_plan(CAPS[model], cfg, 'STANDARD')
    except ValueError as exc:
        assert 'Combined Texture export' in str(exc)
    else:
        raise AssertionError('Separate export override would be silently ignored')
    cfg['custom'] = [override('texture', 'export_options.texture_size', 1024)]
    try:
        a._execution_plan(CAPS[model], cfg, 'STANDARD')
    except ValueError as exc:
        assert 'require combined' in str(exc)
    else:
        raise AssertionError('Inactive combined export options would be silently ignored')

# Real preparation and simulated multi-view worker. The primary front role is
# third in the input list, and its prepared PNG must also reach export projection.
with tempfile.TemporaryDirectory() as tmp:
    views = []
    for i, role in enumerate(('right', 'back', 'front', 'left')):
        path = Path(tmp)/(role+'.png')
        image = Image.new('RGBA', (64, 64))
        image.paste((40+i*50, 120, 90, 255), (12, 10, 40, 50))
        image.save(path)
        views.append({'view_id': role, 'role': role, 'path': str(path)})
    config = settings(model=PIXAL, views=views, input_profile='four_view', background_mode='NONE',
                      postprocess=True, canvas='512', manual_overrides=True,
                      custom=[override('export', 'photo_projection.enabled', True)])
    result = run_job(config, CAPS[PIXAL])
    assert result['job']['state'] == 'importing', result['job']
    posts = {post['stage']: post for post in result['server'].posts}
    assert posts['shape']['params']['primary_view_id'] == 'front'
    assert posts['shape']['params']['input_profile'] == 'four_view'
    received = posts['shape']['files']['view_images'][2]
    assert posts['export']['files']['projection_image'] == received
    import hashlib
    assert result['report']['input_image_sha256'] == hashlib.sha256(received[1]).hexdigest()
    assert result['report']['source_image'] == 'front.png'
    assert ('shape', 'primary_view_id') not in {(c['stage'], c['key']) for c in a._extract_stage_controls(CAPS[PIXAL])}
    assert ('shape', 'input_profile') not in {(c['stage'], c['key']) for c in a._extract_stage_controls(CAPS[PIXAL])}

# Conditioning consumes the generated mesh and produces the exact artifact
# reference used by Hunyuan texture; the original prepared reference stays present.
render = run_job(settings(model=HUNYUAN, render_conditioning=True, manual_overrides=True,
                          custom=[override('render', 'num_views', 6)]), CAPS[HUNYUAN],
                 outputs={'shape': {'artifacts': [{'artifact_type': 'shape', 'artifact_id': 'shape-mesh',
                                                  'filename': 'mesh.glb', 'mime_type': 'model/gltf-binary'}]},
                          'render': {'artifacts': [{'artifact_type': 'condition', 'artifact_id': 'condition-ref'}]}})
assert render['job']['state'] == 'importing', render['job']
posts = {post['stage']: post for post in render['server'].posts}
assert posts['render']['params']['num_views'] == 6 and 'mesh' in posts['render']['files']
assert posts['texture']['input_refs']['condition_artifact']['artifact_id'] == 'condition-ref'
assert 'mesh' not in posts['texture']['files'] and 'image' in posts['texture']['files']

# Combined Texture export is a real pipeline exit, with its own nested options.
combined = run_job(settings(model=TRELLIS, manual_overrides=True, custom=[override('texture', 'export', True),
                            override('texture', 'export_options.texture_size', 1024)]), CAPS[TRELLIS],
                   outputs={'texture': {'artifacts': [{'artifact_type': 'mesh_glb', 'artifact_id': 'final-glb'}]}})
assert combined['job']['state'] == 'importing' and combined['output'] == FINAL_GLB, combined['job']
assert [post['stage'] for post in combined['server'].posts] == ['shape', 'texture']
assert combined['server'].posts[-1]['params']['export_options']['texture_size'] == 1024

print('PASS: stage-specific sampling, inactive overrides, combined export conflicts, four-view primary and prepared projection input')
