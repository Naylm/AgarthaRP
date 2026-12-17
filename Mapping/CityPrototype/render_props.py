"""Render actual created prop models in a catalogue scene. No stock/AI images."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT))
from props import catalogue
from geometry import Batch
OUT=ROOT/'generated'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'city.blend'))
scene=bpy.context.scene
materials={m.name:m for m in bpy.data.materials}
for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
items=catalogue();base=Batch()
for i,(name,(mesh,category,col,dim)) in enumerate(items.items()):
    x=(i%6-2.5)*8;y=(2.5-i//6)*8
    base.box(x,y,-.09,7.5,7.5,.18,'concrete',4)
    o=mesh.mesh(name,materials);o.location=(x,y,.01)
    txt=bpy.data.curves.new('text_'+name,'FONT');txt.body=name.replace('_',' ').upper();txt.align_x='CENTER';txt.size=.31;txt.extrude=.004
    label=bpy.data.objects.new('text_'+name,txt);scene.collection.objects.link(label);label.location=(x,y-3.1,.03);label.data.materials.append(materials['metal_dark'])
base.mesh('showcase_bases',materials)
d=bpy.data.lights.new('Sun','SUN');d.energy=3.;o=bpy.data.objects.new('Sun',d);scene.collection.objects.link(o);o.rotation_euler=(math.radians(30),math.radians(-38),math.radians(-30))
d=bpy.data.cameras.new('Camera');o=bpy.data.objects.new('Camera',d);scene.collection.objects.link(o);o.location=(22,-59,65);o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=65;d.clip_end=500;scene.camera=o
scene.render.resolution_x=1500;scene.render.resolution_y=1180;scene.cycles.samples=24;scene.render.filepath=str(OUT/'prop_catalogue.jpg');bpy.ops.render.render(write_still=True)
