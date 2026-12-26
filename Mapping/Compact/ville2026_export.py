# Conversion des modèles de mobilier.py en objets Blender finis : arêtes chanfreinées et ombrage lissé par angle.
import bmesh as _bm


def model_object(name, bevel=.004):
    b = MOBILIER[name][0]()
    ob = b.mesh('mob_' + name, materials); me = ob.data
    bm = _bm.new(); bm.from_mesh(me)
    _bm.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(me); bm.free(); me.update()
    if bevel and not name.startswith(('terrasse', 'velo', 'station_velos', 'etal', 'pots', 'kiosque', 'potager', 'corde')):   # objets fins ou nombreux : pas de chanfrein
        m = ob.modifiers.new('chanfrein', 'BEVEL'); m.width = bevel; m.segments = 1; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(50); m.use_clamp_overlap = True; m.harden_normals = False
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
    if ob.modifiers: bpy.ops.object.modifier_apply(modifier='chanfrein')
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
    return ob


def export_mobilier():
    """Un FBX rendu et un FBX de collision (boîtes) par modèle utilisé, puis les positions dans mobilier.json."""
    d = OUT / 'mobilier'; d.mkdir(exist_ok=True)
    for f in d.glob('*.fbx'): f.unlink()
    info = {}
    for n in sorted({o['m'] for o in own}):
        ob = model_object(n)
        for sl in ob.material_slots: sl.material.use_fake_user = True
        info[n] = {'triangles': sum(len(p.vertices) - 2 for p in ob.data.polygons), 'taille_m': [round(v, 2) for v in ob.dimensions]}
        export(d / f'mob_{n}.fbx', [ob]); bpy.data.objects.remove(ob, do_unlink=True)
        c = Batch()
        for x, y, z, w, p, h in MOBILIER[n][1]: c.box(x, y, z, w, p, h, 'concrete')
        co = c.mesh(f'mob_{n}_col'); export(d / f'mob_{n}_col.fbx', [co]); bpy.data.objects.remove(co, do_unlink=True)
    (OUT / 'mobilier.json').write_text(json.dumps({'modeles': info, 'objets': own}, ensure_ascii=False))
    print('MOBILIER', len(info), 'modèles', len(own), 'objets', sum(info[o['m']]['triangles'] for o in own), 'triangles', flush=True)
