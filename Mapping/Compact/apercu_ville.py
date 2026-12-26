# Aperçu réaliste hors s&box : python3 sbox/run_bpy.py apercu_ville.py cameras.json  (façades, textures et mobilier réels ; arbres et voitures schématiques)
import bpy,sys,json,math,random
from mathutils import Vector
from pathlib import Path
import numpy as np
G=Path('/home/claude/agartharp/Mapping/Compact/generated');cams=json.load(open(sys.argv[sys.argv.index('--')+1]))
bpy.ops.wm.open_mainfile(filepath=str(G/'river_city.blend'));s=bpy.context.scene
for o in s.objects:
    if '_collision' in o.name or o.type=='LIGHT':o.hide_render=True
# textures Poly Haven comme dans pack_sbox.py
src=(G.parent/'sbox/pack_sbox.py').read_text();i=src.index("PH={");j=src.index("(MAT/'ph').mkdir");exec(src[i:j])
def ph(mat,slug,tint,scale=1.0):
    mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();N=nt.nodes.new;L=nt.links.new
    out=N('ShaderNodeOutputMaterial');p=N('ShaderNodeBsdfPrincipled');L(p.outputs[0],out.inputs[0]);tc=N('ShaderNodeTexCoord');mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,)*3;L(tc.outputs['UV'],mp.inputs[0])
    def im(f,nc):
        t=N('ShaderNodeTexImage');t.image=bpy.data.images.load(f,check_existing=True);t.image.colorspace_settings.name='Non-Color' if nc else 'sRGB';L(mp.outputs[0],t.inputs[0]);return t
    c=im(slug+'_color.jpg',0);mx=N('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[2].default_value=(*tint,1);L(c.outputs[0],mx.inputs[1]);L(mx.outputs[0],p.inputs['Base Color'])
    L(im(slug+'_rough.jpg',1).outputs[0],p.inputs['Roughness']);nm=N('ShaderNodeNormalMap');L(im(slug+'_normal.jpg',1).outputs[0],nm.inputs['Color']);L(nm.outputs[0],p.inputs['Normal'])
def infos(m):
    mx=[n for n in m.node_tree.nodes if n.type=='MIX_RGB'];p=m.node_tree.nodes.get('Principled BSDF');return (mx[0].inputs[0].default_value,list(mx[0].inputs[2].default_value)[:3]) if mx else (0,list(p.inputs[0].default_value)[:3])
lin=lambda t:[x**2.2 for x in t]
for m in list(bpy.data.materials):
    n=m.name;slug=PH.get(n) or ('painted_plaster_wall' if n in PLASTER else None)
    if n.startswith('glass') or n=='win_dark':
        p=m.node_tree.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.05;continue
    if not slug or not m.use_nodes:continue
    k,tc=infos(m)
    tint=[min(1,((1-k)+k*x)**(1/1.4)) for x in tc] if n in TINTED and k else [.55,.45,.42] if n=='brick_dark' else [min(1,x**(1/1.6)) for x in tc] if n in COLORTINT else [1,1,1]
    ph(m,'/tmp/phcache/'+slug,lin(tint))
near=lambda x,y,r=85:any(math.hypot(x-c[1][0],y-c[1][1])<r or math.hypot(x-c[2][0],y-c[2][1])<r for c in cams)
def load(f):
    b=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(f));ob=[o for o in bpy.data.objects if o not in b][0];me=ob.data;me.transform(ob.matrix_world);bpy.data.objects.remove(ob);return me
inst=lambda me,x,y,z,yaw,sc=(1,1,1):(lambda o:(s.collection.objects.link(o),setattr(o,'location',(x,y,z)),setattr(o,'rotation_euler',(0,0,math.radians(yaw))),setattr(o,'scale',sc)))(bpy.data.objects.new('i',me))
# façades
exec((G.parent/'sbox/kit/kitpack.py').read_text().split("def kit_model_name")[0]);T='/tmp/phm/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_';W='/tmp/w/kt';Path(W).mkdir(exist_ok=True)
from PIL import Image
for t in ('plaster','trim_01','trim_02','objects'):
    for a,b in (('diff','color'),('nor_gl','normal'),('rough','rough')):
        if not Path(f'{W}/{t}_{b}.jpg').exists():Image.open(f'{T}{t}_{a}_2k.png').convert('RGB').resize((1024,1024)).save(f'{W}/{t}_{b}.jpg')
km={}
def mk(n,slug,tint=(1,1,1),sc=1):
    if n not in km:km[n]=bpy.data.materials.new('K_'+n);ph(km[n],slug,tint,sc)
    return km[n]
def tone(rgb,base):return [min(1.6,(c/255)**2.2/base) for c in rgb]
gl=bpy.data.materials.new('K_glass');gl.use_nodes=True;p=gl.node_tree.nodes['Principled BSDF'];p.inputs[0].default_value=(.03,.045,.05,1);p.inputs['Roughness'].default_value=.05
cache={};n=0
for k in json.load(open(G/'kit.json')):
    if not near(k['x'],k['y']):continue
    key=(k['m'],k['wv'],k['fv'])
    if key not in cache:
        if k['m'] not in cache:cache[k['m']]=load(f"/tmp/kit/models/{k['m']}.fbx")
        me=cache[k['m']].copy();w=WALLS[k['wv']];f=FRAMES[k['fv']]
        for i,sl in enumerate(me.materials):
            a=sl.name.split('.')[0].replace('modular_urban_apartments_facade_','')
            if 'plaster' in a:me.materials[i]=mk('w'+k['wv'],W+'/plaster' if not isinstance(w,str) else '/tmp/phcache/'+w,tone(w,.55) if isinstance(w,tuple) else (1,1,1),1.5 if isinstance(w,str) else 1)
            elif 'trim' in a:me.materials[i]=mk(a[-7:],W+'/'+('trim_01' if '01' in a else 'trim_02'),(1.5,1.45,1.35))
            elif 'glass' in a:me.materials[i]=gl
            else:me.materials[i]=mk('f'+k['fv'],W+'/objects',tone(f,.25) if f else (1,1,1))
        cache[key]=me
    inst(cache[key],k['x'],k['y'],k['z'],k['yaw'],(k['sx'],1,k['sz']));n+=1
mob={}
for o in json.load(open(G/'mobilier.json'))['objets']:
    if near(o['x'],o['y'],170):
        if o['m'] not in mob:
            me=mob[o['m']]=load(G/f"mobilier/mob_{o['m']}.fbx")
            for i,sl in enumerate(me.materials):
                b=sl.name.split('.')[0]
                if b in bpy.data.materials:me.materials[i]=bpy.data.materials[b]
        inst(mob[o['m']],o['x'],o['y'],o['z'],o['yaw'])
# arbres, voitures, lampadaires du catalogue : silhouettes de contrôle (les vrais modèles viennent de s&box)
import bmesh
def mat(n,c,r=.8):
    m=bpy.data.materials.new(n);m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs[0].default_value=(*c,1);q.inputs['Roughness'].default_value=r;return m
fe,tr,ca,la=mat('fe',(.06,.13,.035)),mat('tr',(.10,.07,.045)),mat('ca',(.25,.27,.30),.25),mat('la',(.05,.055,.06),.4)
def tree(R,h):
    r=random.Random(int(R*10));bm=bmesh.new();bmesh.ops.create_cone(bm,segments=8,radius1=.22,radius2=.12,depth=h*.6);bmesh.ops.translate(bm,verts=bm.verts,vec=(0,0,h*.3));nt=len(bm.faces)
    for _ in range(520):
        d=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized()*r.uniform(.55,1);c=Vector((d.x*R,d.y*R,h*.66+d.z*h*.33));a=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized()*R*.13;b=a.orthogonal().normalized()*R*.11
        bm.faces.new([bm.verts.new(c+q) for q in (a,b,-a,-b)]).material_index=1
    me=bpy.data.meshes.new('t');bm.to_mesh(me);me.materials.append(tr);me.materials.append(fe);return me
def boxes(L,m):
    bm=bmesh.new()
    for x,y,z,w,d,h in L:
        q=bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,verts=q['verts'],vec=(w,d,h));bmesh.ops.translate(bm,verts=q['verts'],vec=(x,y,z))
    me=bpy.data.meshes.new('b');bm.to_mesh(me);me.materials.append(m);return me
TR={'tree_oak_big_a':(7,12),'tree_oak_big_b':(6,11),'oak_tree_3':(3.2,7),'tree_oak_medium_a':(4.5,9),'tree_oak_small_a':(2.8,6),'pine_shrub_tall_a':(.9,4),'pine_shrub_tall_b':(1,4),'beech_bush_large':(1.8,2),'beech_bush_medium':(1.3,1.5)}
P={k:tree(*v) for k,v in TR.items()};P['vista_car']=P['vista_pickup']=boxes([(0,0,.62,4.2,1.75,.65),(-.2,0,1.2,2.3,1.6,.55)],ca);P['street_lamp_tall']=boxes([(0,0,3.75,.12,.12,7.5),(.6,0,7.45,1.3,.2,.1)],la);P['street_lamp_short']=boxes([(0,0,2.3,.1,.1,4.4),(0,0,4.45,.3,.3,.4)],la)
for d in json.load(open(G/'dressing.json')):
    if d['kind'] in P and near(d['x'],d['y'],260):inst(P[d['kind']],d['x'],d['y'],d['z'],d['yaw'],(d['scale'],)*3)
w=s.world;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.68,.88,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9
l=bpy.data.lights.new('S','SUN');l.energy=4.2;l.angle=.02;l.color=(1,.94,.84);o=bpy.data.objects.new('S',l);s.collection.objects.link(o);o.rotation_euler=(math.radians(50),0,math.radians(20))
s.render.engine='CYCLES';s.cycles.samples=28;s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.render.resolution_x=1000;s.render.resolution_y=580;s.view_settings.exposure=.3
print('INST',n)
for nm,loc,tgt,lens in cams:
    d=bpy.data.cameras.new(nm);c=bpy.data.objects.new(nm,d);s.collection.objects.link(c);c.location=loc;c.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=7000;s.camera=c;s.render.filepath=f'/tmp/w/{nm}.jpg';bpy.ops.render.render(write_still=True)
