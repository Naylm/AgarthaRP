"""Blender-only geometric validation. Does not imply real engine performance."""
import bpy, json, math,csv
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'generated'
plan=json.loads((OUT/'plan.json').read_text());m=json.loads((OUT/'manifest.json').read_text());entries=json.loads((OUT/'entrances.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(OUT/'river_city.blend'))
checks=[]; errors={}
def check(n,ok,details=None):
    checks.append((n,bool(ok)));print(('PASS' if ok else 'FAIL')+' '+n+(' '+str(details) if details else ''),flush=True)
    if not ok:errors[n]=details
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
def H(x,y):
    r=max(abs(x)*.86,abs(y));return max(0,(r-770)/420)**2 * (14+5*math.sin(x/260)*math.cos(y/180))
check('all sector collision meshes',len(bvhs)==len(m['sectors']),len(bvhs))
check('FBX visual exports and collision exports',all((OUT/'models'/f'{s}_{t}.fbx').stat().st_size>1000 for s in m['sectors'] for t in ['visual','collision']))
check('single connected road surface component',m['road_surface_components']==1,m['road_surface_components'])
check('all landmarks placed',m['missing_landmarks']==[],m['missing_landmarks'] or m['landmark_count'])
miss=[];n=0
# actual collision check: on each route sample center + both lane centers. Terrain tolerance 0.20m accepts curvature interpolation.
for r in plan['routes']:
    pp=r['points'];dist=0;last=0
    for a,b in zip(pp,pp[1:]):
        length=math.dist(a,b);dist+=length
        if length<.1 or dist-last<17:continue
        last=dist;ang=math.atan2(b[1]-a[1],b[0]-a[0]);x,y=(a[0]+b[0])/2,(a[1]+b[1])/2
        for off in [0,-r['width']*.23,r['width']*.23]:
            xx=x-math.sin(ang)*off;yy=y+math.cos(ang)*off;n+=1;h=ray((xx,yy,H(xx,yy)+12),(0,0,-1),12.8)[0]
            if h is None or abs(h.z-(H(xx,yy)+.065))>.21:miss.append([r['name'],round(xx,2),round(yy,2),None if h is None else round(h.z,3),round(H(xx,yy)+.065,3)])
check('collision continuity of curved drive lanes',not miss,f'{n-len(miss)}/{n}; first {miss[:15]}')
bad=[]
for e in entries:
    x,y,z=e['door'];a=e['angle'];front=(math.sin(a),-math.cos(a));side=(math.cos(a),math.sin(a))
    for off in [-.42,0,.42]:
        for height in [.8,1.8]:
            origin=(x+front[0]*1.0+side[0]*off,y+front[1]*1.0+side[1]*off,z+height)
            h=ray(origin,(-front[0],-front[1],0),2.3)[0]
            if h is not None:bad.append([e['name'],round(h.x,2),round(h.y,2),round(h.z,2)]);break
        else:continue
        break
check('ground floor doors with free rays',not bad,f'{len(entries)-len(bad)}/{len(entries)}; first {bad[:10]}')
# center of every elevated bridge sample has collidable deck, higher than river water -2.45
bmiss=[]
for x,y,a,w,pier,name in plan['bridge_runs']:
    h=ray((x,y,H(x,y)+7),(0,0,-1),7.8)[0]
    if h is None or h.z<-0.19:bmiss.append([name,x,y,None if h is None else h.z])
check('bridge deck samples above water',not bmiss,f'{len(plan["bridge_runs"])-len(bmiss)}/{len(plan["bridge_runs"])}; first {bmiss[:8]}')
# Check dock cranes are on solid land, and ferry assets remain on water.
def contains(p,t):
    x,y=p
    return all((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])>=-1e-5 for a,b in zip(t,t[1:]+t[:1]))
def kinds(x,y):
    s=f'R{int((x+1500)//500)}{int((y+1250)//500)}'
    return [k for k,ts in plan['surfaces'].get(s,{}).items() if any(contains((x,y),t) for t in ts)]
badp=[]
for p in csv.DictReader((OUT/'placements.csv').open()):
    if p['prop'] in ['grue_portique','navette_fluviale_decor']:
        x,y=float(p['x_m']),float(p['y_m']);k=kinds(x,y)
        if (p['prop']=='grue_portique' and 'water' in k) or (p['prop']=='navette_fluviale_decor' and 'water' not in k):badp.append([p['prop'],x,y,k])
check('dock equipment and vessels on intended surfaces',not badp,badp)
catalog=json.loads((OUT/'props_catalogue.json').read_text())
check('all reusable prop models exported',all((OUT/'props'/f'{k}.fbx').stat().st_size>1000 for k in catalog),len(catalog))
leaves=json.loads((OUT/"doors.json").read_text())
check("paired leaves and FBX",len(leaves)==2*len(entries) and all((OUT/"models"/(l["asset"]+".fbx")).exists() for l in leaves),len(leaves))
for frame in (1,36):
    bpy.context.scene.frame_set(frame)
    check("hinges frame "+str(frame),all(abs(bpy.data.objects["Porte_%03d_%s"%(l["entry"],int(l["delta_deg"]/90))].rotation_euler.z-math.radians(l["closed_deg"]+(l["delta_deg"] if frame==36 else 0)))<.001 for l in leaves))
print("TEXTURES",set((i.size[0],i.name.split(".")[0]) for i in bpy.data.images if i.users and i.type=="IMAGE"))
report={'passed':sum(v for _,v in checks),'total':len(checks),'checks':dict(checks),'errors':errors,'road_lane_samples':n,'bridge_deck_samples':len(plan['bridge_runs']),'accessible_door_samples':len(entries)*6,'sbox_validated':False}
(OUT/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
if not all(v for _,v in checks):raise RuntimeError('See validation.json')
