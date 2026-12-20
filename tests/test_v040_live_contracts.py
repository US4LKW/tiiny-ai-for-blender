"""Regression tests for the current device schemas and independent inputs."""
import base64
import json
import pathlib
import tempfile
from unittest import mock
from PIL import Image
from test_v030_profiles import addon as a, settings, run_job, ROOT

HUNYUAN, TRELLIS, PIXAL = [m[0] for m in a.MODELS]
caps = {mid: json.loads((ROOT/'fixtures'/f'tiiny_capabilities_{name}_0162.json').read_text())
        for mid, name in zip((HUNYUAN,TRELLIS,PIXAL),('hunyuan3d','trellis2','pixal3d'))}
assert len(caps) == 3
for model, schema in caps.items():
    for mode in ('STANDARD','DRAFT','MAXIMUM'):
        plan, params = a._execution_plan(schema,settings(model=model,quality=mode),mode)
        assert plan[0] == 'shape' and plan[-1] == 'export'
    controls = {(c['stage'],c['key']) for c in a._extract_stage_controls(schema)}
    assert ('export','photo_projection.enabled') in controls
    assert ('texture','export_options.texture_size') in controls
assert ('render','camera_azims') in {(c['stage'],c['key']) for c in a._extract_stage_controls(caps[HUNYUAN])}
try:
    a._validate_stage_params(caps[PIXAL],'shape',{'pipeline_type':'512'})
except ValueError:
    pass
else:
    raise AssertionError('Pixal accepted unsupported pipeline')
try:
    a._validate_stage_params(caps[TRELLIS],'simplify',{'smoothing_passes':3})
except ValueError:
    pass
else:
    raise AssertionError('Odd smoothing passes accepted')
input_files = {'view_images':[('a.png',b'one','image/png'),('b.png',b'two','image/png')]}
body,_ = a._multipart({'views':json.dumps([{'view_id':'a'},{'view_id':'b'}])},input_files)
assert body.count(b'name="view_images"') == 2 and b'one' in body and b'two' in body
# Current model loading uses only the device's candidate list and retains other resident engines when enough memory exists.
state = {'running':{'resident':{'model_id':'resident','status':'running'}},'free':False}
requests=[]
def fake_request(method, base, key, path, **kw):
    requests.append((method,path,kw))
    if path.startswith('/api/v1/models/?'):
        return [{'id':PIXAL,'status':'downloaded'}]
    if path == '/api/v1/models/running':
        return {'instances':{'running':list(state['running'].values())}}
    if path.endswith('unload_candidate'):
        return {'unload_required':not state['free'],'model_id':['resident'] if not state['free'] else [],'npu_required':24,'npu_available':20 if not state['free'] else 100}
    if path == '/api/v1/npu/status':return {'occupants':[]}
    if path.endswith('/stop'):
        assert '/resident/' in path
        state['running'].pop('resident');state['free']=True;return {'message':'stopped'}
    if path.endswith('/launch'):
        assert kw['json_body']=={'model_id':PIXAL}
        state['running'][PIXAL]={'model_id':PIXAL,'status':'running'};return {'message':'loading'}
    raise AssertionError(path)
with mock.patch.object(a,'_request',fake_request):
    a._load_selected_model('http://example.test','secret',PIXAL)
    assert PIXAL in state['running'] and 'resident' not in state['running']
    assert sum(path.endswith('/stop') for _,path,_ in requests)==1
    a._load_selected_model('http://example.test','secret',PIXAL)
    assert sum(path.endswith('/launch') for _,path,_ in requests)==1
# Test real Pillow operations on a controlled transparent foreground, without downloading model weights.
with tempfile.TemporaryDirectory() as tmp:
    folder=pathlib.Path(tmp); source=folder/'reference.png'
    image=Image.new('RGBA',(100,80)); image.paste((200,100,50,255),(60,35,90,60));image.save(source)
    cfg={'image':str(source),'output_dir':tmp,'model':HUNYUAN,'background_mode':'NONE','postprocess':False,'canvas':'512','smart_crop':True,'center':True,'resize':True,'occupancy':.85}
    output, _, report=a._prepare_reference(cfg)
    assert output.read_bytes()==source.read_bytes() and report['postprocess'] is False
    cfg['postprocess']=True
    output, _, report=a._prepare_reference(cfg)
    assert Image.open(output).size==(512,512) and report['mask']
    assert report['resampling_halo_pixels_removed'] > 0
    with Image.open(output) as prepared, Image.open(output.parent/report['mask']) as saved_mask:
        assert prepared.getchannel('A').tobytes() == saved_mask.tobytes()
    bounds=Image.open(output).getchannel('A').getbbox()
    assert abs((bounds[0]+bounds[2])/2-256)<2 and abs((bounds[1]+bounds[3])/2-256)<2
    opaque=folder/'opaque.png'; Image.new('RGB',(100,80),'white').save(opaque)
    cfg.update(image=str(opaque),background_mode='AUTO',local_ready=False,postprocess=False)
    masked=folder/'remote_masked.png'
    remote_image=Image.new('RGBA',(100,80),(245,205,180,0))
    remote_image.paste((200,100,50,255),(60,35,90,60))
    remote_image.putpixel((59,35),(200,100,50,35))
    remote_image.save(masked)
    with mock.patch.object(a,'_remote_background',return_value=masked.read_bytes()) as remote:
        output, _, report=a._prepare_reference(cfg)
        assert remote.called and report['background_backend']=='TIINY' and Image.open(output).size==(100,80)
        with Image.open(output) as prepared:
            assert prepared.getchannel('A').tobytes() == remote_image.getchannel('A').tobytes()
            assert prepared.getpixel((0,0)) == (0,0,0,0)
            assert prepared.getpixel((59,35)) == (200,100,50,35)
    cfg['postprocess']=True
    with mock.patch.object(a,'_remote_background',return_value=source.read_bytes()) as remote:
        output, _, report=a._prepare_reference(cfg)
        assert remote.called and report['background_backend']=='TIINY'
        assert report['resampling_halo_pixels_removed'] > 0
    # Hard alpha is an opt-in post-processing operation for opaque objects.
    cfg.update(image=str(masked), background_mode='NONE', clean_mask=False,
               smart_crop=False, center=False, resize=False, hard_alpha=False)
    soft, soft_signature, report = a._prepare_reference(cfg)
    assert not report['hard_alpha_applied']
    with Image.open(soft) as prepared:
        assert prepared.getpixel((59,35)) == (200,100,50,35)
    cfg['hard_alpha'] = True
    hard, hard_signature, report = a._prepare_reference(cfg)
    assert hard_signature != soft_signature and report['hard_alpha_applied']
    with Image.open(hard) as prepared:
        assert set(prepared.getchannel('A').getdata()) == {0,255}
        assert prepared.getpixel((59,35)) == (0,0,0,0)
        assert prepared.getpixel((60,35)) == (200,100,50,255)
    cfg['postprocess'] = False
    untouched, _, report = a._prepare_reference(cfg)
    assert untouched.read_bytes() == masked.read_bytes()
print('PASS: live schemas, nested controls, strict validation, repeat multipart, NPU room-making, independent Pillow and remote segmentation')

# Actual TiinyOS 0.1.62 Hunyuan shape returns artifact_type='shape', not mesh_glb.
from test_v030_profiles import SHAPE_GLB
result = run_job({'model':HUNYUAN,'texture':False,'quality':'DRAFT'},caps[HUNYUAN],
                 outputs={'shape': {'artifacts':[{'artifact_type':'shape','artifact_id':'shape-mesh','filename':'mesh.glb','mime_type':'model/gltf-binary'}]}})
assert result['job']['state']=='importing',result['job']
assert result['output']==SHAPE_GLB
assert result['report']['selected_output']['artifact_type']=='mesh_glb'

# A fresh connection falls back by priority; explicit missing selection warns.
with mock.patch.object(a,'_installed_models',return_value={PIXAL:{'status':'downloaded'}}), \
     mock.patch.object(a,'_load_selected_model'), mock.patch.object(a,'_get_caps',return_value=caps[PIXAL]), \
     mock.patch.object(a,'_request',return_value={'npu_available':76}):
    a._probe_worker('connection','http://example.test','secret',HUNYUAN,'fallback-test')
    ident,requested,selected,sequence=a._PENDING_MODEL_SELECTION.get_nowait()
    assert requested==HUNYUAN and selected==PIXAL
    a._probe_worker('model','http://example.test','secret',TRELLIS,'fallback-test')
    assert a._status_get('model')['state']=='error' and 'Model Store' in a._status_get('model')['message']
print('PASS: actual Hunyuan shape artifact contract, deterministic installed-model fallback and warning')
