# Kit de façades Poly Haven « Modular Urban Apartments » (CC0) -> modèles s&box rendus seuls (la collision reste celle du bâtiment).
# Variantes : enduits recolorés / briques / pierre (matériau « plaster » remplacé) et couleurs de menuiseries (atlas « objects » recoloré).
import shutil,glob,os,json
from pathlib import Path
from PIL import Image
import numpy as np
# Enduits et pierres du pays nantais : (couleur moyenne) sur l'enduit neutre, ou nom d'une texture de pierre.
WALLS={'cream':(222,211,188),'white':(229,226,217),'grey':(190,189,183),'ochre':(216,195,155),'rose':(214,192,176),'sage':(196,200,182),
       'bluegrey':(192,198,201),'terra':(205,176,148),'brick':'brick_wall_02','sandstone':'tuffeau','stucco':(236,232,222),
       'miel':(224,190,132),'abricot':(226,180,142),'saumon':(212,160,140),'lin':(206,196,176),'sable':(214,200,164),'vert_eau':(180,196,184),'bleu_pale':(172,190,204),
       'jaune':(234,212,150),'brique_rose':(190,132,108),'ardoise_claire':(158,166,172),'perle':(214,214,208),'mastic':(188,176,156),'vieux_rose':(204,170,164),'moellon':'moellon'}
FRAMES={'dark':((72,76,80),(224,222,214)),'white':((222,220,211),(228,226,219)),'green':((92,116,99),(226,224,216)),'wood':((126,88,58),(126,88,58)),'blue':((116,140,152),(226,225,220)),   # (volets et portes, menuiseries)
        'marine':((44,64,92),(228,226,219)),'bordeaux':((112,40,42),(226,222,212)),'olive':((112,116,76),(224,220,206)),'lavande':((134,132,164),(228,226,222)),'sapin':((36,68,54),(222,218,206)),
        'taupe':((132,120,104),(226,222,212)),'turquoise':((70,134,138),(230,228,222)),'rouge':((158,54,42),(228,224,214)),'ocre':((186,140,74),(226,220,206)),'anthracite':((52,54,57),(58,60,63))}
MACONNERIE=('kw_blank','kc_pier','kc_a_brique','kc_a_pilastre','kc_a_bois')
def kit_model_name(it):
    m=it['m']
    if m.startswith('km_') or m=='kw_blank':return f"{m}__{it['wv']}"          # maçonnerie : seule la teinte du mur compte
    if m.startswith(('kj_','kf_')):return f"{m}__cream__{it['fv']}"               # menuiseries : seule la couleur des volets compte
    return m
def _recolor(src,dst,rgb,scale=1.0):
    a=np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
    L=a@np.array([.299,.587,.114],np.float32);L/=L.mean()
    out=np.clip(L[...,None]*np.array(rgb,np.float32)*scale,0,255).astype(np.uint8)
    Image.fromarray(out).save(dst,quality=90)
def _vmat(path,col,nrm,rgh,ao=None,scale=1.0,metal=0.0):
    import re as _re;_e=json.loads(Path('/tmp/phcache/echelle.json').read_text());scale/=_e.get(_re.sub('_color[.]jpg$','',col.split('/')[-1]),1)   # grandes textures : voir matieres.py
    L=['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SPECULAR"\t\t"1"',f'\t"TextureColor"\t\t"{col}"',f'\t"TextureNormal"\t\t"{nrm}"',
       f'\t"TextureRoughness"\t\t"{rgh}"','\t"g_flModelTintAmount"\t\t"0.000000"','\t"g_flMetalness"\t\t"%.6f"'%metal,'\t"g_bFogEnabled"\t\t"1"',
       '\t"g_vTexCoordOffset"\t\t"[0.000 0.000]"','\t"g_vTexCoordScale"\t\t"[%.4f %.4f]"'%(scale,scale),
       '\t"F_DETAIL_TEXTURE"\t\t"1"','\t"TextureDetail"\t\t"materials/estuaire/ph/ground_variation_detail.png"','\t"g_flDetailBlendFactor"\t\t"0.700"','\t"g_vDetailTexCoordScale"\t\t"[0.071 0.071]"',
       *([f'\t"TextureAmbientOcclusion"\t\t"{ao}"'] if ao else []),'}']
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
    K='materials/estuaire/kit/';C='/tmp/phcache/'
    PT=OUT/'Assets/materials/estuaire/ph';PT.mkdir(parents=True,exist_ok=True);PH_='materials/estuaire/ph/'     # mêmes fichiers que la ville : chargés une seule fois
    def tex(slug,dst=None,rgb=None):
        cs=slug
        if slug.startswith('enduit'):slug='enduit'        # relief commun à tous les enduits
        for suf in ('normal','rough'):shutil.copy(f'{C}{slug}_{suf}.jpg',PT/f'{slug}_{suf}.jpg')
        o=PT/f'{dst or cs}_color.jpg'
        if not o.exists():_recolor(f'{C}{cs}_color.jpg',o,rgb) if rgb else shutil.copy(f'{C}{cs}_color.jpg',o)
        ao=os.path.exists(f'{C}{slug}_ao.jpg') and shutil.copy(f'{C}{slug}_ao.jpg',PT/f'{slug}_ao.jpg')
        return PH_+o.name,PH_+f'{slug}_normal.jpg',PH_+f'{slug}_rough.jpg',(PH_+f'{slug}_ao.jpg' if ao else None)
    for w,v in WALLS.items():_vmat(KT/f'kit_wall_{w}.vmat',*tex(f'enduit_{w}' if isinstance(v,tuple) else v))
    _vmat(KT/'fr_pierre.vmat',*tex('pierre_lisse'))
    def uni(n,rgb,rough,metal=0.0):
        g=FIN.genre(n);FIN.colorer(rgb,g,KT/f'{n}_color.jpg')
        (KT/f'{n}.vmat').write_text('\n'.join(['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SPECULAR"\t\t"1"',f'\t"TextureColor"\t\t"{K}{n}_color.jpg"',f'\t"TextureNormal"\t\t"materials/estuaire/ph/peint_{g}_normal.jpg"',
            '\t"TextureRoughness"\t\t"[%.6f %.6f %.6f 0.000000]"'%((rough,)*3),'\t"g_flMetalness"\t\t"%.6f"'%metal,'\t"g_bFogEnabled"\t\t"1"','}'])+'\n')
    def feuillage(n,rgb):
        # feuilles et pétales : la lumière traverse, visibles des deux côtés
        Image.new('RGB',(4,4),rgb).save(KT/f'{n}_color.png')
        (KT/f'{n}.vmat').write_text('\n'.join(['"Layer0"','{','\t"shader"\t\t"shaders/foliage.shader"','\t"F_TRANSMISSIVE"\t\t"1"','\t"F_RENDER_BACKFACES"\t\t"1"',f'\t"TextureColor"\t\t"{K}{n}_color.png"',
            f'\t"TextureTransmissiveColor"\t\t"{K}{n}_color.png"','\t"TextureRoughness"\t\t"[0.750000 0.750000 0.750000 0.000000]"','\t"NormalVariation"\t\t"0.000"','}'])+'\n')
    def voilage():
        # rideaux : la lumière traverse le tissu
        Image.new('RGB',(4,4),(226,222,212)).save(KT/'fr_rideau_color.png')
        (KT/'fr_rideau.vmat').write_text('\n'.join(['"Layer0"','{','\t"shader"\t\t"shaders/foliage.shader"','\t"F_TRANSMISSIVE"\t\t"1"','\t"F_RENDER_BACKFACES"\t\t"1"',f'\t"TextureColor"\t\t"{K}fr_rideau_color.png"',
            f'\t"TextureTransmissiveColor"\t\t"{K}fr_rideau_color.png"','\t"TextureRoughness"\t\t"[0.950000 0.950000 0.950000 0.000000]"','\t"NormalVariation"\t\t"0.000"','}'])+'\n')
    for f,(volet,men) in FRAMES.items():uni(f'fr_volet_{f}',volet,.62);uni(f'fr_menuiserie_{f}',men,.42)
    uni('fr_fer',(34,36,38),.45,.3);voilage();uni('fr_zinc',(142,148,152),.38,.7);uni('fr_alu',(66,69,73),.4,.3);uni('fr_store',(214,212,204),.7);_vmat(KT/'fr_beton.vmat',*tex('beton'));_vmat(KT/'fr_bois.vmat',*tex('bardage'));_vmat(KT/'fr_brique.vmat',*tex('brique_unie'));_vmat(KT/'fr_tuile.vmat',*tex('terre_cuite'));feuillage('fr_feuille',(74,98,44));feuillage('fr_fleur',(168,120,176))
    Image.new('RGB',(4,4),(52,62,68)).save(KT/'kit_glass_color.png');Image.new('RGB',(4,4),(96,96,96)).save(KT/'kit_glass_trans.png')
    (KT/'kit_glass.vmat').write_text('\n'.join(['"Layer0"','{','\t"shader"\t\t"shaders/complex.shader"','\t"F_SPECULAR"\t\t"1"','\t"F_TRANSLUCENT"\t\t"1"',
        '\t"TextureColor"\t\t"materials/estuaire/kit/kit_glass_color.png"','\t"TextureTranslucency"\t\t"materials/estuaire/kit/kit_glass_trans.png"',
        '\t"g_flOpacityScale"\t\t"0.600000"','\t"TextureRoughness"\t\t"[0.050000 0.050000 0.050000 0.000000]"','\t"g_flMetalness"\t\t"0.300000"','}'])+'\n')
    def remaps(w,f):
        mp={'mur':f'kit_wall_{w}','pierre':'fr_pierre','menuiserie':f'fr_menuiserie_{f}','volet':f'fr_volet_{f}','fer':'fr_fer','verre':'kit_glass','rideau':'fr_rideau','zinc':'fr_zinc','alu':'fr_alu','store':'fr_store','beton':'fr_beton','bois':'fr_bois','brique':'fr_brique','tuile':'fr_tuile','feuille':'fr_feuille','fleur':'fr_fleur'}
        return ''.join(f'\t\t\t\t\t\t\t{{\n\t\t\t\t\t\t\t\tfrom = "fr_{a}.vmat"\n\t\t\t\t\t\t\t\tto = "materials/estuaire/kit/{b}.vmat"\n\t\t\t\t\t\t\t}},\n' for a,b in mp.items())
    for f in glob.glob('/tmp/kit/fr/*.fbx'):shutil.copy(f,KM/Path(f).name)
    done=set()
    for it in items:
        nm=kit_model_name(it)
        if nm in done:continue
        done.add(nm);parts=nm.split('__');w=parts[1] if len(parts)>1 else 'cream';fr=parts[2] if len(parts)>2 else 'dark'
        (KM/f'{nm}.vmdl').write_text(VM.format(remaps=remaps(w,fr),fbx=parts[0]+'.fbx',scale=SCALE))
    return len(done)
