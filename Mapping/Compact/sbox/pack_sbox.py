import json,shutil,uuid,os
from pathlib import Path
from PIL import Image
SRC=Path('/home/user/AgarthaRP/Mapping/Compact/generated');OUT=Path('/tmp/pkg/my_project');shutil.rmtree(OUT,ignore_errors=True)
M=OUT/'Assets/models/estuaire';MAT=OUT/'Assets/materials/estuaire';SC=OUT/'Assets/scenes'
for d in (M,MAT,MAT/'solid',SC):d.mkdir(parents=True,exist_ok=True)
SCALE=39.37
mats=json.load(open('/tmp/tools/mats.json'))
ORIG={'asphalt','brick','concrete','paving','plaster','roof','soil','wood'}
for png in (SRC/'materials').glob('*.png'):shutil.copy(png,MAT/png.name)
PH={'asphalt':'asphalt_02','paving':'pavement_02','concrete':'concrete_floor_02','grey':'concrete_floor_02','floor_dark':'concrete_floor_02',
 'brick':'brick_wall_02','brick_dark':'brick_wall_02','roof':'grey_roof_tiles','slate':'roof_slates_02','terracotta':'clay_roof_tiles_02',
 'grass':'leafy_grass','soil':'leafy_grass','field':'sparse_grass','wood':'brown_planks_08','parquet':'wood_floor','floor_tile':'floor_tiles_06','stone':'white_stucco'}
PLASTER={'plaster','cream','ochre','rose','sage','bluegrey','whitewash','sun_yellow','ochre_wall','int_white','int_beige','int_blue','int_green','int_rose'}
TINTED={'brick_dark','stone'}|PLASTER
(MAT/'ph').mkdir(exist_ok=True)
def vmat(name,info):
    c=info['color'];imgs=info['imgs']
    slug=PH.get(name) or ('painted_plaster_wall' if name in PLASTER else None)
    if slug:
        for suf in ('color','normal','rough'):shutil.copy(f'/tmp/phcache/{slug}_{suf}.jpg',MAT/'ph'/f'{slug}_{suf}.jpg')
        k=info.get('k',0);tc=info.get('tint') or c
        if name in TINTED and k:tint=[min(1,((1-k)+k*x)**(1/1.4)) for x in tc]
        elif name=='brick_dark':tint=[.55,.45,.42]
        else:tint=[1,1,1]
        L=['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SPECULAR"\t\t"1"',
           f'\t"TextureColor"\t\t"materials/estuaire/ph/{slug}_color.jpg"',f'\t"TextureNormal"\t\t"materials/estuaire/ph/{slug}_normal.jpg"',
           f'\t"TextureRoughness"\t\t"materials/estuaire/ph/{slug}_rough.jpg"','\t"g_flModelTintAmount"\t\t"1.000000"',
           '\t"g_vColorTint"\t\t"[%.6f %.6f %.6f 0.000000]"'%tuple(tint),'\t"g_flMetalness"\t\t"0.000000"','\t"g_flRoughnessScaleFactor"\t\t"1.000000"',
           '\t"g_bFogEnabled"\t\t"1"','\t"g_vTexCoordOffset"\t\t"[0.000 0.000]"','\t"g_vTexCoordScale"\t\t"[1.000 1.000]"','}']
        (MAT/f'{name}.vmat').write_text('\n'.join(L)+'\n');return
    if name.startswith('glass'):
        srgb=tuple(int(round(255*min(1,x)**(1/2.2))) for x in c)
        Image.new('RGB',(4,4),srgb).save(MAT/'solid'/f'{name}_color.png');Image.new('RGB',(4,4),(90,90,90)).save(MAT/'solid'/'glass_trans.png')
        L=['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SPECULAR"\t\t"1"','\t"F_TRANSLUCENT"\t\t"1"',
           f'\t"TextureColor"\t\t"materials/estuaire/solid/{name}_color.png"','\t"TextureTranslucency"\t\t"materials/estuaire/solid/glass_trans.png"',
           '\t"g_flOpacityScale"\t\t"0.450000"','\t"TextureRoughness"\t\t"[0.080000 0.080000 0.080000 0.000000]"','\t"g_flMetalness"\t\t"0.200000"','}']
        (MAT/f'{name}.vmat').write_text('\n'.join(L)+'\n');return
    if imgs:
        base=imgs[0].split('_color')[0]
        col=f'materials/estuaire/{base}_color.png';nrm=f'materials/estuaire/{base}_normal.png';rgh=f'materials/estuaire/{base}_rough.png'
        k=info.get('k',0);tc=info.get('tint') or c
        tint=[1,1,1] if name in ORIG or not k else [ (1-k)+k*x for x in tc]
        # linear->srgb-ish for tint
        tint=[min(1,t**(1/1.4)) for t in tint]
    else:
        srgb=tuple(int(round(255*min(1,x)**(1/2.2))) for x in c)
        Image.new('RGB',(4,4),srgb).save(MAT/'solid'/f'{name}_color.png')
        col=f'materials/estuaire/solid/{name}_color.png';nrm=None;rgh=None;tint=[1,1,1]
    L=['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SPECULAR"\t\t"1"',
       f'\t"TextureColor"\t\t"{col}"','\t"g_flModelTintAmount"\t\t"1.000000"',
       '\t"g_vColorTint"\t\t"[%.6f %.6f %.6f 0.000000]"'%tuple(tint),
       '\t"g_flMetalness"\t\t"%.6f"'%info.get('metal',0)]
    if nrm:L+= [f'\t"TextureNormal"\t\t"{nrm}"',f'\t"TextureRoughness"\t\t"{rgh}"']
    else:L+=['\t"TextureRoughness"\t\t"[%.6f %.6f %.6f 0.000000]"'%((info.get('rough',.75),)*3)]
    L+=['\t"g_flRoughnessScaleFactor"\t\t"1.000000"','\t"g_bFogEnabled"\t\t"1"','\t"g_vTexCoordOffset"\t\t"[0.000 0.000]"','\t"g_vTexCoordScale"\t\t"[1.000 1.000]"','}']
    (MAT/f'{name}.vmat').write_text('\n'.join(L)+'\n')
for n,i in mats.items():vmat(n,i)
remaps=''.join(f'\t\t\t\t\t\t\t{{\n\t\t\t\t\t\t\t\tfrom = "{n}.vmat"\n\t\t\t\t\t\t\t\tto = "materials/estuaire/{n}.vmat"\n\t\t\t\t\t\t\t}},\n' for n in mats)
def vmdl(vis,col,arch='static_prop_model',hull=False):
    return f'''<!-- kv3 encoding:text:version{{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d}} format:modeldoc29:version{{3cec427c-1b0e-4d48-a90a-0436f33a6041}} -->
{{
	rootNode = 
	{{
		_class = "RootNode"
		children = 
		[
			{{
				_class = "MaterialGroupList"
				children = 
				[
					{{
						_class = "DefaultMaterialGroup"
						remaps = 
						[
{remaps}						]
						use_global_default = false
						global_default_material = ""
					}},
				]
			}},
			{{
				_class = "RenderMeshList"
				children = 
				[
					{{
						_class = "RenderMeshFile"
						filename = "models/estuaire/{vis}"
						import_translation = [ 0.0, 0.0, 0.0 ]
						import_rotation = [ 0.0, 0.0, 0.0 ]
						import_scale = {SCALE}
						align_origin_x_type = "None"
						align_origin_y_type = "None"
						align_origin_z_type = "None"
						parent_bone = ""
						import_filter = 
						{{
							exclude_by_default = false
							exception_list = [  ]
						}}
					}},
				]
			}},
			{{
				_class = "PhysicsShapeList"
				children = 
				[
					{{
						_class = "{'PhysicsHullFile' if hull else 'PhysicsMeshFile'}"
						parent_bone = ""
						surface_prop = "default"
						collision_tags = "solid"
						recenter_on_parent_bone = false
						offset_origin = [ 0.0, 0.0, 0.0 ]
						offset_angles = [ 0.0, 0.0, 0.0 ]
						align_origin_x_type = "None"
						align_origin_y_type = "None"
						align_origin_z_type = "None"
						filename = "models/estuaire/{col}"
						import_scale = {SCALE}
						maxMeshVertices = 0
						qemError = 0.0
						import_filter = 
						{{
							exclude_by_default = false
							exception_list = [  ]
						}}
					}},
				]
			}},
		]
		model_archetype = "{arch}"
		primary_associated_entity = "prop_static"
		anim_graph_name = ""
		base_model_name = ""
	}}
}}
'''
sectors=json.load(open(SRC/'manifest.json'))['sectors']
for s in sectors:
    for k in ('visual','collision'):shutil.copy(SRC/'models'/f'{s}_{k}.fbx',M/f'{s}_{k}.fbx')
    (M/f'{s}.vmdl').write_text(vmdl(f'{s}_visual.fbx',f'{s}_collision.fbx'))
for f in (SRC/'models').glob('leaf_*.fbx'):
    shutil.copy(f,M/f.name);(M/f'{f.stem}.vmdl').write_text(vmdl(f.name,f.name,'physics_prop_model',True))
shutil.copy(SRC/'doors.json',OUT/'Assets/models/estuaire/doors.json');shutil.copy(SRC/'entrances.json',OUT/'Assets/models/estuaire/entrances.json')
# scene
G=lambda:str(uuid.uuid4())
base=json.load(open('/tmp/minimal.scene'))
objs=[o for o in base['GameObjects'] if o['Name'] in ('Sun','2D Skybox')]
for s in sectors:
    objs.append({"__guid":G(),"Flags":0,"Name":f"Estuaire {s}","Position":"0,0,0","Tags":"world","Enabled":True,"Components":[
      {"__type":"Sandbox.ModelRenderer","__guid":G(),"BodyGroups":18446744073709551615,"Model":f"models/estuaire/{s}.vmdl","RenderType":"On","Tint":"1,1,1,1"},
      {"__type":"EstuaireGlass","__guid":G()},
      {"__type":"Sandbox.ModelCollider","__guid":G(),"IsTrigger":False,"Model":f"models/estuaire/{s}.vmdl","Static":True}]})
dt=json.load(open('/tmp/downtown.scene'))
player=next(o for o in dt['GameObjects'] if o['Name']=='Modèle du joueur')
player=json.loads(json.dumps(player))
player['Components']=[c for c in player['Components'] if c['__type'] not in ('RpPlayer','Sandbox.Dresser')]
# re-guid consistently
txt=json.dumps(player)
import re
for g in set(re.findall(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}',txt)):
    if g=='318496b2-dea3-4b17-af27-b0657ee2ab94':continue
    txt=txt.replace(g,G())
player=json.loads(txt)
ent=next(e for e in json.load(open(SRC/'entrances.json')) if e['name']=='Mairie')
import math
ax,ay=-math.sin(ent['angle']),math.cos(ent['angle'])  # local -y (front) direction is (sin a,-cos a)
fx,fy=math.sin(ent['angle']),-math.cos(ent['angle'])
px,py=ent['door'][0]+fx*9,ent['door'][1]+fy*9
yaw=math.atan2(-fy,-fx)
player.update({"Name":"Joueur (spawn Mairie)","Enabled":True,"Position":f"{px*39.37:.1f},{py*39.37:.1f},{(ent['door'][2]+1)*39.37:.1f}","Rotation":f"0,0,{math.sin(yaw/2):.7f},{math.cos(yaw/2):.7f}"})
for c in player['Components']:
    if c['__type']=='Sandbox.PlayerController':c['UseCameraControls']=True
objs.append(player)
veg={"__guid":G(),"Flags":0,"Name":"Végétation (catalogue s&box)","Enabled":True,"Components":[],"Children":[]}
for dd in json.load(open(SRC/'dressing.json')):
    yaw=_m.radians(dd['yaw']) if False else dd['yaw']*3.14159265/180
    comps=[{"__type":"Sandbox.ModelRenderer","__guid":G(),"BodyGroups":18446744073709551615,"RenderType":"On","Tint":"1,1,1,1"}]
    if dd['solid']:comps.append({"__type":"Sandbox.ModelCollider","__guid":G(),"IsTrigger":False,"Static":True})
    comps.append({"__type":"EstuaireCloudProp","__guid":G(),"Kind":dd['kind']})
    sc=dd['scale']
    veg['Children'].append({"__guid":G(),"Flags":0,"Name":dd['kind'],"Position":f"{dd['x']*39.37:.1f},{dd['y']*39.37:.1f},{dd['z']*39.37:.1f}",
      "Rotation":f"0,0,{__import__('math').sin(yaw/2):.6f},{__import__('math').cos(yaw/2):.6f}","Scale":f"{sc},{sc},{sc}","Tags":"vegetation","Enabled":True,"Components":comps})
objs.append(veg)
import math as _m
doors=json.load(open(SRC/'doors.json'))
seen=set()
for dd in doors:
    hx,hy,hz=dd['hinge_m'];yaw=_m.radians(dd['closed_deg'])
    prim=dd['entry'] not in seen;seen.add(dd['entry'])
    objs.append({"__guid":G(),"Flags":0,"Name":f"Porte {dd['entry']:03d}","Position":f"{hx*39.37:.2f},{hy*39.37:.2f},{hz*39.37:.2f}",
      "Rotation":f"0,0,{_m.sin(yaw/2):.7f},{_m.cos(yaw/2):.7f}","Tags":"door","Enabled":True,"Components":[
      {"__type":"Sandbox.ModelRenderer","__guid":G(),"BodyGroups":18446744073709551615,"Model":f"models/estuaire/{dd['asset']}.vmdl","RenderType":"On","Tint":"1,1,1,1"},
      {"__type":"Sandbox.ModelCollider","__guid":G(),"IsTrigger":False,"Model":f"models/estuaire/{dd['asset']}.vmdl","Static":False},
      {"__type":"EstuaireDoor","__guid":G(),"Entry":dd['entry'],"Primary":prim,"OpenAngle":dd['delta_deg'],"Speed":5,"UseDistance":120}]})
cam=next(o for o in dt['GameObjects'] if any(c['__type']=='Sandbox.CameraComponent' for c in o.get('Components',[])))
cam=json.loads(json.dumps(cam));cam['__guid']=G()
for c in cam['Components']:
    c['__guid']=G()
    if c['__type']=='Sandbox.CameraComponent':c['ZFar']=60000
objs.append(cam)
for o in objs:
    if o['Name']=='Sun':o['Components'][0]['SkyColor']="0.45,0.55,0.65,1"
sc=dict(base);sc['__guid']=G();sc['GameObjects']=objs;sc['Title']='estuaire';sc['Description']='Estuaire v0.4, 12 secteurs'
(SC/'estuaire.scene').write_text(json.dumps(sc,indent=2,ensure_ascii=False))
shutil.copytree('/tmp/pkg_code/Code',OUT/'Code',dirs_exist_ok=True)
print(sum(1 for _ in OUT.rglob('*') if _.is_file()),'files')
