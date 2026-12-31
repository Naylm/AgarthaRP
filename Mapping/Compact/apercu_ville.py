# Aperçu réaliste hors s&box : python3 sbox/run_bpy.py apercu_ville.py cameras.json  (façades, textures et mobilier réels ; arbres et voitures schématiques)
import bpy,sys,json,math,random
from mathutils import Vector
from pathlib import Path
import numpy as np
G=Path(__file__).resolve().parent/'generated';cams=json.load(open(sys.argv[-1]))
bpy.ops.wm.open_mainfile(filepath=str(G/'river_city.blend'));s=bpy.context.scene
for o in s.objects:
    if '_collision' in o.name or o.type=='LIGHT':o.hide_render=True
# textures Poly Haven comme dans pack_sbox.py
src=(G.parent/'sbox/pack_sbox.py').read_text();i=src.index("PH={");j=src.index("(MAT/'ph').mkdir");exec(src[i:j])
import json as _js;ECH=_js.loads(Path('/tmp/phcache/echelle.json').read_text())
def ph(mat,slug,tint,scale=1.0):
    scale/=ECH.get(slug.split('/')[-1],1);rs='/tmp/phcache/enduit' if '/enduit' in slug else slug
    mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();N=nt.nodes.new;L=nt.links.new
    out=N('ShaderNodeOutputMaterial');p=N('ShaderNodeBsdfPrincipled');L(p.outputs[0],out.inputs[0]);tc=N('ShaderNodeTexCoord');mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,)*3;L(tc.outputs['UV'],mp.inputs[0])
    def im(f,nc):
        t=N('ShaderNodeTexImage');t.image=bpy.data.images.load(f,check_existing=True);t.image.colorspace_settings.name='Non-Color' if nc else 'sRGB';L(mp.outputs[0],t.inputs[0]);return t
    c=im(slug+'_color.jpg',0);mx=N('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[2].default_value=(*tint,1);L(c.outputs[0],mx.inputs[1]);L(mx.outputs[0],p.inputs['Base Color'])
    L(im(rs+'_rough.jpg',1).outputs[0],p.inputs['Roughness']);nm=N('ShaderNodeNormalMap');L(im(rs+'_normal.jpg',1).outputs[0],nm.inputs['Color']);L(nm.outputs[0],p.inputs['Normal'])
def infos(m):
    mx=[n for n in m.node_tree.nodes if n.type=='MIX_RGB'];p=m.node_tree.nodes.get('Principled BSDF');return (mx[0].inputs[0].default_value,list(mx[0].inputs[2].default_value)[:3]) if mx else (0,list(p.inputs[0].default_value)[:3])
lin=lambda t:[x**2.2 for x in t]
for m in list(bpy.data.materials):
    n=m.name;slug=PH.get(n) or ('enduit' if n in PLASTER else None)
    if n.startswith('glass') or n=='win_dark':
        p=m.node_tree.nodes['Principled BSDF'];p.inputs[0].default_value=(.012,.017,.02,1);p.inputs['Metallic'].default_value=0;p.inputs['Roughness'].default_value=.04;p.inputs['Alpha'].default_value=1 if n=='win_dark' else .22;continue
    if not slug or not m.use_nodes:continue
    k,tc=infos(m)
    tint=[min(1,((1-k)+k*x)**(1/1.4)) for x in tc] if n in TINTED and k else [.55,.45,.42] if n=='brick_dark' else [min(1,x**(1/1.6)) for x in tc] if n in COLORTINT else [1,1,1]
    ph(m,'/tmp/phcache/'+slug,lin(tint))
for m_ in bpy.data.materials:
    if m_.name in ('water','eau_fleuve'):m_.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.052,.060,.036,1);m_.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.07
if 'patine' in bpy.data.materials:
    m=bpy.data.materials['patine'];m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.95
    for f_,s_ in (('color','Base Color'),('trans','Alpha')):
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'/tmp/phcache/patine_{f_}.png');nt.links.new(t.outputs[0],p.inputs[s_])
import sys as _sys;_sys.path.insert(0,str(G.parent/'sbox'));import finitions as FIN
def peindre(m,rgb,g):
    import os;f=f"/tmp/apercu/peint_{m.name.replace('.','_')}.jpg";os.makedirs('/tmp/apercu',exist_ok=True);FIN.colorer(rgb,g,f);nt=m.node_tree;p=nt.nodes['Principled BSDF'];N=nt.nodes.new
    t=N('ShaderNodeTexImage');t.image=bpy.data.images.load(f);t.image.reload();nt.links.new(t.outputs[0],p.inputs['Base Color'])
    t=N('ShaderNodeTexImage');t.image=bpy.data.images.load(FIN.relief(g),check_existing=True);t.image.colorspace_settings.name='Non-Color';q=N('ShaderNodeNormalMap');nt.links.new(t.outputs[0],q.inputs['Color']);nt.links.new(q.outputs[0],p.inputs['Normal'])
for m in list(bpy.data.materials):
    if m.name in ('sol','flaque'):
        m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.86 if m.name=='sol' else .03
        for f_,s_ in (('color','Base Color'),('trans','Alpha')):
            t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'/tmp/phcache/{m.name}_{f_}.png');nt.links.new(t.outputs[0],p.inputs[s_])
    elif FIN.genre(m.name) and m.name not in PH and m.use_nodes and not any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes):
        c_=m.node_tree.nodes['Principled BSDF'].inputs[0].default_value;peindre(m,[255*min(1,x)**(1/2.2) for x in c_[:3]],FIN.genre(m.name))
near=lambda x,y,r=75:any(math.hypot(x-c[1][0],y-c[1][1])<r or math.hypot(x-c[2][0],y-c[2][1])<r for c in cams)
def load(f):
    b=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(f));ob=[o for o in bpy.data.objects if o not in b][0];me=ob.data;me.transform(ob.matrix_world);bpy.data.objects.remove(ob);return me
inst=lambda me,x,y,z,yaw,sc=(1,1,1):(lambda o:(s.collection.objects.link(o),setattr(o,'location',(x,y,z)),setattr(o,'rotation_euler',(0,0,math.radians(yaw))),setattr(o,'scale',sc)))(bpy.data.objects.new('i',me))
# façades françaises (kit_francais.py) avec les mêmes teintes que kitpack.py
from PIL import Image
km={};C='/tmp/phcache/';_t=(G.parent/'sbox/kit/kitpack.py').read_text();exec(_t[_t.index("WALLS={"):_t.index("def kit_model_name")])
def uni(n,rgb,r=.5,me=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs[0].default_value=(*[(c/255)**2.2 for c in rgb],1);q.inputs['Roughness'].default_value=r;q.inputs['Metallic'].default_value=me;return m
def verre(n):
    m=uni(n,(26,32,36),.04);m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.62;return m
_moy={}
def kmat(a,wv,fv):
    k={'fr_mur':'w_'+wv,'fr_volet':'v_'+fv,'fr_menuiserie':'n_'+fv}.get(a,a)
    if k in km:return km[k]
    if a=='fr_mur':
        w=WALLS[wv];m=bpy.data.materials.new(k)
        if isinstance(w,tuple):ph(m,C+'enduit_'+wv,(1,1,1))
        else:ph(m,C+w,(1,1,1))
    elif a in('fr_beton','fr_bois','fr_brique','fr_tuile'):m=bpy.data.materials.new(k);ph(m,C+{'fr_beton':'beton','fr_bois':'bardage','fr_brique':'brique_unie','fr_tuile':'terre_cuite'}[a],(1,1,1))
    elif a=='fr_pierre':m=bpy.data.materials.new(k);ph(m,C+'pierre_lisse',(1,1,1))
    elif a=='fr_volet':m=uni(k,FRAMES[fv][0],.62)
    elif a=='fr_menuiserie':m=uni(k,FRAMES[fv][1],.42)
    elif a=='fr_verre':m=verre(k)
    else:m=uni(k,*{'fr_fer':((34,36,38),.45,.3),'fr_rideau':((226,222,212),.95),'fr_zinc':((142,148,152),.38,.7),'fr_alu':((66,69,73),.4,.3),'fr_store':((214,212,204),.7),'fr_feuille':((74,98,44),.75),'fr_fleur':((168,120,176),.8)}[a])
    if a in('fr_volet','fr_menuiserie','fr_fer','fr_zinc','fr_alu','fr_store'):peindre(m,{'fr_volet':FRAMES[fv][0],'fr_menuiserie':FRAMES[fv][1],'fr_fer':(34,36,38),'fr_zinc':(142,148,152),'fr_alu':(66,69,73)}.get(a,(214,212,204)),FIN.genre(a+'_'))
    km[k]=m;return m
cache={};n=0
for k in json.load(open(G/'kit.json')):
    if not near(k['x'],k['y']):continue
    key=(k['m'],k['wv'],k['fv'])
    if key not in cache:
        if k['m'] not in cache:cache[k['m']]=load(f"/tmp/kit/fr/{k['m']}.fbx")
        me=cache[k['m']].copy()
        for i,sl in enumerate(me.materials):me.materials[i]=kmat(sl.name.split('.')[0],k['wv'],k['fv'])
        cache[key]=me
    inst(cache[key],k['x'],k['y'],k['z'],k['yaw'],(k['sx'],1,k['sz']));n+=1
mob={}
for o in json.load(open(G/'mobilier.json'))['objets']:
    if near(o['x'],o['y'],90):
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
    r=random.Random(int(R*10));bm=bmesh.new();hb=h*.32
    def branche(p,q,a,b):
        d=(q-p);u=d.orthogonal().normalized();w=d.cross(u).normalized();A=[bm.verts.new(p+(u*math.cos(t)+w*math.sin(t))*a) for t in [k*math.pi/3 for k in range(6)]];B=[bm.verts.new(q+(u*math.cos(t)+w*math.sin(t))*b) for t in [k*math.pi/3 for k in range(6)]]
        for k in range(6):bm.faces.new((A[k],A[(k+1)%6],B[(k+1)%6],B[k]))
    uvl=bm.loops.layers.uv.new('UVMap');e=max(.05,h*.018)
    if R>2:branche(Vector((0,0,-.1)),Vector((.1,0,hb*1.3)),e*1.5,e)
    bq=[]
    for _ in range(int(26+R*14)):
        d=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,.9))).normalized()*r.uniform(.35,.92);bq.append((Vector((d.x*R,d.y*R,hb+(h-hb)*(.5+d.z*.5))),R*r.uniform(.20,.34)))
    if R>2:
        for c,_ in bq[::4]:branche(Vector((.05,0,hb*r.uniform(.7,1.25))),c,e*.45,e*.12)
    for c,q in bq:
        for _ in range(int(80 if R>2 else 40)):   # rameaux feuillus : deux cartes transparentes croisées
            d=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized();p=c+d*q*r.uniform(.45,1);v=(d+Vector((r.gauss(0,.5),r.gauss(0,.5),r.gauss(0,.5)+.15))).normalized();L=r.uniform(.38,.62)*(1 if R>2 else .6);u=v.orthogonal().normalized();k=v.cross(u);t=r.uniform(0,3.14);mi=1+(r.random()<.5)
            for tt in (t,t+1.57):
                e_=(u*math.cos(tt)+k*math.sin(tt))*L*.5;f=bm.faces.new([bm.verts.new(z) for z in (p-e_-v*L*.4,p+e_-v*L*.4,p+e_+v*L*.6,p-e_+v*L*.6)]);f.material_index=mi
                for lo,co in zip(f.loops,((0,0),(1,0),(1,1),(0,1))):lo[uvl].uv=co
    me=bpy.data.meshes.new('t');bm.to_mesh(me);[me.materials.append(m) for m in (tr,fe,fe2)];return me
fe2=mat('fe2',(.10,.17,.045))
os_=__import__('os');sys_=__import__('sys')
exec(compile((G.parent/'sbox/rameau.py').read_text().split("if __name__")[0],'rameau.py','exec'))
for k_,m_ in enumerate((fe,fe2)):
    f_=f'/tmp/phcache/rameau_{k_}.png'
    if not os_.path.exists(f_):rameau(f_,5+k_)
    m_.use_nodes=True;nt=m_.node_tree;nt.nodes.clear();N=nt.nodes.new;t=N('ShaderNodeTexImage');t.image=bpy.data.images.load(f_);b=N('ShaderNodeBsdfPrincipled');b.inputs['Roughness'].default_value=.6;tl=N('ShaderNodeBsdfTranslucent');mx=N('ShaderNodeMixShader');mx.inputs[0].default_value=.35;tp=N('ShaderNodeBsdfTransparent');al=N('ShaderNodeMixShader');o_=N('ShaderNodeOutputMaterial');L_=nt.links.new
    L_(t.outputs[0],b.inputs[0]);L_(t.outputs[0],tl.inputs[0]);L_(b.outputs[0],mx.inputs[1]);L_(tl.outputs[0],mx.inputs[2]);L_(t.outputs[1],al.inputs[0]);L_(tp.outputs[0],al.inputs[1]);L_(mx.outputs[0],al.inputs[2]);L_(al.outputs[0],o_.inputs[0])
def boxes(L,m):
    bm=bmesh.new()
    for x,y,z,w,d,h in L:
        q=bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,verts=q['verts'],vec=(w,d,h));bmesh.ops.translate(bm,verts=q['verts'],vec=(x,y,z))
    me=bpy.data.meshes.new('b');bm.to_mesh(me);me.materials.append(m);return me
TR={'tree_oak_big_a':(7,12),'tree_oak_big_b':(6,11),'oak_tree_3':(3.2,7),'tree_oak_medium_a':(4.5,9),'tree_oak_small_a':(2.8,6),'pine_shrub_tall_a':(.9,4),'pine_shrub_tall_b':(1,4),'beech_bush_large':(1.8,2),'beech_bush_medium':(1.3,1.5)}
P={k:tree(*v) for k,v in TR.items()};P['vista_car']=P['vista_pickup']=boxes([(0,0,.62,4.2,1.75,.65),(-.2,0,1.2,2.3,1.6,.55)],ca);P['street_lamp_tall']=boxes([(0,0,3.75,.12,.12,7.5),(.6,0,7.45,1.3,.2,.1)],la);P['street_lamp_short']=boxes([(0,0,2.3,.1,.1,4.4),(0,0,4.45,.3,.3,.4)],la)
for d in json.load(open(G/'dressing.json')):
    if d['kind'] in P and near(d["x"],d["y"],170):inst(P[d['kind']],d['x'],d['y'],d['z'],d['yaw'],(d['scale'],)*3)
w=bpy.data.worlds.new('Ciel');s.world=w;w.use_nodes=True;nt=w.node_tree;sk=nt.nodes.new('ShaderNodeTexSky')
for a,v in (('sky_type','MULTIPLE_SCATTERING'),('sun_elevation',math.radians(38)),('sun_rotation',math.radians(150)),('sun_disc',False),('air_density',1.0),('aerosol_density',1.6)):
    try:setattr(sk,a,v)
    except Exception as e:print('ciel',a,e)
nt.links.new(sk.outputs[0],nt.nodes['Background'].inputs[0]);nt.nodes['Background'].inputs[1].default_value=.16
l=bpy.data.lights.new('S','SUN');l.energy=4.0;l.angle=.0095;l.color=(1,.93,.82);o=bpy.data.objects.new('S',l);s.collection.objects.link(o);o.rotation_euler=(math.radians(52),0,math.radians(30))
import os
if os.environ.get('NUIT'):    # ambiance de nuit : ciel étoilé, lune, lampadaires de la scène, fenêtres allumées
    nt.nodes.clear();en=nt.nodes.new('ShaderNodeTexEnvironment');en.image=bpy.data.images.load('/tmp/hdri/ciel_nuit.exr');bg=nt.nodes.new('ShaderNodeBackground');ow=nt.nodes.new('ShaderNodeOutputWorld');nt.links.new(en.outputs[0],bg.inputs[0]);nt.links.new(bg.outputs[0],ow.inputs[0]);bg.inputs[1].default_value=1.6
    l.energy=.10;l.color=(.55,.70,1)
    for ob in bpy.data.objects:
        if ob.name.split('.')[0].endswith('_nuit'):ob.hide_render=False;ob.hide_viewport=False
    m=bpy.data.materials['lum_nuit'];p=m.node_tree.nodes['Principled BSDF'];t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load('/tmp/phcache/fenetre_nuit.png');m.node_tree.links.new(t.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=1.1
    def _lampes(o,px=0,py=0,pz=0):
        q=[float(v) for v in o.get('Position','0,0,0').split(',')];q=[q[0]+px,q[1]+py,q[2]+pz]
        for c in o.get('Components') or []:
            if c['__type']=='Sandbox.PointLight' and near(q[0]/39.37,q[1]/39.37,60):
                pl=bpy.data.lights.new('L','POINT');pl.energy=230;pl.color=(1,.72,.42);pl.shadow_soft_size=.12;oo=bpy.data.objects.new('L',pl);oo.location=[v/39.37 for v in q];s.collection.objects.link(oo)
        for e in o.get('Children') or []:_lampes(e,*q)
    for o_ in json.load(open('/tmp/pkg/my_project/Assets/scenes/estuaire.scene'))['GameObjects']:_lampes(o_)
s.render.engine='CYCLES';s.cycles.samples=28;s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.cycles.transparent_max_bounces=24;s.render.resolution_x=1000;s.render.resolution_y=580;s.view_settings.exposure=.0;s.view_settings.look='AgX - Medium High Contrast'
# comme s&box : l'envers des faces est invisible (une face retournée se voit donc tout de suite)
for m in bpy.data.materials:
    if not m.use_nodes or m.name.startswith(('fe','tr')) :continue
    nt=m.node_tree;o=next((q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'),None)
    if m.name.startswith('lum_') and 'Principled BSDF' in nt.nodes:q=nt.nodes['Principled BSDF'];q.inputs['Emission Color'].default_value=q.inputs[0].default_value;q.inputs['Emission Strength'].default_value=6 if m.name=='lum_vitrine' else 1
    if not o or not o.inputs[0].links:continue
    f=o.inputs[0].links[0].from_socket;g=nt.nodes.new('ShaderNodeNewGeometry');t=nt.nodes.new('ShaderNodeBsdfTransparent');x=nt.nodes.new('ShaderNodeMixShader');nt.links.new(g.outputs['Backfacing'],x.inputs[0]);nt.links.new(f,x.inputs[1]);nt.links.new(t.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0])
s.cycles.transparent_max_bounces=16
print('INST',n)
for nm,loc,tgt,lens in cams:
    d=bpy.data.cameras.new(nm);c=bpy.data.objects.new(nm,d);s.collection.objects.link(c);c.location=loc;c.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=7000;s.camera=c;s.render.filepath=f'/tmp/apercu/{nm}.jpg';bpy.ops.render.render(write_still=True)
