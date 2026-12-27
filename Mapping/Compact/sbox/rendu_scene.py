# Rendu d'Estuaire : ciels HDRI, eau à réflexions planaires, brume volumétrique, sondes, post-traitement et particules.
# Exécuté par pack_sbox.py (utilise MAT, SRC, G, U, H, plan).
import math
(MAT/'ciel').mkdir(exist_ok=True);(MAT/'eau').mkdir(exist_ok=True)
for _c in ('jour','couchant','nuit'):   # Poly Haven (CC0), soleil écrêté par sbox/ciels.py
    shutil.copy(f'/tmp/hdri/ciel_{_c}.exr',MAT/'ciel'/f'ciel_{_c}.exr')
    (MAT/'ciel'/f'ciel_{_c}.vmat').write_text('\n'.join(['"Layer0"','{','\t"shader"\t\t"shaders/sky.shader"','\t"F_TEXTURE_FORMAT2"\t\t"6"',
        f'\t"SkyTexture"\t\t"materials/estuaire/ciel/ciel_{_c}.exr"','}'])+'\n')
shutil.copy(MAT/'solid'/'water_normal.png',MAT/'eau'/'fleuve_normal.png')
(MAT/'eau'/'fleuve.vmat').write_text('\n'.join(['"Layer0"','{','\t"shader"\t\t"shaders/water.shader"','\t"SurfaceColor"\t\t"[0.052000 0.058000 0.034000 0.000000]"',
    '\t"Opacity"\t\t"0.720"','\t"g_fRoughness"\t\t"0.030"','\t"DetailNormal"\t\t"materials/estuaire/eau/fleuve_normal.png"','\t"DetailScale"\t\t"300.000"','\t"DetailSpeed"\t\t"0.350"','\t"DetailStrength"\t\t"0.180"',
    '\t"WaterFogColor"\t\t"[0.060000 0.064000 0.036000 0.000000]"','\t"WaterFogDepthRange"\t\t"[0.000 60.000]"','\t"UndersideColor"\t\t"[0.050000 0.060000 0.036000 0.000000]"','\t"RefractionStrength"\t\t"0.600"','}'])+'\n')
_M=39.37
def _go(nom,pos,comps,tags='',enfants=(),rot='0,0,0,1'):
    return {"__guid":G(),"Flags":0,"Name":nom,"Position":pos,"Rotation":rot,"Scale":"1,1,1","Tags":tags,"Enabled":True,"Components":comps,"Children":list(enfants)}
def _boite(dx,dy,z0,z1):return {"Mins":f"{-dx*_M:.0f},{-dy*_M:.0f},{z0*_M:.0f}","Maxs":f"{dx*_M:.0f},{dy*_M:.0f},{z1*_M:.0f}"}
_PF=json.load(open(Path(__file__).with_name('particules.json')))
def _rng(a,b,ev='Seed'):return {"Type":"Range","Evaluation":ev,"Constants":f"{a},{b},0,0"}
def particules(nom,pos,emetteur,vie,taille,vitesse,teinte,force,maxi,feather=20,alpha=None):
    e,r=(json.loads(json.dumps(c)) for c in _PF[:2])
    for c in (e,r):c['__guid']=G()
    e.update(Lifetime=_rng(*vie),Scale=_rng(*taille,'Life'),StartVelocity=_rng(*vitesse),Tint=teinte,ForceDirection=force,MaxParticles=maxi)
    if alpha is not None:e['Gradient']={"Type":"Range","Evaluation":"Particle","ConstantA":"1,1,1,1","ConstantB":"1,1,1,1"}
    r.update(DepthFeather=feather)
    return _go(nom,pos,[e,r,{"__guid":G(),"Delay":0,"DestroyOnEnd":False,"Burst":0,"RateOverDistance":0,"Loop":True,"Duration":10,**emetteur}],'particles')
def effets_scene(objs,cam):
    for o in objs:
        for c in o.get('Components',[]):
            if c['__type']=='Sandbox.DirectionalLight':c.update(ShadowHardness=0,ShadowCascadeCount=4,ShadowCascadeSplitRatio=.91,ContactShadows=True,FogMode='Enabled',FogStrength=1,LightColor='2.3,2.17,1.97,1',SkyColor='0.16,0.20,0.26,1')
            if c['__type']=='Sandbox.AmbientLight':c['Color']='0.09,0.095,0.105,1'
            if c['__type']=='Sandbox.SkyBox2D':c.update(SkyMaterial='materials/estuaire/ciel/ciel_jour.vmat',SkyIndirectLighting=True)
    cam['Components']+=[
        {"__type":"Sandbox.AmbientOcclusion","__guid":G(),"__version":1,"DenoiseMode":"Temporal","FalloffRange":.6,"Intensity":1,"Quality":"Medium","Radius":96,"ThinCompensation":5},
        {"__type":"Sandbox.Bloom","__guid":G(),"__version":1,"Mode":"Additive","Strength":.25,"Threshold":1.1,"Gamma":2.2,"Tint":"1,1,1,1"},
        {"__type":"Sandbox.Tonemapping","__guid":G(),"__version":3,"AutoExposureEnabled":True,"ExposureCompensation":0,"ExposureMethod":"RGB","MaximumExposure":2,"MinimumExposure":1,"Mode":"ACES","Rate":1}]
    # poussières dans la lumière, autour de la caméra
    cam['Children'].append(particules('Poussières','0,0,0',{"__type":"Sandbox.ParticleBoxEmitter","Rate":9,"Size":"900,900,360"},(6,10),(.7,.7),(1,5),'1,0.95,0.85,0.35','0,0,-1',90,4,1))
    # Fleuve : une seule surface au niveau -1 m ; partout ailleurs le terrain est plus haut (contrôlé par controle_ville.py)
    objs.append(_go('Eau du fleuve',f'0,0,{-1.0*_M:.2f}',[{"__type":"Sandbox.WaterBody","__guid":G(),"Size":f"{3600*_M:.0f},{3600*_M:.0f}","Depth":round(2.15*_M,1),"Ocean":False,"Material":"materials/estuaire/eau/fleuve.vmat",
        "Reflections":"Planar","ReflectionEnvironment":"Sky","Refraction":True,"Waves":True,"WaveHeight":2.5,"WaveLength":220,"WaveSpeed":.6,"Effects":True,"Underwater":True}],'water'))
    # Brume légère qui accroche la lumière, plus dense au ras du sol et du fleuve
    objs.append(_go('Brume volumétrique','0,0,0',[{"__type":"Sandbox.VolumetricFogVolume","__guid":G(),"Bounds":_boite(1700,1700,-4,45),"Color":"1,0.98,0.95,1","FalloffExponent":.5,"Strength":.018},
        {"__type":"Sandbox.CubemapFog","__guid":G(),"Blur":.35,"StartDistance":round(350*_M),"EndDistance":round(1900*_M),"FalloffExponent":2.2,"HeightExponent":2,"HeightStart":round(120*_M),"HeightWidth":round(160*_M),"Sky":"materials/estuaire/ciel/ciel_jour.vmat","Tint":"1,1,1,1"}]))
    # Sondes de réflexion : une par case de 330 m sur la ville, calculées une seule fois au chargement
    sondes=[]
    for ix in (-1,0,1):
        for iy in (-1,0,1):
            x,y=ix*330,iy*330
            sondes.append(_go(f'Sonde {len(sondes)+1}',U(x,y,max(0,H(x,y))+9),[{"__type":"Sandbox.EnvmapProbe","__guid":G(),"__version":2,"Mode":"Realtime","UpdateStrategy":"OnEnabled","Bounds":_boite(175,175,-30,70),"Projection":"Box","Resolution":"Small",
                "Feathering":400,"MaxDistance":round(3000*_M),"Priority":10,"TintColor":"1,1,1,1","ZNear":16,"ZFar":60000,"MultiBounce":False,"RenderExcludeTags":"particles"}]))
    objs.append(_go('Sondes de réflexion','0,0,0',[],enfants=sondes))
    # Fumées de cheminée : 28 foyers répartis, au moins 45 m entre deux
    ch=json.load(open(SRC/'cheminees.json'));pris=[]
    for x,y,z in sorted(ch,key=lambda c:(math.sin(c[0]*12.9898+c[1]*78.233)*43758.5453)%1):
        if len(pris)<28 and all(math.hypot(x-a,y-b)>45 for a,b,_ in pris):pris.append((x,y,z))
    ef=[particules(f'Fumée {i+1}',U(*p),{"__type":"Sandbox.ParticleSphereEmitter","Radius":4,"Rate":3,"RadialVelocity":0,"Velocity":0},(5,8),(12,85),(25,40),'0.86,0.86,0.88,0.28','14,8,60',30) for i,p in enumerate(pris)]
    for o in _mob['objets']:
        if o['m']=='fontaine_place':ef.append(particules('Embruns de la fontaine',U(o['x'],o['y'],o['z']+3.1),{"__type":"Sandbox.ParticleSphereEmitter","Radius":5,"Rate":45,"RadialVelocity":30,"Velocity":0},(.9,1.2),(4,16),(70,95),'0.92,0.96,1,0.45','0,0,-900',70,4,1))
    objs.append(_go('Particules','0,0,0',[],enfants=ef))
    print('rendu : sondes',len(sondes),'fumées',len(pris),'effets',len(ef))
