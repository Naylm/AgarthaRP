"""Estuaire compacte à deux rives (v2, 19/12/2026) : rive nord moderne, rive sud village ancien.
Dérivé de plan_city.py. Uses GDAL/OGR + GEOS 3.10+ CDT.
Run /usr/bin/python3 plan_city.py (GDAL python bindings). Units: meters.
All coordinates fictional, no imported Nantes map data.
"""
import json, math, random, ctypes as C
from pathlib import Path
from osgeo import ogr
from collections import defaultdict, Counter
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'generated';OUT.mkdir(exist_ok=True)
rng=random.Random(137)
ogr.UseExceptions()
def pt(x,y):g=ogr.Geometry(ogr.wkbPoint);g.AddPoint_2D(x,y);return g
def line(points):
    g=ogr.Geometry(ogr.wkbLineString)
    for x,y in points:g.AddPoint_2D(x,y)
    return g
def poly(points):
    r=ogr.Geometry(ogr.wkbLinearRing)
    for x,y in points:r.AddPoint_2D(x,y)
    if points[0]!=points[-1]:r.AddPoint_2D(*points[0])
    p=ogr.Geometry(ogr.wkbPolygon);p.AddGeometry(r);return p
def rect(a,b,c,d):return poly([(a,c),(b,c),(b,d),(a,d)])
def polygon_parts(g):
    if g is None or g.IsEmpty():return
    if g.GetGeometryName()=='POLYGON':yield g
    elif g.GetGeometryName() in ('MULTIPOLYGON','GEOMETRYCOLLECTION'):
        for i in range(g.GetGeometryCount()):yield from polygon_parts(g.GetGeometryRef(i))
def sandstone(x,y):
    # terrain elevation is zero on city/shore, rises gently at the natural fringe.
    r=max(abs(x)*.86,abs(y))
    return max(0,(r-770)/420)**2 * (14+5*math.sin(x/260)*math.cos(y/180))
def catmull(points,step=12,closed=False):
    """Centripetal-looking low tension Hermite, preserves all junction positions."""
    p=list(points);n=len(p);out=[]
    for i in range(n if closed else n-1):
        a=p[(i-1)%n] if closed or i else p[0];b=p[i];c=p[(i+1)%n];d=p[(i+2)%n] if closed or i+2<n else p[-1]
        m=max(1,int(math.dist(b,c)/step)+1)
        for k in range(m):
            t=k/m;t2=t*t;t3=t2*t
            out.append(tuple((2*t3-3*t2+1)*b[j]+(t3-2*t2+t)*.36*(c[j]-a[j])+(-2*t3+3*t2)*c[j]+(t3-t2)*.36*(d[j]-b[j]) for j in [0,1]))
    out.append(p[0] if closed else p[-1]);return out
# Ville compacte (env. 900 x 800 m) : contour en mètres réels, converti dans les unités du plan (x 1/0,48).
def MM(pts):return [(x/.48,y/.48) for x,y in pts]
outline=catmull(MM([(-475,-10),(-470,190),(-420,360),(-210,412),(0,420),(200,410),(350,388),(445,290),(452,60),(430,-150),(385,-320),(250,-425),(40,-455),(-200,-440),(-365,-385),(-440,-260),(-470,-130)]),22,True)
territory=poly(outline).MakeValid()
def north(x):return 65+77*math.sin((x+140)/470)+17*math.sin(x/190)
def south(x):return -305+49*math.sin((x-90)/430)+18*math.sin(x/250)
def ic(x):return (north(x)+south(x))/2+8*math.sin(x/125)
def Nm(x):return north(x/.48)*.48
xs=list(range(-1550,1551,20))
river=poly([(x,north(x)) for x in xs]+[(x,south(x)) for x in xs[::-1]])
ix=list(range(-800,801,12))+[800]
def iw(x):return 106*(max(0,1-(x/800)**2)**.55)
island=poly([(x,ic(x)+iw(x)) for x in ix]+[(x,ic(x)-iw(x)) for x in ix[::-1]]).MakeValid()
tributary_pts=catmull([(405,north(405)-20),(390,222),(465,365),(560,500),(610,658),(735,830),(815,1120),(840,1350)],10)
tributary=line(tributary_pts).Buffer(25,10)
water=river.Difference(island).Union(tributary).Intersection(territory).MakeValid()
def shrink(g):
    for i in range(g.GetGeometryCount()):shrink(g.GetGeometryRef(i))
    for i in range(g.GetPointCount()):
        x,y,_=g.GetPoint(i);g.SetPoint_2D(i,x*.48,y*.48)
for g in (territory,water):shrink(g)
land=territory.Difference(water).MakeValid()
# north/south quay nodes spaced by shore, island centre line.
N={x:(x,north(x)+30) for x in [-1110,-950,-760,-590,-420,-245,-75,120,350,490,690,950,1120]}
S={x:(x,south(x)-30) for x in [-1100,-950,-745,-570,-420,-230,0,180,360,600,950,1100]}
I={x:(x,ic(x)) for x in [-690,-555,-420,-230,-25,180,360,540,700]}
routes=[]
def add(name,kind,width,district,nodes,build=True):
    pp=catmull([(x*.48,y*.48) for x,y in nodes],7)
    spd={'périphérique':50,'boulevard':50,'pont':50,'principale':30,'tram':30,'locale':30}[kind]
    routes.append({'name':name,'kind':kind,'width':width,'district':district,'points':[[round(x,3),round(y,3)] for x,y in pp],'build':build,'oneway':0,'speed':spd})
def addm(name,kind,width,district,pts,build=True):add(name,kind,width,district,MM(pts),build)
# --- Rive nord : ville française. Noyau ancien autour de la place de la Mairie (rues sinueuses en étoile,
# parcelles étroites, façades mitoyennes), boulevard sur le tracé des anciens remparts, faubourgs plus récents
# au-delà, quartier de la gare à l'est du canal.
addm('Quai Nord','boulevard',14,'Centre-ville',[(-475.0,17.4),(-425.0,17.4),(-375.0,16.8),(-325.0,15.9),(-275.0,15.7),(-225.0,17.3),(-175.0,21.5),(-125.0,28.8),(-75.0,38.9),(-25.0,50.9),(25.0,63.1),(75.0,74.0),(125.0,82.0),(175.0,86.4),(225.0,86.9),(275.0,84.1),(325.0,79.3),(375.0,73.7),(425.0,68.3)])
PM=(-92,150)   # place de la Mairie
addm('Rue du Pont','principale',11,'Centre-ville',[(-60,42.4),(-66,78),(-78,112),PM])
addm('Grande-Rue','locale',8,'Centre-ville',[PM,(-128,184),(-168,214),(-212,246),(-262,276),(-318,301),(-392,318)])
addm('Rue du Château','locale',7,'Centre-ville',[PM,(-84,198),(-97,240),(-88,282),(-70,322),(-58,354)])
addm('Rue de Paris','principale',10,'Centre-ville',[PM,(-48,176),(2,198),(58,226),(112,262),(168,296),(232,326)])
addm('Rue des Halles','locale',8,'Centre-ville',[PM,(-44,136),(4,128),(56,132),(108,142),(166,132)])
addm('Rue des Tanneurs','locale',8,'Centre-ville',[PM,(-134,138),(-178,124),(-226,108),(-282,94),(-352,82),(-420,70),(-474,64)])
addm('Rue Saint-Michel','locale',7,'Centre-ville',[(-128,184),(-182,178),(-238,172),(-300,176),(-372,182),(-456,186)])
addm('Rue des Cordiers','locale',6,'Centre-ville',[(-212,246),(-176,252),(-130,268),(-97,240)])
addm('Rue Mercière','locale',6,'Centre-ville',[(-97,240),(-54,236),(-12,244),(58,226)])
addm('Rue de l’Horloge','locale',6,'Centre-ville',[(2,198),(16,166),(4,128)])
addm('Ruelle des Tisserands','locale',5,'Centre-ville',[(-178,124),(-170,152),(-182,178)])
addm('Rue du Marché-au-Blé','locale',6,'Centre-ville',[(56,132),(78,176),(58,226)])
addm('Boulevard des Remparts','boulevard',26,'Centre-ville',[(-262,Nm(-262)+15),(-296,64),(-306,122),(-300,176),(-286,232),(-262,276),(-214,310),(-148,330),(-70,322),(10,318),(88,300),(150,262),(178,206),(176,150),(166,132),(168,Nm(168)+15)])
# faubourgs : immeubles plus récents et maisons bourgeoises le long d'avenues courbes
addm('Boulevard Nord','périphérique',15,'Faubourgs',[(-475,17.4),(-468,110),(-456,186),(-430,262),(-392,318),(-300,352),(-160,368),(-58,354),(60,360),(180,352),(232,326),(330,316),(410,262),(446,170),(452,65.8)])
addm('Avenue Jean-Jaurès','principale',11,'Faubourgs',[(-306,122),(-350,128),(-404,140),(-468,110)])
addm('Rue Victor-Hugo','locale',8,'Faubourgs',[(-214,310),(-232,336),(-300,352)])
addm('Rue des Lilas','locale',7,'Faubourgs',[(10,318),(22,340),(60,360)])
addm('Quai du Canal','locale',8,'Faubourgs',[(168,Nm(168)+15),(176,150)])
# --- Quartier de la gare, à l'est du canal : gare routière, commerces, garages, caserne.
addm('Rue de la Gare','principale',11,'Quartier de la Gare',[(285,358),(232,326),(262,262),(296,206),(330,160),(352,Nm(352)+15)])
addm('Rue du Canal','locale',8,'Quartier de la Gare',[(258,Nm(258)+15),(268,128),(296,206)])
addm('Avenue de la Prairie','locale',8,'Quartier de la Gare',[(330,160),(386,186),(446,170)])
# Sens uniques du centre ancien (1 = dans le sens du tracé, -1 = sens inverse) ; boucles lisibles autour de la place.
ONEWAY={'Rue du Château':1,'Rue Mercière':1,'Rue des Cordiers':-1,'Rue de l’Horloge':1,'Ruelle des Tisserands':1,'Rue du Marché-au-Blé':-1,'Rue Saint-Michel':-1,'Grande-Rue':1,'Rue des Tanneurs':-1}
for r in routes:
    if r['name'] in ONEWAY:r['oneway']=ONEWAY[r['name']]
    if r['name'] in ('Rue des Halles','Rue de l’Horloge','Ruelle des Tisserands'):r['speed']=20   # zone de rencontre autour de la place
# Voie ferrée au nord de la ville (ligne vers Nantes à l'est, vers la côte à l'ouest), gare à verrière au nord-est.
RAIL=[(-1800,520),(-1200,470),(-700,420),(-420,392),(-200,398),(0,402),(200,396),(330,380),(460,350),(700,330),(1100,360),(1800,430)]
STATION={'name':'Gare d’Estuaire','x':285,'y':371,'rot':0.0,'w':60,'d':16}
# --- Ponts : pont de l'Île (avenue) et Pont Vieux en pierre vers le village.
addm('Pont de l’Île','pont',15,'Réseau',[(-60,42.4),(-60,15.4),(-60,-70.4),(-60,-149.8),(-60,-175.8)],False)
addm('Pont Vieux','pont',10,'Réseau',[(-330,16.0),(-330,-9.0),(-330,-83.1),(-330,-162.6),(-330,-186.6)],False)
addm('Allée de l’Île','locale',8,'Île d’Agartha',[(-330.0,-83.1),(-260.0,-84.4),(-190.0,-85.6),(-120.0,-81.3),(-50.0,-68.0),(20.0,-49.1),(90.0,-32.9),(160.0,-25.7),(230.0,-26.5),(300.0,-29.7),(300.0,-29.7)])
# --- Rive sud : vieux bourg rustique, rues sinueuses autour de l'église et de la halle.
addm('Quai Sud','locale',9,'Vieux-Bourg',[(-385.0,-180.4),(-340.0,-185.6),(-295.0,-189.3),(-250.0,-191.2),(-205.0,-190.9),(-160.0,-188.4),(-115.0,-183.8),(-70.0,-177.4),(-25.0,-169.8),(20.0,-161.6),(65.0,-153.5),(110.0,-146.1),(155.0,-140.0),(200.0,-135.6),(245.0,-133.2),(290.0,-132.8),(335.0,-134.2)]+[(370,-185),(330,-250)])
addm('Grand-Rue','principale',10,'Vieux-Bourg',[(-60,-175.8),(-46,-238),(-62,-292),(-58,-335),(-50,-372)])
addm('Rue du Lavoir','locale',8,'Vieux-Bourg',[(-62,-292),(-150,-282),(-245,-258),(-300,-222),(-330,-186.6)])
addm('Rue des Vignes','locale',8,'Vieux-Bourg',[(-50,-372),(55,-390),(165,-366),(255,-308),(330,-250)])
addm('Chemin du Moulin','locale',8,'Vieux-Bourg',[(-50,-372),(-140,-398),(-250,-402),(-335,-372)])
addm('Rue de l’Église','locale',8,'Vieux-Bourg',[(-46,-238),(50,-246),(150,-232),(255,-308)])
addm('Ruelle des Pêcheurs','locale',7,'Vieux-Bourg',[(50,-246),(52,-155.8)])
addm('Ruelle du Four','locale',7,'Vieux-Bourg',[(-150,-282),(-160,-340),(-140,-398)])
# Trim geometry to fictional playable boundary; roads include all water crossings as intentionally bridge decks.
for r in routes:r['line']=line(r['points']);r['surface']=r['line'].Buffer(r['width']/2,8)
road=routes[0]['surface'].Clone()
for r in routes[1:]:road=road.Union(r['surface'])
road=road.Intersection(territory).MakeValid()
# Sidewalk shapes from whole road union (no duplicate overlapping ribbons); leave suburban verge.
walk=routes[0]['line'].Buffer(routes[0]['width']/2+2.6,8)
for r in routes[1:]:
    walk=walk.Union(r['line'].Buffer(r['width']/2+(1.6 if r['district']=='Campagne' else 2.45),8))
walk=walk.Intersection(land).Difference(road).MakeValid()
# Road surfaces over water are genuine deck meshes, identified separately.
bridge=road.Intersection(water).MakeValid();ground_road=road.Difference(water).MakeValid()
exec(compile((ROOT/'venelles_plan.py').read_text(),'venelles_plan.py','exec'))
# Plan closed footprint with street-front tangent, not axis-aligned lots.
def tangent_point(points,t):
    dist=0
    for a,b in zip(points,points[1:]):
        l=math.dist(a,b)
        if l<1e-6:continue
        if dist+l>=t:
            k=(t-dist)/l;return (a[0]+k*(b[0]-a[0]),a[1]+k*(b[1]-a[1]),math.atan2(b[1]-a[1],b[0]-a[0]))
        dist+=l
    a,b=points[-2:];return (*b,math.atan2(b[1]-a[1],b[0]-a[0]))
def oriented(x,y,w,d,a):
    c,s=math.cos(a),math.sin(a)
    return poly([(x+u*c-v*s,y+u*s+v*c) for u,v in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]])
# Geographically authored green areas, plazas, former shipyard yards. These reserve land before placing buildings.
zones=[]
def zone(n,kind,coords):
    g=poly(catmull([(x*.48,y*.48) for x,y in coords],6,True)).Intersection(land).Difference(road.Buffer(3,5)).MakeValid()
    zones.append((n,kind,g))
zone('Place de la Mairie','plaza',MM([(-128,136),(-84,124),(-50,140),(-58,172),(-104,184),(-134,166)]))
zone('Jardin des Remparts','park',MM([(-282,200),(-270,250),(-240,266),(-256,226),(-276,196)]))
zone('Square du Canal','park',MM([(190,240),(220,290),(250,260),(240,215),(200,215)]))
zone('Jardin de l’Île','park',MM([(-280,-95),(-120,-110),(60,-80),(220,-50),(240,-25),(60,-30),(-140,-50),(-290,-70)]))
zone('Place de l’Église','plaza',MM([(-120,-292),(-74,-290),(-74,-330),(-118,-332)]))
zone('Prés du Lavoir','park',MM([(-300,-300),(-246,-304),(-240,-330),(-290,-336)]))
zone('Vergers du Bourg','park',MM([(118,-306),(150,-302),(176,-322),(150,-346),(120,-342)]))
zone('Parking des Halles','parking',MM([(96,160),(130,156),(140,186),(104,196)]))
zone('Parking du Bourg','parking',MM([(-30,-300),(20,-300),(20,-330),(-30,-330)]))
reserve=zones[0][2].Clone()
for _,_,g in zones[1:]:reserve=reserve.Union(g)
# Polygon placement spatial index; test entire footprint on land and not into road or public plaza.
occup=defaultdict(list);building_list=[];positions=[]
blocked=road.Buffer(3.0,5).Union(reserve)
_rail=line([(x,y) for x,y in RAIL]).Buffer(7,6);blocked=blocked.Union(_rail);blocked_rues=blocked;blocked=blocked.Union(venelle_surf.Buffer(.7,4))
def buckets(g):
    a,b,c,d=g.GetEnvelope();return [(i,j) for i in range(math.floor(a/60),math.floor(b/60)+1) for j in range(math.floor(c/60),math.floor(d/60)+1)]
def try_build(r,t,side,w,d,use,n,name=None,extra=0,pad=1.6,typ=None):
    ven=r.get('kind')=='venelle'
    x,y,a=tangent_point(r['points'],t);nx,ny=-math.sin(a)*side,math.cos(a)*side
    offset=r['width']/2+(1.05 if ven else 4.0)+d/2+extra
    bx,by=x+nx*offset,y+ny*offset
    # local negative y facade points toward road; flip tangent on south/right side.
    rot=a if side>0 else a+math.pi
    fp=oriented(bx,by,w+pad,d+2,rot)
    if not land.Contains(fp) or fp.Intersects(blocked_v if ven else blocked):return False
    if any(fp.Intersects(g) for k in buckets(fp) for g in occup[k]):return False
    for k in buckets(fp):occup[k].append(fp)
    rec={'name':name or f'{r["district"]} {len(building_list)+1:03d}','use':use,'district':r['district'],'center':[round(bx,3),round(by,3)],'w':round(w,2),'d':round(d,2),'angle':round(rot,6),'floors':n,'road':r['name'],'style':rng.choice(FACADES)}
    if use in ('industrial','garage','showroom','fire','supermarket','port','mechanic','fuel'):rec['style']=rng.choice(['brick','grey','metal_skin','brick_dark','bluegrey'])
    if typ:rec['type']=typ
    if ven:rec['venelle']=True
    # parcelle : du trottoir (jardin de devant) jusqu'au fond (cour ou jardin de derrière)
    back={'bourgeoise':16,'pavillon':14,'longere':14,'mitoyenne':10,'bourg':6}.get(typ,5 if use!='house' else 12)
    c_,s_=math.cos(rot),math.sin(rot);lw=(w+pad)/2;f0=-d/2-extra-1.0;b0=d/2+back
    rec['lot']=[[round(bx+u*c_-v*s_,2),round(by+u*s_+v*c_,2)] for u,v in ((-lw,f0),(lw,f0),(lw,b0),(-lw,b0))]
    building_list.append(rec);positions.append((bx,by));return True
FACADES=['cream','stone','brick','plaster','ochre','rose','sage','bluegrey','whitewash','sun_yellow','brick_dark','cream','stone']
# Lieux RP placés d'abord, sur leur rue et près de leur point cible (mètres réels).
major=[
 ('Mairie','civic',3,32,22,'Rue des Halles',(-50,155)),
 ('Banque du Fleuve','bank',4,20,15,'Rue de Paris',(-20,200)),
 ('Palais de justice','civic',3,34,24,'Boulevard des Remparts',(-150,345)),
 ('Hôpital du Levant','hospital',4,42,18,'Boulevard Nord',(-420,290)),
 ('Commissariat de police','police',3,30,22,'Avenue Jean-Jaurès',(-400,160)),
 ('Caserne des pompiers','fire',1,32,22,'Avenue de la Prairie',(400,200)),
 ('Gare routière','station',2,38,17,'Rue de la Gare',(320,200)),
 ('Marché des Verriers','market',1,26,18,'Grand-Rue',(-30,-280)),
 ('Agartha Motors','showroom',1,36,22,'Boulevard Nord',(420,120)),
 ('Station-service du Sud','fuel',1,34,28,'Rue des Vignes',(230,-345)),
 ('Gendarmerie','gendarmerie',2,30,22,'Rue du Lavoir',(-205,-280)),
 ('Garage du Pont','mechanic',1,26,18,'Rue des Vignes',(110,-395)),
 ('Garage des Cèdres','mechanic',1,24,17,'Rue du Canal',(290,120)),
 ('École des Tilleuls','school',2,36,20,'Boulevard Nord',(-250,360)),
 ('Bureau de poste','post',2,18,14,'Rue du Pont',(-90,95)),
 ('Pharmacie du Fleuve','pharmacy',3,14,13,'Grand-Rue',(-30,-230)),
 ('Boulangerie des Halles','bakery',2,13,12,'Grand-Rue',(-75,-320)),
 ('Supermarché des Aulnes','supermarket',1,38,25,'Rue de la Gare',(370,110)),
 ('Ateliers de l’Estuaire','port',1,19,11,'Allée de l’Île',(-250,-75)),
 ('Maison de santé','hospital',2,26,16,'Boulevard Nord',(80,370)),
 ('Théâtre du Beffroi','theatre',3,26,20,'Grande-Rue',(-200,250)),
 ('Maison du Port','community',2,22,18,'Allée de l’Île',(150,-40)),
 ('Chapelle des Tilleuls','church',1,18,29,'Grand-Rue',(-90,-350)),
 ('Hôtel du Canal','hotel',5,24,18,'Boulevard des Remparts',(190,190)),
]
major=[(a,b,c,d,e,f,(t[0]/.48,t[1]/.48)) for a,b,c,d,e,f,t in major]
major_missing=[]
_sfp=oriented(STATION['x'],STATION['y'],STATION['w'],STATION['d'],STATION['rot'])
for k in buckets(_sfp):occup[k].append(_sfp)
building_list.append({'name':STATION['name'],'use':'station','district':'Quartier de la Gare','center':[STATION['x'],STATION['y']],'w':STATION['w'],'d':STATION['d'],'angle':STATION['rot'],'floors':2,'road':'Rue de la Gare','style':'stone','type':'gare_verriere'})
for nm,use,n,w,d,roadname,target in major:
    r=next(r for r in routes if r['name']==roadname);L=r['line'].Length()
    ts=list(range(13,max(14,int(L-13)),8));ts.sort(key=lambda t:math.dist(tangent_point(r['points'],t)[:2],[v*.48 for v in target]))
    found=any(try_build(r,t,side,w,d,use,n,nm,extra) for t in ts for side in [-1,1] for extra in [0,4,10])
    if not found:major_missing.append(nm)
# Fronts bâtis continus : immeubles mitoyens au nord, maisons de bourg mitoyennes au cœur du village,
# longères et maisons plus espacées en sortie de bourg.
CORE={'Grand-Rue','Rue de l’Église','Rue du Lavoir','Ruelle du Four','Ruelle des Pêcheurs'}
# Typologies de la rive sud (champ « type » du bâtiment) :
#  bourg = maison de bourg mitoyenne (2-3 niveaux, à l'alignement) ; mitoyenne = rangée de maisons identiques ;
#  bourgeoise = grande maison isolée en retrait derrière son jardin ; longere = longère basse ; pavillon = maison isolée.
TYPO={'Grand-Rue':'bourg','Rue du Lavoir':'bourg','Ruelle du Four':'bourg','Rue de l’Église':'bourg',
      'Ruelle des Pêcheurs':'mitoyenne','Rue des Vignes':'mitoyenne_mix','Quai Sud':'bourgeoise','Chemin du Moulin':'mix'}
def _pick(r,state):
    D=r['district'];pad=1.6;typ=None
    if D=='Centre-ville':   # centre ancien : parcelles étroites en lanières, 3 à 5 niveaux, mitoyen
        w=rng.uniform(6,11);d=rng.uniform(11,17);use=rng.choice(['housing','housing','commerce','commerce','cafe','office']);n=rng.randint(3,5);extra=rng.uniform(.35,.8);pad=.25;gap=.25
    elif D=='Faubourgs':
        if rng.random()<.25:
            w=rng.uniform(13,16);d=rng.uniform(11,14);use='house';n=rng.choice([2,3]);extra=rng.uniform(5,8);pad=1.6;gap=rng.uniform(6,12);typ='bourgeoise'
        else:
            w=rng.uniform(18,30);d=rng.uniform(12,16);use=rng.choice(['housing','housing','office']);n=rng.randint(4,7);extra=rng.uniform(2,6);pad=1.6;gap=rng.uniform(5,12)
    elif D=='Quartier de la Gare':
        w=rng.uniform(14,22);d=rng.uniform(13,17);use=rng.choice(['housing','housing','commerce','office']);n=rng.randint(3,5);extra=.3;pad=.3;gap=.4
    elif D=='Vieux-Bourg':
        mode=TYPO.get(r['name'],'mix')
        if mode=='mitoyenne_mix':mode='mitoyenne' if (state.get('left',0)>0 or rng.random()<.55) else 'mix'
        if mode=='mix':mode=rng.choice(['bourgeoise','longere','pavillon','pavillon'])
        if mode=='bourg':
            w=rng.uniform(7,12);d=rng.uniform(9,12);use=rng.choice(['housing','housing','house','commerce','cafe']);n=rng.randint(2,3);extra=rng.uniform(.35,.9);pad=.25;gap=.3;typ='bourg'
        elif mode=='mitoyenne':
            if state.get('left',0)<=0:state['left']=rng.randint(4,8);state['w']=rng.uniform(6,7.5);state['d']=rng.uniform(9,10.5);state['n']=rng.choice([1,2,2])
            state['left']-=1;w=state['w'];d=state['d'];use='house';n=state['n'];extra=2.5;pad=.25
            gap=.3 if state['left']>0 else rng.uniform(6,10);typ='mitoyenne'
        elif mode=='bourgeoise':
            w=rng.uniform(13,17);d=rng.uniform(11,14);use='house';n=rng.choice([2,3]);extra=rng.uniform(6,10);gap=rng.uniform(10,18);typ='bourgeoise'
        elif mode=='longere':
            w=rng.uniform(16,22);d=rng.uniform(8,9.5);use='house';n=1;extra=rng.uniform(2,5);gap=rng.uniform(8,14);typ='longere'
        else:
            w=rng.uniform(9,12);d=rng.uniform(8.5,11);use='house';n=rng.randint(1,2);extra=rng.uniform(4,7);gap=rng.uniform(7,12);typ='pavillon'
    elif D=='Île d’Agartha':
        w=rng.uniform(12,16);d=rng.uniform(9,12);use=rng.choice(['cafe','commerce','housing']);n=rng.randint(2,3);extra=rng.uniform(1,4);gap=14
    else:return None
    return w,d,use,n,extra,pad,gap,typ
for r in routes:
    if not r['build'] or r['district'] not in ('Centre-ville','Faubourgs','Quartier de la Gare','Vieux-Bourg','Île d’Agartha'):continue
    L=r['line'].Length()
    for side in [-1,1]:
        state={};t=8+rng.uniform(0,3);cur=_pick(r,state)
        while True:
            w,d,use,n,extra,pad,gap,typ=cur;tc=t+w/2
            if tc>L-8-w/2:break
            if try_build(r,tc,side,w,d,use,n,extra=extra,pad=pad,typ=typ):t=tc+w/2+gap;cur=_pick(r,state)
            else:
                t+=2.0
                if typ=='mitoyenne':state['left']=0;cur=_pick(r,state)
# Venelles : maisons étroites à l'alignement, en rangs serrés ; le bâti se resserre là où l'îlot est mince.
blocked_v=blocked_rues.Union(venelle_surf.Buffer(.02,2))
n_ven=0
for v in venelles:
    L=v['line'].Length();nord=v['district']!='Vieux-Bourg'
    for side in (-1,1):
        t=3.0
        while t<L-5:
            w=rng.uniform(5.2,8.2);ok=False
            for d in (rng.uniform(8,9.5),7.4,6.2):
                for ww in (w,5.0):
                    n=(rng.choice([2,3,3,4]) if d>7 else rng.choice([2,2,3])) if nord else rng.choice([1,2,2,2,3])
                    use=rng.choice(['housing']*7+['commerce','cafe','commerce']) if nord else rng.choice(['housing']*6+['house','commerce','cafe'])
                    if n==1:use='house'
                    if t+ww<L-1.5 and try_build(v,t+ww/2,side,round(ww,2),round(d,2),use,n,extra=rng.uniform(0,.25),pad=.2,typ='bourg'):ok=True;break
                if ok:break
            if ok:
                n_ven+=1;t+=ww+.22
                if rng.random()<.10:t+=rng.uniform(3,7)      # respiration : porche, jardinet, arbre
            else:t+=1.2
print('VENELLES',len(venelles),'maisons',n_ven)
# Petit écoquartier contemporain à l'ouest des faubourgs (bardage bois, balcons filants, toits végétalisés).
for b in building_list:
    if b['district']=='Faubourgs' and b['center'][0]<-360 and b['use']=='housing' and 'type' not in b:b['type']='eco'
# Cœurs d'îlots : cours plantées au nord, jardins à l'arrière des maisons au sud.
blocks=land.Difference(road.Buffer(5.5,8)).MakeValid()
for block in polygon_parts(blocks):
    area=block.GetArea()
    if not 1500<area<100000:continue
    inner=block.Buffer(-14,6).Difference(reserve.Union(venelle_surf.Buffer(.05,2))).MakeValid()
    if inner.IsEmpty() or inner.GetArea()<400:continue
    inset=inner.Buffer(-2,6)
    if not inset.IsEmpty() and inset.GetArea()>300:zones.append((f'Cœur d’îlot {len(zones)+1}','park',inset))
# Waterfront pedestrian path conforms to every bend of the shore, not a straight strip.
promenade=land.Intersection(water.Buffer(5.8,8)).Difference(road.Buffer(2,5)).MakeValid()
zones.append(('Promenade de l’estuaire','promenade',promenade))
# Small independent plateau lots for parking and rural vegetation.
# GDAL & GEOS constrained Delaunay triangulation of irregular polygon meshes, including holes.
geos=C.CDLL('libgeos_c.so.1')
def proto(n,args,ret):f=getattr(geos,n);f.argtypes=args;f.restype=ret;return f
ctx=proto('GEOS_init_r',[],C.c_void_p)()
read=proto('GEOSGeomFromWKB_buf_r',[C.c_void_p,C.c_void_p,C.c_size_t],C.c_void_p)
cdt=proto('GEOSConstrainedDelaunayTriangulation_r',[C.c_void_p,C.c_void_p],C.c_void_p)
write=proto('GEOSGeomToWKB_buf_r',[C.c_void_p,C.c_void_p,C.POINTER(C.c_size_t)],C.c_void_p)
free=proto('GEOSFree_r',[C.c_void_p,C.c_void_p],None)
destroy=proto('GEOSGeom_destroy_r',[C.c_void_p,C.c_void_p],None)
def tris(g):
    if g.IsEmpty():return []
    wkb=bytes(g.ExportToWkb());buf=C.create_string_buffer(wkb);ptr=read(ctx,buf,len(wkb))
    res=cdt(ctx,ptr);destroy(ctx,ptr)
    if not res:raise RuntimeError('GEOS constrained triangulation failed')
    size=C.c_size_t();raw=write(ctx,res,C.byref(size));out=ogr.CreateGeometryFromWkb(C.string_at(raw,size.value));free(ctx,raw);destroy(ctx,res)
    result=[]
    for part in polygon_parts(out):
        ring=part.GetGeometryRef(0);points=[ring.GetPoint(i)[:2] for i in range(ring.GetPointCount()-1)]
        if len(points)!=3:raise RuntimeError('Nontriangle')
        if ((points[1][0]-points[0][0])*(points[2][1]-points[0][1])-(points[1][1]-points[0][1])*(points[2][0]-points[0][0]))<0:points[1],points[2]=points[2],points[1]
        result.append([[round(x,3),round(y,3)] for x,y in points])
    return result
# 500m chunks, subgrid clipping improves consistent terrain elevation at road/building; visual boundary still organic.
def tile(x,y):return f'R{int((x+1500)//500)}{int((y+1250)//500)}'
# Each 50m cell compact triangles preserving exact polygon boundary. Land geometry and road/sidewalk union match.
surfaces=defaultdict(lambda:defaultdict(list))
def make_surface(g,kind,step=50):
    a,b,c,d=g.GetEnvelope()
    for i in range(math.floor((a+1500)/step),math.ceil((b+1500)/step)):
        x0=-1500+i*step
        for j in range(math.floor((c+1250)/step),math.ceil((d+1250)/step)):
            y0=-1250+j*step;cell=rect(x0,x0+step,y0,y0+step)
            if not g.Intersects(cell):continue
            sub=g.Intersection(cell)
            if sub.IsEmpty() or sub.GetArea()<1e-5:continue
            if not sub.IsValid():sub=sub.MakeValid()
            for part in polygon_parts(sub):
                if part.GetArea()>1e-5:surfaces[tile(x0+step/2,y0+step/2)][kind].extend(tris(part))
make_surface(land.Difference(road.Union(walk).Union(venelle_surf)).MakeValid(),'land',50)
make_surface(venelle_surf,'venelle',50)
make_surface(water,'water',50)
make_surface(ground_road,'road',50)
make_surface(bridge,'bridge',50)
make_surface(walk,'walk',50)
for name,kind,g in zones:
    make_surface(g,'park' if kind=='park' else ('plaza' if kind=='plaza' else ('parking' if kind=='parking' else ('promenade' if kind=='promenade' else 'yard'))),50)
# Bank edges from every water polygon boundary, retaining walls where close to urban roads.
banks=[]
for g in polygon_parts(water):
    for k in range(g.GetGeometryCount()):
        ring=g.GetGeometryRef(k)
        for i in range(ring.GetPointCount()-1):
            a=ring.GetPoint(i)[:2];b=ring.GetPoint(i+1)[:2]
            if math.dist(a,b)<.01:continue
            mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
            # actual shore iff land geometry within 0.3m; open map-water outer edges omitted
            if land.Distance(pt(*mid))<.35:banks.append([a,b])
# Street-side props and road markings from true curved centerlines.
placements=[];markings=[];bridge_runs=[]
def is_free(x,y,pad=.5):
    q=pt(x,y)
    if not land.Contains(q) or road.Distance(q)<pad or venelle_surf.Distance(q)<pad:return False
    fp=q.Buffer(pad,5)
    return not any(fp.Intersects(g) for k in buckets(fp) for g in occup[k])
def put(n,x,y,yaw,scale=1,group='',z=None):
    if z is None:z=sandstone(x,y)+.12
    placements.append({'name':n,'x':round(x,3),'y':round(y,3),'z':round(z,3),'angle':round(yaw,6),'scale':round(scale,3),'district':group})
for r in routes:
    L=r['line'].Length()
    for t in range(10,int(L-5),8):
        x,y,a=tangent_point(r['points'],t)
        # Exclude intersection segments: markings must remain within original roadway and not across different axes.
        if any(other is not r and other['line'].Distance(pt(x,y))<other['width']/2+5 and other['name']!=r['name'] for other in routes):continue
        markings.append([x,y,a,3.8,.13,'paint_white'])
        if r['kind']=='tram':
            for off in [-1.0,1.0]:markings.append([x-math.sin(a)*off,y+math.cos(a)*off,a,7.9,.075,'metal_dark'])
        if r['kind']=='périphérique':
            for off in [-r['width']*.23,r['width']*.23]:markings.append([x-math.sin(a)*off,y+math.cos(a)*off,a,3.8,.13,'paint_white'])
    for t in range(18,int(L-10),25):
        x,y,a=tangent_point(r['points'],t)
        for side in [-1,1]:
            nx,ny=-math.sin(a)*side,math.cos(a)*side;xx=x+nx*(r['width']/2+1.3);yy=y+ny*(r['width']/2+1.3)
            if is_free(xx,yy,.45):put('lampadaire',xx,yy,a if side>0 else a+math.pi,group=r['district'])
            xx=x+nx*(r['width']/2+3.1);yy=y+ny*(r['width']/2+3.1)
            if t%50==18 and r['district']!='Centre historique' and is_free(xx,yy,1.4):put('arbre_feuillu',xx,yy,a,rng.uniform(.85,1.25),r['district'],sandstone(xx,yy)+.02)
            if t%100==18 and is_free(xx,yy,.5):put('poubelle',xx,yy,a,group=r['district'])
    # rail segments for actual bridges; each curve sampled densely, add piers every ~36m.
    for t in range(3,int(L-3),6):
        x,y,a=tangent_point(r['points'],t)
        if not water.Contains(pt(x,y)):continue
        bridge_runs.append([x,y,a,r['width'],int(t)%36==3,r['name']])
# Public parks and plazas get props inside their organic boundaries.
for name,kind,g in zones:
    if kind=='promenade':continue
    a,b,c,d=g.GetEnvelope();spacing=9 if kind=='park' else 14
    for x in range(int(a)+4,int(b)-3,spacing):
        for y in range(int(c)+4,int(d)-3,spacing):
            xx=x+rng.uniform(-2,2);yy=y+rng.uniform(-2,2)
            if not g.Contains(pt(xx,yy)) or not is_free(xx,yy,2):continue
            if kind=='park' and rng.random()<.58:put(rng.choice(['arbre_feuillu','sapin','buisson']),xx,yy,rng.random()*6.28,rng.uniform(.85,1.35),name,sandstone(xx,yy)+.03)
            elif kind=='plaza' and rng.random()<.31:put(rng.choice(['banc','bac_fleuri','poubelle','table_cafe']),xx,yy,rng.random()*6.28,1,name,sandstone(xx,yy)+.09)
            elif kind=='yard' and rng.random()<.38:put(rng.choice(['conteneur','palette','caisse','benne']),xx,yy,0,1,name,sandstone(xx,yy)+.05)
parking_spaces=0
for name,kind,g in zones:
    if kind!='parking':continue
    a,b,c,d=g.GetEnvelope();cy=(c+d)/2
    for xx in range(int(a)+3,int(b)-3,3):
        for side in [-1,1]:
            yy=cy+side*7
            q=rect(xx-1.4,xx+1.4,yy-2.7,yy+2.7)
            if not g.Contains(q):continue
            parking_spaces+=1
            markings.append([xx-1.4,yy,math.pi/2,5.1,.10,'paint_white'])
            markings.append([xx,yy+side*2.6,0,2.7,.10,'paint_white'])
            if parking_spaces%12==3:put('vehicule_civile_decor',xx,yy,math.pi/2,1,name,sandstone(xx,yy)+.09)
# Willow-lined waterfront promenades: use the actual riverbank shape and avoid every lot/road.
for x in range(-1090,1091,20):
    for yy in [north(x/.48)*.48+4,south(x/.48)*.48-4]:
        if is_free(x,yy,1.2):
            put('arbre_feuillu' if x%60!=10 else 'banc',x,yy,0,1.1,'Quais',sandstone(x,yy)+.025)
# Add landmark marker positions and bridge crossing locations; graph and surface metrics.
for r in routes:del r['line'];del r['surface']
for v in venelles:del v['line']
roadlength=sum(sum(math.dist(p,q) for p,q in zip(r['points'],r['points'][1:])) for r in routes)
manifest={'version':'2.0.0-compacte','territory_m2':round(territory.GetArea()),'land_m2':round(land.GetArea()),'water_m2':round(water.GetArea()),'route_count':len(routes),'centerline_m':round(roadlength),'building_count':len(building_list),'landmark_count':len(major)-len(major_missing)+1,'missing_landmarks':major_missing,'outdoor_prop_instances':len(placements),'bridge_sample_count':len(bridge_runs),'parking_spaces':parking_spaces,'road_surface_components':len(list(polygon_parts(road))),'districts':dict(Counter(b['district'] for b in building_list)),'generated_sectors':len(surfaces),'valid_footprints_checked':True,'sbox_validated':False}
plan={'venelles':venelles,'placettes':[{'name':a,'district':b,'c':c,'r':r_} for a,b,c,r_ in PLACETTES],'railway':{'line':[[x*.48 if False else x,y] for x,y in RAIL],'station':STATION},'surfaces':surfaces,'banks':banks,'buildings':building_list,'routes':routes,'placements':placements,'markings':markings,'bridge_runs':bridge_runs,'zones':[{'name':name,'kind':kind,'area':round(g.GetArea())} for name,kind,g in zones],'manifest':manifest}
(OUT/'plan.json').write_text(json.dumps(plan,separators=(',',':'),ensure_ascii=False))
(OUT/'plan_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
# GIS-style SVG map actual coordinates shown, not arbitrary concept sketch. Background water and land clip.
def path(g):
    parts=[]
    for p in polygon_parts(g):
        for i in range(p.GetGeometryCount()):
            ring=p.GetGeometryRef(i);pts=[ring.GetPoint(j)[:2] for j in range(ring.GetPointCount())]
            parts.append('M'+' L'.join(f'{x:.2f},{-y:.2f}' for x,y in pts)+' Z')
    return ' '.join(parts)
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1450 -1250 2900 2500"><rect x="-1450" y="-1250" width="2900" height="2500" fill="#192d31"/>']
for g,col in [(water,'#406d83'),(land,'#75826b'),(walk,'#a5a18e'),(road,'#555c61')]:
    svg.append(f'<path d="{path(g)}" fill="{col}" fill-rule="evenodd"/>')
for nm,kind,g in zones:svg.append(f'<path d="{path(g)}" fill="{ {"park":"#4e744c","plaza":"#c0b59b","yard":"#858582","parking":"#4d5153","promenade":"#b9b29d"}[kind]}" fill-rule="evenodd"/>')
for b in building_list:
    x,y=b['center'];g=oriented(x,y,b['w'],b['d'],b['angle']);col={'bourgeoise':'#e2b98a','mitoyenne':'#b9825a','longere':'#a98d6a','pavillon':'#d9c3a0','bourg':'#c79f78'}.get(b.get('type'),None) or {'Centre-ville':'#d8cfc2','Faubourgs':'#a7a49d','Quartier de la Gare':'#b9b4ac','Vieux-Bourg':'#c79f78','Île d’Agartha':'#c3aea3','Campagne':'#a88e72'}.get(b['district'],'#a29e94');svg.append(f'<path d="{path(g)}" fill="{col}" stroke="#3b433e" stroke-width="1"/>')
svg.append('</svg>');(OUT/'actual_plan.svg').write_text(''.join(svg))
print(json.dumps(manifest,indent=2,ensure_ascii=False))