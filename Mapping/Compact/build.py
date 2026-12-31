"""Generate organic Agartha Estuaire from plan_city.py's true polygon meshes.
Blender 4.3+, reuses only our own original v0.1 materials and v0.2 prop catalogue.
"""
import bpy,json,math,sys,random,shutil,csv,gc
from pathlib import Path
from collections import defaultdict,Counter
from mathutils import Vector
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'generated';PILOT=ROOT.parent/'QuarterPilot'/'generated'
sys.path.insert(0,str(ROOT.parent/'CityPrototype'))
from geometry import Batch
from props import catalogue
plan=json.loads((OUT/'plan.json').read_text());rng=random.Random(137)
exec(compile((ROOT/'rangees.py').read_text(),'rangees.py','exec'))
exec(compile((ROOT/'coherence.py').read_text(),'coherence.py','exec'))
RACCORDS=raccords()
bpy.ops.wm.open_mainfile(filepath=str(PILOT/'quarter.blend'))
scene=bpy.context.scene
for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
materials={m.name:m for m in bpy.data.materials}
def material(n,c,r=.75,m=0,tex=None,k=.22):
    if n in materials:return
    a=bpy.data.materials.new(n);a.use_nodes=True;a.diffuse_color=(*c,1);p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=m
    if tex:
        # Tint the inherited original procedural image maps, without claiming photoscans.
        src=materials.get(tex)
        if src:
            for node in src.node_tree.nodes:
                if node.type!='TEX_IMAGE':continue
                suffix=node.image.name.lower();dst=a.node_tree.nodes.new('ShaderNodeTexImage');dst.image=node.image
                if '_color' in suffix:
                    mix=a.node_tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=k;mix.inputs[2].default_value=(*c,1);a.node_tree.links.new(dst.outputs['Color'],mix.inputs[1]);a.node_tree.links.new(mix.outputs[0],p.inputs['Base Color'])
                elif '_normal' in suffix:
                    nd=a.node_tree.nodes.new('ShaderNodeNormalMap');nd.inputs['Strength'].default_value=.35;a.node_tree.links.new(dst.outputs['Color'],nd.inputs['Color']);a.node_tree.links.new(nd.outputs[0],p.inputs['Normal'])
    materials[n]=a
for n,c,r,m,t in [
 ('green',(.13,.25,.12),.86,0,None),('white',(.9,.91,.87),.6,0,None),('paint_yellow',(.8,.57,.09),.65,0,None),
 ('cream',(.93,.79,.60),.83,0,'plaster'),('stone',(.96,.88,.72),.82,0,'plaster'),('ochre',(.77,.54,.32),.78,0,'plaster'),('grey',(.39,.42,.43),.8,0,'concrete'),
 ('slate',(.13,.17,.22),.72,0,'roof'),('terracotta',(.48,.16,.08),.8,0,'roof'),('metal_skin',(.33,.37,.38),.53,.4,None),
 ('grass',(.19,.28,.13),.94,0,'soil'),('field',(.28,.29,.12),.91,0,'soil'),('water',(.055,.20,.25),.19,.12,None),
 ('metal_rail',(.16,.18,.19),.38,.75,None),('glass_tint',(.12,.25,.30),.22,.25,None),('facade_green',(.20,.29,.19),.65,0,None),
 ('red_boat',(.43,.11,.08),.5,.1,None),('sand',(.56,.49,.35),.9,0,None),('lamp',(.82,.73,.49),.3,0,None)
]:material(n,c,r,m,t)
# v0.5: strongly tinted facade renders, interior finishes and civic colours.
for n,c,r,m,t in [
 ('rose',(.86,.60,.54),.82,0,'plaster'),('sage',(.60,.69,.53),.82,0,'plaster'),('bluegrey',(.53,.61,.68),.8,0,'plaster'),
 ('whitewash',(.97,.96,.92),.82,0,'plaster'),('sun_yellow',(.94,.77,.40),.82,0,'plaster'),('ochre_wall',(.80,.55,.30),.82,0,'plaster'),
 ('brick_dark',(.42,.22,.17),.8,0,'brick'),
 ('int_white',(.95,.94,.90),.88,0,'plaster'),('int_beige',(.87,.78,.63),.88,0,'plaster'),('int_blue',(.68,.77,.84),.88,0,'plaster'),
 ('int_green',(.72,.81,.68),.88,0,'plaster'),('int_rose',(.90,.76,.72),.88,0,'plaster'),
 ('floor_tile',(.86,.84,.80),.45,0,'paving'),('floor_dark',(.36,.34,.32),.6,0,'concrete'),('parquet',(.62,.42,.25),.55,0,'wood'),
]:material(n,c,r,m,t,.85)
for n,c,r,m in [('police_blue',(.04,.10,.33),.45,0),('fire_red',(.60,.04,.03),.42,0),('sign_green',(.03,.45,.18),.45,0),
 ('flag_blue',(.0,.13,.52),.7,0),('flag_red',(.78,.04,.09),.7,0),('canopy_white',(.90,.91,.93),.4,.1),('shutter_blue',(.17,.32,.52),.6,0),
 ('shutter_red',(.47,.12,.09),.6,0),('awning_blue',(.14,.30,.55),.7,0),('awning_orange',(.85,.42,.10),.7,0),('clock_face',(.95,.94,.88),.5,0),
 ('door_steel',(.42,.45,.47),.45,.6),('win_dark',(.07,.09,.11),.06,.35),('neon_cross',(.05,.8,.25),.3,0)]:material(n,c,r,m)
# Distinct water shading: procedural micro-wave normal; simple opaque visual river, no gameplay water.
wa=materials['water'];node=wa.node_tree.nodes;links=wa.node_tree.links;p=node.get('Principled BSDF')
noise=node.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=8;noise.inputs['Detail'].default_value=3
bump=node.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.12
links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],p.inputs['Normal'])
materials['eau_fleuve']=wa.copy();materials['eau_fleuve'].name='eau_fleuve'  # fleuve et canaux : surface animée par le moteur (WaterBody), absente des FBX
for m in materials.values():
    if not m.use_nodes:continue
    for node in list(m.node_tree.nodes):
        if node.type!='TEX_IMAGE':continue
        path=OUT/'materials'/Path(node.image.filepath).name
        if path.exists():
            node.image=bpy.data.images.load(str(path),check_existing=False) 
            if '_color' not in path.name:node.image.colorspace_settings.name='Non-Color'
(OUT/'models').mkdir(exist_ok=True);(OUT/'props').mkdir(exist_ok=True)
props=catalogue()
visual=defaultdict(Batch);collision=defaultdict(Batch);labels=defaultdict(list);placed=[];entries=[];counts=Counter();cat_windows=[];marches=[];shop_windows=[];kit_items=[];val_bld=[]
def tile(x,y):return f'R{int((x+1500)//500)}{int((y+1250)//500)}'
# Relief de la ville (20/12, demande de Melvin : « c'est super flat ») : les quais restent au niveau du
# fleuve, puis le coteau nord monte doucement vers les faubourgs (~13 m) avec la butte du Château dans le
# vieux centre ; la rive sud remonte vers le bourg (~8 m) et le tertre de l'église. Pentes de rue < 10 %.
import numpy as _tnp_, shapely as _shp_
from shapely.geometry import Polygon as _TRP
def _tsm(t):
    t=_tnp_.clip(t,0,1);return t*t*(3-2*t)
def _nm_(x):return (65+77*_tnp_.sin((x/.48+140)/470)+17*_tnp_.sin(x/.48/190))*.48
def _sm_(x):return (-305+49*_tnp_.sin((x/.48-90)/430)+18*_tnp_.sin(x/.48/250))*.48
_TW=_shp_.union_all([_TRP(t) for s_ in plan['surfaces'].values() for t in s_.get('water',[]) if len(t)>=3 and _TRP(t).area>1e-6])
_TG=4.0;_TX0,_TY0=-560.0,-520.0;_TNX,_TNY=281,266
_gx,_gy=_tnp_.meshgrid(_TX0+_tnp_.arange(_TNX)*_TG,_TY0+_tnp_.arange(_TNY)*_TG)
_dw=_shp_.distance(_shp_.points(_gx.ravel(),_gy.ravel()),_TW).reshape(_gx.shape)
_inw=_shp_.contains_xy(_TW,_gx.ravel(),_gy.ravel()).reshape(_gx.shape)
_dw[_inw]=0
_north=_gy>(_nm_(_gx)+_sm_(_gx))/2+40
_sN=_gy-_nm_(_gx);_sS=_sm_(_gx)-_gy
_rel=_tnp_.where(_north,12.0*_tsm((_sN-20)/360)+1.2*_tnp_.sin(_gx/95)*_tsm((_sN-60)/120),
                 8.0*_tsm((_sS-20)/260)+.8*_tnp_.sin(_gx/80+1)*_tsm((_sS-60)/120))
_rel+=_tnp_.where(_north,5.0*_tnp_.exp(-((_gx+215)**2+(_gy-185)**2)/(2*85**2)),4.0*_tnp_.exp(-((_gx+70)**2+(_gy+322)**2)/(2*58**2)))
_rel*=_tsm((_dw-10)/240)          # quais, berges et île restent au niveau de l'eau
_rel=_tnp_.maximum(_rel,0)
_TREL=_rel
_TERR={'Commissariat de police': 10, 'Gare d’Estuaire': 10, 'Marché des Verriers': 10, 'Hôpital du Levant': 10, 'Boulangerie des Halles': 10}
# Terrasses sous les bâtiments phares : le terrain rejoint la hauteur du trottoir devant l'entrée, puis se
# raccorde au relief sur 14 m. Sans cela le rez-de-chaussée se perche sur un soubassement de 2 m.
for _b in [q for q in plan['buildings'] if q['name'] in _TERR]:
    _bx,_by=_b['center'];_ca,_sa=math.cos(_b['angle']),math.sin(_b['angle'])
    _u=(_gx-_bx)*_ca+(_gy-_by)*_sa;_v=-(_gx-_bx)*_sa+(_gy-_by)*_ca
    _i=int(_tnp_.argmin(_u**2+(_v+_b['d']/2+2)**2));_hz=float(_TREL.ravel()[_i])
    _dd=_tnp_.hypot(_tnp_.maximum(abs(_u)-_b['w']/2-3,0),_tnp_.maximum(abs(_v)-_b['d']/2-3,0))
    _TREL=_TREL+(_hz-_TREL)*(1-_tsm(_dd/_TERR[_b['name']]))
def T_rel(x,y):
    fx=(x-_TX0)/_TG;fy=(y-_TY0)/_TG
    if not (0<=fx<_TNX-1 and 0<=fy<_TNY-1):return 0.0
    i=int(fy);j=int(fx);u=fx-j;v=fy-i;R=_TREL
    return float(R[i,j]*(1-u)*(1-v)+R[i,j+1]*u*(1-v)+R[i+1,j]*(1-u)*v+R[i+1,j+1]*u*v)
def H(x,y):
    r=max(abs(x)*.86,abs(y))
    return max(0,(r-770)/420)**2 * (14+5*math.sin(x/260)*math.cos(y/180)) + T_rel(x,y)
def tri(b,points,material,scale=3):
    i=len(b.v);b.v.extend(points)
    # horizontal triangles keep the XY mapping; vertical ones (gables, walls) use the planar projection
    a,c,d=points[0],points[1],points[2];nz=abs((c[0]-a[0])*(d[1]-a[1])-(c[1]-a[1])*(d[0]-a[0]))
    tot=nz+abs((c[1]-a[1])*(d[2]-a[2])-(c[2]-a[2])*(d[1]-a[1]))+abs((c[2]-a[2])*(d[0]-a[0])-(c[0]-a[0])*(d[2]-a[2]))
    b.face([i,i+1,i+2],material,[(p[0]/scale,p[1]/scale) for p in points] if nz>=.5*tot else None,scale)
def polygon_strip(b,p1,p2,za,zb,low,mat):
    a=len(b.v);b.v.extend([(p1[0],p1[1],za),(p2[0],p2[1],zb),(p2[0],p2[1],low),(p1[0],p1[1],low)])
    # world-scale UVs (3 m per texture tile) so the quay stone is never stretched
    L=math.dist(p1,p2)/3;uv=[(0,(za-low)/3),(L,(zb-low)/3),(L,0),(0,0)]
    b.face([a,a+1,a+2,a+3],mat,uv)
    # back-facing bank remains solid/rendered from either side
    b.face([a+3,a+2,a+1,a],mat,uv[::-1])
layers={'land':('grass',-.045,True,2.5),'water':('eau_fleuve',-1.0,False,18),'road':('asphalt',.065,True,4.04),'bridge':('asphalt',.065,True,4.04),'walk':('paving',.17,True,1.85),'park':('grass',.015,True,2.0),'plaza':('plaza_stone',.038,True,4.0),'yard':('concrete',.04,True,2.0),'parking':('asphalt',.04,True,4.04),'promenade':('promenade_stone',.025,True,2.0),'venelle':('promenade_stone',.165,True,2.0)}
for _n,_c in (('dev_vert',(.030,.085,.055)),('dev_bleu',(.030,.062,.115)),('dev_bordeaux',(.13,.018,.022)),('dev_noir',(.020,.021,.023)),('dev_gris',(.17,.18,.175)),('dev_creme',(.62,.56,.44)),('dev_bois',(.17,.085,.04)),('enseigne_claire',(.80,.72,.52)),('toile_ecrue',(.72,.66,.54)),('toile_verte',(.035,.14,.075)),('toile_bordeaux',(.30,.03,.035))):material(_n,_c,.45 if _n.startswith('dev') else .85,0)
material('bandeau',(.83,.79,.70),.85,0);material('bordure',(.60,.60,.60),.8,0,'concrete');material('enrobe_frais',(.10,.10,.105),.9,0,'concrete');material('souche',(.80,.74,.64),.9,0,'plaster')
for _n in ('cream','white','grey','ochre','rose','sage','bluegrey','terra','brick','sandstone','stucco'):material('mur_'+_n,(.8,.78,.72),.85,0)
material('patine',(.3,.28,.24),.95,0);material('joint',(.10,.10,.095),.9,0);material('sol',(.27,.27,.26),.86,0);material('flaque',(.06,.065,.07),.03,0);material('lum_nuit',(1,.75,.45),.9,0);material('leaf_light_herbe',(.13,.20,.055),.9,0)
material('plaza_stone',(.80,.78,.74),.85,0,'paving');material('promenade_stone',(.78,.74,.68),.85,0,'paving')
# Trémies des passages souterrains : le sol est percé au-dessus des escaliers (voir underpass.py).
from shapely.geometry import Polygon as _HP,box as _HB
from shapely.ops import triangulate as _HT
# Plan compact (v2) : passages souterrains et voie ferrée à replacer dans le nouveau plan.
UNDERPASS=[]
HOLES=[]
def _cut(t):
    P=_HP(t)
    if not any(P.intersects(h) for h in HOLES):return [t]
    D=P
    for h in HOLES:D=D.difference(h)
    out=[]
    for g in getattr(D,'geoms',[D]):
        if g.is_empty or g.area<1e-4:continue
        for tt in _HT(g):
            if g.contains(tt.centroid):
                c=list(tt.exterior.coords)[:3]
                if _HP(c).exterior.is_ccw!=_HP(t).exterior.is_ccw:c=c[::-1]
                out.append(c)
    return out
for s,ls in sols_fins.items():
    for k,tris in ls.items():
        mat,z,col,uv=layers[k]
        for t0 in tris:
          for t in _cut(t0):
            pts=[(x,y,z if k=='water' else H(x,y)+z) for x,y in t];tri(visual[s],pts,mat,uv)
            if col:tri(collision[s],pts,mat,uv)
# Bordures : chaque surface surélevée reçoit un flanc vertical, sinon on voit le ciel entre deux niveaux.
from shapely.geometry import Polygon as _SP
from shapely.ops import unary_union as _SU
_skirts=0
for _k,_km in (('walk','bordure'),('road','asphalt'),('plaza','plaza_stone'),('promenade','promenade_stone'),('venelle','promenade_stone'),('park','grass'),('yard','concrete'),('parking','asphalt')):
    _z=layers[_k][1]
    _u=_SU([_SP(t).buffer(.01) for ls_ in plan['surfaces'].values() for t in ls_.get(_k,[]) if _SP(t).area>1e-6])
    for _g in getattr(_u,'geoms',[_u]):
        for _ring in [_g.exterior,*_g.interiors]:
            _c=list(_ring.coords)
            for _a,_b in zip(_c,_c[1:]):
                if math.dist(_a,_b)<.05:continue
                _za,_zb=H(*_a)+_z,H(*_b)+_z
                polygon_strip(visual[tile((_a[0]+_b[0])/2,(_a[1]+_b[1])/2)],_a,_b,_za,_zb,min(_za,_zb)-.6,_km);_skirts+=1
print('SKIRTS',_skirts,flush=True)
# Lit du fleuve : fond solide sous toute l'eau, pour nager au lieu de tomber dans le vide.
material('riverbed',(.16,.15,.11),.95,0,'soil')
water_cells=[]
for s_,ls in plan['surfaces'].items():
    for t in ls.get('water',[]):
        pts=[(x,y,-3.15) for x,y in t];tri(visual[s_],pts,'riverbed',4);tri(collision[s_],pts,'riverbed',4)
# Berges et quais : voir shores.py (exécuté après dress()).
def box(x,y,z,w,d,h,mat,angle=0,col=False):
    s=tile(x,y);t=Batch();t.box(0,0,0,w,d,h,mat);visual[s].add(t,x,y,z,angle)
    if col:collision[s].add(t,x,y,z,angle)
def prop(n,x,y,z,angle=0,scale=1,group=''):
    batch,cat,co,dim=props[n];s=tile(x,y);visual[s].add(batch,x,y,z,angle,scale)
    if co=='box' and dim:
        p=Batch();p.box(0,0,dim[2]/2,*dim,'concrete');collision[s].add(p,x,y,z,angle,scale)
    placed.append((n,x,y,z,angle,scale,group))
def label(name,x,y,z,angle,size=.42,material='paint_white'):
    d=bpy.data.curves.new('sign_'+name,'FONT');d.body=name.upper();d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.01
    o=bpy.data.objects.new('sign_'+name,d);scene.collection.objects.link(o);o.data.materials.append(materials[material]);o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,angle);labels[tile(x,y)].append(o)
# Peinture au sol : bandes de 4 mm posées sur les triangles réels de la chaussée (plus de traits en relief).
from mathutils.bvhtree import BVHTree as _BVH
_rv,_rf=[],[]
for _sn in sols_fins.values():
    for _k in ('road','bridge','parking'):
        for _t in _sn.get(_k,[]):
            _i=len(_rv);_rv+=[(_x,_y,H(_x,_y)+layers[_k][1]) for _x,_y in _t];_rf.append((_i,_i+1,_i+2))
_rb=_BVH.FromPolygons(_rv,_rf)
def zroute(x,y):
    h=_rb.ray_cast(Vector((x,y,300)),Vector((0,0,-1)),600)[0];return h.z if h else H(x,y)+.065
def trait(x,y,length,width,mat,a=0,ep=.006):
    n=max(1,math.ceil(length/.6));m=max(1,math.ceil(width/.8));c,s_=math.cos(a),math.sin(a);b=visual[tile(x,y)]
    P=[[None]*(m+1) for _ in range(n+1)]
    for i in range(n+1):
        for j in range(m+1):
            u=-length/2+length*i/n;v=-width/2+width*j/m;px,py=x+c*u-s_*v,y+s_*u+c*v;P[i][j]=(px,py,zroute(px,py)+ep)
    for i in range(n):
        for j in range(m):
            k=len(b.v);b.v.extend([P[i][j],P[i+1][j],P[i+1][j+1],P[i][j+1]]);b.face([k,k+1,k+2,k+3],mat)
# Continuous local-tangent lane/parking markings, metal tram lines represented as static deco.
from shapely.geometry import LineString as _ML,Point as _MP
_TRAM=[_ML([tuple(q[:2]) for q in r['points']]) for r in plan['routes'] if r['kind']=='tram']
for x,y,a,length,width,m in plan['markings']:
    # the tram corridor gets real double track (street.py); no centre dashes between the tracks
    if m=='metal_dark' or any(t.distance(_MP(x,y))<4.2 for t in _TRAM):continue
    trait(x,y,length,width,m,a)
# Bridge deck fascias, guardrails, bridge piers and overhead truss details on long spans.
from shapely.geometry import Polygon as _Poly,Point as _Pt
from shapely.ops import unary_union as _union
_drive=_union([_Poly(t).buffer(.02) for s_ in plan['surfaces'].values() for k_ in ('road','bridge','walk','plaza','promenade','venelle') for t in s_.get(k_,[]) if _Poly(t).area>1e-6])
def _open_side(x,y,a,w,side):
    # A parapet is only drawn where the bridge edge faces the void: if the ground just outside the
    # deck is still a road, sidewalk or square (junction over the canal), the parapet would cut it.
    nx,ny=-math.sin(a),math.cos(a);c,s2=math.cos(a),math.sin(a)
    for off in (.9,1.8):
        for u in (-2.6,0,2.6):
            if _drive.contains(_Pt(x+nx*side*(w/2+off)+c*u,y+ny*side*(w/2+off)+s2*u)):return False
    return True
for x,y,a,w,pier,name in plan['bridge_runs']:
    z=H(x,y);nx,ny=-math.sin(a),math.cos(a)
    for side in [-1,1]:
        if not _open_side(x,y,a,w,side):continue
        xx=x+nx*side*(w/2-.26);yy=y+ny*side*(w/2-.26)
        box(xx,yy,z-.22,6.1,.42,.58,'stone',a,False)
        box(xx,yy,z+.48,6.13,.13,.86,'metal_rail',a,True)
        box(xx,yy,z+.99,6.18,.18,.11,'metal_rail',a)
        if pier:
            box(xx,yy,-1.62,1.9,1.4,3.8,'stone',a)
            box(xx,yy,z+1.9,.16,.16,2.1,'metal_dark',a)
    if pier:
        box(x,y,-1.75,2.8,w*.67,3.4,'concrete',a)
        box(x,y,-.55,3.8,w+.45,.45,'concrete',a)
# Custom dock crane (simple but visually memorable original silhouette), mooring bollards and river craft.
def custom_props():
    b=Batch()
    for x in [-2.8,2.8]:
        for y in [-2.1,2.1]:
            b.box(x,y,3,.55,.55,6,'metal_dark');b.box(x,y,.18,.94,.94,.36,'concrete')
    b.box(0,0,6.0,6.4,5.3,.65,'metal_dark');b.cylinder(0,0,7.2,1.05,2,'metal_dark',12);b.box(0,0,10.5,1.2,1.2,6,'metal_dark')
    b.box(4.5,0,13.2,15,.53,.6,'paint_yellow');b.box(-3.3,0,12.7,2.1,1.5,1.4,'metal_dark')
    b.box(9.8,0,9.3,.045,.045,7.5,'metal_dark');b.box(9.8,0,5.55,.65,.6,.23,'metal_dark');b.box(1.2,.10,8.0,1.4,1.3,1.5,'glass_light')
    props['grue_portique']=(b,'port','box',(5.8,4.6,6))
    b=Batch();b.cylinder(0,0,.36,.19,.72,'metal_dark');b.cylinder(0,0,.72,.28,.16,'metal_dark');b.cylinder(0,0,.04,.32,.08,'concrete')
    props['bitte_amarrage']=(b,'port','box',(.64,.64,.8))
    # Generic low-poly small river shuttle, not a replica of Nantes' fleet.
    b=Batch();a=len(b.v)
    pts=[(-7,-1.8),(5.4,-1.8),(7.7,-.85),(7.7,.85),(5.4,1.8),(-7,1.8),(-8.1,.9),(-8.1,-.9)]
    for z,sc in [(-.45,.82),(.68,1)]:
        b.v.extend([(x*sc,y*sc,z) for x,y in pts])
    for i in range(8):j=(i+1)%8;b.face([a+i,a+j,a+8+j,a+8+i],'red_boat')
    # split deck to quads/fan triangles
    b.v.append((0,0,.68))
    for i in range(8):b.face([a+16,a+8+i,a+8+(i+1)%8],'white')
    b.box(-.7,0,1.6,7.0,3.1,1.75,'white');b.box(-.5,0,2.57,7.5,3.4,.24,'red_boat')
    for yy in [-1.57,1.57]:
        for xx in [-3.1,-1.7,-.3,1.1,2.5]:b.box(xx,yy,1.82,1.10,.08,.8,'glass_tint')
    b.box(3.0,0,1.9,.09,2.55,.8,'glass_tint');b.cylinder(-2,0,3.0,.07,1,'metal_dark')
    props['navette_fluviale_decor']=(b,'port','none',None)
    b=Batch();b.cylinder(0,0,1.76,.062,3.5,'metal_dark',12,.045);b.box(0,0,3.54,.48,.48,.05,'metal_dark');b.box(0,0,3.74,.34,.34,.38,'lamp');b.cylinder(0,0,3.99,.29,.18,'metal_dark',8,.07);b.cylinder(0,0,4.13,.055,.23,'metal_dark')
    props['lanterne_historique']=(b,'historique','box',(.23,.23,3.5))
    b=Batch()
    for x in [-2.6,2.6]:
        b.box(x,0,1.35,.17,.17,2.7,'metal_dark')
    b.box(0,0,2.8,5.8,1.85,.18,'metal_dark');b.box(0,.70,1.4,5.0,.07,2.3,'glass_light');b.box(0,.3,.49,3.3,.5,.13,'wood')
    props['abri_tramway']=(b,'transport','box',(5.4,1.6,2.6))
custom_props()
b=Batch();b.cylinder(0,0,.24,3.8,.48,'stone',32);b.cylinder(0,0,.50,3.4,.07,'water',32);b.cylinder(0,0,.63,.40,1.3,'stone',16);b.cylinder(0,0,1.35,1.05,.20,'stone',20,.85);b.cylinder(0,0,1.56,.36,.25,'stone',12);b.cylinder(0,0,2.1,.14,.95,'stone',12)
props['fontaine_de_la_bourse']=(b,'historique','box',(7.6,7.6,.5))
b=Batch()
for x in [-1.6,1.6]:
    for y in [-1.0,1.0]:b.cylinder(x,y,1.18,.06,2.36,'metal_dark',8)
b.wedge_roof(0,0,2.35,3.6,2.4,.55,'terracotta')
b.box(0,0,.80,3.1,1.5,.14,'wood');b.box(-.8,0,.97,.55,.44,.24,'green');b.box(.8,0,.97,.55,.44,.24,'red')
props['kiosque_marche']=(b,'commerce','box',(3.3,1.7,.85))
# v0.5: vegetation comes from the official s&box catalogue (cloud models), listed in dressing.json.
dressing=[];drng=random.Random(2026)
from shapely.geometry import Polygon as _WP,Point as _WPt
from shapely.ops import unary_union as _wu
_WATER=_wu([_WP(t).buffer(.02) for s_ in plan['surfaces'].values() for t in s_.get('water',[]) if _WP(t).area>1e-6])
def dress(kind,x,y,z,yaw=None,scale=1.0,solid=False,h=0,arm=False,long=False,street=False,w=0,dp=0):
    # nothing planted in or overhanging the river and canals (street furniture may stand on quays)
    if not street and _WATER.distance(_WPt(x,y))<(CROWN.get(kind,1.2)*scale+.8 if 'CROWN' in globals() else 1.5):return
    dressing.append({'kind':kind,'x':round(x,3),'y':round(y,3),'z':round(z,3),'yaw':round(drng.uniform(0,360) if yaw is None else yaw,1),'scale':round(scale,3),'solid':solid,'h':h,'arm':arm,'long':long,'w':w,'dp':dp})
exec(compile((ROOT/'shores.py').read_text(),'shores.py','exec'))
# Trees only where a real town would plant them: crown clear of facades and roads, spaced out,
# big oaks in parks, small ones along streets and quays.
from shapely.geometry import Polygon as _TP,Point as _TPt
from shapely.ops import unary_union as _tu
from shapely.strtree import STRtree as _Tree
from shapely.ops import nearest_points as _tnp
def _fp(bb):
    cx,cy=bb['center'];a=bb['angle'];hw,hd=bb['w']/2,bb['d']/2
    return _TP([(cx+math.cos(a)*u-math.sin(a)*v,cy+math.sin(a)*u+math.cos(a)*v) for u,v in [(-hw,-hd),(hw,-hd),(hw,hd),(-hw,hd)]])
_blds=_tu([_fp(bb) for bb in plan['buildings']])
_roads=_tu([_TP(t).buffer(.02) for s_ in plan['surfaces'].values() for k_ in ('road','bridge','parking') for t in s_.get(k_,[]) if _TP(t).area>1e-6])
_parks=_tu([_TP(t).buffer(.02) for s_ in plan['surfaces'].values() for t in s_.get('park',[]) if _TP(t).area>1e-6])
_waters=_tu([_TP(t).buffer(.02) for s_ in plan['surfaces'].values() for t in s_.get('water',[]) if _TP(t).area>1e-6])
CROWN={'tree_oak_big_a':6.5,'tree_oak_big_b':6.5,'oak_tree_3':5,'tree_oak_medium_a':4.5,'tree_oak_small_a':3,'pine_shrub_tall_a':2.2,'pine_shrub_tall_b':2.2,'beech_shrub_tall_medium':2}
_planted=[]
def plant(kinds,x,y,z,scale):
    pt=_TPt(x,y);inpark=_parks.contains(pt)
    if _roads.contains(pt) or _waters.contains(pt):return False
    for k in kinds if inpark else [k for k in kinds if CROWN[k]<=4.5]:
        r=CROWN[k]*scale
        if pt.distance(_blds)<r+.5 or _waters.distance(pt)<r+.8 or pt.distance(_roads)<min(r*.6,2.2) and not inpark:continue
        if any((x-a)**2+(y-b)**2<(r+rb)**2*.55 for a,b,rb in _planted):continue
        _planted.append((x,y,r));dress(k,x,y,z,None,scale,True);return True
    return False
for p in plan['placements']:
    n=p['name']
    if n=='arbre_feuillu':
        ks=['tree_oak_big_a','tree_oak_big_b','oak_tree_3','tree_oak_medium_a','tree_oak_small_a'];drng.shuffle(ks)
        plant(sorted(ks,key=lambda k:-CROWN[k]) if drng.random()<.6 else ks,p['x'],p['y'],p['z'],drng.uniform(.85,1.05));continue
    if n=='sapin':
        plant(drng.sample(['pine_shrub_tall_a','pine_shrub_tall_b','beech_shrub_tall_medium'],3),p['x'],p['y'],p['z'],drng.uniform(.9,1.1));continue
    if n=='buisson':
        k=drng.choice(['beech_bush_large','beech_bush_medium','beech_bush_small','beech_shrub_wide_medium','pine_bush_regular_a','pine_bush_regular_b'])
        dress(k,p['x'],p['y'],p['z']);
        for _ in range(2):dress(drng.choice(['summer_flowers_01','summer_flowers_02','summer_flowers_03','summer_flowers_04']),p['x']+drng.uniform(-1.6,1.6),p['y']+drng.uniform(-1.6,1.6),p['z'])
        continue
    if n in ('lampadaire','poubelle','banc'):
        # Street furniture from the s&box catalogue, oriented against the nearest carriageway.
        q=_tnp(_roads,_TPt(p['x'],p['y']))[0];toroad=math.degrees(math.atan2(q.y-p['y'],q.x-p['x']))
        if n=='lampadaire':
            hist=p['district']=='Vieux-Bourg'
            dress('street_lamp_short' if hist else 'street_lamp_tall',p['x'],p['y'],p['z'],toroad,1,True,4.6 if hist else 7.5,True,street=True)
        elif n=='poubelle':dress('eurorp_bin',p['x'],p['y'],p['z'],toroad,1,True,1.05,street=True)
        else:dress('old_bench',p['x'],p['y'],p['z'],toroad+90,1,True,.9,long=True,street=True)
        continue
    prop(n,p['x'],p['y'],p['z'],p['angle'],p['scale'],p['district'])
# Grass tufts and wild flowers scattered in parks and lawns (sampled on real park triangles).
for s_,ls in plan['surfaces'].items():
    for t in ls.get('park',[]):
        (x1,y1),(x2,y2),(x3,y3)=t;area=abs((x2-x1)*(y3-y1)-(x3-x1)*(y2-y1))/2
        nn=int(area/70)+(1 if drng.random()<(area/70)%1 else 0)
        for _ in range(nn):
            a,b_=drng.random(),drng.random()
            if a+b_>1:a,b_=1-a,1-b_
            x=x1+a*(x2-x1)+b_*(x3-x1);y=y1+a*(y2-y1)+b_*(y3-y1)
            k=drng.choice(['grass_clump_a','grass_clump_b','grass_clump_c','tallgrass_a','tallgrass_b','tallgrass_c','summer_flowers_01','summer_flowers_03'])
            dress(k,x,y,H(x,y)+.015)
pass  # ancien plan (position caduque) : prop('fontaine_de_la_bourse',-
pass  # ancien plan (position caduque) : for x,y,a in [(-435,419,.15),(
# Actual fixed positions on west island near the point, and water vessels in open Loire.
pass  # ancien plan : conteneurs de l'Esplanade des Forges
pass  # ancien plan (position caduque) : for x,y,a in [(-800,-145,.12),
# Solid roof shapes, optional original pitched/mansard, dormers and spire.
def hip(b,w,d,z,rise,m):
    a=len(b.v);ridge=max(0,(w-d)/2)
    b.v.extend([(-w/2,-d/2,z),(w/2,-d/2,z),(w/2,d/2,z),(-w/2,d/2,z),(-ridge,0,z+rise),(ridge,0,z+rise)])
    for f in [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(0,3,2,1)]:b.face([a+i for i in f],m)
def mansard(b,w,d,z,rise,m):
    a=len(b.v);b.v.extend([(-w/2,-d/2,z),(w/2,-d/2,z),(w/2,d/2,z),(-w/2,d/2,z)])
    b.v.extend([(-w*.39,-d*.33,z+rise*.69),(w*.39,-d*.33,z+rise*.69),(w*.39,d*.33,z+rise*.69),(-w*.39,d*.33,z+rise*.69)])
    for i in range(4):j=(i+1)%4;b.face([a+i,a+j,a+4+j,a+4+i],m)
    # Upper flatter hip is deliberately original, not an exact named monument.
    temp=Batch();hip(temp,w*.78,d*.66,z+rise*.69,rise*.31,m);b.add(temp)
_SOUCHES=[];cheminees=[]
def souche(b,u,v,z,h=1.5,l=1.1):
    # souche de cheminée enduite, couronnement et mitrons en terre cuite
    _SOUCHES.append((id(b),u,v,z+h/2+.35));b.box(u,v,z,.48,l,h,'souche');b.box(u,v,z+h/2+.05,.60,l+.12,.10,'stone')
    k=max(2,int(l/.36))
    for i in range(k):b.cylinder(u,v-l/2+(i+.5)*l/k,z+h/2+.27,.105,.34,'terracotta',8,.085)
def rateau(b,u,v,z):
    # antenne de télévision
    b.cylinder(u,v,z+.9,.018,1.8,'metal_rail',6);b.box(u,v,z+1.7,1.1,.02,.02,'metal_rail')
    for i in range(6):b.box(u-.5+i*.2,v,z+1.7,.012,.55-.04*i,.012,'metal_rail')
def lucarne(b,u,v,z,face,mat,w=1.15,h=1.45,dp=1.7):
    f=face;b.box(u,v-f*dp/2,z+h/2,w,dp,h,'whitewash');y=v+f*.02
    for s_ in (-1,1):b.box(u+s_*(w/2-.09),y,z+h/2,.18,.10,h,'stone')
    b.box(u,y,z+h-.08,w+.12,.14,.18,'stone');b.box(u,y,z+.08,w+.12,.16,.12,'stone');b.box(u,y+f*.0,z+h/2,w-.34,.05,h-.32,'win_dark')
    for s_ in (-1,0,1):b.box(u+s_*(w/2-.21),y+f*.035,z+h/2,.05,.05,h-.32,'paint_white')
    for k in (.36,.62):b.box(u,y+f*.035,z+h*k+.05,w-.34,.045,.035,'paint_white')
    a=len(b.v);y0,y1=(v+f*.16,v-f*dp);b.v.extend([(u-w/2-.12,y0,z+h),(u+w/2+.12,y0,z+h),(u,y0,z+h+.62),(u-w/2-.12,y1,z+h),(u+w/2+.12,y1,z+h),(u,y1,z+h+.62)])
    for t in ((0,3,5,2),(1,2,5,4)):b.face([a+i for i in (t[::-1] if f<0 else t)],mat)
    b.face([a+i for i in ((0,1,2) if f<0 else (2,1,0))],'stone')
def toit_ville(b,w,d,z,mat,brisis,rr,lucs,mur='whitewash'):
    # toit entre pignons (rue mitoyenne) : faîtage parallèle à la rue, débord de 35 cm sur la gouttière seulement
    e=d/2+.32
    prof=[(-e,z),(-e+1.15,z+2.35),(0,z+2.35+max(.8,(e-1.15)*.38)),(e-1.15,z+2.35),(e,z)] if brisis else [(-e,z),(0,z+min(5.2,e*.84)),(e,z)]
    for (y0,z0),(y1,z1) in zip(prof,prof[1:]):
        a=len(b.v);b.v.extend([(-w/2,y0,z0),(w/2,y0,z0),(w/2,y1,z1),(-w/2,y1,z1)]);L=math.hypot(y1-y0,z1-z0);o=0 if y0<0 else 1
        b.face([a,a+1,a+2,a+3],mat,[(0,0),(w/2,0),(w/2,L/2),(0,L/2)] if o==0 else [(0,L/2),(w/2,L/2),(w/2,0),(0,0)])
    for s_ in (-1,1):
        a=len(b.v);b.v.extend([(s_*w/2,y,q) for y,q in prof]);b.face([a+i for i in (range(len(prof)-1,-1,-1) if s_>0 else range(len(prof)))],mur)
    top=max(q for _,q in prof);b.box(0,0,top+.02,w,.26,.10,'metal_skin' if mat!='terracotta' else mat)
    n=lucs
    for f in (-1,1):
        for i in range(n):
            u=-w/2+(i+.5)*w/n;v=f*(e-.55) if brisis else f*(e-1.0);zz=z+.35 if brisis else z+.84*1.0-.35
            lucarne(b,u,v,zz,f,mat)
    s0=rr.choice((-1,1));souche(b,s0*(w/2-.30),-d*.12,top+.15,1.7,1.3)
    if rr.random()<.55:souche(b,-s0*(w/2-.30),d*.16,top-.1,1.7,.9)
    if rr.random()<.4:rateau(b,s0*(w/2-.30),-d*.12,top+1.0)
def transform(x,y,rot,u,v):
    return x+math.cos(rot)*u-math.sin(rot)*v,y+math.sin(rot)*u+math.cos(rot)*v

# Commerces privés : enseigne laissée vierge, aux joueurs de la choisir. Seuls les services publics, la banque et la station gardent leur nom.
PRIVES={'mechanic','pharmacy','bakery','hotel','showroom','supermarket','port','commerce','cafe','office'}
SIGNS={'civic':None,'police':'POLICE','gendarmerie':'GENDARMERIE','fire':'POMPIERS','hospital':'URGENCES','school':'ÉCOLE','post':'BUREAU DE POSTE','mechanic':'GARAGE','pharmacy':'PHARMACIE','bakery':'BOULANGERIE','bank':'BANQUE'}
SHOPS=[('BOULANGERIE','awning_orange'),('PHARMACIE','sign_green'),('TABAC PRESSE','red'),('BOUCHERIE','red_boat'),('COIFFURE','awning_blue'),
 ('ÉPICERIE','facade_green'),('FLEURISTE','sage'),('LIBRAIRIE','shutter_blue'),('RESTAURANT','red_boat'),('BAR','sign_blue'),('OPTIQUE','awning_blue'),
 ('PRESSING','canopy_white'),('PIZZERIA','awning_orange'),('AGENCE IMMOBILIÈRE','police_blue'),('CORDONNERIE','wood'),('SUPÉRETTE','sign_green'),('LAVERIE','awning_blue'),('KEBAB','awning_orange')]
CAFES=[('CAFÉ','red_boat'),('BRASSERIE','facade_green'),('BAR','sign_blue'),('SALON DE THÉ','rose')]
def interior(b,c,bx,rec,index,w,d,gh,doorw,industrial,rr,limit=None):
    """Unfurnished, varied ground-floor shells: finishes and partitions only."""
    use=rec['use']
    wall=rr.choice(['int_white','int_beige','int_blue','int_green','int_rose','int_white'])
    floor='floor_dark' if industrial else ('floor_tile' if use in ('commerce','cafe','hospital','pharmacy','bakery','police','gendarmerie','post','bank','civic','market','supermarket') else rr.choice(['parquet','floor_tile','parquet']))
    if industrial:wall='int_white' if rr.random()<.5 else 'concrete'
    bx(0,0,.01,w-.66,d-.66,.02,floor)
    ih=gh-.28
    # lining on the inside of the shell so rooms do not show the street render
    for side in (-1,1):bx(side*(w/2-.34),0,ih/2,.02,d-.66,ih,wall)
    fen=rec.get('_fen')
    if fen:doublage_rdc(bx,w,d,ih,doorw,fen,wall)
    else:
        bx(0,d/2-.3,ih/2,w-.66,.02,ih,wall)
        for side in (-1,1):
            seg=(w-doorw)/2-.33;bx(side*(doorw/2+seg/2),-d/2+.3,ih/2,seg,.02,ih,wall)
    if industrial:return
    layout=index%5
    if rec.get('_metier'):
        layout=1 if d>7.5 else 0;agencement(b,c,rr,rec['_metier'],w,d,gh,limit if limit is not None else w/2-.32)
        for xx_,aa_ in fen[-1][2]:vitrine(b,rr,rec['_metier'],xx_,aa_,d)
    dw=1.0;t=.14
    def wall_x(v,u0,u1,gap_u):
        # wall along x at local y=v, from u0 to u1, with a doorway centred on gap_u
        for a,b_ in [(u0,gap_u-dw/2),(gap_u+dw/2,u1)]:
            if b_-a>.2:bx((a+b_)/2,v,ih/2,b_-a,t,ih,wall,True)
        bx(gap_u,v,(ih+2.15)/2,dw,t,ih-2.15,wall,True)
    def wall_y(u,v0,v1,gap_v):
        for a,b_ in [(v0,gap_v-dw/2),(gap_v+dw/2,v1)]:
            if b_-a>.2:bx(u,(a+b_)/2,ih/2,t,b_-a,ih,wall,True)
        bx(u,gap_v,(ih+2.15)/2,t,dw,ih-2.15,wall,True)
    u0,u1=-w/2+.32,w/2-.32;v0,v1=-d/2+.32,d/2-.32
    if limit is not None:
        u1=limit-.3
        if layout in (2,4) or u1-u0<4:layout=1 if u1-u0>=4 else 0
    if layout==0:pass  # open plan
    elif layout==1:wall_x(d*.18,u0,u1,rr.uniform(u0+1,u1-1))  # back room
    elif layout==2:
        wall_x(d*.05,u0,u1,0);wall_y(0,d*.05,v1,d*.28)  # two back rooms
    elif layout==3:
        cu=-w*.22 if limit is not None else rr.choice([-1,1])*w*.22;wall_y(cu,v0+2.2,v1,v0+3.4)  # side office
    else:
        wall_x(d*.22,u0,u1,w*.3);wall_y(-w*.18,d*.22,v1,d*.34);wall_y(w*.12,d*.22,v1,d*.34)  # back corridor rooms
def sign(rec,text,u,v,z,size,mat='paint_white'):
    x,y=rec['center'];xx,yy=transform(x,y,rec['angle'],u,v);label(text,xx,yy,z+rec.get('_z',0),rec['angle'],size,mat)
def flag(bx,u,v,z0):
    bx(u,v,z0+3.5,.08,.08,7.0,'metal_rail')
    for k,m in enumerate(['flag_blue','canopy_white','flag_red']):bx(u+.35+k*.5,v,z0+6.4,.5,.03,1.0,m)
def extras(b,c,bx,rec,index,w,d,ht,gh,doorw,doorh,base,special,rr):
    use=rec['use'];front=-d/2
    if rec['name'] in LM_HANDLED:pass
    elif use=='civic' and rec['name']=='Mairie':
        # Belfry with clock faces, tricolour flags and a wide stair: reads as a town hall from the square.
        bx(0,0,ht+2.6,5.2,5.2,5.2,'stone',True);bx(0,0,ht+5.35,5.6,5.6,.3,'stone')
        rb=Batch();hip(rb,5.6,5.6,ht+5.5,3.2,'slate');b.add(rb);b.cylinder(0,0,ht+9.4,.06,1.6,'metal_dark')
        for k in range(4):
            a=k*math.pi/2;cx,cy=math.cos(a)*2.63,math.sin(a)*2.63
            t=Batch();t.cylinder(0,0,0,1.05,.08,'clock_face',20);t.box(0,.05,.25,.08,.03,.7,'metal_dark');t.box(.2,.05,0,.45,.03,.07,'metal_dark')
            q=Batch()
            for vx,vy,vz in t.v:q.v.append((vx,vz,vy))
            q.f=t.f;q.mat=t.mat;q.uv=t.uv
            b.add(q,cx,cy,ht+3.0,a-math.pi/2)
        for side in (-1,1):flag(bx,side*(doorw/2+2.2),front-2.2,0)
        for k in range(3):bx(0,front-.9-k*.4,-.02-k*.0,doorw+4-k*.6,.4+k*.0,.18*(3-k),'stone',True)
        sign(rec,'MAIRIE',0,front-1.05,ht-1.2,1.1,'metal_dark')
        sign(rec,'LIBERTÉ ÉGALITÉ FRATERNITÉ',0,front-.35,doorh+1.05,.32,'metal_dark')
    elif use in ('police','gendarmerie'):
        col='police_blue'
        bx(0,front-.06,gh+.25,w+.06,.12,.55,col)
        bx(w*.3,d*.2,ht+4,.25,.25,8,'metal_rail');bx(w*.3,d*.2,ht+7.5,1.2,.05,.05,'metal_rail')
        flag(bx,-w/2-1.5,front-1.5,0)
        sign(rec,'COMMISSARIAT' if use=='police' else 'BRIGADE TERRITORIALE',-w*.28,front-.16,gh+.25,.40)
    elif use=='fire':
        sign(rec,'SAPEURS-POMPIERS',0,front-.3,ht-.9,.8)
    elif use=='hospital':
        bx(0,front-2.6,3.1,doorw+5,5.2,.25,'canopy_white');[bx(k*(doorw/2+2.2),front-5,1.55,.3,.3,3.1,'metal_dark') for k in (-1,1)]
        bx(0,front-.08,ht-1.8,1.6,.08,.5,'flag_red');bx(0,front-.08,ht-1.8,.5,.08,1.6,'flag_red')
        sign(rec,'URGENCES',0,front-5.15,3.0,.55,'flag_red')
    elif use=='school':
        sign(rec,'ÉCOLE PRIMAIRE',0,front-.2,ht-1,.9)
        sign(rec,'LIBERTÉ ÉGALITÉ FRATERNITÉ',0,front-.2,doorh+.6,.3,'metal_dark')
        flag(bx,w/2+1,front-1,0)
    elif use=='post':
        bx(0,front-.08,doorh+.75,w*.7,.1,.7,'paint_yellow');sign(rec,'BUREAU DE POSTE',0,front-.2,doorh+.75,.42,'sign_blue')
    elif use in ('garage','mechanic'):
        bx(0,front-.06,ht-.6,w*.8,.1,.9,'awning_blue');sign(rec,'GARAGE - MÉCANIQUE' if use=='mechanic' else 'GARAGE',0,front-.2,ht-.6,.6)
        for k in (-1,1):bx(k*(w/2-2.6),front-.04,doorh+.9,3.8,.12,1.0,'door_steel')
    elif use in ('pharmacy',):
        bx(0,front-.9,doorh+.9,.15,.9,.9,'neon_cross');bx(0,front-.9,doorh+.9,.15,.3,.3,'neon_cross')
    if use in ('commerce','cafe','pharmacy','bakery') and not special or use in ('pharmacy','bakery'):
        name,colr=(SHOPS[index%len(SHOPS)] if use=='commerce' else CAFES[index%len(CAFES)] if use=='cafe' else ('PHARMACIE','sign_green') if use=='pharmacy' else ('BOULANGERIE','awning_orange'))
        if not special:
            # devanture en applique : soubassement à panneaux, pilastres, bandeau et corniche en bois peint
            dv=('dev_vert','dev_bleu','dev_bordeaux','dev_noir','dev_gris','dev_creme','dev_bois')[(index*5+index//7)%7];divide=max(2,int(w/3.3));winw=min(w/divide*.86,2.5)
            _vit=fenetres_rdc(rec,w,d,doorw,True,False)[-1][2]
            for xx,winw in _vit:
                bx(xx,front-.17,.40,winw+.06,.10,.62,dv);bx(xx,front-.17,.74,winw+.14,.17,.06,dv)
                for k in range(max(1,round(winw/.9))):q=max(1,round(winw/.9));bx(xx-winw/2+(k+.5)*winw/q,front-.23,.40,winw/q-.16,.03,.40,dv)
                for k in (-1,1):bx(xx+k*(winw/2+.10),front-.16,1.45,.18,.16,2.82,dv);bx(xx+k*(winw/2+.10),front-.17,.12,.22,.20,.24,dv);bx(xx+k*(winw/2+.10),front-.17,2.80,.22,.20,.10,dv)
                bx(xx,front-.17,2.33,winw,.06,.05,dv);bx(xx,front-.17,2.80,winw,.08,.09,dv)
            _ed=[]
            for xx,winw in _vit:_ed+=[(xx-winw/2-.19,xx+winw/2+.19)]
            _z=[(-w/2+.10,None)]+sorted(_ed)+[(None,w/2-.10)]
            for (p0,p1),(q0,q1) in zip(_z,_z[1:]):       # trumeaux lambrissés entre vitrines et porte
                u0,u1=(p1 if p1 is not None else p0),(q0 if q0 is not None else q1)
                for a0,a1 in (((u0,-doorw/2-.05),(doorw/2+.05,u1)) if u0<0<u1 else ((u0,u1),)):
                    if a1-a0>.06:
                        bx((a0+a1)/2,front-.09,1.45,a1-a0,.12,2.82,dv)
                        if a1-a0>.40:bx((a0+a1)/2,front-.16,1.75,a1-a0-.22,.03,1.7,dv);bx((a0+a1)/2,front-.16,.42,a1-a0-.22,.03,.5,dv)
            for k in (-1,1):bx(k*(doorw/2+.14),front-.15,1.45,.18,.16,2.82,dv)
            bx(0,front-.10,2.50,doorw,.05,.62,'win_dark')
            bx(0,front-.15,3.09,w-.35,.16,.46,dv);bx(0,front-.24,3.09,w-.75,.02,.34,dv);bx(0,front-.20,3.36,w-.22,.36,.07,dv);bx(0,front-.17,3.30,w-.28,.26,.06,dv)
            return
        bx(0,front-.08,doorh+.62,min(w-1.4,9),.12,.62,colr)
def fuel_station(rec,index):
    """Shop at the back, open canopy with two pump islands at the front, price totem by the road."""
    x,y=rec['center'];rot=rec['angle'];w,d=rec['w'],rec['d'];s=tile(x,y)
    corners=[H(*transform(x,y,rot,u,v)) for u in [-w/2,w/2] for v in [-d/2,d/2]];base=max(corners)+.12
    b=Batch();c=Batch()
    def bx(u,v,z,ww,dd,hh,m,coll=False):
        b.box(u,v,z,ww,dd,hh,m)
        if coll:c.box(u,v,z,ww,dd,hh,m)
    bx(0,0,(min(corners)-.2-base)/2,w,d,base-min(corners)+.2,'concrete',True)
    bx(0,0,.02,w,d,.04,'floor_dark')
    # canopy
    cz=5.2
    for u in (-w*.28,w*.28):
        for v in (-d*.3,-d*.02):bx(u,v,cz/2,.45,.45,cz,'canopy_white',True)
    bx(0,-d*.16,cz+.3,w*.82,d*.56,.6,'canopy_white');bx(0,-d*.16-d*.28-.02,cz+.3,w*.82,.06,.5,'flag_red')
    for u in (-w*.28,w*.28):
        bx(u,-d*.16,.12,1.4,6.0,.24,'concrete',True)
        for v in (-d*.16-1.6,-d*.16+1.6):
            bx(u,v,.95,.7,.5,1.6,'canopy_white',True);bx(u,v,1.3,.72,.52,.4,'flag_red');bx(u,v-.26,1.25,.4,.02,.3,'glass_tint')
    # shop
    sw,sd=w*.55,d*.28;sv=d/2-sd/2-.3;sh=3.6;dw=1.8
    for side in (-1,1):bx(side*(sw/2-.15),sv,sh/2,.3,sd,sh,'whitewash',True)
    bx(0,sv+sd/2-.15,sh/2,sw,.3,sh,'whitewash',True)
    seg=(sw-dw)/2;[bx(k*(dw/2+seg/2),sv-sd/2+.15,sh/2,seg,.3,sh,'whitewash',True) for k in (-1,1)]
    bx(0,sv-sd/2+.15,(sh+2.4)/2,dw,.3,sh-2.4,'whitewash',True)
    for k in (-1,1):bx(k*(dw/2+seg/2),sv-sd/2,1.5,seg-.6,.08,1.8,'glass_tint')
    bx(0,sv,sh+.12,sw+.3,sd+.3,.24,'roof');bx(0,sv,.02,sw-.6,sd-.6,.03,'floor_tile')
    for side in (-1,1):bx(side*(sw/2-.32),sv,(sh-.3)/2,.02,sd-.6,sh-.3,'int_white')
    bx(0,sv-sd/2-.05,sh-.45,sw,.12,.6,'flag_red')
    # totem
    bx(w/2-1.2,-d/2+1.2,3.0,1.2,.4,6.0,'flag_red',True);bx(w/2-1.2,-d/2+1.2-.22,4.6,1.0,.02,2.0,'canopy_white')
    xx,yy=transform(x,y,rot,w/2-1.2,-d/2+.95);label('CARBURANT',xx,yy,base+5.5,rot,.18)
    xx,yy=transform(x,y,rot,0,-d*.16-d*.28-.06);label('STATION-SERVICE',xx,yy,base+cz+.3,rot,.36)
    visual[s].add(b,x,y,base,rot);collision[s].add(c,x,y,base,rot)
    dx,dy=transform(x,y,rot,0,sv-sd/2)
    entries.append({'name':rec['name'],'x':round(x,3),'y':round(y,3),'angle':rot,'w':sw,'d':sd,'door':[round(dx,3),round(dy,3),round(base,3)],'width':dw,'height':2.4})
    counts['accessible']+=1

STEP_RISE=.17;STEP_RUN=.28
def bar_yz(b,u,p0,p1,t,mat):
    """Square bar of half-size t between (v,z) points p0,p1 at fixed local u."""
    (v0,z0),(v1,z1)=p0,p1;dv,dz=v1-v0,z1-z0;L=math.hypot(dv,dz) or 1;nv,nz=-dz/L*t,dv/L*t
    a=len(b.v)
    for (vv,zz) in ((v0,z0),(v1,z1)):
        for su,sn in ((-1,-1),(1,-1),(1,1),(-1,1)):b.v.append((u+su*t,vv+sn*nv,zz+sn*nz))
    for f in [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,3,2,1),(4,5,6,7)]:b.face([a+i for i in f],mat)
def stair_flight(b,c,u,v_start,direction,z0,z1,width,rail_u=None,mat='stone'):
    """Real steps (rise ~17 cm, tread 28 cm) from v_start along direction (+1/-1); returns end v."""
    nsteps=max(2,round((z1-z0)/STEP_RISE));rise=(z1-z0)/nsteps;run=STEP_RUN*direction
    for k in range(nsteps):
        vv=v_start+run*(k+.5);top=z0+rise*(k+1)
        b.box(u,vv,top-rise/2,width,STEP_RUN+.005,rise,mat)
        b.box(u,vv+run*.45,top+.004,width,.03,.008,'metal_dark')  # nosing
        c.box(u,vv,top-rise/2,width,STEP_RUN+.005,rise,'concrete')
    v_end=v_start+run*nsteps
    # sloped soffit under the flight
    a=len(b.v);hw=width/2
    for uu in (u-hw,u+hw):b.v.extend([(uu,v_start,z0),(uu,v_end,z1-rise),(uu,v_end,z1-rise-.22),(uu,v_start+run*1.2,z0)])
    b.face([a,a+1,a+2,a+3],'concrete');b.face([a+7,a+6,a+5,a+4],'concrete');b.face([a+3,a+2,a+6,a+7],'int_white')
    if rail_u is not None:
        # handrail at 0.9 m with balusters every second step
        for k in range(0,nsteps,2):
            vv=v_start+run*(k+.5);top=z0+rise*(k+1);b.box(rail_u,vv,top+.45,.035,.035,.9,'metal_dark');c.box(rail_u,vv,top+.45,.05,.05,.9,'concrete')
        bar_yz(b,rail_u,(v_start,z0+rise+.9),(v_end,z1+.9),.03,'wood')
    return v_end
def wall_holes(bx,axis,pos,span0,span1,z0,z1,holes,hz0,hz1,t,mat):
    """Wall slab with rectangular window holes; axis 'x' = wall along local x at y=pos."""
    def piece(a0,a1,zz0,zz1):
        if a1-a0<.02 or zz1-zz0<.02:return
        if axis=='x':bx((a0+a1)/2,pos,(zz0+zz1)/2,a1-a0,t,zz1-zz0,mat,True)
        else:bx(pos,(a0+a1)/2,(zz0+zz1)/2,t,a1-a0,zz1-zz0,mat,True)
    if not holes:piece(span0,span1,z0,z1);return
    piece(span0,span1,z0,hz0);piece(span0,span1,hz1,z1)
    edges=[span0]+[e for cc,wd in sorted(holes) for e in (cc-wd/2,cc+wd/2)]+[span1]
    for i in range(0,len(edges),2):piece(edges[i],edges[i+1],hz0,hz1)
def multistorey(b,c,bx,rec,index,w,d,n,gh,fh,ht,doorw,doorh,style,historic,rr,kp=None,pied='stone'):
    t=.28;gst=pied if kp else style;wall=rr.choice(['int_white','int_beige','int_blue','int_green','int_rose'])
    levels=[0]+[gh+k*fh for k in range(n-1)]+[ht]
    count=max(2,int((w-1.0)/3.3));ww=1.38 if historic else 1.66
    fx=[(-w/2+(j+.5)*w/count,ww+.02) for j in range(count)]
    cnt2=max(2,int(d/4));sy=[(-d/2+(j+.5)*d/cnt2,1.42) for j in range(cnt2)]
    # ground storey shell
    for side in (-1,1):bx(side*(w/2-.16),0,gh/2,.32,d,gh,gst,True)
    if rec.get('_fen'):murs_rdc(bx,w,d,gh,doorw,doorh,rec['_fen'],gst)
    else:
        bx(0,d/2-.14,gh/2,w,t,gh,gst,True)
        bx(0,-d/2+.14,(gh+doorh)/2,w,t,gh-doorh,gst,True)
        for side in (-1,1):
            seg=(w-doorw)/2;bx(side*(doorw/2+seg/2),-d/2+.14,doorh/2,seg,.30,doorh,gst,True)
    # upper storeys with real window openings
    for k in range(1,n):
        z0,z1=levels[k],levels[k+1];zz=gh+(k-.5)*fh
        if kp:
            # façade du kit posée au nu extérieur : mur réel en retrait de 30 cm, ouvertures alignées sur ses fenêtres
            for face in (-1,1):
                hl=trous_etage(kp,w,face,k,n,z0);mur_perce(bx,face*(d/2-.44),-w/2,w/2,z0,z1,hl,t,style)
                for cc,wd,a0,a1 in hl:
                    # embrasure intérieure enduite et tablette de fenêtre, à la hauteur réelle de l'ouverture
                    for su in (-1,1):b.box(cc+su*(wd/2+.02),face*(d/2-.42),(a0+a1)/2,.04,.34,a1-a0,wall)
                    b.box(cc,face*(d/2-.42),a1+.02,wd+.08,.34,.04,wall);b.box(cc,face*(d/2-.42),a0-.015,wd,.34,.03,wall)
                    if a0-z0>.4:bx(cc,face*(d/2-.62),a0-.02,wd+.2,.2,.04,'wood')
        else:
            for face in (-1,1):wall_holes(bx,'x',face*(d/2-.14),-w/2,w/2,z0,z1,fx,zz-.875,zz+.875,t,style)
        for side in (-1,1):wall_holes(bx,'y',side*(w/2-.16),-d/2+.28,d/2-.28,z0,z1,sy,zz-.86,zz+.86,.32,style)
        if kp:      # fenêtres françaises dans les ouvertures des pignons
            for side in (-1,1):
                for vv,wv_ in sy:
                    wx,wy=transform(*rec['center'],rec['angle'],side*(w/2+.02),vv);cat_windows.append((wx,wy,rec['_z']+zz-.98,math.degrees(rec['angle'])+90*side,1.72,1.96,*(('kf_moderne',) if kp.get('mod') else ())))
        # interior lining between windows (visual)
        for face in (-1,1):
            if kp:mur_perce(lambda *a:b.box(*a[:7]),face*(d/2-.59),-w/2+.33,w/2-.33,z0,z1-.26,trous_etage(kp,w,face,k,n,z0),.02,wall)
            else:wall_holes(lambda *a:b.box(*a[:7]),'x',face*(d/2-.29),-w/2+.33,w/2-.33,z0,z1-.26,fx,zz-.875,zz+.875,.02,wall)
        for side in (-1,1):wall_holes(lambda *a:b.box(*a[:7]),'y',side*(w/2-.33),-d/2+.3,d/2-.3,z0,z1-.26,sy,zz-.86,zz+.86,.02,wall)
        for face in (() if kp else (-1,1)):
            for cc,wd in fx:bx(cc,face*(d/2-.14),zz-.9,wd,t+.06,.05,'stone')
    # stairwell: two lanes along the right wall, alternating direction, real steps, landings at both ends
    lw=1.1;uA=w/2-.34-lw/2;uB=uA-lw;inner=uB-lw/2
    vb=d/2-.34-1.2;holes={}
    for k in range(n-1):
        z0,z1=levels[k],levels[k+1];L=max(2,round((z1-z0)/STEP_RISE))*STEP_RUN
        if k%2==0:stair_flight(b,c,uA,vb-L,1,z0,z1,lw,rail_u=uA-lw/2+.06);holes[k+1]=(uA,vb-L,vb)
        else:stair_flight(b,c,uB,vb,-1,z0,z1,lw,rail_u=inner+.06);holes[k+1]=(uB,vb-L,vb)
    # floors/ceilings: slab top at each level, hole over the flight arriving from below
    floormat=rr.choice(['parquet','floor_tile','parquet'])
    for k in range(1,n+1):
        z=levels[k];top=k==n
        def slab(u0,u1,v0,v1,m='interior'):
            if u1-u0>.05 and v1-v0>.05:
                bx((u0+u1)/2,(v0+v1)/2,z-.13,u1-u0,v1-v0,.26,m,True)
                if not top:b.box((max(u0,-w/2+.34)+min(u1,w/2-.34))/2,(max(v0,-d/2+.31)+min(v1,d/2-.31))/2,z+.006,min(u1,w/2-.34)-max(u0,-w/2+.34),min(v1,d/2-.31)-max(v0,-d/2+.31),.012,floormat)
        U0,U1,V0,V1=-w/2+.3,w/2-.3,-d/2+.28,d/2-.28
        if top:slab(U0,U1,V0,V1);continue
        lane,vf,vbb=holes[k]
        h0,h1=lane-lw/2,lane+lw/2
        slab(U0,h0,V0,V1);slab(h1,U1,V0,V1);slab(h0,h1,V0,vf);slab(h0,h1,vbb,V1)
        # one partition with a doorway on some floors, kept clear of the stairwell
        if rr.random()<.6 and d>11:
            pv=rr.uniform(-d*.1,d*.2);gap=rr.uniform(-w/2+2,inner-1.5);t2=.14
            for a0,a1 in ((-w/2+.34,gap-.5),(gap+.5,inner-.25)):
                if a1-a0>.2:bx((a0+a1)/2,pv,z+(fh-.26)/2,a1-a0,t2,fh-.26,wall,True)
            bx(gap,pv,z+2.15+(fh-.26-2.15)/2,1.0,t2,fh-.26-2.15,wall,True)
        # guard rails: room side of the stairwell and lane divider beside the hole
        for uu in (inner,):
            bx(uu,(vf+vbb)/2,z+.5,.06,vbb-vf,1.0,'metal_rail',True)
        bx((h0 if lane==uA else h1),(vf+vbb)/2,z+.5,.05,vbb-vf,1.0,'metal_rail',True)
    return inner

# Uniquement des fenêtres (pas de portes-fenêtres aux étages) ; None = pan de mur plein entre deux fenêtres.
KIT_SETS={'cl':['window_centered_large_0%d'],'cs':['window_centered_small_0%d'],'cd':['window_centered_double_0%d',None],
  'of':['window_offset_small_0%d','window_offset_small_0%d'],'clb':['window_centered_large_0%d',None],'csb':['window_centered_small_0%d','window_centered_small_0%d',None]}
KIT_LEVEL={'window_offset_small_0%d':((1,3,5),(2,4,6))}
KIT_TINTS=[(1,.96,.88),(1,.9,.76),(.93,.93,.91),(1,.9,.86),(1,1,1),(.96,.88,.76),(.9,.92,.95),(1,.94,.8)]
KIT_INFO=json.loads((ROOT/'sbox'/'kit'/'kit.json').read_text())
def kit_plan(w,n,fh,historic,rr):
    """Choix des modules du kit pour chaque étage et chaque travée (partagé par la façade et les vraies ouvertures)."""
    kind=rr.choice(['cl','cs','cd','of','clb','csb','clb'] if not historic else ['cl','clb','csb','cd','clb'])
    tint=(1,1,1)
    wv=rr.choice(['cream','white','sandstone','ochre','stucco','cream','sandstone','grey'] if historic else
                 ['cream','cream','white','white','grey','ochre','rose','sage','terra','bluegrey','stucco','sandstone','sandstone','sandstone'])
    fv=rr.choice(['dark','white','white','green','wood','blue'] if wv!='brick' else ['white','dark','green','wood'])
    count=max(1,round(w/3));mw=w/count
    grid={}
    for level in range(1,n):
        lv=3 if level==n-1 and n>=4 else 2
        for i in range(count):
            pat=KIT_SETS[kind];name=pat[i%len(pat)]
            if name is None:grid[level,i]=None;continue
            if kind=='of':nr=KIT_LEVEL[name][i%2][lv-1]
            elif kind=='db':nr=(3,7,11)[lv-1]
            elif name.startswith('door_window'):nr=(1,5,9)[lv-1]
            else:nr=lv
            m=name.replace('0%d','')+'0%d'%nr
            grid[level,i]=None if (count>=4 and i in (0,count-1) and level>1 and rr.random()<.25) else m
    door=rr.choice(['door_centered_large_01','door_centered_small_01','door_centered_small_02','door_centered_small_01'])
    return {'kind':kind,'tint':tint,'wv':wv,'fv':fv,'door':door,'count':count,'mw':mw,'sx':mw/3,'sz':fh/3,'grid':grid}
def kit_door_bay(a,b,doorw):
    return b>-doorw/2-.7 and a<doorw/2+.7
def kit_holes(kp,w,face,level):
    """Ouvertures réelles (centre, largeur) derrière les fenêtres du kit, pour les immeubles visitables."""
    out=[]
    for i in range(kp['count']):
        m=kp['grid'][level,i]
        if not m:continue
        inf=KIT_INFO[m];c=(inf['win_min_x']+inf['win_w']/2)*kp['sx'];wd=(2.2 if 'double' in m else 1.2 if 'large_02' in m else 1.12 if 'large' in m else 1.0 if 'centered' in m else 1.18 if 'door_window' in m else .94)*kp['sx']
        out.append(((-w/2+i*kp['mw']+c) if face==-1 else (w/2-i*kp['mw']-c),wd))
    return out
# Nu des façades : la matière court d'un bout à l'autre du mur (elle recommençait à chaque travée de 3 m).
MURS_KIT=json.loads((ROOT/'sbox'/'kit'/'murs.json').read_text())
_PAT=random.Random(63);_NUI=random.Random(64);nuit={}
def salir(t,x0,x1,z0,z1,k,y=-.012,P=None):
    '''salissure transparente (case k de l'atlas patine) posée devant le mur ; P place un point (u,z) du mur'''
    i,j=k%4,k//4;e=.004;u0,u1,v0,v1=i/4+e,(i+1)/4-e,1-(j+1)/4+e,1-j/4-e;a=len(t.v);P=P or (lambda u,z:(u,y,z))
    if _PAT.random()<.5:u0,u1=u1,u0
    t.v+=[P(x0,z0),P(x1,z0),P(x1,z1),P(x0,z1)];t.face([a,a+1,a+2,a+3],'patine',[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
def pan(m,x,y,z,yaw,sx,sz,wv,U=0,V=0,mod=False,coul=False):
    t=Batch();D=MURS_KIT.get(m)
    if m=='kw_blank' or (D and D['faces']):
        if mod:U,V=_PAT.uniform(0,8),_PAT.uniform(0,8)        # panneaux préfabriqués : chacun a sa propre peau
        for f in (D['faces'] if D else [[[0,0,0],[3,0,0],[3,0,3],[0,0,3]]]):
            a=len(t.v);t.v+=[(q[0]*sx,q[1],q[2]*sz) for q in f];t.face(list(range(a,a+len(f))),'mur_'+wv,[((U+q[0]*sx+q[1])/2,(V+q[2]*sz)/2) for q in f])
        if mod:                                               # joints creux entre panneaux
            for x0,x1,z0,z1 in ((-.011,.011,0,3*sz),(0,3*sx,-.011,.011)):
                a=len(t.v);t.v+=[(x0,-.005,z0),(x1,-.005,z0),(x1,-.005,z1),(x0,-.005,z1)];t.face([a,a+1,a+2,a+3],'joint',[(0,0),(1,0),(1,1),(0,1)])
        if D and coul:                                        # coulures sous les appuis de fenêtre
            for x0,x1,z0,z1 in D['ouv']:
                if z0>.2 and _PAT.random()<.8:zt=z0*sz-.10;salir(t,(x0-.2)*sx,(x1+.2)*sx,max(zt-_PAT.uniform(.7,1.5),-.5*sz),zt,_PAT.randrange(8))
    else:
        pr=[(0,.10),(-.045,.10),(-.045,.24),(-.085,.29),(-.085,.34),(0,.36)]
        for (y0,z0),(y1,z1) in zip(pr,pr[1:]):
            a=len(t.v);t.v+=[(0,y0,z0),(3*sx,y0,z0),(3*sx,y1,z1),(0,y1,z1)];t.face([a,a+1,a+2,a+3],'bandeau',[(0,z0/2),(1.5*sx,z0/2),(1.5*sx,z1/2),(0,z1/2)])
    visual[tile(x,y)].add(t,x,y,z,yaw)
    if D:                                                    # fenêtres allumées la nuit, juste devant la vitre
        n_=Batch()
        for x0,x1,z0,z1 in D['ouv']:
            if _NUI.random()<(.36 if coul else .14 if z0>.3 else 0):
                c_=_NUI.randrange(4)/4;yy=.134 if m.startswith('km_mod') else .146;n_.v+=[(x0*sx+.03,yy,z0*sz+.03),(x1*sx-.03,yy,z0*sz+.03),(x1*sx-.03,yy,z1*sz-.03),(x0*sx+.03,yy,z1*sz-.03)];a=len(n_.v)-4;n_.face([a,a+1,a+2,a+3],'lum_nuit',[(c_+.004,.01),(c_+.246,.01),(c_+.246,.99),(c_+.004,.99)])
        if n_.f:nuit.setdefault(tile(x,y),Batch()).add(n_,x,y,z,yaw)
def kit_facade(kp,x,y,rot,w,d,n,gh,fh,ht,base,ground=(),doorw=0,sides=False):
    count,mw,sx,sz,tint=kp['count'],kp['mw'],kp['sx'],kp['sz'],kp['tint'];Q=kp.get('P');ang=None if kp.get('mod') else Q['angle'] if Q else 'kc_pier'
    _dU,_dV=(int(abs(x)*37+abs(y)*91)%160)/20,(int(abs(x)*53+abs(y)*17)%8)*.33
    def put(m,u,v,z,yaw,zs=None,wv=None):
        wv=wv or kp['wv']
        wx,wy=transform(x,y,rot,u,v)
        # recouvrement de 4 mm entre panneaux : sans lui, le fond sombre perce en pointillé aux joints
        UV=(_dU+(u if yaw==rot else -u),_dV+z,bool(kp.get('mod')),z>0)
        if m in ('kw_blank','kc_dado'):pan(m,wx,wy,base+z,yaw,sx*1.0014,(zs or sz)*1.0014,wv,*UV);return
        if m in MURS_KIT:pan(m,wx,wy,base+z,yaw,sx*1.0014,(zs or sz)*1.0014,wv,*UV)
        kit_items.append({'m':m,'x':round(wx,3),'y':round(wy,3),'z':round(base+z,3),'yaw':round(math.degrees(yaw),2),'sx':round(sx*1.0014,4),'sz':round((zs or sz)*1.0014,4),'tint':tint,'wv':wv,'fv':kp['fv']})
    TT=kp.get('teinte') or {}
    # rez-de-chaussée habillé (immeubles non visitables) : travée de la porte laissée à la porte générée
    for face in ground:
        yaw=rot if face==-1 else rot+math.pi;zs=gh/3
        for i in range(count):
            u=(-w/2+i*mw) if face==-1 else (w/2-i*mw);a,b_=sorted((u,u+(mw if face==-1 else -mw)))
            if face==-1 and i==count//2:
                put('km_'+kp['door'],u,face*d/2,0,yaw,zs,TT.get((0,i)));continue
            m=kp.get('sol') or kp['grid'].get((1,i)) or 'window_centered_large_02'
            if kp.get('mod'):m='mod_a2' if m[4] in 'bc' else m
            put('km_'+m,u,face*d/2,0,yaw,zs,TT.get((0,i)))
        for corner in ((0,1) if ang else ()):
            u=(-w/2 if corner==0 else w/2)*(-face);put('kc_pier' if ang=='kc_a_bois' else ang,u,face*d/2,0,yaw+corner*math.pi/2,zs)
    for face in (-1,1):
        yaw=rot if face==-1 else rot+math.pi
        for level in range(1,n):
            z=gh+(level-1)*fh
            for i in range(count):
                u=(-w/2+i*mw) if face==-1 else (w/2-i*mw);m=kp['grid'][level,i]
                put('km_'+m if m else 'kw_blank',u,face*d/2,z,yaw,None,TT.get((level,i)))
            for corner in ((0,1) if ang else ()):
                u=(-w/2 if corner==0 else w/2)*(-face);put(ang,u,face*d/2,z,yaw+corner*math.pi/2)
        for i in range(0 if kp.get('mod') else count):
            u=(-w/2+i*mw) if face==-1 else (w/2-i*mw)
            put(Q['corn'] if Q else 'kc_crown',u,face*d/2,ht-.75,yaw)
            for l_ in ((1,) if not Q or Q['bandeau']=='un' else range(1,n) if Q['bandeau']=='tous' else ()):put('kc_dado',u,face*d/2,gh-.25+(l_-1)*fh,yaw)
    if sides:
        # pignons enduits (mur plein), posés 2 cm devant le mur généré
        cs=max(1,round(d/3));ms=d/cs;sxs=ms/3
        for side in (-1,1):
            yaw=rot+side*math.pi/2;z0=0 if ground else gh
            for level in range(0 if ground else 1,n):
                z=0 if level==0 else gh+(level-1)*fh;zs=gh/3 if level==0 else sz
                for i in range(cs):
                    v=(-d/2+i*ms) if side==1 else (d/2-i*ms)
                    wx,wy=transform(x,y,rot,side*(w/2+.02),v)
                    pan('kw_blank',wx,wy,base+z,yaw,sxs,zs,kp['wv'],_dU+7+v*side,_dV+z,bool(kp.get('mod')))
def doorw_(use,industrial,special):return 4.6 if use in ('garage','mechanic','fire') else 4.0 if industrial else (2.05 if special else 1.55)
from shapely import affinity as _SAF
_BTREE=_shp_.STRtree([_SAF.translate(_SAF.rotate(_shp_.box(-q['w']/2,-q['d']/2,q['w']/2,q['d']/2),math.degrees(q['angle']),origin=(0,0)),*q['center']) for q in plan['buildings']])
def building(rec,index):
    x,y=rec['center'];rot=rec['angle'];w,d,n=rec['w'],rec['d'],rec['floors'];use=rec['use'];district=rec['district'];s=tile(x,y)
    style={'stone':'mur_sandstone','whitewash':'mur_white','plaster':'mur_stucco','sun_yellow':'mur_ochre','cream':'mur_cream','rose':'mur_rose','sage':'mur_sage','bluegrey':'mur_bluegrey','grey':'mur_grey' if use=='housing' else 'grey'}.get(rec['style'],rec['style'])
    special=index<plan['manifest']['landmark_count']
    rr=random.Random(index*7919+13)
    if use=='fuel':
        val_bld.append({'name':rec['name'],'x':x,'y':y,'rot':rot,'w':w,'d':d,'z1':H(x,y)+6,'kind':'plan'});return fuel_station(rec,index)
    accessible=special or ((index%3==0 or district=='Île d’Agartha' or use in ('commerce','cafe')) and use!='courtyard')
    historic=district=='Vieux-Bourg' or use in ('church','theatre','civic','bank')
    industrial=use in ('industrial','garage','showroom','fire','port','supermarket','station','mechanic')
    if use in ('garage','mechanic'):accessible=True
    house=use=='house'
    # Elevate grade against sloped outskirts; foundations continue down so buildings don't float.
    corners=[H(*transform(x,y,rot,u,v)) for u in [-w/2,w/2] for v in [-d/2,d/2]]
    P=PERSO.get(index)
    if P:style='mur_'+P['wv']
    base=max(corners)+.14 if accessible else max(corners)+.11;bottom=min(corners)-.2
    shopfront=use in ('commerce','cafe','pharmacy','bakery','bank','post','civic','police','gendarmerie','hospital','school','market','theatre','hotel','community')
    gh=4.4 if industrial else (3.5 if shopfront else 2.96);fh=2.96
    kit=not special and not industrial and use not in ('church','theatre','courtyard') and n>=2;moderne=est_moderne(rec,n,kit)
    if P and not moderne and not (accessible and n>1 and d>=10 and w>=10):gh+=P['rdc'];fh=P['etage']   # (escaliers : hauteurs d'origine)
    ht=gh+(n-1)*fh
    val_bld.append({'name':rec['name'],'x':x,'y':y,'rot':rot,'w':w,'d':d,'z1':base+ht,'kind':'plan','door':list(transform(x,y,rot,0,-d/2-1.0))})
    rec['_z']=base
    b=Batch();c=Batch()
    # Familles de fenêtres et de portes : chaque bâtiment tire la sienne, pour que deux immeubles voisins diffèrent.
    wf=('historic' if historic else 'house' if house else 'office' if use=='office' else 'industrial' if industrial
        else rr.choice(['modern','modern','haussmann','brick']))
    wcol=rr.choice({'historic':['cream','paint_white','wood'],'house':['paint_white','paint_white','metal_dark','wood','facade_green','shutter_blue'],
                    'modern':['paint_white','metal_dark','metal_dark','cream'],'haussmann':['cream','paint_white'],'brick':['paint_white','wood','metal_dark'],
                    'office':['metal_dark'],'industrial':['metal_dark']}[wf])
    hww,hwh=rr.uniform(1.0,1.4),rr.uniform(1.2,1.45);rmat=rr.choice(['paint_white','metal_dark','cream'])
    dstyle=('histo' if historic else 'house' if house else 'glass' if (shopfront or use in ('office','hotel')) else 'metal' if industrial else 'immeuble')
    dcol=rr.choice(['facade_green','shutter_blue','shutter_red','wood','metal_dark','paint_white']) if dstyle in ('histo','house') else 'metal_dark'
    stair=accessible and n>1 and not industrial and d>=10 and w>=10
    # Kit Poly Haven « Modular Urban Apartments » (CC0) : étages habillés de modules de façade photoréalistes de 3 m.
    kp=(plan_moderne(rec,w,n,fh,rr) if moderne else plan_perso(P,w,n,fh) if P else kit_plan(w,n,fh,historic,rr)) if kit else None
    if moderne:style='mur_'+kp['wv']
    boutique=use in ('cafe','commerce') and not special;rec.pop('_fen',None);rec.pop('_metier',None)
    if accessible and not industrial and use not in ('church','theatre'):
        rec['_fen']=fenetres_rdc(rec,w,d,doorw_(use,industrial,special),boutique,(historic or house or (kit and not shopfront)) and not moderne)
        if boutique:rec['_metier']='libre'   # local neutre : c'est le joueur qui choisit son commerce
    fen=rec.get('_fen');pied='beton_clair' if moderne else {'stone':'stone','mur':style,'moellon':'mur_moellon'}[P['pied']] if P else 'stone'
    if kit:wf='kit'
    def bx(u,v,z,ww,dd,hh,m,coll=False,tileuv=2):
        # Real see-through glass only where a finished interior lies behind it; elsewhere a dark
        # reflective pane, so a solid shell never shows through a transparent window.
        if m.startswith('glass') and not (stair or (accessible and z<gh)):m='win_dark'
        b.box(u,v,z,ww,dd,hh,m,tileuv)
        if coll:c.box(u,v,z,ww,dd,hh,m,tileuv)
    def wframe(xx,yy,f,zz,ww,wh,col,glass='glass_blue'):
        bx(xx,yy+f*.115,zz,ww,.075,wh,glass)
        for su in (-1,1):bx(xx+su*(ww/2+.05),yy+f*.06,zz,.1,.14,wh+.2,col)
        bx(xx,yy+f*.06,zz+wh/2+.05,ww+.2,.14,.1,col);bx(xx,yy+f*.1,zz-wh/2-.06,ww+.3,.22,.08,col)
    bx(0,0,(bottom-base)/2,w+.05,d+.05,base-bottom,pied,True)
    doorw=doorw_(use,industrial,special);doorh=3.1 if industrial else 2.15
    # perron : marches de 17 cm devant la porte quand la rue descend sous le seuil
    _gd=H(*transform(x,y,rot,0,-d/2-.6));_df=base-_gd
    if _df>.2:
        _ns=min(12,math.ceil(_df/.17));_ri=_df/_ns
        for _j in range(1,_ns):
            _top=base-_j*_ri;bx(0,-d/2-.025-(_j-.5)*.3,(_top+_gd-.25)/2-base,doorw+.9,.3+.02,_top-_gd+.25,'stone',True)
            _mx,_my=transform(x,y,rot,0,-d/2-.025-(_j-.5)*.3);marches.append((rec['name'],round(_mx,3),round(_my,3),round(_gd-.25,3)))
    if stair:
        limit=multistorey(b,c,bx,rec,index,w,d,n,gh,fh,ht,doorw,doorh,style,historic,rr,kp,pied)
        interior(b,c,bx,rec,index,w,d,gh,doorw,industrial,rr,limit)
    elif accessible:
        for xx in [-w/2+.16,w/2-.16]:
            if kit:bx(xx,0,gh/2,.32,d,gh,'mur_'+kp['wv'],True);bx(xx,0,(gh+ht)/2,.32,d,ht-gh,style,True)
            else:bx(xx,0,ht/2,.32,d,ht,style,True)
        if kit:
            # étages en retrait de 30 cm : place pour l'embrasure des fenêtres du kit posées au nu de la façade
            for f_ in (-1,1):bx(0,f_*(d/2-.44),(gh+ht)/2,w,.28,ht-gh,style,True)
        elif ht-gh>.05:
            for f_ in (-1,1):bx(0,f_*(d/2-.14),(gh+ht)/2,w,.28,ht-gh,style,True)
        if fen:murs_rdc(bx,w,d,gh,doorw,doorh,fen,pied if kit else style)
        else:
            bx(0,d/2-.14,gh/2,w,.28,gh,style,True);bx(0,-d/2+.14,(gh+doorh)/2,w,.28,gh-doorh,style,True)
            for side in [-1,1]:
                segment=(w-doorw)/2;xx=side*(doorw/2+segment/2);bx(xx,-d/2+.14,doorh/2,segment,.30,doorh,style,True)
        bx(0,0,gh-.13,w-.40,d-.4,.26,'interior',True)
        interior(b,c,bx,rec,index,w,d,gh,doorw,industrial,rr)
    elif kit:
        gfront=not shopfront;y0=-d/2+(.3 if gfront else 0);y1=d/2-.3
        bx(0,(y0+y1)/2,gh/2,w,y1-y0,gh,style,True);bx(0,0,(gh+ht)/2,w,d-.6,ht-gh,style,True)
        for sx_ in (-1,1):bx(sx_*(w/2-.09),0,ht/2,.18,d,ht,style,True)
        for f_ in ((1,-1) if gfront else (1,)):bx(0,f_*(d/2-.29),gh/2,w-.36,.02,gh,'win_dark')
    else:
        bx(0,0,ht/2,w,d,ht,style,True)
    if kit:
        for f_ in (() if stair else (-1,1)):bx(0,f_*(d/2-.29),(gh+ht)/2,w-.36,.02,ht-gh,'win_dark')
        kit_facade(kp,x,y,rot,w,d,n,gh,fh,ht,base,(((1,-1) if not shopfront else (1,)) if not accessible else ()),doorw,sides=not stair)
    if not industrial and not special:
        # usure des murs : pied sali par la pluie et la rue, coulures sous la rive du toit, reprises d'enduit
        enduit_=not (kp and kp.get('mod')) and not (kp and kp['wv'] in ('brick','sandstone','moellon'))
        for nom_,L_,P_ in (('av',w,lambda u,z:(u,-d/2-.014,z)),('ar',w,lambda u,z:(-u,d/2+.014,z)),('d',d,lambda u,z:(w/2+.034,u,z)),('g',d,lambda u,z:(-w/2-.034,-u,z))):
            bouts=[(-L_/2+.05,L_/2-.05)]
            if nom_=='av':bouts=[] if boutique or shopfront else [(-w/2+.05,-doorw/2-.3),(doorw/2+.3,w/2-.05)]
            k_=8+_PAT.randrange(4);hp=_PAT.uniform(.7,1.25)
            for a_,b_ in bouts:
                nn=max(1,round((b_-a_)/2.6))
                if b_-a_>.4:
                    for i_ in range(nn):salir(b,a_+(b_-a_)*i_/nn,a_+(b_-a_)*(i_+1)/nn,.0,hp,k_,P=P_)
            if nom_ in 'dg':
                nn=max(1,round(L_/3.2));hh=_PAT.uniform(1.2,2.4)
                for i_ in range(nn):salir(b,-L_/2+L_*i_/nn,-L_/2+L_*(i_+1)/nn,ht-hh,ht,12+_PAT.randrange(2),P=P_)
                for _ in range(_PAT.choice((0,0,1,2)) if enduit_ and ht>5 and L_>5 else 0):
                    r_=_PAT.uniform(.6,1.3);u_=_PAT.uniform(-L_/2+r_,L_/2-r_);z_=_PAT.uniform(r_+.6,ht-r_-.6);salir(b,u_-r_,u_+r_,z_-r_*.8,z_+r_*.8,_PAT.choice((14,15)),P=P_)
    # Ground facade: masonry slots, shop windows or recessed-looking panel doors.
    if fen:habille_rdc(rec,bx,w,d,doorw,fen,base,wcol)
    for face in [f_ for f_ in (-1,1) if not fen and not (kit and not accessible and (f_==1 or not shopfront))]:
        yy=face*(d/2+.025);divide=max(2,int(w/3.3))
        for j in range(divide):
            xx=-w/2+(j+.5)*w/divide
            if face==-1 and abs(xx)<doorw/2+.65:continue
            if house or historic:
                winw=min(w/divide*.68,1.65);winh=1.6 if house else 1.95
            else:winw=min(w/divide*.86,2.5);winh=2.35
            if historic or house:
                winw=min(winw,1.45);winh=min(winh,1.85)
                wx,wy=transform(x,y,rot,xx,yy+face*.14);cat_windows.append((wx,wy,base+1.65-(winh+.19)/2,math.degrees(rot)+(180 if face==1 else 0),winw+.18,winh+.19))
                bx(xx,yy+face*.09,1.65,winw,.075,winh,'glass_tint')
            elif house or historic:
                if house:winw,winh=min(w/divide*.6,hww),hwh
                wframe(xx,yy-face*.03,face,1.65,winw,winh,wcol,'glass_tint')
                if house:bx(xx,yy+face*.06,1.65+winh/2+.24,winw+.24,.22,.24,wcol)
            else:
                bx(xx,yy,1.65,winw+.18,.15,winh+.19,'metal_dark')
                bx(xx,yy+face*.09,1.65,winw,.075,winh,'glass_tint')
                for dx in [-winw*.44,0,winw*.44]:bx(xx+dx,yy+face*.15,1.65,.048,.045,winh,'metal_dark')
                bx(xx,yy+face*.15,1.65+.23*winh,winw,.05,.058,'metal_dark')
            if historic:bx(xx,yy+face*.12,1.65-winh/2-.05,winw+.40,.25,.13,'stone')
    kdoor=(kit and not accessible and not shopfront)
    if not accessible and not kdoor:bx(0,-d/2-.05,doorh/2,doorw,.13,doorh,'wood' if historic or house else 'metal_dark')
    for side in ([] if kdoor or boutique else [-1,1]):bx(side*(doorw/2+.13),-d/2-.08,doorh/2,.21,.23,doorh,'stone')
    if historic and not kdoor and not boutique:bx(0,-d/2-.16,doorh+.1,doorw+.70,.37,.26,'stone')
    # Curved voussoirs, glazed fanlight and metal ribs
    if moderne and not boutique:
        # marquise d'entrée d'immeuble et son éclairage
        bx(0,-d/2-.62,2.98,3.2,1.20,.14,'beton_clair',True);bx(0,-d/2-.62,3.07,3.3,1.30,.04,'alu_sombre');bx(0,-d/2-.55,2.895,.9,.14,.03,'lum_vitrine')
    if not industrial and not special and not kdoor and not shopfront and not moderne:
        rad=doorw/2+.065
        for j in range(18):
            t=math.pi*j/18;u=math.pi*(j+1)/18
            for r1,r2,mat in [(0.001,rad,'glass_tint'),(rad,rad+.19,'stone' if j%2 else 'cream')]:
                a=len(b.v)
                for r,ang in [(r1,t),(r2,t),(r2,u),(r1,u)]:b.v.append((r*math.cos(ang),-d/2-.23,doorh+r*math.sin(ang)))
                b.face([a,a+1,a+2,a+3],mat)
    for side in (() if moderne else (-1,1)):
        b.cylinder(side*(w/2-.25),-d/2-.12,ht/2,.066,ht,'metal_rail')
        for z in range(1,int(ht),3):b.cylinder(side*(w/2-.25),-d/2-.12,z,.086,.055,'metal_dark')
    if not special and (use=='cafe' and index%3 or use=='commerce' and index%4==0):
        for j in range(24):
            x0=(j/24-.5)*(w-.8);x1=x0+(w-.8)/24
            mat='toile_ecrue' if j%2 else ('toile_verte' if index%2 else 'toile_bordeaux')
            a=len(b.v);b.v.extend([(x0,-d/2-1.6,2.44),(x1,-d/2-1.6,2.44),(x1,-d/2-.2,2.86),(x0,-d/2-.2,2.86)])
            b.face([a,a+1,a+2,a+3],mat);bx((x0+x1)/2,-d/2-1.6,2.36,x1-x0,.02,.17,mat)
    shutter=rr.choice(['facade_green','shutter_blue','shutter_red','paint_white','facade_green'])
    def window(xx,yy,f,zz,j,level,sw):
        g='glass_light' if (j+level)%7==0 else 'glass_blue'
        if wf in ('historic','haussmann'):
            ww=1.3 if wf=='historic' else 1.2;wh=2.05
            if wf=='historic' and index%2==0:
                wx,wy=transform(x,y,rot,xx,yy+f*.16);cat_windows.append((wx,wy,base+zz-wh/2-.06,math.degrees(rot)+(180 if f==1 else 0),ww+.2,wh+.1))
                bx(xx,yy+f*.115,zz,ww,.075,wh*.85,g)
            else:
                wframe(xx,yy,f,zz,ww,wh,wcol,g)
                bx(xx,yy+f*.16,zz,.05,.04,wh,wcol);bx(xx,yy+f*.16,zz+wh*.28,ww,.04,.05,wcol)
            if wf=='haussmann' or (j+level)%3==0:
                zb=zz-wh/2+.95;bx(xx,yy+f*.24,zb,ww+.12,.05,.05,'metal_rail')
                for k in range(9):b.cylinder(xx+(k-4)*(ww+.1)/8,yy+f*.24,zb-.45,.014,.9,'metal_rail',6)
            return ww
        if wf=='house':
            ww,wh=min(sw*.6,hww),hwh;wframe(xx,yy,f,zz,ww,wh,wcol,g)
            bx(xx,yy+f*.16,zz,.05,.04,wh,wcol);bx(xx,yy+f*.09,zz+wh/2+.24,ww+.24,.22,.24,wcol)
            return ww
        if wf=='modern':
            ww,wh=min(sw*.72,2.1),1.45;wframe(xx,yy,f,zz,ww,wh,wcol,g)
            bx(xx,yy+f*.09,zz+wh/2+.22,ww+.2,.2,.22,rmat)
            t=(.15+.6*((index*31+j*17+level*7)%10)/10) if (index+j*3+level)%3 else 0
            if t:bx(xx,yy+f*.14,zz+wh/2-t*wh/2,ww,.04,t*wh,rmat)
            bx(xx,yy+f*.16,zz-wh/2-.08,ww+.4,.3,.07,'concrete')
            return ww
        if wf=='brick':
            ww,wh=1.1,1.6;wframe(xx,yy,f,zz,ww,wh,wcol,g)
            bx(xx,yy+f*.08,zz+wh/2+.2,ww+.42,.18,.26,'stone');bx(xx,yy+f*.14,zz-wh/2-.1,ww+.36,.26,.1,'stone')
            bx(xx,yy+f*.16,zz,.05,.04,wh,wcol)
            return ww
        if wf=='office':
            ww,wh=sw*.94,2.15;bx(xx,yy+f*.115,zz+.1,ww,.075,wh,g)
            k=max(1,int(ww/1.4))
            for m in range(k+1):bx(xx-ww/2+m*ww/k,yy+f*.15,zz+.1,.07,.08,wh,'metal_dark')
            bx(xx,yy+f*.12,zz-wh/2-.3,ww+.1,.1,.55,'metal_dark')
            return ww
        ww,wh=min(sw*.8,2.6),.9;wframe(xx,yy,f,zz+.55,ww,wh,'metal_dark',g)
        return ww
    if not kit and not historic and not industrial and n>1 and rr.random()<.45:
        # Shutters and window boxes on ordinary housing too, so streets are not uniform.
        for level in range(1,n):
            zz=gh+(level-.5)*fh;count=max(2,int((w-1.0)/3.3))
            for j in range(count):
                xx=-w/2+(j+.5)*w/count
                for k in [-1,1]:bx(xx+k*1.0,-d/2-.07,zz,.27,.12,1.74,shutter)
    if not kit and use in ('housing','office') and n>2 and rr.random()<.35:
        for level in range(1,n):
            zz=gh+(level-1)*fh+.1
            bx(0,-d/2-.75,zz,w*.62,1.5,.16,'concrete');bx(0,-d/2-1.48,zz+.55,w*.62,.05,.06,'metal_rail')
            for k in range(int(w*.62/.6)):b.cylinder(-w*.31+k*.6,-d/2-1.48,zz+.32,.02,.5,'metal_rail',6)
    # Facade cadence follows the curved parcel orientation, with French-like pitched roofs, shutters, cornices.
    for level in range(1,n):
        zz=gh+(level-.5)*fh
        for yy,face in ([] if kit else [(-d/2,-1),(d/2,1)]):
            if historic:bx(0,yy+face*.07,zz-fh/2+.13,w+.05,.19,.16,'stone')
            count=max(2,int((w-1.0)/3.3))
            for j in range(count):
                xx=-w/2+(j+.5)*w/count
                if stair:
                    ww=1.38 if historic else 1.66
                    if special:
                        # une seule menuiserie : la fenêtre française, devant l'ouverture réelle du mur
                        wx,wy=transform(x,y,rot,xx,yy+face*.16);cat_windows.append((wx,wy,base+zz-.99,math.degrees(rot)+(180 if face==1 else 0),ww+.2,1.98))
                        if historic:bx(xx,yy+face*.16,zz-.99,ww+.37,.25,.15,'stone')
                        continue
                    for su in (-1,1):bx(xx+su*(ww/2+.05),yy+face*.025,zz,.1,.14,1.98,wcol)
                    for sz in (-1,1):bx(xx,yy+face*.025,zz+sz*.94,ww+.2,.14,.1,wcol)
                    bx(xx,yy+face*.115,zz,ww,.075,1.75,'glass_light' if (j+level)%7==0 else 'glass_blue')
                    bx(xx,yy+face*.17,zz,.056,.05,1.75,wcol);bx(xx,yy+face*.17,zz+.31,ww,.05,.054,wcol)
                else:ww=window(xx,yy,face,zz,j,level,w/count)
                if historic:
                    bx(xx,yy+face*.16,zz-.99,ww+.37,.25,.15,'stone')
                    if (index+j)%4==0:
                        for k in [-1,1]:bx(xx+k*(ww/2+.16),yy+face*.07,zz,.27,.15,1.74,shutter)
                    if level==2 and j%2==0:
                        bx(xx,yy+face*.55,zz-fh/2+.15,ww+.5,1,.17,'stone');bx(xx,yy+face*.98,zz-fh/2+1.09,ww+.52,.075,.06,'metal_rail')
                        for k in range(13):b.cylinder(xx+(k-6)*(ww+.5)/12,yy+face*.98,zz-fh/2+.65,.018,.88,'metal_rail',6)
                elif use=='office':
                    bx(xx,yy+face*.15,zz,.06,.05,1.75,'metal_dark')
        # Side windows only on buildings with wider separation (keeps dense facade budget sensible).
        if n>1 and not kit:
            for yy in [(-d/2+(j+.5)*d/max(2,int(d/4))) for j in range(max(2,int(d/4)))]:
                
                for side in [-1,1]:
                    if n>1 and rr.random()<.55:
                        wx,wy=transform(x,y,rot,side*(w/2+.02),yy);bx(side*(w/2+.005),yy,zz,.03,1.0,1.6,'win_dark');cat_windows.append((wx,wy,base+zz-.95,math.degrees(rot)+90*side,1.3,1.85))
    # Pignons dégagés : quelques fenêtres, pour ne pas laisser de grand mur aveugle face au vide.
    if kit and not stair:
        for side in (-1,1):
            px,py=transform(x,y,rot,side*(w/2+3.2),0)
            zone=_shp_.box(-2.6,-d/2+.6,2.6,d/2-.6);zone=_SAF.translate(_SAF.rotate(zone,math.degrees(rot),origin=(0,0)),px,py)
            if len(_BTREE.query(zone,predicate='intersects')):continue
            for level in range(1,n):
                for vv in ((-d*.24,d*.24) if d>=9 else (0,)):
                    wx,wy=transform(x,y,rot,side*(w/2+.16),vv);zz=gh+(level-.5)*fh
                    bx(side*(w/2+.035),vv,zz,.02,1.05,1.6,'win_dark')
                    cat_windows.append((wx,wy,base+zz-.92,math.degrees(rot)+90*side,1.25,1.84,*(('kf_moderne',) if kp.get('mod') else ())))
    # limite régionale : tuile canal au sud de la Loire, ardoise (ou zinc sur les immeubles récents) au nord
    south=district=='Vieux-Bourg' or y<(_nm_(x)+_sm_(x))/2
    roofmat='terracotta' if south else ('slate' if historic or house or index%3==0 else 'roof')
    roofkind=rr.random()
    ville=not special and not industrial and not house and use!='church' and (kit or district=='Centre-ville')
    if moderne:cage_escalier(bx,kp,w,d,gh,ht);toit_moderne(b,bx,rr,w,d,ht,kp['kind'],kp)
    elif P:toit_perso(b,bx,rec,P,w,d,ht,base,rot)
    elif ville and (n<=5 or district=='Centre-ville') and not (use=='office' and district!='Centre-ville'):
        toit_ville(b,w,d,ht,roofmat if roofmat!='roof' else 'slate',(n>=3 and not south and roofkind<.42),rr,max(1,int(w/3.4)) if n>=2 and rr.random()<.8 else 0,'mur_'+kp['wv'] if kp else style)
    elif not historic and not industrial and not special and use in ('housing','commerce','cafe','office','pharmacy','bakery') and roofkind<.4:
        rr2=Batch();rr2.wedge_roof(0,0,ht,w+.5,d+.6,max(1.6,min(3.6,d*.22)),(rr.choice(['terracotta','slate','roof']),roofmat)[1]);b.add(rr2)
        bx(0,0,ht-.08,w+.3,d+.3,.2,'stone')
        souche(b,-w*.25,d*.15,ht+1.6,1.8,.9)
    elif historic or house or use=='church':
        rise=max(1.8,min(4.4,d*.24));rb=Batch()
        if historic and n>=3 and index%3==0:mansard(rb,w+.5,d+.5,ht,rise,roofmat)
        else:hip(rb,w+.5,d+.5,ht,rise,roofmat)
        b.add(rb)
        # Roof edge and chimneys/dormer cues break rectangular blocks.
        bx(0,0,ht-.08,w+.3,d+.3,.23,'stone')
        souche(b,w*.22,d*.12,ht+rise*.86,1.6,.9)
        if rr.random()<.35:rateau(b,w*.22,d*.12,ht+rise*.86+.8)
        if historic and w>14:
            for xx in [-w*.27,0,w*.27]:
                bx(xx,-d*.28,ht+.68,1.3,1.25,1.05,'stone');bx(xx,-d*.28-.65,ht+.64,1.0,.09,.75,'glass_blue');tmp=Batch();tmp.wedge_roof(xx,-d*.28,ht+1.2,1.52,1.5,.48,roofmat);b.add(tmp)
    elif industrial:
        # Saw-tooth-like shed silhouette; roof arrangement follows parcel not global axes.
        nroof=max(2,int(w/8));rw=w/nroof
        for k in range(nroof):
            rr=Batch();rr.wedge_roof(-w/2+rw*(k+.5),0,ht,rw+.1,d+.25,min(2.1,d*.13),'metal_skin');b.add(rr)
        if use in ('port','industrial'):bx(w*.31,d*.25,ht+2.6,.7,.7,5.2,'brick')
    else:
        bx(0,0,ht+.10,w+.25,d+.25,.20,'roof')
        for sgn in [-1,1]:bx(sgn*w/2,0,ht+.38,.24,d+.3,.6,'stone');bx(0,sgn*d/2,ht+.38,w+.3,.24,.6,'stone')
        bx(w*.24,d*.19,ht+.52,1.8,1.1,.86,'metal_skin')
        if n>=4 and index%3==0:
            bx(0,0,ht+1.5,w*.66,d*.62,2.8,style);bx(0,0,ht+2.95,w*.68,d*.64,.22,'roof')
    # Landmark massing: distinct church tower, civic portico and hospital wings/sign.
    if use=='church':
        bx(0,-d*.27,ht+3.1,5.2,5.1,6.2,'stone',True);bx(0,-d*.27,ht+6.35,5.5,5.4,.30,'stone')
        b.cylinder(0,-d*.27,ht+9.0,3.1,5.3,'slate',8,.14);b.cylinder(0,-d*.27,ht+12,.09,.7,'metal_dark')
        bx(0,-d*.27-2.58,ht+4.0,1.26,.12,2.2,'glass_blue')
    if use in ('civic','theatre','bank') and rec['name'] not in LM_HANDLED:
        for xx in [-2.5,2.5]:b.cylinder(xx,-d/2-.68,1.9,.22,3.8,'stone',12)
        bx(0,-d/2-.80,3.8,min(w-2,8.5),1.6,.32,'stone')
    if use=='hospital':bx(0,0,ht+1.65,w*.65,d*.62,3.2,'white');bx(0,0,ht+3.35,w*.68,d*.64,.22,'roof')
    if special and use not in ('police','gendarmerie') and rec['name'] not in LM_HANDLED:
        bx(0,-d/2-.48,doorh+.52,min(w-2,12),.8,.18,'metal_dark')
        bx(0,-d/2-.94,doorh+.41,min(w-2,12),.10,.38,'sign_blue')
        xx,yy=transform(x,y,rot,0,-d/2-1.01)
        if use not in PRIVES:label(SIGNS.get(use) or rec['name'],xx,yy,base+doorh+.41,rot,.38)
    # Interior doors open only for designated accessible prototype shells. Furniture is actually geometrical.
    if accessible:
        # Interior entrance-clear path and paved threshold (short approach ends on sidewalk, no road obstruction).
        xx,yy=transform(x,y,rot,0,-d/2-1.0)
        box(xx,yy,H(xx,yy)+.06,min(doorw+.5,4.8),2.0,.13,'paving',rot,True)
        entries.append({'name':rec['name'],'x':round(x,3),'y':round(y,3),'angle':rot,'w':w,'d':d,'door':[round(transform(x,y,rot,0,-d/2)[0],3),round(transform(x,y,rot,0,-d/2)[1],3),round(base,3)],'width':doorw,'height':doorh,'ds':dstyle,'dc':dcol})
    if special:
        rec['_base']=base;landmark(b,c,bx,rec,index,w,d,n,ht,gh,fh,doorw,doorh,base)
    extras(b,c,bx,rec,index,w,d,ht,gh,doorw,doorh,base,special,rr)
    if P:details_perso(b,bx,rec,P,kp,w,d,n,gh,fh,ht,base,rot,accessible,doorw,shopfront,stair)
    if use=='house' or (use=='housing' and rr.random()<.3):
        for side in (-1,1):
            for k in range(2):
                fx_,fy_=transform(x,y,rot,side*(doorw/2+1.2+k*1.3),-d/2-.6);dress(rr.choice(['summer_flowers_01','summer_flowers_02','summer_flowers_03','summer_flowers_04']),fx_,fy_,base-.12)
    for _i,_u,_v,_z in _SOUCHES:
        if _i==id(b):cheminees.append([round(q_,2) for q_ in (*transform(x,y,rot,_u,_v),base+_z)])
    _SOUCHES.clear()
    rec['_base'],rec['_ht'],rec['_mur']=base,ht,style
    visual[s].add(b,x,y,base,rot);collision[s].add(c,x,y,base,rot)
    counts['accessible' if accessible else 'decorative']+=1
exec(compile((ROOT/'rdc_moderne.py').read_text(),'rdc_moderne.py','exec'))
exec(compile((ROOT/'landmarks.py').read_text(),'landmarks.py','exec'))
exec(compile((ROOT/'countryside.py').read_text(),'countryside.py','exec'))
exec(compile((ROOT/'personnalite.py').read_text(),'personnalite.py','exec'))
for i,b in enumerate(plan['buildings']):
    _k0=len(cat_windows);building(b,i)
    if i in PERSO:signer_fenetres(PERSO[i],_k0)
# Raccords des rangées : maçonnerie entre deux mitoyennes de biais, mur de jardin entre deux maisons écartées.
for i,j,x,y,a,g,dp,genre in RACCORDS:
    A,Z=plan['buildings'][i],plan['buildings'][j]
    if genre=='plein' and '_ht' in A and '_ht' in Z:
        z0=min(A['_base'],Z['_base'])-.8;z1=min(A['_base']+A['_ht'],Z['_base']+Z['_ht'])-.12;box(x,y,(z0+z1)/2,g+.16,dp,z1-z0,A['_mur'],a,True);box(x,y,z1+.03,g+.2,dp+.06,.06,'zinc' if 'zinc' in bpy.data.materials else 'metal_dark',a)
    else:
        z=H(x,y);z1=z+2.15;box(x,y,z+.75,g+.04,.28,2.8,'mur_moellon' if A['district']=='Vieux-Bourg' else A.get('_mur','stone'),a,True);box(x,y,z1+.05,g+.04,.42,.10,'stone',a)
(OUT/'plan_final.json').write_text(json.dumps({**plan,'buildings':[{k:v for k,v in b.items() if k[0]!='_'}|({'rangee':True} if '_rang' in b else {}) for b in plan['buildings']],'raccords':RACCORDS},separators=(',',':'),ensure_ascii=False,default=list))
(OUT/'personnalites.json').write_text(json.dumps([{'nom':plan['buildings'][i]['name'],'x':plan['buildings'][i]['center'][0],'y':plan['buildings'][i]['center'][1],'n':plan['buildings'][i]['floors'],'sig':signature(P,plan['buildings'][i]['floors']),**{k:P[k] for k in ('wv','fv','fen','ryt','toit','luc')}} for i,P in PERSO.items()],ensure_ascii=False))
# Add original tram shelter & café seating near actual historic streets using the plan's reusable assets.
# Reuse safe planning positions from the actual outdoor props, avoid adding into any building/road.
for p in plan['placements']:
    if p['district']=='Centre-ville' and p['name']=='poubelle' and rng.random()<.14:
        # small low detail bench adjacent to the existing sidewalk prop.
        xx=p['x']+1.2*math.cos(p['angle']);yy=p['y']+1.2*math.sin(p['angle'])
        q=_tnp(_roads,_TPt(xx,yy))[0];dress('old_bench',xx,yy,p['z'],math.degrees(math.atan2(q.y-yy,q.x-xx))+90,1,True,.9,long=True,street=True)
exec(compile((ROOT/'street.py').read_text(),'street.py','exec'))
exec(compile((ROOT/'dressing_extra.py').read_text(),'dressing_extra.py','exec'))
exec(compile((ROOT/'underpass.py').read_text(),'underpass.py','exec'))
exec(compile((ROOT/'railway.py').read_text(),'railway.py','exec'))
exec(compile((ROOT/'tidy.py').read_text(),'tidy.py','exec'))
exec(compile((ROOT/'placement.py').read_text(),'placement.py','exec'))
exec(compile((ROOT/'mobilier.py').read_text(),'mobilier.py','exec'))
exec(compile((ROOT/'ville2026.py').read_text(),'ville2026.py','exec'))
exec(compile((ROOT/'usure.py').read_text(),'usure.py','exec'))
print('BUILT GEOMETRY',len(visual),len(entries),len(placed),flush=True)
def export(path,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.hide_viewport=False;o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',object_types={'MESH','OTHER'},add_leaf_bones=False,bake_anim=False,path_mode='AUTO')
stats={'visual_triangles':sum(m.triangles for m in visual.values()),'collision_triangles':sum(m.triangles for m in collision.values()),'sectors':sorted(visual)}
sector_bounds={};bas=[]
for s in sorted(visual):
    vb=visual.pop(s);keep,gl,eau=Batch(),Batch(),Batch()
    remap={id(keep):{},id(gl):{},id(eau):{}}
    for f,m,uv in zip(vb.f,vb.mat,vb.uv):
        t=gl if m.startswith('glass') else eau if m=='eau_fleuve' else keep;rm=remap[id(t)];idx=[]
        for k in f:
            if k not in rm:rm[k]=len(t.v);t.v.append(vb.v[k])
            idx.append(rm[k])
        t.face(idx,m,uv)
    del vb
    xs=[v[0] for v in keep.v];ys=[v[1] for v in keep.v];zs=[v[2] for v in keep.v]
    sector_bounds[s]=[min(xs),min(ys),min(zs),max(xs),max(ys),max(zs)]
    obj=keep.mesh(s+'_visual',materials);export(OUT/'models'/f'{s}_visual.fbx',[obj]+labels[s])
    if eau.f:eau.mesh(s+'_eau',materials)
    for f in keep.f:
        q=[keep.v[k] for k in f[:3]]
        if max(v[2] for v in q)<-1.02 and (q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[1][1]-q[0][1])*(q[2][0]-q[0][0])>.2:bas.append([round(sum(v[j] for v in q)/3,2) for j in range(3)])
    if gl.f:
        go=gl.mesh(s+'_glass',materials);export(OUT/'models'/f'{s}_glass.fbx',[go]);go.hide_viewport=True
    if s in nuit:
        go=nuit.pop(s).mesh(s+'_nuit',materials);export(OUT/'models'/f'{s}_nuit.fbx',[go]);go.hide_viewport=True;go.hide_render=True
    if s in collision:
        co=collision.pop(s).mesh(s+'_collision');co.hide_render=True;export(OUT/'models'/f'{s}_collision.fbx',[co]);co.hide_viewport=True
    gc.collect()
(OUT/'bas.json').write_text(json.dumps(bas));(OUT/'cheminees.json').write_text(json.dumps(cheminees))
exec(compile((ROOT/'ville2026_export.py').read_text(),'ville2026_export.py','exec'));export_mobilier()
for n,(b,ca,co,dim) in props.items():
    obj=b.mesh(n,materials);export(OUT/'props'/f'{n}.fbx',[obj]);bpy.data.objects.remove(obj,do_unlink=True)
    if co=='box' and dim:
        pr=Batch();pr.box(0,0,dim[2]/2,*dim,'concrete');obj=pr.mesh(n+'_collision');export(OUT/'props'/f'{n}_collision.fbx',[obj]);bpy.data.objects.remove(obj,do_unlink=True)
# Door leaves in hinge-local coordinates. Static exports always omit leaves.
doorlist=[];templates={}
for i,e in enumerate(entries):
    a=e['angle'];x,y,z=e['door'];span=e['width'];h=e['height']-.035
    ds=e.get('ds','immeuble');dc=e.get('dc','wood')
    for sign in [1,-1]:
        w=span/2-.015;key=f'leaf_{int(span*100)}_{sign}_{ds}_{dc}'
        if key not in templates:
            leaf=Batch();cx_=sign*w/2
            if ds=='histo':
                # porte ancienne en bois peint : deux panneaux moulurés, pas de vitre
                leaf.box(cx_,0,h/2,w,.07,h,dc)
                for zz,hh in [(.55,.75),(h*.62,h*.5)]:
                    leaf.box(cx_,-.045,zz,w-.18,.03,hh,dc);leaf.box(cx_,-.05,zz+hh/2+.02,w-.14,.03,.04,'wood');leaf.box(cx_,-.05,zz-hh/2-.02,w-.14,.03,.04,'wood')
                leaf.cylinder(sign*(w-.09),-.104,1.05,.03,.12,'metal_rail')
            elif ds=='house':
                leaf.box(cx_,0,h/2,w,.065,h,dc);leaf.box(cx_,-.04,h*.62,.18 if w<.9 else w*.3,.03,h*.55,'glass_tint')
                leaf.cylinder(sign*(w-.085),-.104,1,.028,.32,'metal_rail')
            elif ds=='metal':
                leaf.box(cx_,0,h/2,w,.06,h,'metal_dark');leaf.box(cx_,-.04,.18,w-.1,.02,.3,'metal_rail')
                leaf.box(cx_,-.04,1.05,w*.6,.03,.05,'metal_rail')
            else:
                # vitrée (commerces, bureaux) ou porte d'immeuble à grand vitrage
                st=.07 if ds=='glass' else .11
                leaf.box(cx_,0,h/2,w*.98,.02,h-.1,'glass_tint')
                for su in (-1,1):leaf.box(cx_+su*(w/2-st/2),0,h/2,st,.06,h,'metal_dark')
                for zz in ([.06,h-.05] if ds=='glass' else [.15,h*.45,h-.06]):leaf.box(cx_,0,zz,w,.06,.12 if ds=='glass' else .2,'metal_dark')
                leaf.box(sign*(w-.12),-.06,1.05,.03,.04,.8 if ds=='glass' else .35,'metal_rail')
            ob=leaf.mesh(key,materials);export(OUT/'models'/(key+'.fbx'),[ob]);templates[key]=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
        o=bpy.data.objects.new(f'Porte_{i:03}_{sign}',templates[key]);scene.collection.objects.link(o)
        px,py=transform(x,y,a,-sign*(span/2-.006),.09);o.location=(px,py,z+.022)
        for frame,angle in [(1,a),(36,a+sign*math.pi/2)]:
            o.rotation_euler.z=angle;o.keyframe_insert(data_path='rotation_euler',frame=frame)
        doorlist.append(dict(entry=i,asset=key,hinge_m=list(o.location),closed_deg=math.degrees(a),delta_deg=90*sign))
(OUT/'doors.json').write_text(json.dumps(doorlist,indent=2));(OUT/'dressing.json').write_text(json.dumps(dressing));_ko=len(kit_items);kit_items+=[dict(k,m='kj_'+k['m'][3:]) for k in kit_items if k['m'].startswith('km_') and Path(f"/tmp/kit/fr/kj_{k['m'][3:]}.fbx").exists()];kit_items=[k for k in kit_items if k['m'] not in MURS_KIT or MURS_KIT[k['m']]['reste']];(OUT/'kit.json').write_text(json.dumps(kit_items));exec(compile((ROOT/'validation_export.py').read_text(),'validation_export.py','exec'));print('KIT ITEMS',len(kit_items),flush=True);scene.frame_end=36;scene.frame_set(36)
# Light model. Original geometry, actual renders. No source map recreation.
world=bpy.data.worlds.new('Estuaire — ciel lumineux');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.51,.64,.83,1);world.node_tree.nodes['Background'].inputs[1].default_value=.55
data=bpy.data.lights.new('Soleil','SUN');data.energy=3.4;data.angle=.13;sun=bpy.data.objects.new('Soleil',data);scene.collection.objects.link(sun);sun.rotation_euler=(math.radians(27),math.radians(-38),math.radians(-26))
def camera(n,loc,tgt,lens=45,ortho=None):
    d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=7000
    if ortho:d.type='ORTHO';d.ortho_scale=ortho
    return o
def street_camera(name,landmark):
    rec=next(b for b in plan['buildings'] if b['name']==landmark);x,y=rec['center'];a=rec['angle'];xx,yy=transform(x,y,a,-13,-rec['d']/2-14);tx,ty=transform(x,y,a,2,-rec['d']/2)
    return camera(name,(xx,yy,H(xx,yy)+2.05),(tx,ty,H(tx,ty)+3.6),35)
bridge_samples=[q for q in plan['bridge_runs'] if q[-1]=='Pont de l’Île']
bx,by,ba,bw,_,_=bridge_samples[len(bridge_samples)//3]
bridge_cam=camera('Ponts de l’île',(bx-math.sin(ba)*1.5,by+math.cos(ba)*1.5,H(bx,by)+2.25),(bx+math.cos(ba)*55-math.sin(ba)*11,by+math.sin(ba)*55+math.cos(ba)*11,6),30)
cameras={
 'overview':camera('Estuaire entier',(1400,-1700,2800),(0,0,0),ortho=1740),
 'island':camera('Île et quais',(500,-620,360),(0,-80,0),ortho=780),
 'historic':camera('Centre historique',(-310,40,120),(-190,180,0),ortho=240),
 'historic_street':street_camera('Rue ancienne','Banque du Fleuve'),
 'bridge':bridge_cam,
 'island_street':street_camera('Quartier de l’île','Hôpital du Levant'),
 'plaza':camera('Place de la Bourse',(-209,186,3.8),(-196,205,5.4),35)
}
scene.render.engine='CYCLES';scene.cycles.samples=5;scene.cycles.use_denoising=False;scene.render.resolution_x=1120;scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=87;scene.view_settings.view_transform='AgX';scene.camera=cameras['overview']
bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'river_city.blend'),compress=True)
manifest={**plan['manifest'],**stats,'accessible_ground_floors':counts['accessible'],'decorative_buildings':counts['decorative'],'prop_types':len(props),'physical_prop_placements':len(placed)}
manifest['sector_bounds']=sector_bounds;(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2));(OUT/'entrances.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2));(OUT/'props_catalogue.json').write_text(json.dumps({n:{'category':cat,'collision':co,'collision_dimensions_m':dim,'triangles':b.triangles}for n,(b,cat,co,dim) in props.items()},indent=2))
with (OUT/'placements.csv').open('w',newline='') as f:
    writer=csv.writer(f);writer.writerow(['prop','x_m','y_m','z_m','angle_radians','scale','district']);writer.writerows(placed)
print('RIVER_CITY_MANIFEST',json.dumps(manifest,ensure_ascii=False),flush=True)
if '--render' in sys.argv:
    shop=next(b for b in plan['buildings'] if b['use']=='cafe')
    def at(u,v,z):return (*transform(*shop['center'],shop['angle'],u,v-shop['d']/2),z)
    cameras['cafe']=camera('Café',at(-4,-9,1.67),at(0,0,2.8),30)
    for name in ['cafe','overview','island','historic_street']:
        cameraobj=cameras[name]
        scene.camera=cameraobj;scene.render.filepath=str(OUT/(name+'.jpg'));bpy.ops.render.render(write_still=True)
