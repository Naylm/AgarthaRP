# Kit de façades Poly Haven « Modular Urban Apartments » (CC0) -> modèles s&box rendus seuls (la collision reste celle du bâtiment).
import shutil,glob,os
from pathlib import Path
from PIL import Image
def kitpack(OUT,SCALE=39.37):
    KM=OUT/'Assets/models/estuaire/kit';KT=OUT/'Assets/materials/estuaire/kit';KM.mkdir(parents=True,exist_ok=True);KT.mkdir(parents=True,exist_ok=True)
    src='/tmp/phm/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_'
    mats=['plaster','trim_01','trim_02','objects']
    for m in mats:
        for suf,dst in (('diff','color'),('nor_gl','normal'),('rough','rough')):
            o=KT/f'kit_{m}_{dst}.jpg'
            if not o.exists():Image.open(f'{src}{m}_{suf}_2k.png').convert('RGB').save(o,quality=90)
        L=['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SPECULAR"\t\t"1"',
           f'\t"TextureColor"\t\t"materials/estuaire/kit/kit_{m}_color.jpg"',f'\t"TextureNormal"\t\t"materials/estuaire/kit/kit_{m}_normal.jpg"',
           f'\t"TextureRoughness"\t\t"materials/estuaire/kit/kit_{m}_rough.jpg"','\t"g_flModelTintAmount"\t\t"%s"'%('1.000000' if m=='plaster' else '0.000000'),
           '\t"g_vColorTint"\t\t"[1.000000 1.000000 1.000000 0.000000]"','\t"g_flMetalness"\t\t"0.000000"','\t"g_bFogEnabled"\t\t"1"','}']
        (KT/f'kit_{m}.vmat').write_text('\n'.join(L)+'\n')
    Image.new('RGB',(4,4),(60,72,78)).save(KT/'kit_glass_color.png');Image.new('RGB',(4,4),(110,110,110)).save(KT/'kit_glass_trans.png')
    (KT/'kit_glass.vmat').write_text('\n'.join(['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SPECULAR"\t\t"1"','\t"F_TRANSLUCENT"\t\t"1"',
        '\t"TextureColor"\t\t"materials/estuaire/kit/kit_glass_color.png"','\t"TextureTranslucency"\t\t"materials/estuaire/kit/kit_glass_trans.png"',
        '\t"g_flOpacityScale"\t\t"0.700000"','\t"TextureRoughness"\t\t"[0.050000 0.050000 0.050000 0.000000]"','\t"g_flMetalness"\t\t"0.300000"','}'])+'\n')
    remaps=''.join(f'\t\t\t\t\t\t\t{{\n\t\t\t\t\t\t\t\tfrom = "modular_urban_apartments_facade_{m}.vmat"\n\t\t\t\t\t\t\t\tto = "materials/estuaire/kit/kit_{m}.vmat"\n\t\t\t\t\t\t\t}},\n' for m in mats+['glass'])
    n=0
    for f in glob.glob('/tmp/kit/models/*.fbx'):
        f=Path(f);shutil.copy(f,KM/f.name);n+=1
        (KM/f'{f.stem}.vmdl').write_text(f'''<!-- kv3 encoding:text:version{{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d}} format:modeldoc29:version{{3cec427c-1b0e-4d48-a90a-0436f33a6041}} -->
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
						filename = "models/estuaire/kit/{f.name}"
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
		]
		model_archetype = "static_prop_model"
		primary_associated_entity = "prop_static"
		anim_graph_name = ""
		base_model_name = ""
	}}
}}
''')
    return n
