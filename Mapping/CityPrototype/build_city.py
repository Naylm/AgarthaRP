"""Generate Agartha City v0.2 with original reusable geometry, 25 sector origins.
Run in Blender 4.3+ after QuarterPilot build. No network or game dependency.
"""
import bpy,json,math,sys,random,shutil,csv
from pathlib import Path
from collections import defaultdict,Counter
from mathutils import Vector
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from geometry import Batch
from props import catalogue
OUT=ROOT/'generated';OUT.mkdir(exist_ok=True)
PILOT=ROOT.parent/'QuarterPilot'/'generated'
cfg=json.loads((ROOT/'layout.json').read_text()); rng=random.Random(cfg['seed'])
if not (PILOT/'quarter.blend').exists(): raise FileNotFoundError('Build QuarterPilot first')
bpy.ops.wm.open_mainfile(filepath=str(PILOT/'quarter.blend'))
scene=bpy.context.scene
for o in list(scene.objects):
    if o.type in {'CAMERA','LIGHT'}:bpy.data.objects.remove(o,do_unlink=True)
    else:o['pilot_v01']=True
materials={m.name:m for m in bpy.data.materials}
def material(n,c,r=.75,m=0):
    a=bpy.data.materials.new(n);a.use_nodes=True;a.diffuse_color=(*c,1);p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=m;materials[n]=a
for n,c in [('green',(.12,.28,.16)),('white',(.88,.9,.87)),('sand',(.62,.54,.39)),('tile_roof',(.32,.11,.07)),('grass',(.12,.23,.09)),('field',(.26,.26,.12)),('water',(.055,.16,.20)),('glass_tint',(.12,.25,.3)),('cream',(.75,.68,.51)),('grey',(.39,.42,.43)),('terracotta',(.56,.24,.14)),('paint_yellow',(.9,.65,.1))]:
    if n not in materials: material(n,c,.22 if n in ['water','glass_tint'] else .8)
# Copy the original 24 PBR texture maps and retain the precise v0.1 models.
shutil.copytree(PILOT/'materials',OUT/'materials',dirs_exist_ok=True)
(OUT/'models').mkdir(exist_ok=True);(OUT/'props').mkdir(exist_ok=True)
for p in (PILOT/'models').glob('*.fbx'):shutil.copy2(p,OUT/'models'/('pilot_'+p.name))
(OUT/'props_metadata').mkdir(exist_ok=True)
props=catalogue(); placed=[]; buildings=[]; parking_stalls=0; districts=Counter()
visible=defaultdict(Batch); collision=defaultdict(Batch); labels=defaultdict(list)
BOUNDS=(-1000,-600,-200,200,600,1000)
def sector(x,y):
    i=max(0,min(4,int((x+1000)//400)));j=max(0,min(4,int((y+1000)//400)));return f'T{i}{j}'
def box(x,y,z,w,d,h,mat,coll=True,tile=2,s=None):
    if min(w,d,h)<=1e-5:return
    s=s or sector(x,y);visible[s].box(x,y,z,w,d,h,mat,tile)
    if coll:collision[s].box(x,y,z,w,d,h,mat,tile)
def slab_rect(x0,x1,y0,y1,z,mat,h=.15,coll=True,tile=2):
    if x1-x0<=1e-5 or y1-y0<=1e-5:return
    # Segmentation at sector boundaries without overlapping surfaces.
    xs=sorted({x0,x1,*[p for p in BOUNDS if x0<p<x1]});ys=sorted({y0,y1,*[p for p in BOUNDS if y0<p<y1]})
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(ys,ys[1:]):box((a+b)/2,(c+d)/2,z-h/2,b-a,d-c,h,mat,coll,tile)
def flat(x,y,w,d,z,mat,h=.15,coll=True,tile=2):slab_rect(x-w/2,x+w/2,y-d/2,y+d/2,z,mat,h,coll,tile)
def dbox(x,y,z,w,d,h,m,s=None):box(x,y,z,w,d,h,m,False,s=s)
def place(n,x,y,z=0,rot=0,scale=1,category=''):
    p,cat,col,dim=props[n];s=sector(x,y);r=math.radians(rot);visible[s].add(p,x,y,z,r,scale)
    if col=='box' and dim:
        w,d,h=dim;pr=Batch();pr.box(0,0,h/2,w,d,h,'concrete');collision[s].add(pr,x,y,z,r,scale)
    placed.append({'prop':n,'district':category,'sector':s,'x_m':round(x,3),'y_m':round(y,3),'z_m':round(z,3),'yaw_deg':rot,'scale':round(scale,3),'collision':col})
def sign(n,x,y,z,yaw=0,size=.55,s=None,ground=False):
    name=f'label_{len([o for o in scene.objects if o.name.startswith("label_")]):03d}'
    c=bpy.data.curves.new(name,'FONT');c.body=n;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.006
    o=bpy.data.objects.new(name,c);scene.collection.objects.link(o);o.data.materials.append(materials['paint_white']);o.location=(x,y,z);o.rotation_euler=(0,0,math.radians(yaw)) if ground else (math.pi/2,0,math.radians(yaw));s=s or sector(x,y);labels[s].append(o)
# Ground, leaving pilot's own ground unchanged. Terrain outside ring is traversable and flat at this stage.
for a,b in zip(BOUNDS,BOUNDS[1:]):
    for c,d in zip(BOUNDS,BOUNDS[1:]):
        xs=sorted({a,b,*[p for p in [-100,100] if a<p<b]});ys=sorted({c,d,*[p for p in [-100,100] if c<p<d]})
        for x0,x1 in zip(xs,xs[1:]):
            for y0,y1 in zip(ys,ys[1:]):
                x,y=(x0+x1)/2,(y0+y1)/2
                if abs(x)<100 and abs(y)<100:continue
                slab_rect(x0,x1,y0,y1,-.06,'soil',.5,True,12)
# Roads: intersections built by clipping V segments against H surfaces.
H=cfg['horizontal']+cfg['extra_horizontal'];V=cfg['vertical']
def exposed(p,roadlist):
    return not any(abs(p[0]-x)<w/2 and a<p[1]<b for x,a,b,w,k in roadlist)
def onroad(x,y,pad=0):
    return any(a-pad<x<b+pad and abs(y-r)<w/2+pad for r,a,b,w,k in H) or any(a-pad<y<b+pad and abs(x-r)<w/2+pad for r,a,b,w,k in V)
def intersections_for(h): 
    y,a,b,w,k=h
    return [(x,vw) for x,va,vb,vw,vk in V if a-vw/2<=x<=b+vw/2 and va-w/2<=y<=vb+w/2]
def v_intersections(v):
    x,a,b,w,k=v
    return [(y,hw) for y,ha,hb,hw,hk in H if a-hw/2<=y<=b+hw/2 and ha-w/2<=x<=hb+w/2]
# Exact rectilinear surface union: no gaps or duplicate coplanar faces at T/cross junctions.
rects=[(a,b,y-w/2,y+w/2) for y,a,b,w,k in H]+[(x-w/2,x+w/2,a,b) for x,a,b,w,k in V]
for y,a,b,w,k in H:
    for x,c,d,vw,vk in V:
        if a<=x<=b and c<=y<=d:rects.append((x-vw/2,x+vw/2,y-w/2,y+w/2))
for x,y in [(-980,0),(980,0),(0,-980),(0,980),(500,-950),(-500,-900),(-900,-500)]:
    rects.append((x-10,x+10,y-10,y+10))
ys=sorted({q for R in rects for q in R[2:]})
for low,high in zip(ys,ys[1:]):
    mid=(low+high)/2;spans=sorted((a,b) for a,b,c,d in rects if c<mid<d)
    if not spans:continue
    a,b=spans[0]
    for c,d in spans[1:]:
        if c<=b:b=max(b,d)
        else:slab_rect(a,b,low,high,0,'asphalt',.15,True,8);a,b=c,d
    slab_rect(a,b,low,high,0,'asphalt',.15,True,8)
# Road markings, double lines on ring, dashed on roads; no markings across intersections.
for axis,roads,crossfn in [('H',H,intersections_for),('V',V,v_intersections)]:
    for r,a,b,w,k in roads:
        crosses=crossfn((r,a,b,w,k));step=9 if k=='ring' else 6
        for t in range(math.ceil((a+4)/step)*step,math.floor(b-4),step):
            if any(abs(t-q)<qw/2+4 for q,qw in crosses):continue
            lanes=[0,-w*.22,w*.22] if k=='ring' else [0]
            for lane in lanes:
                x,y=(t,r+lane) if axis=='H' else (r+lane,t)
                dbox(x,y,.012,3.8 if axis=='H' else .13,.13 if axis=='H' else 3.8,.02,'paint_white')
        # Edge lines in segments within the ring (avoid spanning intersections).
        if k in ['ring','avenue']:
            for t in range(math.ceil((a+5)/10)*10,math.floor(b-5),10):
                if any(abs(t-q)<qw/2+6 for q,qw in crosses):continue
                for off in [-w/2+.38,w/2-.38]:
                    x,y=(t,r+off) if axis=='H' else (r+off,t)
                    dbox(x,y,.012,8.9 if axis=='H' else .11,.11 if axis=='H' else 8.9,.02,'paint_white')
# Intersection crosswalks and signal furniture: no collision in travelled lanes.
junctions=set()
for h in H:
    y,a,b,w,k=h
    for x,vw in intersections_for(h):
        if not (a<=x<=b) or not any(r==x and va<=y<=vb for r,va,vb,_,_ in V):continue
        if (x,y) in junctions:continue
        junctions.add((x,y))
        if abs(x)>520 or abs(y)>520:continue
        for f in [-1,1]:
            for t in range(-int(w/2)+1,int(w/2),1):dbox(x+f*(vw/2+2),y+t,.015,2,.48,.022,'paint_white')
            for t in range(-int(vw/2)+1,int(vw/2),1):dbox(x+t,y+f*(w/2+2),.015,.48,2,.022,'paint_white')
        for dx,dy,rot in [(-1,-1,90),(1,1,-90)]:
            xx=x+dx*(vw/2+1.5);yy=y+dy*(w/2+1.5)
            if not onroad(xx,yy,.3):place('feu_tricolore',xx,yy,.13,rot,category='Réseau')
# Endpoints beyond ring: soft paved turnaround + barriers at map edge. Road lengths include connectors.
for x,y,axis in [(-980,0,'H'),(980,0,'H'),(0,-980,'V'),(0,980,'V'),(500,-950,'V'),(-500,-900,'V'),(-900,-500,'V')]:
    if abs(x)>960 or abs(y)>960:
        for i in [-1,0,1]:
            xx=x+(8.5*math.copysign(1,x) if axis=='H' else i*3)
            yy=y+(8.5*math.copysign(1,y) if axis=='V' else i*3)
            place('barriere',xx,yy,0,90 if axis=='H' else 0,category='Réseau')
# Building prototypes: modular ground floor shells with real door gaps, fully closed upper floors.
def building(name,x,y,w,d,n,front,style,use,district):
    s=sector(x,y); f=1 if front=='north' else -1; fy=y+f*d/2;by=y-f*d/2
    floor=.16;gh=4.2 if use in ('garage','industrial','showroom','fire','farm') else 3.75;fh=3.1;ht=gh+(n-1)*fh
    garage=use in ('garage','industrial','showroom','fire','farm');dw=4.3 if garage else (2.1 if use in ('hospital','police','civic','bank','supermarket') else 1.65);dh=3.1 if garage else 2.45
    flat(x,y,w,d,floor,'concrete',.18,True,4)
    for dx in [-w/2+.15,w/2-.15]:box(x+dx,y,floor+ht/2,.30,d,ht,style,s=s)
    box(x,by,floor+ht/2,w,.29,ht,style,s=s)
    # Paved approach at parcel grade, finishing at the entrance. Garage apron is wider.
    if abs(x)<=750 and abs(y)<=750:
        approach=10 if garage else 8
        flat(x,fy+f*approach/2,5.3 if garage else max(2.6,dw+.45),approach,.05,'concrete' if garage else 'paving',.10,True,2)
    # exact doorway clearance; avoid collision geometry spanning doorway.
    box(x,fy,floor+(dh+gh)/2,w,.30,gh-dh,style,s=s)
    for a in [-1,1]:
        seg=(w-dw)/2;cx=x+a*(dw/2+seg/2)
        box(cx,fy,floor+.43,seg,.29,.86,style,s=s)
        box(cx,fy,floor+(.86+dh)/2,seg,.19,dh-.86,'glass_tint' if use not in ('industrial','farm') else 'grey',s=s)
        for i in range(max(2,round(seg/3.0))+1):
            xx=x+a*(dw/2+i*seg/max(2,round(seg/3.0)));dbox(xx,fy+f*.13,floor+(.86+dh)/2,.115,.14,dh-.86,'metal_dark',s=s)
    for dx in [-dw/2,dw/2]:dbox(x+dx,fy,floor+dh/2,.11,.4,dh,'metal_dark',s=s)
    box(x,y,floor+gh-.11,w-.55,d-.55,.22,'interior',s=s)
    roof=floor+ht
    for level in range(1,n):
        zz=floor+gh+(level-.5)*fh
        box(x,fy,zz,w,.30,fh,style,s=s)
        # actual inset looking bordered windows on front, rear and ends, varied shading.
        for xx in [x-w/2+1.7+i*3.1 for i in range(int((w-2)/3.1))]:
            for sy in [f,-f]:
                yy=y+sy*d/2
                dbox(xx,yy+sy*.14,zz,1.77,.16,2.0,'metal_dark',s)
                dbox(xx,yy+sy*.24,zz,1.51,.06,1.75,'glass_light' if rng.random()<.30 else 'glass_blue',s)
                dbox(xx,yy+sy*.28,zz-.99,1.97,.25,.14,'concrete',s)
                dbox(xx,yy+sy*.28,zz,.07,.07,1.72,'metal_dark',s)
        for yy in [y-d/2+1.7+i*3.4 for i in range(int((d-2)/3.4))]:
            for side in [-1,1]:
                xx=x+side*w/2
                dbox(xx,yy,zz,.16,1.7,1.95,'metal_dark',s);dbox(xx+side*.12,yy,zz,.08,1.46,1.72,'glass_blue',s)
        if use in ('housing','house') and level%2:
            for xx in [x-w*.24,x+w*.24]:
                dbox(xx,fy+f*.58,zz-fh/2+.25,3.0,1.2,.17,'concrete',s)
                for j in range(8):dbox(xx-1.42+j*.4,fy+f*1.12,zz-fh/2+.75,.065,.065,.95,'metal_dark',s)
                dbox(xx,fy+f*1.12,zz-fh/2+1.25,3,.08,.08,'metal_dark',s)
    # facade roof forms distinct by role; add roof equipment, bands and entrance canopy.
    if use in ('house','farm'):
        flat(x,y,w+.45,d+.45,roof+.1,'cream',.2,True,4);b=Batch();b.wedge_roof(x,y,roof+.1,w+.8,d+.8,max(1.7,d*.20),'tile_roof' if use=='house' else 'roof');visible[s].add(b);dbox(x+w*.23,y,roof+max(1.7,d*.20)+.1,.55,.55,1.6,'brick',s)
    else:
        flat(x,y,w+.36,d+.36,roof+.12,'roof',.22,True,4)
        for dx in [-w/2,w/2]:dbox(x+dx,y,roof+.35,.22,d+.35,.48,'concrete',s)
        for dy in [-d/2,d/2]:dbox(x,y+dy,roof+.35,w+.35,.22,.48,'concrete',s)
        if w>16:place('climatisation',x+w*.25,y+d*.23,roof+.12,rot=90,category=district)
        if w>28:place('climatisation',x-w*.25,y-d*.2,roof+.12,category=district)
    if use not in ('house','farm'):
        dbox(x,fy+f*.59,floor+dh+.53,min(w-1,12),1.25,.18,'metal_dark',s)
        dbox(x,fy+f*1.2,floor+dh+.4,min(w-1,12),.15,.42,'sign_blue' if district!='Commerce' else 'red',s)
        # label on representative major services only; keep text mesh count reasonable.
        if name in LANDMARKS or use in ('hospital','police','fire','bank','supermarket','showroom'):sign(name.upper(),x,fy+f*1.3,floor+dh+.4,0 if f<0 else 180,.43,s)
    # Ground-floor props are placed away from the door and free central path.
    if use=='hospital':
        for dx in [-w*.28,w*.28]:
            place('lit_medical',x+dx,y-f*d*.18,floor,90,category=district);place('armoire',x+dx,y-f*d*.35,floor,category=district)
    elif use in ('police','civic','bank','fire'):
        place('comptoir',x-w*.27,y,floor,category=district);place('bureau',x+w*.29,y-f*d*.20,floor,category=district);place('armoire',x+w*.30,y-f*d*.36,floor,category=district)
    elif use in ('commerce','supermarket','cafe'):
        place('comptoir',x+w*.28,y-f*d*.14,floor,category=district)
        for dx in [-w*.27,w*.27]:place('etagere',x+dx,y-f*d*.32,floor,90,category=district)
    elif use in ('industrial','farm','garage','showroom'):
        for dx in [-w*.32,w*.32]:place('palette',x+dx,y-f*d*.25,floor,category=district);place('caisse',x+dx,y-f*d*.35,floor,category=district)
    else:
        place('bureau',x+w*.25,y-f*d*.15,floor,category=district);place('chaise',x+w*.25,y-f*d*.15-1,floor,category=district)
    buildings.append({'name':name,'district':district,'use':use,'sector':s,'center_m':[x,y],'size_m':[w,d],'floors':n,'door_center_m':[x,fy,floor],'door_width_m':dw,'door_height_m':dh,'front':front,'interior':'ground_floor_only'})
    districts[district]+=1
LANDMARKS={'Hôpital Saint-Agartha','Commissariat central','Caserne des pompiers','Palais de justice','Hôtel de ville','Banque Agartha','Gare routière','Agartha Motors','Station-service','Supermarché','Pôle logistique','Maison de santé','Marché couvert'}
# Exact blocks through 8x8 street lattice, excluding original Docks core.
G=[-750,-500,-300,-115,0,115,300,500,750]
# Assign unique major uses by block (i,j), south -- north.
SPECIAL={
 (4,5):('Services',[('Hôpital Saint-Agartha','hospital',3),('Maison de santé','hospital',2)]),
 (5,5):('Services',[('Commissariat central','police',3),('Caserne des pompiers','fire',1)]),
 (3,5):('Centre',[('Hôtel de ville','civic',3),('Palais de justice','civic',3)]),
 (2,4):('Centre',[('Banque Agartha','bank',3),('Marché couvert','commerce',2)]),
 (5,3):('Commerce',[('Agartha Motors','showroom',1),('Station-service','garage',1)]),
 (5,2):('Commerce',[('Supermarché','supermarket',1),('Gare routière','commerce',2)]),
 (1,1):('Industrie',[('Pôle logistique','industrial',1),('Atelier municipal','garage',1)]),
 (3,2):('Loisirs',[]),(4,2):('Loisirs',[]),(2,5):('Loisirs',[]),(6,6):('Loisirs',[])
}
plots=[]
def parking(x,y,w,d,district,access_edge=None):
    global parking_stalls
    if w<15 or d<16:return
    flat(x,y,w,d,.031,'asphalt',.09,True,4)
    count=max(3,min(14,int((w-4)/2.65)))
    for f in [-1,1]:
        for i in range(count+1):
            xx=x-(count*2.65)/2+i*2.65;dbox(xx,y+f*(d/2-3),.044,.10,5.2,.018,'paint_white')
            if i<count:
                dbox(xx+1.325,y+f*(d/2-.4),.044,2.65,.10,.018,'paint_white')
                if i%7==2 and f==1:place('vehicule_civile_decor',xx+1.325,y+f*(d/2-3),.031,90,category=district)
        parking_stalls+=count
    for a in [-1,1]:place('lampadaire',x+a*(w/2-1.2),y,.031,0 if a==1 else 180,category=district)
def park(x0,x1,y0,y1,district):
    x=(x0+x1)/2;y=(y0+y1)/2;w=x1-x0;d=y1-y0
    slab_rect(x0,x1,y0,y1,.002,'grass',.06,True,8)
    flat(x,y,3.2,d-7,.038,'paving',.07,True,3);flat(x,y,w-7,3.2,.043,'paving',.07,True,3)
    # central path, perimeter plantings, benches, bins; playground/football court at wide lots.
    for t in range(int(x0+6),int(x1-5),14):
        for yy in [y0+6,y1-6]:place('arbre_feuillu',t,yy,0,scale=rng.uniform(.9,1.4),category=district)
    for t in range(int(y0+13),int(y1-12),18):
        for xx in [x0+7,x1-7]:place('arbre_feuillu',xx,t,0,scale=rng.uniform(.85,1.3),category=district)
    for dx in [-6,6]:
        place('banc',x+dx,y+2,.04,180,category=district);place('poubelle',x+dx+2,y+2,.04,category=district)
    if w>76 and d>65:
        xx=x+w*.23;yy=y+d*.23;fw=min(w*.38,39);fd=min(d*.39,32)
        flat(xx,yy,fw,fd,.025,'field',.05,True,6)
        for dy in [-fd/2,fd/2]:dbox(xx,yy+dy,.041,fw,.12,.02,'paint_white')
        for dx in [-fw/2,fw/2]:dbox(xx+dx,yy,.041,.12,fd,.02,'paint_white')
        dbox(xx,yy,.041,fw,.12,.02,'paint_white')
        for dy in [-fd/2+.9,fd/2-.9]:place('but_sport',xx,yy+dy,.025,category=district)
def block(i,j):
    xa,xb=G[i],G[i+1];ya,yb=G[j],G[j+1]
    if xa>=-115 and xb<=115 and ya>=-115 and yb<=115:return
    cx,cy=(xa+xb)/2,(ya+yb)/2
    # 10m buffer around ring, 7m around normal arteries, sidewalks are separately built.
    x0=xa+10 if xa==-750 else xa+7;x1=xb-10 if xb==750 else xb-7
    y0=ya+10 if ya==-750 else ya+7;y1=yb-10 if yb==750 else yb-7
    w,d=x1-x0,y1-y0
    if min(w,d)<65:return
    if (i,j) in SPECIAL:district,types=SPECIAL[i,j]
    elif cy<-300 and cx<0:district,types='Industrie',None
    elif cy<-300 and cx>0:district,types='Logistique',None
    elif cx>300 and abs(cy)<300:district,types='Commerce',None
    elif abs(cx)<300 and abs(cy)<300:district,types='Centre',None
    else:district,types='Résidentiel',None
    if district=='Loisirs':park(x0,x1,y0,y1,district);plots.append({'district':district,'rect':[x0,y0,x1,y1],'use':'park'});return
    plots.append({'district':district,'rect':[x0,y0,x1,y1],'use':'developed'})
    slab_rect(x0,x1,y0,y1,-.012,'concrete' if district in ('Industrie','Logistique','Commerce') else 'grass',.055,True,5)
    # frontage walks, intentional 8m curb cut at midpoint; roadway / parcel step < .15m.
    for yy in [y0+1.5,y1-1.5]:
        for l,r in [(x0,cx-4),(cx+4,x1)]:slab_rect(l,r,yy-1.5,yy+1.5,.13,'paving',.16,True,2)
    for xx in [x0+1.5,x1-1.5]:slab_rect(xx-1.5,xx+1.5,y0+3,y1-3,.13,'paving',.16,True,2)
    # Access strip at grade to central parking/courtyard; no curb collision across entrance.
    flat(cx,cy,8,d-7,.012,'asphalt',.075,True,4)
    for yy,zz1,zz2 in [(y0-1.5,0,.012),(y1+1.5,.012,0)]:
        rb=Batch();rb.ramp(cx,yy,zz1,zz2,8,3,'asphalt');s=sector(cx,yy);visible[s].add(rb);collision[s].add(rb)
    for t in range(int(x0+9),int(x1-7),24):
        if abs(t-cx)<6:continue
        for yy,rot in [(y0+1.6,180),(y1-1.6,0)]:
            if not onroad(t,yy,.5):place('lampadaire',t,yy,.13,rot,category=district)
    for xx,yy in [(x0+5,y0+9),(x1-5,y1-9)]:
        place('poubelle',xx,yy,.02,category=district);place('borne_incendie',xx,yy+1.5,.02,category=district)
    # Architectural layout: two frontage rows, center drive clear; 2–6 buildings per block.
    if types:
        # major public buildings grouped, no road frontage overlap; label individually.
        for idx,(nm,use,n) in enumerate(types):
            sign_y=-1 if idx==0 else 1; bw=min(w*.40,60);bd=min(d*.22,38)
            xx=cx+(-1 if idx==0 else 1)*(w*.26); yy=cy+sign_y*(d/2-bd/2-13)
            # offset position to leave drive at x=cx: drives connect to parking but buildings can cross center.
            building(nm,xx,yy,bw,bd,n,'south' if sign_y<0 else 'north','plaster' if use not in ('fire','garage') else 'brick',use,district)
        # central parking is accessible from side lanes; paved courtyards, props set back.
        parking(cx,cy,min(w-14,84),min(d*.29,24),district)
        for xx in [x0+8,x1-8]:
            flat(xx,cy,8,d-16,.018,'asphalt',.08,True,4)
        if district=='Services':
            place('ambulance_decor',x0+11,cy-8,.018,90,category=district)
            # Service pad / medical helipad marking off the public street (decorative).
            if any(t[1]=='hospital' for t in types):
                hx=x1-18;hy=cy-8;flat(hx,hy,14,14,.04,'concrete',.12,True,4)
                for off in [-2,2]:dbox(hx+off,hy,.055,.55,6,.02,'paint_white')
                dbox(hx,hy,.055,4,.55,.02,'paint_white')
            for xx in [x0+16,x1-16]:place('panneau_route',xx,cy+6,.02,category=district)
        if district=='Commerce' and any(t[0]=='Station-service' for t in types):
            xx=x1-14;yy=cy+4;flat(xx,yy,18,14,.034,'concrete',.10,True,4)
            for dx in [-5,0,5]:place('pompe_essence',xx+dx,yy,.034,category=district)
            for dx in [-7,7]:
                for dy in [-5,5]:box(xx+dx,yy+dy,2.5,.25,.25,5.0,'metal_dark')
            box(xx,yy,5,18,13,.38,'red')
    else:
        # leave a central driveway, 2 west/east lots per row; number responds to block width.
        columns=2 if w<175 else 4
        usable=w-24-10;unit=usable/columns
        rowdepth=min(30,d*.24)
        for row in [-1,1]:
            for idx in range(columns):
                # distribute on either side of central 8m driveway
                group=idx<columns/2; side=-1 if group else 1; k=idx if group else idx-columns//2
                xx=cx+side*(5+(k+.5)*unit)
                yy=cy+row*(d/2-rowdepth/2-13)
                bw=min(unit-4,38 if district not in ('Industrie','Logistique') else 50);bd=rowdepth*rng.uniform(.80,1)
                if bw<9:continue
                if district in ('Industrie','Logistique'):use=rng.choice(['industrial','garage','industrial']);n=1;style=rng.choice(['concrete','brick','grey'])
                elif district=='Commerce':use=rng.choice(['commerce','showroom','cafe']);n=rng.choice([1,2]);style=rng.choice(['plaster','concrete','brick'])
                elif district=='Centre':use=rng.choice(['commerce','cafe','housing']);n=rng.choice([2,3,4,5,6]);style=rng.choice(['plaster','brick','cream','grey'])
                else:use=rng.choice(['house','housing','housing']);n=rng.choice([1,2,3]) if use=='house' else rng.choice([2,3,4]);style=rng.choice(['plaster','brick','cream'])
                if use=='house':bw=min(bw,16);bd=min(bd,14);n=min(n,2)
                nm=f'{district}_{i}{j}_{row:+d}_{idx+1}'
                building(nm,xx,yy,bw,bd,n,'south' if row<0 else 'north',style,use,district)
        if district in ('Industrie','Logistique'):
            for side in [-1,1]:
                for t in [-8,8]:
                    xx=cx+side*(w*.26);yy=cy+t;place('conteneur',xx,yy,.02,0 if t<0 else 90,category=district);place('palette',xx-5,yy+3,.02,category=district);place('fut',xx+5,yy+4,.02,category=district)
                place('benne',cx+side*(w*.38),cy,.02,90,category=district)
                # Container stacks and load staging, with clear central 8m drive.
                if w>110 and d>125:
                    for tx in [-13,0,13]:
                        for ty in [-16,16]:
                            xx=cx+side*(w*.29)+tx;yy=cy+ty
                            if abs(xx-cx)>11 and x0+7<xx<x1-7:
                                place('conteneur',xx,yy,.02,0,category=district)
                                if (i+j+tx+ty)%3==0:place('conteneur',xx,yy,2.61,0,category=district)
                    for zz in [-1,1]:
                        xx=cx+side*(w*.38);yy=cy+zz*(min(d*.21,24))
                        place('caisse',xx,yy,.02,category=district);place('palette',xx-2,yy-2,.02,category=district)
                # Guard posts at yards, no sealed perimeter.
                place('local_technique',cx+side*(w*.37),cy-5,.02,category=district)
        elif district=='Résidentiel' and (i+j)%3==0:
            flat(cx-15,cy,20,min(d*.25,24),.03,'grass',.06,True,5)
            for p in [-8,8]:place('arbre_feuillu',cx-15+p,cy,.03,scale=1.1,category=district)
            place('banc',cx-15,cy+4,.03,category=district)
        else:
            parking(cx,cy,min(w-16,68),min(d*.25,24),district)
    if district not in ('Industrie','Logistique'):
        for xx in [x0+6,x1-6]:
            for yy in [cy-8,cy+8]:
                place('arbre_feuillu',xx,yy,.02,scale=rng.uniform(.75,1.2),category=district)
        for xx in [x0+11,x1-11]:
            for yy in [y0+5,y1-5]:
                place('bac_fleuri',xx,yy,.02,category=district)
                place('banc',xx+(-2.2 if xx>cx else 2.2),yy+2,.02,category=district)
        place('rack_velo',x1-11,y1-8,.02,category=district)
        # Fill courtyard margins with clusters without choking the central parking/drive.
        if d>148:
            for xx in [x0+9,x1-9]:
                for yy in [cy-d*.20,cy+d*.20]:place('arbre_feuillu',xx,yy,.02,scale=rng.uniform(.85,1.15),category=district)
        if district in ('Centre','Commerce') and w>100:
            for xx in [x0+9,x1-9]:
                place('table_cafe',xx,cy+4,.02,category=district)
                place('chaise',xx+.8,cy+4,.02,90,category=district)
                place('chaise',xx-.8,cy+4,.02,-90,category=district)
    if (i+j)%4==0:
        place('abribus',x0+13,y0+4,.02,180,category=district)
for i in range(8):
    for j in range(8):block(i,j)
# Peripheral countryside: sparse villages, cultivated fields, farms, woods and open roads.
# Place outside ring without overlapping any road.
for n,x,y,front in [('Ferme des Saules',-650,835,'south'),('Grange',-400,835,'south'),('Relais de campagne',190,850,'north'),('Ferme du Vallon',390,-835,'north'),('Maison du garde',-625,-835,'north')]:
    building(n,x,y,25 if 'Ferme' in n else 18,17,1,front,'brick' if 'Ferme' in n else 'plaster','farm' if 'Ferme' in n or n=='Grange' else 'house','Campagne')
    for dx in [-19,19]:place('portique_ferme',x+dx,y-14,.00,category='Campagne')
for x,y in [(-630,930),(-390,930),(180,935),(650,850),(-650,-930),(-370,-880),(200,-850),(650,-920)]:
    w,d=130,55
    # If a parcel intersects a road, clip the decorative cultivated area by skipping it.
    if any(onroad(x+dx,y+dy,4) for dx in [-w/2,0,w/2] for dy in [-d/2,0,d/2]):continue
    flat(x,y,w,d,.002,'field',.05,True,7)
    for xx in range(int(x-w/2+2),int(x+w/2-1),5):dbox(xx,y,.016,1.9,d-2,.026,'soil')
    plots.append({'district':'Campagne','rect':[x-w/2,y-d/2,x+w/2,y+d/2],'use':'field'})
# Tree belts/forests in outside ring; spaced so paths and road edges stay free.
for side in [-1,1]:
    for x in range(-960,961,16):
        for y in [side*775,side*805,side*975]:
            xx=x+rng.uniform(-3,3);yy=y+rng.uniform(-3,3)
            if onroad(xx,yy,6) or any(abs(xx-b['center_m'][0])<b['size_m'][0]/2+5 and abs(yy-b['center_m'][1])<b['size_m'][1]/2+5 for b in buildings):continue
            if rng.random()<.73:place(rng.choice(['sapin','arbre_feuillu']),xx,yy,0,scale=rng.uniform(.7,1.4),category='Campagne')
    for y in range(-720,721,14):
        for x in [side*775,side*827,side*965]:
            xx=x+rng.uniform(-3,3);yy=y+rng.uniform(-3,3)
            if onroad(xx,yy,6) or rng.random()>.8:continue
            place(rng.choice(['sapin','arbre_feuillu']),xx,yy,0,scale=rng.uniform(.75,1.45),category='Campagne')
# Add selected props directly within existing Docks courtyards, not on v0.1 roads / buildings.
for n,x,y,rot in [('abribus',-23,12,180),('rack_velo',22,12,0),('borne_incendie',80,12,0),('bac_fleuri',-73,12,0),('poubelle',-31,12,0),('benne',76,-56,90),('palette',70,-52,0),('conteneur',45,-50,0),('table_cafe',17,12,0)]:place(n,x,y,.16,rot,category='Docks')
# Materialize the 25 mesh sectors and export. World origin retained (same axes settings as QuarterPilot).
def export_fbx(path,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.hide_viewport=False;o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',object_types={'MESH','OTHER'},add_leaf_bones=False,bake_anim=False,path_mode='AUTO')
for s in sorted(visible):
    v=visible[s].mesh(s+'_visual',materials); export_fbx(OUT/'models'/f'{s}_visual.fbx',[v]+labels[s])
    if s in collision:
        c=collision[s].mesh(s+'_collision');c.hide_render=True;export_fbx(OUT/'models'/f'{s}_collision.fbx',[c]);c.hide_viewport=True
# Export individual reusable props at local origin, not additionally rendered in city.
for name,(batch,cat,col,dim) in props.items():
    obj=batch.mesh('prop_'+name,materials);export_fbx(OUT/'props'/f'{name}.fbx',[obj]);bpy.data.objects.remove(obj,do_unlink=True)
    if col=='box' and dim:
        proxy=Batch();proxy.box(0,0,dim[2]/2,*dim,'concrete');obj=proxy.mesh('prop_'+name+'_collision');export_fbx(OUT/'props'/f'{name}_collision.fbx',[obj]);bpy.data.objects.remove(obj,do_unlink=True)
# Light and actual visualizations (external profiles to S&box, not fake concepts).
world=bpy.data.worlds.new('Agartha_daylight');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.51,.65,.84,1);world.node_tree.nodes['Background'].inputs[1].default_value=.55
bpy.ops.object.light_add(type='SUN',location=(0,0,200));sun=bpy.context.object;sun.rotation_euler=(math.radians(31),math.radians(-38),math.radians(-26));sun.data.energy=3.2;sun.data.angle=.13
def camera(n,loc,tgt,lens=45,ortho=None):
    d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=5000
    if ortho:d.type='ORTHO';d.ortho_scale=ortho
    return o
cams={
 'overview':camera('Territory',(1620,-1650,2100),(0,0,0),ortho=2820),
 'downtown':camera('Centre',(115,-165,120),(0,160,1),ortho=420),
 'services':camera('Services',(160,120,105),(205,212,1),ortho=255),
 'street':camera('Street',(155,115,2.0),(190,135,5),36),
 'logistics':camera('Logistique',(-360,-280,75),(-420,-396,0),ortho=250)
}
scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=False;scene.render.resolution_x=1200;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=86;scene.view_settings.view_transform='AgX';scene.camera=cams['overview']
# Pack images; .blend stores full city, source of all visual previews.
bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'city.blend'))
old=json.loads((PILOT/'manifest.json').read_text())
manifest={'name':cfg['name'],'version':cfg['version'],'extent_m':[2000,2000],'territory_m2':4_000_000,'pilot_preserved':True,'pilot_buildings':len(old['buildings']),'new_buildings':len(buildings),'all_buildings':len(buildings)+len(old['buildings']),'new_sectors':sorted(visible),'pilot_sectors':old['static_sectors'],'new_road_centerline_m':sum(b-a for _,a,b,_,_ in H+V),'junctions':len(junctions),'prop_types':len(props),'prop_instances':len(placed),'prop_counts':dict(Counter(p['prop'] for p in placed)),'parking_marked':parking_stalls+old['parking_stalls'],'building_district_counts':dict(districts),'static_new_visual_triangles':sum(m.triangles for m in visible.values()),'static_new_collision_triangles':sum(m.triangles for m in collision.values()),'sbox_validated':False,'spawn_m':cfg['spawn_m']}
(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
(OUT/'buildings.json').write_text(json.dumps(buildings,ensure_ascii=False,indent=2))
(OUT/'parcels.json').write_text(json.dumps(plots,ensure_ascii=False,indent=2))
(OUT/'props_metadata'/'catalogue.json').write_text(json.dumps({n:{'category':c,'collision':co,'collision_dimensions_m':d,'visual_triangles':b.triangles,'file':f'props/{n}.fbx'} for n,(b,c,co,d) in props.items()},indent=2))
with (OUT/'props_metadata'/'placements.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=placed[0].keys());writer.writeheader();writer.writerows(placed)
print('CITY_MANIFEST',json.dumps(manifest,ensure_ascii=False))
if '--render' in sys.argv:
    for n,cam in cams.items():
        scene.camera=cam;scene.render.filepath=str(OUT/(n+'.jpg'));bpy.ops.render.render(write_still=True)
