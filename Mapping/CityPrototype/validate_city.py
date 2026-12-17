"""Geometry checks in Blender, not gameplay or performance tests."""
import bpy,json,math,csv
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'generated';cfg=json.loads((ROOT/'layout.json').read_text());m=json.loads((OUT/'manifest.json').read_text())
buildings=json.loads((OUT/'buildings.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(OUT/'city.blend'))
checks=[]; failures={}
def check(name,ok,details=None):
    checks.append((name,bool(ok)));print(('PASS' if ok else 'FAIL')+' '+name+(f' ({details})' if details else ''))
    if not ok and details:failures[name]=details
bvhs={}
for o in bpy.context.scene.objects:
    if o.type=='MESH' and o.name.endswith('_collision'):
        bvhs[o.name]=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
def ray(origin,direction,maxdist):
    hits=[]
    for b in bvhs.values():
        h=b.ray_cast(Vector(origin),Vector(direction),maxdist)
        if h[0] is not None:hits.append(h)
    return min(hits,key=lambda h:h[3]) if hits else (None,None,None,None)
check('30 collision sectors',len(bvhs)==30,len(bvhs))
check('60 static FBXs',len(list((OUT/'models').glob('*.fbx')))==60)
catalog=json.loads((OUT/'props_metadata'/'catalogue.json').read_text())
check('all reusable prop FBXs',all((OUT/'props'/f'{name}.fbx').stat().st_size>1000 for name in catalog),len(catalog))
check('all prop collision proxy FBXs',all((OUT/'props'/f'{name}_collision.fbx').stat().st_size>1000 for name,d in catalog.items() if d['collision']=='box'))
H=cfg['horizontal']+cfg['extra_horizontal'];V=cfg['vertical']
# Graph of each road segment; overlaps and perpendicular pairwise junctions count.
roads=[('H',*r) for r in H]+[('V',*r) for r in V]
adj={i:set() for i in range(len(roads))}
for i,A in enumerate(roads):
    ax,r,a,b,w,k=A
    for j,B in enumerate(roads[:i]):
        bx,s,c,d,v,l=B
        connected=(r==s and max(a,c)<=min(b,d)) if ax==bx else (a<=s<=b and c<=r<=d)
        if connected:adj[i].add(j);adj[j].add(i)
seen=set();todo=[0]
while todo:
    i=todo.pop()
    if i in seen:continue
    seen.add(i);todo.extend(adj[i]-seen)
check('all public road segments connected via network',len(seen)==len(roads),f'{len(seen)}/{len(roads)}')
# Sample centerline and lane centers via collision rays at 10m intervals.
miss=[];n=0
for axis,r,a,b,w,k in roads:
    for t in range(math.ceil((a+4)/10)*10,math.floor(b-4),10):
        for off in [0,-w*.23,w*.23]:
            x,y=(t,r+off) if axis=='H' else (r+off,t)
            h=ray((x,y,4),(0,0,-1),4.6)[0];n+=1
            if h is None or abs(h.z)>.035:miss.append([axis,round(x,2),round(y,2),None if h is None else round(h.z,3)])
check('collision continuity of sampled road lanes',not miss,f'{n-len(miss)}/{n} passed; first errors {miss[:10]}')
# Ensure seam crossings between old and new, both lane centers.
miss=[]
for axis in ['X','Y']:
    for f in [-1,1]:
        for t in [94.5,95,95.5,99.5,100,100.5,110]:
            x,y=(f*t,0) if axis=='X' else (0,f*t);h=ray((x,y,4),(0,0,-1),4.6)[0]
            if h is None or abs(h.z)>.035:miss.append([x,y,None if h is None else h.z])
check('four physical pilot road connections',not miss,miss[:8] if miss else '28 samples')
# Door opening check 6 rays per new building, physical ground level.
bad=[]
for b in buildings:
    x,y,z=b['door_center_m'];f=1 if b['front']=='north' else -1
    for off in [-.45,0,.45]:
        for height in [.85,1.8]:
            hit=ray((x+off,y+f,z+height),(0,-f,0),2.5)[0]
            if hit is not None:bad.append([b['name'],round(x+off,2),round(y,2),round(height,2)]);break
        else:continue
        break
check('new ground-floor door passages',not bad,f'{len(buildings)-len(bad)}/{len(buildings)}; errors {bad[:12]}')
overlap=[]
for i,a in enumerate(buildings):
    for b in buildings[i+1:]:
        if all(abs(a['center_m'][k]-b['center_m'][k])<(a['size_m'][k]+b['size_m'][k])/2-.01 for k in [0,1]):overlap.append([a['name'],b['name']])
check('no overlapping new building footprints',not overlap,overlap[:10] if overlap else f'{len(buildings)} buildings')
placed=list(csv.DictReader((OUT/'props_metadata'/'placements.csv').open()))
check('prop metadata matches placement count',len(placed)==m['prop_instances'],len(placed))
check('all placement types declared',all(r['prop'] in catalog for r in placed))
# Distinct check of actual imported FBX scale of one 400m sector (corner terrain sector).
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=str(OUT/'models'/'T00_visual.fbx'))
meshes=[o for o in bpy.context.selected_objects if o.type=='MESH']
v=[o.matrix_world@p.co for o in meshes for p in o.data.vertices]
ext=[max(p[k] for p in v)-min(p[k] for p in v) for k in [0,1]]
check('FBX round-trip corner tile size',all(abs(t-400)<.03 for t in ext),[round(t,3) for t in ext])
report={'passed':sum(v for _,v in checks),'total':len(checks),'checks':dict(checks),'failures':failures,'lane_samples':n,'building_door_samples':len(buildings)*6,'sbox_validated':False}
(OUT/'validation.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
if not all(v for _,v in checks):raise RuntimeError('See validation.json')
