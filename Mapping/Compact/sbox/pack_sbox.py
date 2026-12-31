import glob
import json,shutil,uuid,os
from pathlib import Path
from PIL import Image
SRC=Path(os.environ.get('ESTUAIRE_GEN',Path(__file__).resolve().parents[1]/'generated'));OUT=Path(os.environ.get('ESTUAIRE_PKG','/tmp/pkg/my_project'));shutil.rmtree(OUT,ignore_errors=True)
M=OUT/'Assets/models/estuaire';MAT=OUT/'Assets/materials/estuaire';SC=OUT/'Assets/scenes'
for d in (M,MAT,MAT/'solid',SC):d.mkdir(parents=True,exist_ok=True)
SCALE=39.37
mats=json.load(open('/tmp/tools/mats.json'))
ORIG={'asphalt','brick','concrete','paving','plaster','roof','soil','wood'}
for png in (SRC/'materials').glob('*.png'):shutil.copy(png,MAT/png.name)
PH={'furrows':'farm_furrows','farmsoil':'farm_soil','forest_floor':'sous_bois','bordure':'granit_gris','enrobe_frais':'rustine','souche':'enduit','bandeau':'pierre_lisse','gravel_road':'gravel_road','asphalt':'enrobe','paving':'trottoir_gris','plaza_stone':'pave_place','promenade_stone':'cobblestone_floor_05','concrete':'concrete_floor_02','grey':'concrete_floor_02','floor_dark':'concrete_floor_02',
 'brick':'brick_wall_02','brick_dark':'brick_wall_02','roof':'grey_roof_tiles','slate':'ardoise','terracotta':'tuile_canal',
 'grass':'pelouse','soil':'pelouse','field':'prairie','m_chene':'brown_planks_08','m_granit_poli':'concrete_floor_02','wood':'brown_planks_08','parquet':'wood_floor','floor_tile':'floor_tiles_06','stone':'pierre_lisse','beton_clair':'beton','ag_bois':'brown_planks_08','gravillon':'gravel_road','quai_edge':'large_sandstone_blocks','quay_granite':'granite_wall','riprap':'low_tide_rocks','mudflat':'brown_mud_02','deck':'weathered_planks','metal_dark':'metal_plate','door_steel':'painted_metal_shutter',
 'white':'enduit','facade_green':'enduit','police_blue':'enduit','poste_yellow':'enduit','fire_red':'enduit',
 'mur_brick':'brick_wall_02','mur_sandstone':'tuffeau','mur_moellon':'moellon','slate_b':'ardoise_mousse','slate_c':'ardoise_brune','terracotta_b':'tuile_vieille','terracotta_c':'tuile_rose',**{'mur_'+w_:'enduit_'+w_ for w_ in ('cream','white','grey','ochre','rose','sage','bluegrey','terra','stucco','miel','abricot','saumon','lin','sable','vert_eau','bleu_pale','jaune','brique_rose','ardoise_claire','perle','mastic','vieux_rose')}}
COLORTINT={'white','facade_green','police_blue','poste_yellow','fire_red','metal_dark','door_steel','quai_edge'}
PLASTER={'plaster','cream','ochre','rose','sage','bluegrey','whitewash','sun_yellow','ochre_wall','int_white','int_beige','int_blue','int_green','int_rose'}
TINTED={'brick_dark'}|PLASTER
(MAT/'ph').mkdir(exist_ok=True)
GROUND={'riprap','mudflat','furrows','farmsoil','forest_floor','gravel_road','asphalt','paving','plaza_stone','promenade_stone','grass','field','soil','concrete','grey'}
FACADE=PLASTER|{'white','facade_green','stone','brick','brick_dark','souche','bandeau','roof','slate','slate_b','slate_c','terracotta','terracotta_b','terracotta_c','quai_edge'}|{n_ for n_ in mats if n_.startswith('mur_')}
# Tissus et feuilles : lumière qui traverse la matière (foliage.shader, F_TRANSMISSIVE).
TRANSLUCIDE=('m_toile_','toile_','flag_','canopy_white','leaf_light','m_vert_legume')
# Large-scale wear/variation (mod2x, neutral grey 128): periodic low-frequency noise + stains, breaks visible tiling.
import numpy as _np
_r=_np.random.default_rng(7);_n=1024
_f=_np.fft.fftfreq(_n);_k=_np.sqrt(_f[:,None]**2+_f[None,:]**2);_k[0,0]=1
_acc=_np.zeros((_n,_n))
for _p,_amp in ((1.6,1.0),(1.2,.45)):
    _spec=(_r.normal(size=(_n,_n))+1j*_r.normal(size=(_n,_n)))/_k**_p;_spec[0,0]=0
    _v=_np.real(_np.fft.ifft2(_spec));_acc+=_amp*(_v-_v.mean())/_v.std()
_img=_np.clip(128+_acc*21,64,196).astype(_np.uint8)
Image.fromarray(_np.stack([_img]*3,-1)).save(MAT/'ph'/'ground_variation_detail.png')
import sys as _sys;_sys.path.insert(0,str(Path(__file__).parent));import finitions as FIN
for _g in ('bois','metal','tissu'):shutil.copy(FIN.relief(_g),MAT/'ph'/f'peint_{_g}_normal.jpg')
ECH=json.loads(Path('/tmp/phcache/echelle.json').read_text())   # grandes textures sans motif visible (matieres.py)
def vmat(name,info):
    c=info['color'];imgs=info['imgs']
    if name=='patine':
        for q_ in ('color','trans'):shutil.copy(f'/tmp/phcache/patine_{q_}.png',MAT/'ph'/f'patine_{q_}.png')
        (MAT/'patine.vmat').write_text('\n'.join(['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_TRANSLUCENT"\t\t"1"','\t"TextureColor"\t\t"materials/estuaire/ph/patine_color.png"','\t"TextureTranslucency"\t\t"materials/estuaire/ph/patine_trans.png"',
            '\t"TextureRoughness"\t\t"[0.950000 0.950000 0.950000 0.000000]"','\t"g_flOpacityScale"\t\t"1.000000"','\t"g_flMetalness"\t\t"0.000000"','\t"g_bFogEnabled"\t\t"1"','}'])+'\n');return
    if name in ('sol','flaque'):   # détails de chaussée (usure.py)
        for q_ in ('color','trans')+(('normal',) if name=='sol' else ()):shutil.copy(f'/tmp/phcache/{name}_{q_}.png',MAT/'ph'/f'{name}_{q_}.png')
        r_=.86 if name=='sol' else .03
        (MAT/f'{name}.vmat').write_text('\n'.join(['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SPECULAR"\t\t"1"','\t"F_TRANSLUCENT"\t\t"1"',f'\t"TextureColor"\t\t"materials/estuaire/ph/{name}_color.png"',f'\t"TextureTranslucency"\t\t"materials/estuaire/ph/{name}_trans.png"',
            *(['\t"TextureNormal"\t\t"materials/estuaire/ph/sol_normal.png"'] if name=='sol' else []),'\t"TextureRoughness"\t\t"[%.6f %.6f %.6f 0.000000]"'%((r_,)*3),'\t"g_flOpacityScale"\t\t"1.000000"','\t"g_flMetalness"\t\t"0.000000"','\t"g_bFogEnabled"\t\t"1"','}'])+'\n');return
    if name=='lum_nuit':           # fenêtres éclairées, affichées la nuit par EstuaireDayNight
        shutil.copy('/tmp/phcache/fenetre_nuit.png',MAT/'ph'/'fenetre_nuit.png')
        (MAT/'lum_nuit.vmat').write_text('\n'.join(['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SELF_ILLUM"\t\t"1"','\t"TextureColor"\t\t"materials/estuaire/ph/fenetre_nuit.png"','\t"TextureRoughness"\t\t"[0.900000 0.900000 0.900000 0.000000]"',
            '\t"TextureSelfIllumMask"\t\t"[1.000000 1.000000 1.000000 0.000000]"','\t"g_flSelfIllumScale"\t\t"1.100"','\t"g_flMetalness"\t\t"0.000000"','\t"g_bFogEnabled"\t\t"1"','}'])+'\n');return
    slug=PH.get(name) or ('enduit' if name in PLASTER else None)
    if slug:
        rs='enduit' if slug.startswith('enduit') else slug;kk=1/ECH.get(slug,1);shutil.copy(f'/tmp/phcache/{slug}_color.jpg',MAT/'ph'/f'{slug}_color.jpg')
        for suf in ('normal','rough','ao'):
            if suf!='ao' or os.path.exists(f'/tmp/phcache/{rs}_ao.jpg'):shutil.copy(f'/tmp/phcache/{rs}_{suf}.jpg',MAT/'ph'/f'{rs}_{suf}.jpg')
        k=info.get('k',0);tc=info.get('tint') or c
        if name in TINTED and k:tint=[min(1,((1-k)+k*x)**(1/1.4)) for x in tc]
        elif name=='brick_dark':tint=[.55,.45,.42]
        elif name=='slate':tint=[.62,.64,.70]   # l'ardoise paraissait presque blanche au soleil dans le jeu
        elif name in COLORTINT:tint=[min(1,x**(1/1.6)) for x in c]
        else:tint=[1,1,1]
        L=['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SPECULAR"\t\t"1"',
           f'\t"TextureColor"\t\t"materials/estuaire/ph/{slug}_color.jpg"',f'\t"TextureNormal"\t\t"materials/estuaire/ph/{rs}_normal.jpg"',
           f'\t"TextureRoughness"\t\t"materials/estuaire/ph/{rs}_rough.jpg"','\t"g_flModelTintAmount"\t\t"1.000000"',
           '\t"g_vColorTint"\t\t"[%.6f %.6f %.6f 0.000000]"'%tuple(tint),'\t"g_flMetalness"\t\t"0.000000"','\t"g_flRoughnessScaleFactor"\t\t"1.000000"',
           '\t"g_bFogEnabled"\t\t"1"','\t"g_vTexCoordOffset"\t\t"[0.000 0.000]"','\t"g_vTexCoordScale"\t\t"[%.4f %.4f]"'%(kk,kk),'}']
        if (MAT/'ph'/f'{rs}_ao.jpg').exists():L.insert(-1,f'\t"TextureAmbientOcclusion"\t\t"materials/estuaire/ph/{rs}_ao.jpg"')
        if name in GROUND or name in FACADE:
            L=L[:-1]+['\t"F_DETAIL_TEXTURE"\t\t"1"','\t"TextureDetail"\t\t"materials/estuaire/ph/ground_variation_detail.png"',
               '\t"g_flDetailBlendFactor"\t\t"1.000"','\t"g_flDetailBlendToFull"\t\t"0.000"','\t"g_flDetailTexCoordRotation"\t\t"0.000"',
               '\t"g_vDetailTexCoordOffset"\t\t"[0.000 0.000]"','\t"g_vDetailTexCoordScale"\t\t"[0.071 0.071]"','}']
        (MAT/f'{name}.vmat').write_text('\n'.join(L)+'\n');return
    if name.startswith(TRANSLUCIDE):
        srgb=tuple(int(round(255*min(1,x)**(1/2.2))) for x in c)
        (FIN.colorer(srgb,'tissu',MAT/'solid'/f'{name}_color.png') if FIN.genre(name) else Image.new('RGB',(4,4),srgb).save(MAT/'solid'/f'{name}_color.png'));Image.new('RGB',(4,4),tuple(min(255,int(v*1.15)+12) for v in srgb)).save(MAT/'solid'/f'{name}_trans.png')
        (MAT/f'{name}.vmat').write_text('\n'.join(['"Layer0"','{','\t"shader"\t\t"shaders/foliage.shader"','\t"F_TRANSMISSIVE"\t\t"1"','\t"F_RENDER_BACKFACES"\t\t"1"',
            f'\t"TextureColor"\t\t"materials/estuaire/solid/{name}_color.png"',f'\t"TextureTransmissiveColor"\t\t"materials/estuaire/solid/{name}_trans.png"',
            '\t"TextureRoughness"\t\t"[0.850000 0.850000 0.850000 0.000000]"','\t"TransmissionScale"\t\t"1.000"','\t"NormalVariation"\t\t"0.000"','}'])+'\n');return
    if name=='water':
        # Eau : légèrement translucide (on devine le lit), très lisse, normal map de vaguelettes périodique.
        _r2=_np.random.default_rng(11);_n2=512;_f2=_np.fft.fftfreq(_n2);_k2=_np.sqrt(_f2[:,None]**2+_f2[None,:]**2);_k2[0,0]=1
        _sp=(_r2.normal(size=(_n2,_n2))+1j*_r2.normal(size=(_n2,_n2)))*_np.exp(-((_k2-.035)/.02)**2);_sp[0,0]=0
        _h=_np.real(_np.fft.ifft2(_sp));_h/=_h.std()
        _gx=(_np.roll(_h,-1,1)-_np.roll(_h,1,1))*.9;_gy=(_np.roll(_h,-1,0)-_np.roll(_h,1,0))*.9
        _nz=1/_np.sqrt(1+_gx**2+_gy**2);_nm=_np.stack([(-_gx*_nz+1)*127.5,(_gy*_nz+1)*127.5,_nz*255],-1).clip(0,255).astype(_np.uint8)
        Image.fromarray(_nm).save(MAT/'solid'/'water_normal.png')
        Image.new('RGB',(4,4),(66,70,54)).save(MAT/'solid'/'water_color.png');Image.new('RGB',(4,4),(200,200,200)).save(MAT/'solid'/'water_trans.png')
        L=['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SPECULAR"\t\t"1"','\t"F_TRANSLUCENT"\t\t"1"',
           '\t"TextureColor"\t\t"materials/estuaire/solid/water_color.png"','\t"TextureNormal"\t\t"materials/estuaire/solid/water_normal.png"',
           '\t"TextureTranslucency"\t\t"materials/estuaire/solid/water_trans.png"','\t"g_flOpacityScale"\t\t"0.880000"',
           '\t"TextureRoughness"\t\t"[0.040000 0.040000 0.040000 0.000000]"','\t"g_flMetalness"\t\t"0.100000"','\t"g_bFogEnabled"\t\t"1"','}']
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
        g_=FIN.genre(name);nrm=rgh=None;tint=[1,1,1]
        if g_:FIN.colorer(srgb,g_,MAT/'solid'/f'{name}_color.jpg');col=f'materials/estuaire/solid/{name}_color.jpg';nrm=f"materials/estuaire/ph/peint_{'metal' if g_=='marque' else g_}_normal.jpg"
        else:Image.new('RGB',(4,4),srgb).save(MAT/'solid'/f'{name}_color.png');col=f'materials/estuaire/solid/{name}_color.png'
    L=['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SPECULAR"\t\t"1"',
       f'\t"TextureColor"\t\t"{col}"','\t"g_flModelTintAmount"\t\t"1.000000"',
       '\t"g_vColorTint"\t\t"[%.6f %.6f %.6f 0.000000]"'%tuple(tint),
       '\t"g_flMetalness"\t\t"%.6f"'%info.get('metal',0)]
    if nrm:L+=[f'\t"TextureNormal"\t\t"{nrm}"']
    if rgh:L+=[f'\t"TextureRoughness"\t\t"{rgh}"']
    else:L+=['\t"TextureRoughness"\t\t"[%.6f %.6f %.6f 0.000000]"'%((info.get('rough',.75),)*3)]
    if name.startswith('lum_'):L+=['\t"F_SELF_ILLUM"\t\t"1"','\t"TextureSelfIllumMask"\t\t"[1.000000 1.000000 1.000000 0.000000]"','\t"g_flSelfIllumScale"\t\t"%.3f"'%(2.5 if name=='lum_vitrine' else .5)]
    L+=['\t"g_flRoughnessScaleFactor"\t\t"1.000000"','\t"g_bFogEnabled"\t\t"1"','\t"g_vTexCoordOffset"\t\t"[0.000 0.000]"','\t"g_vTexCoordScale"\t\t"[1.000 1.000]"','}']
    (MAT/f'{name}.vmat').write_text('\n'.join(L)+'\n')
mats.pop('eau_fleuve',None)
for n,i in mats.items():vmat(n,i)
exec(compile(Path(__file__).with_name('rendu_scene.py').read_text(),'rendu_scene.py','exec'))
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
    if (SRC/'models'/f'{s}_glass.fbx').exists():
        shutil.copy(SRC/'models'/f'{s}_glass.fbx',M/f'{s}_glass.fbx')
        v=vmdl(f'{s}_glass.fbx','x');i=v.index('\t\t\t{\n\t\t\t\t_class = "PhysicsShapeList"');j=v.index('\t\t]\n\t\tmodel_archetype')
        (M/f'{s}_glass.vmdl').write_text(v[:i]+v[j:])
for s in sectors:
    if (SRC/'models'/f'{s}_nuit.fbx').exists():
        shutil.copy(SRC/'models'/f'{s}_nuit.fbx',M/f'{s}_nuit.fbx');v=vmdl(f'{s}_nuit.fbx','x');i=v.index('\t\t\t{\n\t\t\t\t_class = "PhysicsShapeList"');j=v.index('\t\t]\n\t\tmodel_archetype');(M/f'{s}_nuit.vmdl').write_text(v[:i]+v[j:])
for f in (SRC/'models').glob('leaf_*.fbx'):
    shutil.copy(f,M/f.name);(M/f'{f.stem}.vmdl').write_text(vmdl(f.name,f.name,'physics_prop_model',True))
shutil.copy(SRC/'doors.json',OUT/'Assets/models/estuaire/doors.json');shutil.copy(SRC/'entrances.json',OUT/'Assets/models/estuaire/entrances.json')
# scene
G=lambda:str(uuid.uuid4())
base=json.load(open(Path(__file__).with_name('minimal.scene')))
objs=[o for o in base['GameObjects'] if o['Name'] in ('Sun','2D Skybox')]
assert {o['Name'] for o in objs}>={'Sun','2D Skybox'},'minimal.scene doit contenir Sun et 2D Skybox'
for s in sectors:
    objs.append({"__guid":G(),"Flags":0,"Name":f"Estuaire {s}","Position":"0,0,0","Tags":"world","Enabled":True,"Components":[
      {"__type":"Sandbox.ModelRenderer","__guid":G(),"BodyGroups":18446744073709551615,"Model":f"models/estuaire/{s}.vmdl","RenderType":"On","Tint":"1,1,1,1"},
      {"__type":"Sandbox.ModelCollider","__guid":G(),"IsTrigger":False,"Model":f"models/estuaire/{s}.vmdl","Static":True}],
      "Children":[{"__guid":G(),"Flags":0,"Name":f"Vitrages {s}","Position":"0,0,0","Tags":"world","Enabled":True,"Components":[
        {"__type":"Sandbox.ModelRenderer","__guid":G(),"BodyGroups":18446744073709551615,"Model":f"models/estuaire/{s}_glass.vmdl","RenderType":"Off","Tint":"1,1,1,1"},
        {"__type":"EstuaireGlass","__guid":G()}]}] if (M/f'{s}_glass.vmdl').exists() else []})
    if (M/f'{s}_nuit.vmdl').exists():
        objs.append({"__guid":G(),"Flags":0,"Name":f"Fenêtres de nuit {s}","Position":"0,0,0","Tags":"fenetres_nuit","Enabled":False,"Components":[{"__type":"Sandbox.ModelRenderer","__guid":G(),"BodyGroups":18446744073709551615,"Model":f"models/estuaire/{s}_nuit.vmdl","RenderType":"Off","Tint":"1,1,1,1"}],"Children":[]})
dt=json.load(open('/tmp/downtown.scene'))
import re,math
from shapely.geometry import Polygon as _P,Point as _Pt
from shapely.ops import unary_union as _U
plan=json.load(open(SRC/'plan_final.json'))
def regd(o,keep=()):
    txt=json.dumps(o,ensure_ascii=False)
    for g in set(re.findall(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}',txt)):
        if g in keep:continue
        txt=txt.replace(g,G())
    return json.loads(txt)
def quat(yaw):return f"0,0,{math.sin(yaw/2):.7f},{math.cos(yaw/2):.7f}"
def U(x,y,z):return f"{x*39.37:.1f},{y*39.37:.1f},{z*39.37:.1f}"
# Same multiplayer setup as downtown.scene: disabled player template, server spawning on connect, HUD.
keep_names=('Modèle du joueur','Serveur RP Downtown','Interface RP','Tournée des coursiers · trois relais','Guichet municipal · état civil')
dtobjs=[o for o in dt['GameObjects'] if o['Name'] in keep_names]
# Model references (citizen etc.) are resource ids that must survive; only GameObject/Component guids are renewed.
modelids=set(re.findall(r'"Id": "([0-9a-f-]{36})"',json.dumps(dtobjs,ensure_ascii=False)))
dtobjs=regd({'l':dtobjs},keep=modelids|{'318496b2-dea3-4b17-af27-b0657ee2ab94'})['l']
byname={o['Name']:o for o in dtobjs}
ents={e['name']:e for e in json.load(open(SRC/'entrances.json'))}
# Altitude réelle du sol (relief compris), lue sur les triangles construits : les arrivées ne sont jamais sous la carte.
_sol=json.load(open(SRC/'sols.json'));from shapely.strtree import STRtree as _ST
_stt=_ST([_P([p[:2] for p in t]) for t in _sol['tri']])
def H(x,y):
    best=None
    for i in _stt.query(_Pt(x,y),predicate='intersects'):
        a,b,c=_sol['tri'][i];d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9:continue
        l=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/d;m=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/d;z=l*a[2]+m*b[2]+(1-l-m)*c[2]
        best=z if best is None else max(best,z)
    return 0.0 if best is None else best
_mob=json.load(open(SRC/'mobilier.json'))
def front(name):
    e=ents[name];return e,math.sin(e['angle']),-math.cos(e['angle'])
# 64 spawns on sidewalks and squares around four hubs, clear of facades, trees and street props.
walk=_U([_P(t).buffer(.02) for s_ in plan['surfaces'].values() for k in ('walk','plaza','promenade','venelle') for t in s_.get(k,[]) if _P(t).area>1e-6])
def fp(b):
    cx,cy=b['center'];a=b['angle'];hw,hd=b['w']/2,b['d']/2
    return _P([(cx+math.cos(a)*u-math.sin(a)*v,cy+math.sin(a)*u+math.cos(a)*v) for u,v in [(-hw,-hd),(hw,-hd),(hw,hd),(-hw,hd)]])
blds=_U([fp(b) for b in plan['buildings']])
obst=[(d_['x'],d_['y'],1.6) for d_ in json.load(open(SRC/'dressing.json')) if d_['solid']]+[(q['x'],q['y'],1.0) for q in plan['placements']]+[(o_['x'],o_['y'],.6+max(abs(v_) for v_ in _sol['dim'][o_['m']])) for o_ in _mob['objets']]
spawns=[]
for hub in ['Mairie','Gare routière','Hôpital du Levant','Gendarmerie']:
    e,fx,fy=front(hub);dx,dy,dz=e['door'];got=0
    for ring in range(3,40):
        for k in range(int(2*math.pi*ring/1.9)):
            t=k/max(1,int(2*math.pi*ring/1.9))*2*math.pi
            x,y=dx+math.cos(t)*ring*.9,dy+math.sin(t)*ring*.9;pt=_Pt(x,y)
            if not walk.contains(pt) or pt.distance(blds)<1.3:continue
            if any((x-a)**2+(y-b)**2<r*r for a,b,r in obst):continue
            if any((x-a)**2+(y-b)**2<1.9**2 for a,b,_,_ in spawns):continue
            spawns.append((x,y,hub,math.atan2(dy-y,dx-x)));got+=1
            if got==16:break
        if got==16:break
    print('spawns',hub,got)
group={"__guid":G(),"Flags":0,"Name":"Arrivées Estuaire (64)","Position":"0,0,0","Rotation":"0,0,0,1","Scale":"1,1,1","Tags":"","Enabled":True,"NetworkMode":2,"Components":[],"Children":[]}
for i,(x,y,hub,yaw) in enumerate(spawns):
    group['Children'].append({"__guid":G(),"Flags":0,"Name":f"Arrivée {i+1:02d} · {hub}","Position":U(x,y,H(x,y)+.1),"Rotation":quat(yaw),"Scale":"1,1,1","Tags":"spawn","Enabled":True,"NetworkMode":2,"Components":[],"Children":[]})
srv=byname['Serveur RP Downtown'];srv['Name']='Serveur RP Estuaire'
for c in srv['Components']:
    if c['__type']=='QuartierServer':c['SpawnPoints']=[{"_type":"gameobject","go":ch['__guid']} for ch in group['Children']]
for c in byname['Modèle du joueur']['Components']:
    if c['__type']=='Sandbox.PlayerController':c['UseCameraControls']=True
# Job stations moved onto Estuaire landmarks (outside the door, État civil inside the Mairie lobby).
def put(o,name,dist):
    e,fx,fy=front(name);x,y=e['door'][0]+fx*dist,e['door'][1]+fy*dist
    o['Position']=U(x,y,H(x,y)+.02 if dist>0 else e['door'][2]+.02);o['Rotation']=quat(math.atan2(-fy,-fx)+(math.pi if dist<0 else 0))
for ch in byname['Tournée des coursiers · trois relais']['Children']:
    put(ch,{'Marche':'Marché des Verriers','Garage':'Garage du Pont','Cafe':'Boulangerie des Halles'}[next(c['Kind'] for c in ch['Components'] if c['__type']=='RpStation')],2.4)
put(byname['Guichet municipal · état civil'],'Mairie',-3.5)
objs+=dtobjs+[group]
_hubs={h_:(front(h_)[0]['door'][0],front(h_)[0]['door'][1]) for h_ in ['Mairie','Gare routière','Hôpital du Levant','Gendarmerie']};_hubn={h_:0 for h_ in _hubs}
_vcars=[(d_['x'],d_['y']) for d_ in json.load(open(SRC/'dressing.json')) if d_['kind'] in ('vista_car','vista_pickup')]
_drivable={}
# Toutes les voitures de la carte sont jouables (aucune voiture de décor), rattachées au point d'arrivée le plus proche.
for c_ in _vcars:_drivable[c_]=min(_hubs,key=lambda h_:(c_[0]-_hubs[h_][0])**2+(c_[1]-_hubs[h_][1])**2)
veg={"__guid":G(),"Flags":0,"Name":"Végétation (catalogue s&box)","Enabled":True,"Components":[],"Children":[]}
for dd in json.load(open(SRC/'dressing.json')):
    yaw=_m.radians(dd['yaw']) if False else dd['yaw']*3.14159265/180
    comps=[{"__type":"Sandbox.ModelRenderer","__guid":G(),"BodyGroups":18446744073709551615,"RenderType":"On","Tint":"1,1,1,1"}]
    if dd['solid']:comps.append({"__type":"Sandbox.ModelCollider","__guid":G(),"IsTrigger":False,"Static":True})
    comps.append({"__type":"EstuaireCloudProp","__guid":G(),"Kind":dd['kind'],"BasePosition":f"{dd['x']*39.37:.1f},{dd['y']*39.37:.1f},{dd['z']*39.37:.1f}",
                  "BaseYaw":dd['yaw'],"BaseScale":dd['scale'],"TargetHeight":dd.get('h',0),"ArmToward":dd.get('arm',False),"LongAlong":dd.get('long',False),"TargetWidth":dd.get('w',0),"TargetDepth":dd.get('dp',0)})
    _hb=_drivable.get((dd['x'],dd['y']))
    if _hb:
        _hubn[_hb]+=1;globals()['_nveh']=globals().get('_nveh',0)+1
        for c_ in comps:
            if c_['__type']=='Sandbox.ModelCollider':c_['Static']=False
        comps.append({"__type":"EstuaireVehicle","__guid":G(),"Label":"Dépanneuse" if dd['kind']=='vista_pickup' else "Voiture","MaxSpeedKmh":70,"UseDistance":300,"FlipForward":False})
    sc=dd['scale']
    veg['Children'].append({"__guid":G(),"Flags":0,"Name":dd['kind'],"Position":f"{dd['x']*39.37:.1f},{dd['y']*39.37:.1f},{dd['z']*39.37:.1f}",
      "Rotation":f"0,0,{__import__('math').sin(yaw/2):.6f},{__import__('math').cos(yaw/2):.6f}","Scale":f"{sc},{sc},{sc}","Tags":"vegetation","Enabled":True,"Components":comps})
    if any(c_['__type']=='EstuaireVehicle' for c_ in comps):
        veg['Children'][-1].update({"Tags":"vehicle","NetworkMode":2,"NetworkOrphaned":1,"OwnerTransfer":1})
    if dd['kind'].startswith('street_lamp') and (_lampn:=globals().get('_lampn',0)+1) and globals().__setitem__('_lampn',_lampn) is None and _lampn%2==0:
        lz=dd['z']+dd.get('h',5)-.7
        veg['Children'].append({"__guid":G(),"Flags":0,"Name":"Lumière lampadaire","Position":f"{dd['x']*39.37:.1f},{dd['y']*39.37:.1f},{lz*39.37:.1f}",
          "Tags":"light","Enabled":True,"Components":[{"__type":"Sandbox.PointLight","__guid":G(),"LightColor":"1,0.82,0.62,1","Intensity":10,"Temperature":3400,"Radius":1100,"Attenuation":1,
          "Shadows":False,"FogMode":"Enabled","FogStrength":1}]})
_LMC={'warm':("1,0.8,0.55,1",3300),'cool':("0.85,0.92,1,1",5600),'blue':("0.2,0.35,1,1",9000)}
for lx,ly,lz,lk in (json.load(open(SRC/'landmark_lights.json')) if (SRC/'landmark_lights.json').exists() else []):
    veg['Children'].append({"__guid":G(),"Flags":0,"Name":"Éclairage de façade","Position":f"{lx*39.37:.1f},{ly*39.37:.1f},{lz*39.37:.1f}",
      "Tags":"light","Enabled":True,"Components":[{"__type":"Sandbox.PointLight","__guid":G(),"LightColor":_LMC[lk][0],"Intensity":6,"Temperature":_LMC[lk][1],"Radius":700,"Attenuation":1,"Shadows":False}]})
for lx,ly,lz in (json.load(open(SRC/'extra_lights.json')) if (SRC/'extra_lights.json').exists() else []):
    veg['Children'].append({"__guid":G(),"Flags":0,"Name":"Lumière passage souterrain","Position":f"{lx*39.37:.1f},{ly*39.37:.1f},{lz*39.37:.1f}",
      "Tags":"tunnel","Enabled":True,"Components":[{"__type":"Sandbox.PointLight","__guid":G(),"LightColor":"0.9,0.95,1,1","Intensity":3,"Temperature":5200,"Radius":400,"Attenuation":1,"Shadows":False}]})
DOOR_IMPORT_FIX_KIT=-90
# Façades du kit Poly Haven (CC0) : modules de 3 m posés au nu des façades par build.py (kit.json).
exec(open('/tmp/kit/kitpack.py').read());_kitj=json.load(open(SRC/'kit.json'));print('kit models',kitpack(OUT,items=_kitj))
_kit={"__guid":G(),"Flags":0,"Name":"Façades (kit Poly Haven CC0)","Enabled":True,"Components":[],"Children":[]}
for k_ in _kitj:
    _y=math.radians(k_['yaw']+DOOR_IMPORT_FIX_KIT);_t=k_['tint']
    _kit['Children'].append({"__guid":G(),"Flags":0,"Name":k_['m'],"Position":f"{k_['x']*39.37:.1f},{k_['y']*39.37:.1f},{k_['z']*39.37:.1f}",
      "Rotation":f"0,0,{math.sin(_y/2):.6f},{math.cos(_y/2):.6f}","Scale":f"1,{k_['sx']},{k_['sz']}","Tags":"facade","Enabled":True,
      "Components":[{"__type":"Sandbox.ModelRenderer","__guid":G(),"BodyGroups":18446744073709551615,"Model":f"models/estuaire/kit/{kit_model_name(k_)}.vmdl","RenderType":"On","Tint":f"{_t[0]},{_t[1]},{_t[2]},1"}]})
# Mobilier original (mobilier.py) : un modèle s&box par objet, avec collision propre ; même recalage de -90° que les portes.
(M/'mobilier').mkdir(exist_ok=True)
for f_ in (SRC/'mobilier').glob('*.fbx'):shutil.copy(f_,M/'mobilier'/f_.name)
for m_ in _mob['modeles']:(M/'mobilier'/f'{m_}.vmdl').write_text(vmdl(f'mobilier/mob_{m_}.fbx',f'mobilier/mob_{m_}_col.fbx'))
_mo={"__guid":G(),"Flags":0,"Name":"Mobilier original d'Estuaire","Enabled":True,"Components":[],"Children":[]}
for o_ in _mob['objets']:
    _y=math.radians(o_['yaw']+DOOR_IMPORT_FIX_KIT);_mp=f"models/estuaire/mobilier/{o_['m']}.vmdl"
    _mo['Children'].append({"__guid":G(),"Flags":0,"Name":o_['m'],"Position":U(o_['x'],o_['y'],o_['z']),"Rotation":f"0,0,{math.sin(_y/2):.6f},{math.cos(_y/2):.6f}","Scale":"1,1,1","Tags":"world","Enabled":True,
      "Components":[{"__type":"Sandbox.ModelRenderer","__guid":G(),"BodyGroups":18446744073709551615,"Model":_mp,"RenderType":"On","Tint":"1,1,1,1"},
                    {"__type":"Sandbox.ModelCollider","__guid":G(),"IsTrigger":False,"Model":_mp,"Static":True}]})
objs.append(_mo);print('mobilier original',len(_mo['Children']))
objs.append(_kit);print('kit objets',len(_kit['Children']))
objs.append(veg);print('vehicules',globals().get('_nveh',0),_hubn)
import math as _m
doors=json.load(open(SRC/'doors.json'))
# Les battants sont des FBX importés avec la même rotation que les secteurs (recalage mesuré : +90°) :
# on la compense ici puisque l'ancrage tourne déjà tout le groupe.
DOOR_IMPORT_FIX=-90
seen=set()
for dd in doors:
    hx,hy,hz=dd['hinge_m'];yaw=_m.radians(dd['closed_deg']+DOOR_IMPORT_FIX)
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
effets_scene(objs,cam)
objs.append({"__guid":G(),"Flags":0,"Name":"Cycle jour/nuit","Position":"0,0,0","Rotation":"0,0,0,1","Scale":"1,1,1","Tags":"","Enabled":True,
  "Components":[{"__type":"EstuaireDayNight","__guid":G(),"DayLengthMinutes":48,"StartHour":10,"Running":True,"Hour":10,"SkyYawOffset":36,"DaySky":"materials/estuaire/ciel/ciel_jour.vmat","DuskSky":"materials/estuaire/ciel/ciel_couchant.vmat","NightSky":"materials/estuaire/ciel/ciel_nuit.vmat"}],"Children":[]})
# Everything placed from plan coordinates goes under one anchor that re-aligns itself on the imported sector geometry.
_top=lambda o:o['Name'] in ('Sun','2D Skybox','Modèle du joueur','Serveur RP Estuaire','Interface RP','Cycle jour/nuit','Eau du fleuve','Brume volumétrique') or o['Name'].startswith(('Estuaire R','Estuaire C')) or any(c['__type']=='Sandbox.CameraComponent' for c in o.get('Components',[]))
_sb=json.load(open(SRC/'manifest.json'))['sector_bounds'];_ref='R11' if 'R11' in _sb else sorted(_sb)[0];_b=_sb[_ref]
anchor={"__guid":G(),"Flags":0,"Name":"Ancrage Estuaire (recalage automatique)","Position":"0,0,0","Rotation":"0,0,0,1","Scale":"1,1,1","Tags":"","Enabled":True,"NetworkMode":2,
  "Components":[{"__type":"EstuaireAnchor","__guid":G(),"ReferenceModel":f"models/estuaire/{_ref}.vmdl",
  "ExpectedMins":",".join(f"{v*39.37:.1f}" for v in _b[:3]),"ExpectedMaxs":",".join(f"{v*39.37:.1f}" for v in _b[3:])}],
  "Children":[o for o in objs if not _top(o)]}
objs=[o for o in objs if _top(o)]+[anchor]
print('anchor children',len(anchor['Children']),'ref',_ref,_b)
sc=dict(base);sc['__guid']=G();sc['GameObjects']=objs;sc['Title']='estuaire';sc['Description']='Estuaire, 12 secteurs, 64 joueurs'
# paquets du catalogue référencés par le code : l'éditeur ne les monte au chargement de la scène que s'ils sont listés ici
_cs=''.join(open(f,encoding='utf-8').read() for f in glob.glob('/tmp/pkg_code/Code/Estuaire/*.cs'))
sc['__references']=sorted(set(re.findall(r'Cloud\.(?:Model|Material)\( *"([^"]+)"',_cs)))
(SC/'estuaire.scene').write_text(json.dumps(sc,indent=2,ensure_ascii=False))
shutil.copytree('/tmp/pkg_code/Code',OUT/'Code',dirs_exist_ok=True)
print(sum(1 for _ in OUT.rglob('*') if _.is_file()),'files')
