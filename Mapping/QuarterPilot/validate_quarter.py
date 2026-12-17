"""Headless Blender validation of the generated .blend and FBX exports (not S&box)."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
out=root/'generated'
cfg=json.loads((root/'layout.json').read_text())
manifest=json.loads((out/'manifest.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(out/'quarter.blend'))
checks=[]
def check(name,condition):
    checks.append((name,bool(condition)))
    print(('PASS' if condition else 'FAIL')+' '+name)
for s in manifest['static_sectors']:
    check(s+' visual FBX', (out/'models'/f'{s}_visual.fbx').stat().st_size>1000)
    check(s+' collision FBX',(out/'models'/f'{s}_collision.fbx').stat().st_size>1000)
    check(s+' collision mesh hidden from rendering',bpy.data.objects[f'{s}_collision'].hide_render)
# Validate intersections and ring continuity by downward collision rays on road center.
bvh={}
for s in manifest['static_sectors']:
    o=bpy.data.objects[f'{s}_collision']
    bvh[s]=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
road=bvh['roads']
def surface(x,y):
    hit=road.ray_cast(Vector((x,y,3)),Vector((0,0,-1)),5)[0]
    return hit is not None and abs(hit.z)<.005
road_samples=[(x,y) for y in [-87,0,87] for x in range(-90,91,5)]+[(x,y) for x in [-87,0,87] for y in range(-90,91,5)]
check(f'{len(road_samples)} road samples at grade',all(surface(*xy) for xy in road_samples))
for b in cfg['buildings']:
    door=next(v for v in manifest['buildings'] if v['name']==b['name'])
    x,y,z=door['door_center_m']; f=1 if b['front']=='north' else -1
    # Rays from one meter outside to 1.5m inside at torso and head height; no wall in doorway.
    checks_door=[]
    for h in [.9,1.8]:
        for dx in [-.45,0,.45]:
            hit=bvh[b['sector']].ray_cast(Vector((x+dx,y+f,z+h)),Vector((0,-f,0)),2.5)[0]
            checks_door.append(hit is None)
    check(b['name']+' doorway clearance',all(checks_door))
# Building footprints must not intersect each other.
for i,a in enumerate(cfg['buildings']):
    for b in cfg['buildings'][i+1:]:
        dx=abs(a['center'][0]-b['center'][0]); dy=abs(a['center'][1]-b['center'][1])
        if dx<(a['size'][0]+b['size'][0])/2 and dy<(a['size'][1]+b['size'][1])/2:
            check(a['name']+' overlaps '+b['name'],False)
# Import actual FBX back to check transform and extents.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=str(out/'models'/'roads_visual.fbx'))
mesh=[o for o in bpy.context.selected_objects if o.type=='MESH']
v=[o.matrix_world@p.co for o in mesh for p in o.data.vertices]
ext=[max(p[i] for p in v)-min(p[i] for p in v) for i in range(3)]
check(f'FBX round trip 200 m ground (measured {ext[0]:.3f} x {ext[1]:.3f})',abs(ext[0]-200)<.02 and abs(ext[1]-200)<.02)
report={'passed':sum(v for _,v in checks),'total':len(checks),'checks':dict(checks),'sbox_tested':False}
(out/'validation.json').write_text(json.dumps(report,indent=2))
if not all(v for _,v in checks): raise RuntimeError('Quarter validation failed')
