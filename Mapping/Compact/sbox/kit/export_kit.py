import bpy,bmesh,json,math
from mathutils import Vector,Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath='/tmp/phm/modular_urban_apartments_facade/modular_urban_apartments_facade.fbx')
objs={o.name:o for o in bpy.context.scene.objects if o.type=='MESH'}
def bbox(o):
    bb=[o.matrix_world@Vector(c) for c in o.bound_box]
    return [min(v[i] for v in bb) for i in range(3)],[max(v[i] for v in bb) for i in range(3)]
def export(name,src,origin,planar=False,ratio=None,extra=None):
    me=src.data.copy();ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
    me.transform(src.matrix_world);me.transform(Matrix.Translation(-Vector(origin)))
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    if planar:
        m=ob.modifiers.new('d','DECIMATE');m.decimate_type='DISSOLVE';m.angle_limit=math.radians(2);bpy.ops.object.modifier_apply(modifier='d')
    if extra:
        me2=extra.data.copy();o2=bpy.data.objects.new(name+'_x',me2);bpy.context.scene.collection.objects.link(o2)
        me2.transform(extra.matrix_world);me2.transform(Matrix.Translation(-Vector(origin)))
        o2.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.join()
    if ratio:
        m=ob.modifiers.new('d','DECIMATE');m.ratio=ratio;bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.export_scene.fbx(filepath=f'/tmp/kit/models/{name}.fbx',use_selection=True,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',object_types={'MESH'},add_leaf_bones=False,bake_anim=False,path_mode='STRIP')
    me2=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    tris=sum(len(p.vertices)-2 for p in me2.polygons);bpy.data.objects.remove(ob);return tris
out={}
walls=[n for n in objs if n.startswith(('wall_window_','wall_door_window_'))]
for n in sorted(objs):
    if not n.startswith(('window_','door_window_')) or 'angled' in n:continue
    mn,mx=bbox(objs[n])
    cand=[]
    for w in walls:
        wmn,wmx=bbox(objs[w])
        if abs(wmn[1]-round(mn[1]+.2))<.3 and wmn[0]-.01<=mn[0]<wmn[0]+3 and -0.01<=mn[2]-wmn[2]<1:cand.append(w)
    if len(cand)!=1:print('PAIR?',n,cand);continue
    w=cand[0];wmn,_=bbox(objs[w]);o=(wmn[0],round(wmn[1]),wmn[2])
    t1=export('km_'+n,objs[w],o,planar=True,extra=objs[n]);t2=0
    out[n]={'wall':w,'tris':[t1,t2],'win_min_x':round(mn[0]-o[0],2),'win_w':round(mx[0]-mn[0],2)}
out['blank']={'tris':[export('kw_blank',objs['wall_standard_standard_01'],(-3,0,0),planar=True)]}
out['crown']={'tris':[export('kc_crown',objs['crown_standard_standard_01'],(-3,0,4))]}
out['crown_end']={'tris':[export('kc_crown_end',objs['crown_end_01'],(-24.1,0,4))]}
out['dado']={'tris':[export('kc_dado',objs['dado_standard_standard_01'],(-3,0,-1))]}
out['pier']={'tris':[export('kc_pier',objs['wall_pier_corner_01'],(-20,0,0),planar=True)]}
for k,v in out.items():print('KIT',k,v)
json.dump(out,open('/tmp/kit/kit.json','w'),indent=1)
