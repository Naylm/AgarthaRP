"""Run with Blender 4.3+: blender -b --python-exit-code 1 -P Mapping/AssetImport/validate_polyhaven.py
Checks actual FBX mesh import / texture decode. Does not compile S&box resources.
"""
import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]/'Assets/ThirdParty/PolyHaven'
manifest=json.loads((ROOT/'sources.json').read_text())
results=[]
for rec in manifest:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for f in rec['files']:
        p=ROOT/f['path']
        assert p.stat().st_size==f['bytes'], f['path']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==f['sha256'], f['path']
        if f['kind']!='mesh':
            im=bpy.data.images.load(str(p),check_existing=False)
            assert tuple(im.size)==tuple(f['pixels']) and im.has_data, f['path']
    if rec['type']=='material':
        details={'id':rec['id'],'texture_files':len(rec['files']),'checks':'hash, dimensions and decode'}
        results.append(details)
        continue
    f=next(f for f in rec['files'] if f['kind']=='mesh')
    bpy.ops.import_scene.fbx(filepath=str(ROOT/f['path']),use_image_search=False)
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert obs and all(o.data.vertices and o.data.uv_layers for o in obs), rec['id']
    pts=[o.matrix_world@Vector(v) for o in obs for v in o.bound_box]
    dims=[max(p[i] for p in pts)-min(p[i] for p in pts) for i in range(3)]
    d=rec['dimensions_mm']
    # Compare bounding boxes independent of ordering of author dimensions.
    assert max(abs(a-b*.001) for a,b in zip(sorted(dims),sorted(d)))<.03, (rec['id'],dims,d)
    mats=sorted({m.name for o in obs for m in o.data.materials if m})
    remaps={}
    for m in mats:
        key=m if rec['id']=='outdoor_table_chair_set_01' else rec['id']
        for suffix in ('color','normal','rough'):
            assert (ROOT/'Models'/rec['id']/(key+'_'+suffix+'.jpg')).exists()
        remaps[m]=key
    for o in obs:o.data.calc_loop_triangles()
    details={'id':rec['id'],'mesh_objects':len(obs),'triangles':sum(len(o.data.loop_triangles) for o in obs),'dimensions_m':[round(v,5) for v in dims],'material_slots':remaps,'texture_files':len(rec['files'])-1,'checks':'hash, image decode, actual FBX import, UV, dimensions, material maps present'}
    results.append(details)
    print('PASS',details,flush=True)
report={'passed':len(results),'total':len(manifest),'sbox_compiled':False,'blender_version':bpy.app.version_string,'results':results}
(ROOT/'validation.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print('COMPLETE',len(results),flush=True)
