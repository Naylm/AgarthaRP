"""Blender 4.3 headless generator. Geometry in meters, export FBX per static sector.
Run after generate_materials.py. All geometry and textures are original placeholders.
"""
import bpy, json, math, sys, random
from pathlib import Path
from mathutils import Vector
from collections import defaultdict

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"generated"; OUT.mkdir(exist_ok=True)
cfg=json.loads((ROOT/"layout.json").read_text())
rng=random.Random(67)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'; scene.unit_settings.scale_length=1
materials={}
def material(name,rgb,rough=.75,metal=0,texture=False,em=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*rgb,1); m.use_nodes=True
    nodes=m.node_tree.nodes; links=m.node_tree.links; p=nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*rgb,1); p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metal
    if em:
        p.inputs["Emission Color"].default_value=(*rgb,1); p.inputs["Emission Strength"].default_value=em
    if texture:
        for suff,socket in [('color','Base Color'),('rough','Roughness'),('normal','Normal')]:
            path=OUT/"materials"/f"{name}_{suff}.png"
            if not path.exists(): raise FileNotFoundError(path)
            node=nodes.new("ShaderNodeTexImage"); node.image=bpy.data.images.load(str(path),check_existing=True)
            if suff!="color": node.image.colorspace_settings.name='Non-Color'
            if suff=="normal":
                n=nodes.new("ShaderNodeNormalMap"); n.inputs["Strength"].default_value=.65; links.new(node.outputs["Color"],n.inputs["Color"]); links.new(n.outputs["Normal"],p.inputs[socket])
            else: links.new(node.outputs["Color"],p.inputs[socket])
    materials[name]=m
for n,c in [('asphalt',(.2,.2,.2)),('concrete',(.5,.5,.5)),('paving',(.5,.5,.5)),('brick',(.5,.2,.14)),('plaster',(.7,.6,.5)),('roof',(.25,.25,.25)),('soil',(.2,.3,.1)),('wood',(.4,.25,.15))]: material(n,c,texture=True)
for n,c,r,m in [('paint_white',(.85,.83,.76),.75,0),('paint_yellow',(.9,.65,.1),.7,0),('metal_dark',(.07,.09,.10),.35,.65),('glass_blue',(.075,.14,.18),.16,.35),('glass_light',(.23,.36,.41),.24,.15),('leaf',(.09,.22,.07),.92,0),('leaf_light',(.17,.31,.09),.9,0),('trunk',(.23,.14,.08),.8,0),('interior',(.68,.66,.59),.75,0),('sign_blue',(.055,.15,.23),.55,0),('sign_green',(.055,.23,.15),.6,0),('red',(.46,.065,.045),.6,0),('gravel',(.36,.34,.31),.9,0)]: material(n,c,r,m)
material('lamp',(.82,.73,.49),.3,0,em=1.5)
# Mesh batching by sector; keep collisions as a separate clean mesh, never one convex hull.
class Batch:
    def __init__(self): self.v=[]; self.f=[]; self.mat=[]; self.uv=[]
    def box(self,x,y,z,w,d,h,mat,tile=2):
        if min(w,d,h)<=0: return
        a=len(self.v); self.v += [(x+sx*w/2,y+sy*d/2,z+sz*h/2) for sx,sy,sz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        for face,extent in [((0,3,2,1),(d,w)),((4,5,6,7),(w,d)),((0,1,5,4),(w,h)),((1,2,6,5),(d,h)),((2,3,7,6),(w,h)),((3,0,4,7),(d,h))]:
            self.f.append(tuple(a+i for i in face)); self.mat.append(mat)
            u,v=extent[0]/tile,extent[1]/tile; self.uv.append([(0,0),(u,0),(u,v),(0,v)])
    def mesh(self,name,coll=False):
        me=bpy.data.meshes.new(name); me.from_pydata(self.v,[],self.f); me.update()
        obj=bpy.data.objects.new(name,me); scene.collection.objects.link(obj)
        if not coll:
            names=sorted(set(self.mat)); slots={n:i for i,n in enumerate(names)}
            for n in names: me.materials.append(materials[n])
            uv=me.uv_layers.new(name='UVMap')
            for i,p in enumerate(me.polygons):
                p.material_index=slots[self.mat[i]]
                for li,coord in zip(p.loop_indices,self.uv[i]): uv.data[li].uv=coord
        return obj
visual=defaultdict(Batch); collision=defaultdict(Batch)
counts=defaultdict(int)
def box(s,x,y,z,w,d,h,mat,coll=True,tile=2):
    visual[s].box(x,y,z,w,d,h,mat,tile); counts[s]+=1
    if coll: collision[s].box(x,y,z,w,d,h,mat,tile)
def slab(s,x,y,w,d,top,mat,h=.15):
    box(s,x,y,top-h/2,w,d,h,mat)
def detail(s,x,y,z,w,d,h,mat): box(s,x,y,z,w,d,h,mat,False)
# Unified road surface and four raised blocks. Road sections are separated to avoid z-fighting.
slab('roads',0,0,200,200,-.06,'soil',.5)
# horizontal avenue + parallel outer ring
for y,w in [(0,14),(-87,8),(87,8)]:
    slab('roads',0,y,190,w,0,'asphalt')
# vertical segments split at horizontal roads
for x,w in [(0,8),(-87,8),(87,8)]:
    for lo,hi in [(-95,-91),(-83,-7),(7,83),(91,95)]:
        slab('roads',x,(lo+hi)/2,w,hi-lo,0,'asphalt')
# road markings (broken axes, crosswalks, edge markings)
for y in (0,-87,87):
    for x in range(-81,82,6):
        if abs(x)<9: continue
        detail('roads',x,y,.013,3,.12,.02,'paint_white')
for x in (0,-87,87):
    for y in range(-78,79,6):
        if abs(y)<10: continue
        detail('roads',x,y,.013,.12,3,.02,'paint_white')
for sx in [-1,1]:
    for sy in [-1,1]:
        for i in range(7):
            detail('roads',sx*7.0,sy*(.65+i*.83),.016,2.4,.43,.022,'paint_white')
        for i in range(4):
            detail('roads',sx*(.52+i*.91),sy*9,.016,.43,2.6,.022,'paint_white')
def base_with_cuts(s,x0,x1,y0,y1,top,mat,h,cuts):
    xs=sorted({x0,x1,*[max(x0,min(x1,k)) for c in cuts for k in c[:2]]})
    ys=sorted({y0,y1,*[max(y0,min(y1,k)) for c in cuts for k in c[2:]]})
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(ys,ys[1:]):
            x,y=(a+b)/2,(c+d)/2
            if any(l<x<r and q<y<t for l,r,q,t in cuts): continue
            slab(s,x,y,b-a,d-c,top,mat,h)
cuts={'SW':[(-44,-36,-83,-76)],'SE':[(23,31,-15,-7),(58,66,-16.5,-7)]}
for x,y,s in [(-43.5,45,'NW'),(43.5,45,'NE'),(-43.5,-45,'SW'),(43.5,-45,'SE')]:
    base_with_cuts(s,x-39.5,x+39.5,y-38,y+38,.16,'paving',.22,cuts.get(s,[]))
    base_with_cuts(s,x-34,x+34,y-33.5,y+33.5,.18,'concrete',.07,cuts.get(s,[]))
# Low-step modelled curb cuts; replace by smooth mapping ramps in editor if suspension demands it.
for s,xc,lo,hi,direction in [('SW',-40,-83,-76,1),('SE',27,-15,-7,-1),('SE',62,-16.5,-7,-1)]:
    steps=8
    for i in range(steps):
        length=(hi-lo)/steps
        top=.025*(i+1) if direction>0 else .025*(steps-i)
        slab(s,xc,lo+length*(i+.5),8,length,top,'asphalt',.16)
# Pedestrian street lighting, seating, planters.
def lamp(s,x,y):
    box(s,x,y,.3,.52,.52,.3,'concrete')
    detail(s,x,y,2.9,.15,.15,5.3,'metal_dark')
    detail(s,x,y-.62,5.5,.15,1.35,.13,'metal_dark')
    detail(s,x,y-1.25,5.43,.44,.72,.16,'metal_dark')
    detail(s,x,y-1.25,5.32,.37,.58,.06,'lamp')
def bench(s,x,y):
    box(s,x,y,.48,1.95,.58,.13,'wood')
    for dx in [-.73,.73]: detail(s,x+dx,y,.31,.11,.44,.43,'metal_dark')
    detail(s,x,y+.24,.84,1.95,.11,.39,'wood')
def tree(s,x,y,scale=1):
    box(s,x,y,.27,2.1,2.1,.24,'concrete')
    detail(s,x,y,.4,1.85,1.85,.08,'soil')
    box(s,x,y,1.9,.34*scale,.34*scale,3.2,'trunk')
    # Individual low-poly crown groups, combined at export, no giant collider.
    for ox,oy,oz,r in [(0,0,4.2,1.6),(-1.0,.2,3.8,1.15),(.8,.3,4,1.3),(0,-.8,4.3,1.1),(0,.3,5.1,1.12)]:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r*scale,location=(x+ox*scale,y+oy*scale,oz*scale))
        o=bpy.context.object; o.name=f"{s}_foliage"; o.data.materials.append(materials['leaf_light' if rng.random()<.3 else 'leaf']); o['sector']=s; o['visual_only']=True
for x in [-74,-56,-38,-20,20,38,56,74]:
    for y,s in [(10,'NW' if x<0 else 'NE'),(-10,'SW' if x<0 else 'SE')]: lamp(s,x,y)
for x,y,s in [(-16,31,'NW'),(-16,50,'NW'),(-19,71,'NW'),(13,42,'NE'),(13,64,'NE'),(77,65,'NE'),(-17,-22,'SW'),(-17,-38,'SW'),(-35,-29,'SW'),(-46,-22,'SW'),(-76,-44,'SW'),(13,-52,'SE'),(74,-52,'SE')]:
    tree(s,x,y,rng.uniform(.8,1.1))
for x,y,s in [(-25,13,'NW'),(15,35,'NE'),(-25,-26,'SW'),(-44,-36,'SW'),(16,-43,'SE')]: bench(s,x,y)
# Front-facing ground floor entrances are real holes, upper stories deliberately sealed.
fronts=[]
def building(b):
    s=b['sector']; x,y=b['center']; w,d=b['size']; n=b['floors']; facade=b['facade']; f=1 if b['front']=='north' else -1
    floor=.23; gh=3.8; fh=3.2; H=gh+(n-1)*fh
    front=y+f*d/2; back=y-f*d/2; door=3.8 if b['use'] in ('garage','showroom','industrial') else 1.65
    slab(s,x,y,w,d,floor,'concrete',.16)
    # sides / rear and upper facade
    box(s,x-w/2+.15,y,floor+H/2,.30,d,H,facade)
    box(s,x+w/2-.15,y,floor+H/2,.30,d,H,facade)
    box(s,x,back,floor+H/2,w,.32,H,facade)
    # front ground-floor columns, real door opening and glazed panels
    head=2.7 if door>2 else 2.45
    box(s,x,front,floor+(head+gh)/2,w,.32,gh-head,facade)
    for sign in (-1,1):
        segment=(w-door)/2
        # glazing is purely visual; collision wall below and behind the pane.
        cx=x+sign*(door/2+segment/2)
        box(s,cx,front,floor+.43,segment,.30,.86,facade)
        box(s,cx,front,floor+(head+.86)/2,segment,.12,head-.86,'glass_blue')
        for j in range(max(2,round(segment/3.2))+1):
            xx=x+sign*(door/2+segment*j/max(2,round(segment/3.2)))
            detail(s,xx,front+f*.08,floor+(head+.86)/2,.12,.24,head-.86,'metal_dark')
        detail(s,cx,front+f*.13,floor+.88,segment,.18,.12,'concrete')
    for dx in (-door/2,door/2): detail(s,x+dx,front,floor+head/2,.14,.42,head,'metal_dark')
    # accessible interior ground floor, ceiling/roof slab; floor level 0.23 vs sidewalk 0.18
    box(s,x,y,floor+gh-.11,w,d,.22,'interior')
    for k in range(1,n):
        z=floor+gh+(k-.5)*fh
        box(s,x,front,z,w,.36,fh,facade)
        # horizontal facade bands and repeated window frames
        detail(s,x,front+f*.22,z-fh/2+.15,w+.18,.24,.13,'concrete')
        for xx in [x-w/2+1.6+i*3.1 for i in range(int((w-2.2)/3.1))]:
            detail(s,xx,front+f*.21,z,1.65,.18,2.02,'metal_dark')
            detail(s,xx,front+f*.31,z,1.43,.08,1.79,'glass_light' if rng.random()<.25 else 'glass_blue')
            detail(s,xx,front+f*.37,z,.065,.065,1.8,'metal_dark')
            detail(s,xx,front+f*.35,z-.99,1.86,.34,.13,'concrete')
        for yy in [y-d/2+1.7+i*3.2 for i in range(int((d-2)/3.2))]:
            for dx in (-w/2,w/2):
                detail(s,x+dx,yy,z,.18,1.6,1.94,'metal_dark')
                detail(s,x+dx+math.copysign(.13,dx),yy,z,.08,1.37,1.71,'glass_blue')
    slab(s,x,y,w+.40,d+.40,floor+H+.12,'roof',.25)
    for dx in (-w/2,w/2): detail(s,x+dx,y,floor+H+.37,.22,d+.25,.5,'concrete')
    for dy in (-d/2,d/2): detail(s,x,y+dy,floor+H+.37,w+.25,.22,.5,'concrete')
    for i in range(2): detail(s,x+w*.25-i*2.7,y+d*.2,floor+H+.58,1.45,1.2,.75,'metal_dark')
    # projecting canopy + fascia
    detail(s,x,front+f*.75,floor+3.16,min(w-1,12),1.6,.2,'metal_dark')
    detail(s,x,front+f*1.52,floor+3.05,min(w-1,12),.12,.4,'sign_green' if b['use']=='cafe' else 'sign_blue')
    # interior simple decorative counter, shelves or benches, free path down middle.
    box(s,x+w*.29,y-f*d*.18,floor+.53,2.6,.85,1.06,'wood')
    for dx in (-w*.29,w*.29):
        box(s,x+dx,y-f*d*.30,floor+.85,1.8,.5,1.7,'wood')
    # Per-use facade details: side windows, balcony railings and awnings.
    if b['use'] not in ('garage','industrial'):
        for yy in [y-d/2+2+i*3.6 for i in range(int((d-2)/3.6))]:
            for dx in (-w/2,w/2):
                detail(s,x+dx,yy,floor+1.95,.22,1.90,2.1,'metal_dark')
                detail(s,x+dx+math.copysign(.13,dx),yy,floor+1.95,.08,1.68,1.86,'glass_light')
                detail(s,x+dx+math.copysign(.18,dx),yy,floor+1.95,.07,.07,1.86,'metal_dark')
    if b['use']=='housing':
        for k in range(1,n):
            zz=floor+gh+(k-1)*fh+.22
            for xx in [x-w*.25,x+w*.25]:
                detail(s,xx,front+f*.68,zz,3.8,1.35,.17,'concrete')
                for i in range(11): detail(s,xx-1.75+i*.35,front+f*1.30,zz+.62,.06,.06,1.0,'metal_dark')
                detail(s,xx,front+f*1.30,zz+1.12,3.6,.09,.09,'metal_dark')
                for dx in [-1.78,1.78]: detail(s,xx+dx,front+f*.68,zz+.63,.07,1.3,1.0,'metal_dark')
    if b['use']=='cafe':
        detail(s,x-5,front+f*1.07,floor+2.68,4.0,2.0,.12,'red')
        for q in range(5): detail(s,x-6.6+q*.8,front+f*1.07,floor+2.76,.36,2.0,.05,'paint_white')
        for dx in [-5.6,4.7]:
            yy=front+f*3.0
            box(s,x+dx,yy,.65,1.2,.9,.09,'wood')
            detail(s,x+dx,yy,.40,.12,.12,.5,'metal_dark')
            for side in (-1,1):
                box(s,x+dx+side*.85,yy,.45,.48,.48,.09,'wood')
                detail(s,x+dx+side*.85,yy,.25,.3,.3,.4,'metal_dark')
    if b['use']=='civic':
        for dx in [-5.6,-3.3,3.3,5.6]:
            box(s,x+dx,front+f*.83,floor+1.65,.50,.50,3.3,'concrete')
    for xx in [x-w*.27,x+w*.27]:
        detail(s,xx,y,floor+3.63,2.1,.38,.09,'lamp')
    fronts.append({'name':b['name'],'sector':s,'door_center_m':[x,front,floor],'door_width_m':door,'door_height_m':head,'interior':'ground floor only'})
    # Renderable sign letters; export them with sector mesh after conversion.
    text=bpy.data.curves.new(b['name'],'FONT'); text.body={'Halles':'LES HALLES','Cafe_des_Docks':'CAFE DES DOCKS','Mairie_annexe':'HOTEL DE VILLE','Atelier_Mecanique':'ATELIER AUTO','Concession':'AGARTHA MOTORS','Entrepot':'LOGISTIQUE','Maison_du_Parc':'MAISON DU PARC'}.get(b['name'],'RESIDENCES')
    text.align_x='CENTER'; text.align_y='CENTER'; text.size=.45; text.extrude=.008
    o=bpy.data.objects.new('sign_'+b['name'],text); scene.collection.objects.link(o); o.location=(x,front+f*1.60,floor+3.05); o.rotation_euler=(math.pi/2,0,0 if f<0 else math.pi); o.data.materials.append(materials['paint_white']); o['sector']=s; o['visual_only']=True
for b in cfg['buildings']: building(b)
# Parking court: 18 stalls, two rows and 6m central aisle; access either side.
p=cfg['parking']; x,y=p['center']; w,d=p['size']
slab('SW',x,y,w,d,.21,'asphalt',.08)
for sign in [-1,1]:
    for i in range(10):
        xx=x-11.925+i*2.65
        detail('SW',xx,y+sign*7.2,.23,.10,5.2,.026,'paint_white')
        if i<9:
            detail('SW',xx+1.325,y+sign*9.8,.23,2.65,.1,.026,'paint_white')
            detail('SW',xx+1.325,y+sign*9.4,.28,1.6,.13,.12,'concrete')
# Street bins, bounded planters and low divider bollards.
for xx,yy,s in [(-27,13,'NW'),(12,35,'NE'),(-24,-25,'SW'),(16,-43,'SE'),(-75,45,'NW'),(77,44,'NE')]:
    box(s,xx,yy,.58,.48,.47,.8,'metal_dark')
    detail(s,xx,yy,.99,.54,.53,.1,'metal_dark')
for xx,yy,s in [(-26,17,'NW'),(76,15,'NE'),(-28,-20,'SW'),(75,-14,'SE')]:
    box(s,xx,yy,.43,3.3,1.15,.54,'concrete')
    detail(s,xx,yy,.72,3.04,.94,.18,'leaf')
# Pocket park: lawn inset, two paths, small square.
slab('SW',-40,-26,20,24,.24,'soil',.08)
slab('SW',-40,-26,2.6,23,.26,'paving',.05)
slab('SW',-40,-26,19,2.6,.27,'paving',.05)
# Export separately in common world coordinates, material slots stable by name.
export=OUT/'models'; export.mkdir(exist_ok=True)
objs=[]
for s,b in visual.items(): objs.append((s,b.mesh(f'{s}_visual')))
for s,b in collision.items():
    o=b.mesh(f'{s}_collision',True); o.hide_render=True; o.hide_viewport=True; objs.append((s,o))
for s,o in objs:
    iscoll=o.name.endswith('_collision'); o.hide_viewport=False
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    if not iscoll:
        for extra in list(scene.objects):
            if extra.get('visual_only') and extra.get('sector')==s:
                extra.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(export/(o.name+'.fbx')),use_selection=True,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',object_types={'MESH','OTHER'},add_leaf_bones=False,bake_anim=False,path_mode='AUTO')
    if iscoll: o.hide_viewport=True
# simple PBR-rendered actual preview lighting
world=bpy.data.worlds.new("Daylight"); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.51,.64,.85,1); world.node_tree.nodes['Background'].inputs[1].default_value=.45
bpy.ops.object.light_add(type='SUN',location=(0,0,45)); sun=bpy.context.object; sun.rotation_euler=(math.radians(26),math.radians(-38),math.radians(-35)); sun.data.energy=3; sun.data.angle=.13
def camera(name,location,target,lens=40,ortho=None):
    data=bpy.data.cameras.new(name); obj=bpy.data.objects.new(name,data); scene.collection.objects.link(obj); obj.location=location; obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler(); data.lens=lens; data.clip_end=1600
    if ortho: data.type='ORTHO'; data.ortho_scale=ortho
    return obj
aerial=camera("Aerial",(163,-180,175),(0,0,0),ortho=271)
street=camera("Street",(-11,-1,1.75),(31,17,4.7),39)
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.use_denoising=False
scene.render.resolution_x=960; scene.render.resolution_y=640; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'; scene.render.image_settings.quality=86; scene.view_settings.view_transform='AgX'
scene.camera=aerial
# Pack original textures to keep .blend portable.
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'quarter.blend'))
manifest={'extent_m':cfg['extent_m'],'buildings':fronts,'static_sectors':list(visual),'visual_boxes':sum(counts.values()),'visual_triangles_excluding_foliage_and_text':sum(len(b.f)*2 for b in visual.values()),'collision_triangles':sum(len(b.f)*2 for b in collision.values()),'parking_stalls':18,'spawn_m':cfg['spawn_m'],'editor_validation':False}
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))
if '--render' in sys.argv:
    for cam,p in [(aerial,'aerial'),(street,'street')]:
        scene.camera=cam; scene.render.filepath=str(OUT/f'{p}.jpg'); bpy.ops.render.render(write_still=True)
print('BUILD MANIFEST',json.dumps(manifest))
