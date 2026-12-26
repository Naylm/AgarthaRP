import bpy,json
bpy.ops.wm.open_mainfile(filepath=__import__('os').environ.get('ESTUAIRE_GEN','/home/user/AgarthaRP/Mapping/Compact/generated')+'/river_city.blend')
used=set()
for o in bpy.data.objects:
    for s in getattr(o,'material_slots',[]):
        if s.material:used.add(s.material.name)
used|={m.name for m in bpy.data.materials if m.use_fake_user}   # matériaux du mobilier instancié
out={}
for m in bpy.data.materials:
    if m.name not in used:continue
    p=m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
    info={'color':list(p.inputs['Base Color'].default_value)[:3] if p else list(m.diffuse_color)[:3]}
    if p:info['rough']=p.inputs['Roughness'].default_value;info['metal']=p.inputs['Metallic'].default_value;info['alpha']=p.inputs['Alpha'].default_value
    imgs=[n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image] if m.use_nodes else []
    mix=[n for n in m.node_tree.nodes if n.type=='MIX_RGB'] if m.use_nodes else []
    info['k']=mix[0].inputs[0].default_value if mix else 0
    info['tint']=list(mix[0].inputs[2].default_value)[:3] if mix else None
    info['imgs']=imgs;out[m.name]=info
print('MATS',json.dumps(out))
