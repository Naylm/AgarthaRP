# Kit de façades Poly Haven « Modular Urban Apartments » (CC0) -> modèles s&box rendus seuls (la collision reste celle du bâtiment).
# Variantes : enduits recolorés / briques / pierre (matériau « plaster » remplacé) et couleurs de menuiseries (atlas « objects » recoloré).
import shutil,glob,os,json
from pathlib import Path
from PIL import Image
import numpy as np
WALLS={'cream':(226,212,186),'white':(236,233,226),'grey':(188,188,184),'ochre':(214,178,118),'rose':(218,176,160),'sage':(182,192,166),
       'bluegrey':(176,186,196),'terra':None,'brick':'brick_wall_02','sandstone':'white_sandstone_blocks_02','stucco':'white_stucco'}
FRAMES={'dark':None,'white':(232,230,222),'green':(62,92,70),'wood':(120,82,52),'blue':(92,106,124)}
def kit_model_name(it):
    m=it['m']
    if m.startswith('km_') or m=='kw_blank':return f"{m}__{it['wv']}__{it['fv']}"
    if m=='kc_pier':return f"{m}__{it['wv']}"
    return m
def _recolor(src,dst,rgb,scale=1.0):
    a=np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
    L=a@np.array([.299,.587,.114],np.float32);L/=L.mean()
    out=np.clip(L[...,None]*np.array(rgb,np.float32)*scale,0,255).astype(np.uint8)
    Image.fromarray(out).save(dst,quality=90)
def _vmat(path,col,nrm,rgh,scale=1.0,metal=0.0):
    L=['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SPECULAR"\t\t"1"',f'\t"TextureColor"\t\t"{col}"',f'\t"TextureNormal"\t\t"{nrm}"',
       f'\t"TextureRoughness"\t\t"{rgh}"','\t"g_flModelTintAmount"\t\t"0.000000"','\t"g_flMetalness"\t\t"%.6f"'%metal,'\t"g_bFogEnabled"\t\t"1"',
       '\t"g_vTexCoordOffset"\t\t"[0.000 0.000]"','\t"g_vTexCoordScale"\t\t"[%.3f %.3f]"'%(scale,scale),'}']
    Path(path).write_text('\n'.join(L)+'\n')
VM='''<!-- kv3 encoding:text:version{{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d}} format:modeldoc29:version{{3cec427c-1b0e-4d48-a90a-0436f33a6041}} -->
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
						filename = "models/estuaire/kit/{fbx}"
						import_translation = [ 0.0, 0.0, 0.0 ]
						import_rotation = [ 0.0, 0.0, 0.0 ]
						import_scale = {scale}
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
		]
		model_archetype = "static_prop_model"
		primary_associated_entity = "prop_static"
		anim_graph_name = ""
		base_model_name = ""
	}}
}}
'''
def kitpack(OUT,SCALE=39.37,items=()):
    KM=OUT/'Assets/models/estuaire/kit';KT=OUT/'Assets/materials/estuaire/kit'
    shutil.rmtree(KM,ignore_errors=True);KM.mkdir(parents=True,exist_ok=True);KT.mkdir(parents=True,exist_ok=True)
    src='/tmp/phm/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_'
    for m in ['plaster','trim_01','trim_02','objects']:
        for suf,dst in (('diff','color'),('nor_gl','normal'),('rough','rough')):
            o=KT/f'kit_{m}_{dst}.jpg'
            if not o.exists():Image.open(f'{src}{m}_{suf}_2k.png').convert('RGB').save(o,quality=90)
        _vmat(KT/f'kit_{m}.vmat',f'materials/estuaire/kit/kit_{m}_color.jpg',f'materials/estuaire/kit/kit_{m}_normal.jpg',f'materials/estuaire/kit/kit_{m}_rough.jpg')
    K='materials/estuaire/kit/'
    # bandeaux et corniches en pierre claire (l'atlas d'origine est brun)
    for t in ('trim_01','trim_02'):
        o=KT/f'kit_{t}_stone_color.jpg'
        if not o.exists():_recolor(KT/f'kit_{t}_color.jpg',o,(210,203,190))
        _vmat(KT/f'kit_{t}.vmat',K+o.name,K+f'kit_{t}_normal.jpg',K+f'kit_{t}_rough.jpg')
    for w,v in WALLS.items():
        if v is None:_vmat(KT/f'kit_wall_{w}.vmat',K+'kit_plaster_color.jpg',K+'kit_plaster_normal.jpg',K+'kit_plaster_rough.jpg')
        elif isinstance(v,tuple):
            o=KT/f'kit_plaster_{w}_color.jpg'
            if not o.exists():_recolor(KT/'kit_plaster_color.jpg',o,v)
            _vmat(KT/f'kit_wall_{w}.vmat',K+o.name,K+'kit_plaster_normal.jpg',K+'kit_plaster_rough.jpg')
        else:
            for suf in ('color','normal','rough'):shutil.copy(f'/tmp/phcache/{v}_{suf}.jpg',KT/f'{v}_{suf}.jpg')
            _vmat(KT/f'kit_wall_{w}.vmat',K+f'{v}_color.jpg',K+f'{v}_normal.jpg',K+f'{v}_rough.jpg',1.5 if w!='stucco' else 1.0)
    for f,v in FRAMES.items():
        if v is None:_vmat(KT/f'kit_frame_{f}.vmat',K+'kit_objects_color.jpg',K+'kit_objects_normal.jpg',K+'kit_objects_rough.jpg');continue
        o=KT/f'kit_objects_{f}_color.jpg'
        if not o.exists():_recolor(KT/'kit_objects_color.jpg',o,v,.9)
        _vmat(KT/f'kit_frame_{f}.vmat',K+o.name,K+'kit_objects_normal.jpg',K+'kit_objects_rough.jpg')
    Image.new('RGB',(4,4),(60,72,78)).save(KT/'kit_glass_color.png');Image.new('RGB',(4,4),(110,110,110)).save(KT/'kit_glass_trans.png')
    (KT/'kit_glass.vmat').write_text('\n'.join(['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SPECULAR"\t\t"1"','\t"F_TRANSLUCENT"\t\t"1"',
        '\t"TextureColor"\t\t"materials/estuaire/kit/kit_glass_color.png"','\t"TextureTranslucency"\t\t"materials/estuaire/kit/kit_glass_trans.png"',
        '\t"g_flOpacityScale"\t\t"0.700000"','\t"TextureRoughness"\t\t"[0.050000 0.050000 0.050000 0.000000]"','\t"g_flMetalness"\t\t"0.300000"','}'])+'\n')
    def remaps(w,f):
        mp={'plaster':f'kit_wall_{w}','trim_01':'kit_trim_01','trim_02':'kit_trim_02','objects':f'kit_frame_{f}','glass':'kit_glass'}
        return ''.join(f'\t\t\t\t\t\t\t{{\n\t\t\t\t\t\t\t\tfrom = "modular_urban_apartments_facade_{a}.vmat"\n\t\t\t\t\t\t\t\tto = "materials/estuaire/kit/{b}.vmat"\n\t\t\t\t\t\t\t}},\n' for a,b in mp.items())
    for f in glob.glob('/tmp/kit/models/*.fbx'):shutil.copy(f,KM/Path(f).name)
    done=set()
    for it in items:
        nm=kit_model_name(it)
        if nm in done:continue
        done.add(nm);parts=nm.split('__');w=parts[1] if len(parts)>1 else 'terra';fr=parts[2] if len(parts)>2 else 'dark'
        (KM/f'{nm}.vmdl').write_text(VM.format(remaps=remaps(w,fr),fbx=parts[0]+'.fbx',scale=SCALE))
    return len(done)
