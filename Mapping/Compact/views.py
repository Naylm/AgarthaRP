import bpy,json,math
from pathlib import Path
out=Path(__file__).parent/'generated'
bpy.ops.wm.open_mainfile(filepath=str(out/'river_city.blend'))
s=bpy.context.scene
shop=next(b for b in json.loads((out/'plan.json').read_text())['buildings'] if b['use']=='cafe' and b['district']=='Centre historique')
a=shop['angle'];x,y=shop['center']
for i,v in enumerate([-.29,.26]):
    l=bpy.data.lights.new('Suspension','POINT');l.energy=410;l.color=(1,.72,.48);l.shadow_soft_size=.6
    o=bpy.data.objects.new('Lumière café',l);s.collection.objects.link(o);o.location=(x-math.sin(a)*v*shop['d'],y+math.cos(a)*v*shop['d'],3)
from mathutils import Vector
def at(u,v,z):
    v-=shop["d"]/2
    return Vector((x+math.cos(a)*u-math.sin(a)*v,y+math.sin(a)*u+math.cos(a)*v,z))
c=bpy.data.objects.new("Café",bpy.data.cameras.new("Café"));s.collection.objects.link(c);c.location=at(-3,-7,1.66);c.rotation_euler=(at(0,0,2.1)-c.location).to_track_quat("-Z","Y").to_euler();c.data.lens=32;c.data.clip_end=4000
s.camera=bpy.data.objects['Café'];s.cycles.samples=24;s.cycles.use_denoising=False
for f,n in [(1,'ferme'),(36,'ouvert')]:
    s.frame_set(f);s.render.filepath=str(out/(n+'.jpg'));bpy.ops.render.render(write_still=True)
