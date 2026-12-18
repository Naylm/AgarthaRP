"""Original, non-grid river-city plan. Uses GDAL/OGR + GEOS 3.10+ CDT.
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
# OGR/GEOS initial plan boundary irregular, no square or grid edge exposed.
outline=catmull([(-1250,-385),(-1350,30),(-1260,550),(-1060,880),(-710,1040),(-330,1090),(80,1140),(540,1080),(930,950),(1200,710),(1300,320),(1280,-100),(1310,-470),(1120,-810),(740,-1010),(330,-1110),(-160,-1095),(-620,-1030),(-1050,-835)],22,True)
territory=poly(outline).MakeValid()
def north(x):return 65+77*math.sin((x+140)/470)+17*math.sin(x/190)
def south(x):return -305+49*math.sin((x-90)/430)+18*math.sin(x/250)
def ic(x):return (north(x)+south(x))/2+8*math.sin(x/125)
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
    routes.append({'name':name,'kind':kind,'width':width,'district':district,'points':[[round(x,3),round(y,3)] for x,y in pp],'build':build})
# Meandering quays, large two-bank belt, diagonal links; named junctions share exact coordinates.
add('Quai des Verriers','boulevard',14,'Centre historique',list(N.values()))
add('Quai de la Fonderie','boulevard',14,'Rive Sud',list(S.values()))
add('Avenue de l’Île','boulevard',13,'Île d’Agartha',list(I.values()))
A=(-1080,330);B=(-955,530);C0=(-720,725);D=(-445,835);E=(-140,810);F=(135,755);G=(405,760);J=(930,650);K=(1100,430)
add('Boulevard des Horizons','périphérique',19,'Quartiers Nord',[N[-1110],A,B,C0,D,E,F,G,(695,750),J,K,N[1120]])
SW=(-1040,-555);S1=(-850,-740);S2=(-515,-850);S3=(-135,-910);S4=(260,-835);S5=(620,-790);S6=(930,-620);SE=(1100,-455)
add('Boulevard de l’Estuaire','périphérique',19,'Rive Sud',[S[-1100],SW,S1,S2,S3,S4,S5,S6,SE,S[1100]])
add('Pont des Aulnes','pont',15,'Réseau',[N[-950],(-975,20),(-970,-185),S[-950]],False)
add('Pont de la Vigie','pont',15,'Réseau',[N[950],(980,40),(985,-165),S[950]],False)
add('Ponts du Marché','pont',12,'Réseau',[N[-420],(-435,(north(-420)+ic(-420))/2),I[-420],(-405,(south(-420)+ic(-420))/2),S[-420]],False)
add('Ponts du Levant','pont',14,'Réseau',[N[350],(340,(north(350)+ic(360))/2),I[360],(350,(south(360)+ic(360))/2),S[360]],False)
# Central historic district: radiating streets that turn around places rather than squares.
P=(-420,335);Q=(-265,490);R=(-80,390);T=(130,325);U=(315,420);V0=(540,450);W=(835,420)
add('Rue de la Bourse','principale',12,'Centre historique',[A,(-855,315),(-705,370),(-580,340),P,(-255,300),R,T,(300,290),(410,275),(595,280),(790,310),K])
add('Rue des Carmes','locale',8,'Centre historique',[N[-590],(-540,195),P,Q,(-230,650),E])
add('Rue du Beffroi','locale',8,'Centre historique',[N[-245],(-205,190),(-255,300),Q,(-75,590),F])
add('Cours des Tilleuls','tram',15,'Centre historique',[N[-75],(-55,185),R,(-20,500),(120,610),G])
add('Rue du Théâtre','locale',8,'Centre historique',[(-705,370),(-630,520),(-530,580),Q,(-75,590),(120,610),U,V0,W,J])
add('Rue du Château d’Eau','locale',9,'Quartiers Nord',[B,(-630,520),(-530,580),(-440,680),D])
add('Rue des Ateliers','locale',9,'Centre historique',[N[-760],(-790,190),(-855,315),B])
add('Montée des Cèdres','principale',11,'Quartiers Nord',[N[120],T,U,(305,575),G])
add('Allée du Clos','locale',8,'Quartiers Nord',[C0,(-640,870),(-480,930),(-245,950),(-90,900),E])
add('Rue des Jardins','locale',8,'Quartiers Nord',[(-440,680),(-310,720),(-230,650),(-75,590),(-20,500)])
add('Rue de la Verrerie','locale',8,'Centre historique',[(-580,340),(-510,435),(-530,580)])
# Eastern tributary district with separate road character and three road crossings.
add('Route de la Prairie','principale',12,'Rive Est',[N[490],(595,280),V0,(675,560),(695,750)])
add('Rue du Canal','locale',8,'Rive Est',[N[690],(790,310),W,(865,520),J])
add('Rue des Résidences','locale',8,'Rive Est',[N[950],(1000,270),K,(1025,570),J])
add('Route du Haut-Bois','locale',9,'Quartiers Nord',[F,(170,920),(390,970),(620,950),(800,895),J])
# Island: shorter internal loop that follows shoreline instead of a rectangle.
add('Rue des Cales','locale',9,'Chantiers',[I[-555],(-465,ic(-465)-56),(-275,ic(-275)-64),(-90,ic(-90)-62),(95,ic(95)-55),I[180]])
add('Rue des Écluses','locale',9,'Île d’Agartha',[I[180],(295,ic(295)-61),(440,ic(440)-53),I[540]])
# South: industrial waterfront in west, garden suburbs and retail in east.
M=(-760,-515);O=(-530,-595);L=(-270,-570);Y=(-10,-590);Z=(255,-560);AA=(505,-540);BB=(805,-475)
add('Route des Chantiers','principale',13,'Industrie',[SW,M,O,L,Y,Z,AA,BB,SE])
add('Rue des Hangars','locale',10,'Industrie',[S[-745],M,S1])
add('Rue du Dépôt','locale',10,'Industrie',[S[-570],O,S2])
add('Rue des Acacias','locale',8,'Rive Sud',[S[-230],L,(-280,-740),S3])
add('Rue de la Gare','principale',12,'Rive Sud',[S[0],Y,(50,-760),S4])
add('Rue des Halles Sud','locale',9,'Rive Sud',[S[180],Z,S4])
add('Route des Maraîchers','locale',9,'Rive Sud',[S[600],AA,S5])
add('Rue de la Roseraie','locale',8,'Rive Sud',[S[950],BB,S6])
add('Route du Moulin','locale',8,'Campagne',[S1,(-925,-820),(-660,-925),S2])
add('Route des Vignes','locale',8,'Campagne',[S4,(460,-960),(740,-920),S5])
# Local passages, asymmetric residential bends and shorter historic walkable blocks.
add('Rue du Musée','locale',8,'Centre historique',[A,(-995,420),(-780,465),(-630,520)])
add('Rue des Arts','locale',8,'Centre historique',[N[-420],(-390,235),(-255,300),(-230,390),Q])
add('Rue des Oliviers','locale',8,'Rive Sud',[S[-420],(-375,-440),L])
add('Clos des Bouvreuils','locale',8,'Rive Sud',[L,(-405,-690),S2])
add('Rue des Saules','locale',8,'Rive Sud',[Y,(120,-695),Z])
add('Allée du Canal','locale',8,'Rive Est',[V0,(590,600),(675,560)])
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
zone('Jardin des Brumes','park',[(-420,940),(-220,1010),(-65,965),(-115,870),(-320,875)])
zone('Parc du Canal','park',[(205,470),(345,470),(422,535),(350,640),(185,625)])
zone('Place de la Bourse','plaza',[(-475,370),(-390,355),(-340,400),(-365,470),(-454,480)])
zone('Esplanade des Forges','plaza',[(-735,ic(-735)),(-610,ic(-610)+32),(-560,ic(-560)+72),(-710,ic(-710)+43)])
zone('Jardin du Levant','park',[(550,ic(550)+12),(715,ic(715)+12),(780,ic(780)),(630,ic(630)-33)])
zone('Dépôt des Fonderies','yard',[(-880,-460),(-680,-440),(-635,-570),(-790,-610),(-905,-565)])
zone('Parc des Vallons','park',[(275,-660),(405,-620),(520,-700),(530,-765),(300,-795)])
zone('Parc des Aulnes','park',[(-1160,470),(-1035,480),(-1000,660),(-1110,730),(-1200,660)])
zone('Parking du Théâtre','parking',[(-515,470),(-480,470),(-460,505),(-495,520)])
zone('Parking du Canal','parking',[(635,325),(685,338),(680,380),(629,375)])
zone('Parking du Marché','parking',[(-340,180),(-292,169),(-288,204),(-332,215)])
zone('Stationnement des Fonderies','parking',[(-680,-645),(-620,-630),(-625,-680),(-683,-690)])
zone('Parking des Écluses','parking',[(220,ic(220)+15),(278,ic(278)+12),(272,ic(272)+40),(226,ic(226)+39)])
zone('Parking des Aulnes','parking',[(-1020,575),(-974,575),(-960,605),(-1008,615)])
reserve=zones[0][2].Clone()
for _,_,g in zones[1:]:reserve=reserve.Union(g)
# Polygon placement spatial index; test entire footprint on land and not into road or public plaza.
occup=defaultdict(list);building_list=[];positions=[]
blocked=road.Buffer(3.0,5).Union(reserve)
def buckets(g):
    a,b,c,d=g.GetEnvelope();return [(i,j) for i in range(math.floor(a/60),math.floor(b/60)+1) for j in range(math.floor(c/60),math.floor(d/60)+1)]
def try_build(r,t,side,w,d,use,n,name=None,extra=0):
    x,y,a=tangent_point(r['points'],t);nx,ny=-math.sin(a)*side,math.cos(a)*side
    offset=r['width']/2+4.0+d/2+extra
    bx,by=x+nx*offset,y+ny*offset
    # local negative y facade points toward road; flip tangent on south/right side.
    rot=a if side>0 else a+math.pi
    fp=oriented(bx,by,w+1.6,d+2,rot)
    if not land.Contains(fp) or fp.Intersects(blocked):return False
    if any(fp.Intersects(g) for k in buckets(fp) for g in occup[k]):return False
    for k in buckets(fp):occup[k].append(fp)
    rec={'name':name or f'{r["district"]} {len(building_list)+1:03d}','use':use,'district':r['district'],'center':[round(bx,3),round(by,3)],'w':round(w,2),'d':round(d,2),'angle':round(rot,6),'floors':n,'road':r['name'],'style':rng.choice(FACADES)}
    if use in ('industrial','garage','showroom','fire','supermarket','port','mechanic','fuel'):rec['style']=rng.choice(['brick','grey','metal_skin','brick_dark','bluegrey'])
    building_list.append(rec);positions.append((bx,by));return True
FACADES=['cream','stone','brick','plaster','ochre','rose','sage','bluegrey','whitewash','sun_yellow','brick_dark','cream','stone']
# Important RP spaces are placed first, target their own suitable road and approximate point.
major=[
 ('Mairie','civic',3,29,25,'Rue de la Bourse',(-390,350)),
 ('Banque du Fleuve','bank',4,24,17,'Rue des Carmes',(-420,350)),
 ('Palais de justice','civic',3,34,25,'Boulevard des Horizons',(-450,800)),
 ('Hôpital du Levant','hospital',4,27,14,'Avenue de l’Île',(400,-140)),
 ('Commissariat de police','police',3,32,24,'Montée des Cèdres',(240,480)),
 ('Caserne des pompiers','fire',1,32,22,'Rue de la Gare',(0,-750)),
 ('Gare routière','station',2,42,19,'Cours des Tilleuls',(-15,480)),
 ('Marché des Verriers','market',2,26,18,'Quai des Verriers',(-550,180)),
 ('Agartha Motors','showroom',1,37,23,'Rue de la Roseraie',(880,-520)),
 ('Station-service du Sud','fuel',1,34,28,'Route des Maraîchers',(570,-620)),
 ('Gendarmerie','gendarmerie',2,30,22,'Rue de la Gare',(8,-560)),
 ('Garage du Pont','mechanic',1,26,18,'Rue des Halles Sud',(256,-571)),
 ('Garage des Cèdres','mechanic',1,24,17,'Montée des Cèdres',(420,560)),
 ('Station-service du Nord','fuel',1,34,28,'Route de la Prairie',(520,420)),
 ('École des Tilleuls','school',2,36,20,'Rue des Jardins',(-150,640)),
 ('Bureau de poste','post',2,20,15,'Rue des Arts',(-314,275)),
 ('Pharmacie du Fleuve','pharmacy',3,14,13,'Quai des Verriers',(-200,130)),
 ('Boulangerie des Halles','bakery',3,13,12,'Rue de la Bourse',(60,330)),
 ('Supermarché des Aulnes','supermarket',1,38,25,'Route de la Prairie',(600,350)),
 ('Ateliers de l’Estuaire','port',1,19,11,'Avenue de l’Île',(-440,-170)),
 ('Logistique des Fonderies','industrial',1,48,28,'Route des Chantiers',(-680,-530)),
 ('Maison de santé','hospital',2,28,18,'Rue des Jardins',(-250,690)),
 ('Théâtre du Beffroi','theatre',3,28,22,'Rue du Théâtre',(-340,520)),
 ('Maison du Port','community',2,22,18,'Avenue de l’Île',(-500,-120)),
 ('Chapelle des Tilleuls','church',1,18,29,'Rue du Beffroi',(-180,420)),
 ('Hôtel du Canal','hotel',5,26,19,'Rue du Canal',(840,440)),
]
major_missing=[]
for nm,use,n,w,d,roadname,target in major:
    r=next(r for r in routes if r['name']==roadname);L=r['line'].Length()
    ts=list(range(13,max(14,int(L-13)),8));ts.sort(key=lambda t:math.dist(tangent_point(r['points'],t)[:2],[v*.48 for v in target]))
    found=any(try_build(r,t,side,w,d,use,n,nm,extra) for t in ts for side in [-1,1] for extra in [0,4,10])
    if not found:major_missing.append(nm)
# Fill main streets with near-continuous varied blocks, sidewalks fronting each door instead of isolated squares.
for r in routes:
    if not r['build']:continue
    D=r['district'];L=r['line'].Length()
    for side in [-1,1]:
        t=19+rng.uniform(0,7)
        while t<L-18:
            if D=='Centre historique':
                w=rng.uniform(13,23);d=rng.uniform(12,21);use=rng.choice(['housing','housing','commerce','cafe','office']);n=rng.randint(3,5);extra=rng.uniform(.2,2);step=w+4
            elif D in ('Quartiers Nord','Rive Sud','Rive Est'):
                w=rng.uniform(11,19);d=rng.uniform(10,16);use=rng.choice(['house','house','housing','commerce']);n=rng.randint(1,2) if use=='house' else rng.randint(2,4);extra=rng.uniform(3,8);step=w+rng.uniform(7,13)
            elif D in ('Industrie','Chantiers'):
                w=rng.uniform(25,43);d=rng.uniform(15,26);use=rng.choice(['industrial','garage','port']);n=1;extra=rng.uniform(5,15);step=w+12
            elif D=='Île d’Agartha':
                w=rng.uniform(12,18);d=rng.uniform(9,14);use=rng.choice(['housing','office','commerce','cafe']);n=rng.randint(2,5);extra=rng.uniform(1,5);step=w+6
            else:
                w=rng.uniform(10,15);d=rng.uniform(10,15);use='house';n=rng.randint(1,2);extra=rng.uniform(7,19);step=w+23
            # no buildings on peripheral land not dense all along the drive; sparse country development.
            if r['kind']=='périphérique' and rng.random()<.30:t+=step;continue
            if try_build(r,t,side,w,d,use,n,extra=extra):t+=step
            else:t+=max(8,step*.42)
# Interior urban fabric: adapt courtyards to the ACTUAL polygons enclosed by roads.
# No rectangular grid, no duplication of the perimeter buildings.
blocks=land.Difference(road.Buffer(5.5,8)).MakeValid()
for block in polygon_parts(blocks):
    area=block.GetArea()
    if not 2400<area<100000:continue
    center=block.Centroid();cx,cy=center.GetX(),center.GetY()
    if not block.Contains(center):continue
    if not (-980<cx<360 and 150<cy<800) and rng.random()>.40:continue
    inner=block.Buffer(-11,6).Difference(reserve).MakeValid()
    if inner.IsEmpty() or inner.GetArea()<900:continue
    historic=-980<cx<360 and 150<cy<800
    # Infill detached or courtyard offices into a few very wide central blocks; follow nearby facade orientations.
    if historic and area>7000:
        a,b,c,d=inner.GetEnvelope()
        close=min(building_list,key=lambda rec:math.dist(rec['center'],[cx,cy]))
        angle=close['angle']+rng.uniform(-.17,.17)
        added=0
        for j in range(45):
            xx=rng.uniform(a,b);yy=rng.uniform(c,d);ww=rng.uniform(14,24);dd=rng.uniform(12,19)
            fp=oriented(xx,yy,ww+3,dd+3,angle)
            if not inner.Contains(fp) or fp.Intersects(blocked) or any(fp.Intersects(g) for k in buckets(fp) for g in occup[k]):continue
            for k in buckets(fp):occup[k].append(fp)
            building_list.append({'name':f'Cour des Arcades {len(building_list)+1:03d}','use':'courtyard','district':'Centre historique','center':[round(xx,3),round(yy,3)],'w':round(ww,2),'d':round(dd,2),'angle':round(angle,6),'floors':rng.choice([3,4,5]),'road':'Cour intérieure','style':rng.choice(['cream','stone','plaster','ochre','rose','whitewash'])});added+=1
            if added>=min(5,int(area/5000)):break
    # Urban courtyards, pocket gardens and usable open land. A setback means no road clipping.
    # No fake box perimeter: use the enclosed polygon shapefile itself.
    kind='plaza' if historic and rng.random()<.30 else 'park'
    inset=inner.Buffer(-max(3,min(18,math.sqrt(area)*.055)),6)
    if not inset.IsEmpty() and inset.GetArea()>500:zones.append((f'Cour intérieure {len(zones)+1}',kind,inset))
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
make_surface(land.Difference(road.Union(walk)).MakeValid(),'land',50)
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
    if not land.Contains(q) or road.Distance(q)<pad:return False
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
# Irregular wooded northern and southern fringes; keep roads and development clear.
for x in range(-1300,1301,19):
    for y in range(-1100,1151,19):
        if max(abs(x)*.85,abs(y))<355:continue
        xx=x+rng.uniform(-6,6);yy=y+rng.uniform(-6,6)
        if rng.random()<.37 and is_free(xx,yy,6):put(rng.choice(['sapin','arbre_feuillu']),xx,yy,rng.random()*6.28,rng.uniform(.75,1.5),'Frange boisée',sandstone(xx,yy)+.01)
# Add landmark marker positions and bridge crossing locations; graph and surface metrics.
for r in routes:del r['line'];del r['surface']
roadlength=sum(sum(math.dist(p,q) for p,q in zip(r['points'],r['points'][1:])) for r in routes)
manifest={'version':'0.4.0','territory_m2':round(territory.GetArea()),'land_m2':round(land.GetArea()),'water_m2':round(water.GetArea()),'route_count':len(routes),'centerline_m':round(roadlength),'building_count':len(building_list),'landmark_count':len(major)-len(major_missing),'missing_landmarks':major_missing,'outdoor_prop_instances':len(placements),'bridge_sample_count':len(bridge_runs),'parking_spaces':parking_spaces,'road_surface_components':len(list(polygon_parts(road))),'districts':dict(Counter(b['district'] for b in building_list)),'generated_sectors':len(surfaces),'valid_footprints_checked':True,'sbox_validated':False}
plan={'surfaces':surfaces,'banks':banks,'buildings':building_list,'routes':routes,'placements':placements,'markings':markings,'bridge_runs':bridge_runs,'zones':[{'name':name,'kind':kind,'area':round(g.GetArea())} for name,kind,g in zones],'manifest':manifest}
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
    x,y=b['center'];g=oriented(x,y,b['w'],b['d'],b['angle']);col={'Centre historique':'#bfa690','Chantiers':'#816b62','Industrie':'#8c8e8d','Île d’Agartha':'#c3aea3','Rive Est':'#c4b8a5','Rive Sud':'#a8a397','Quartiers Nord':'#c6af8d','Campagne':'#a88e72'}.get(b['district'],'#a29e94');svg.append(f'<path d="{path(g)}" fill="{col}" stroke="#3b433e" stroke-width="1"/>')
svg.append('</svg>');(OUT/'actual_plan.svg').write_text(''.join(svg))
print(json.dumps(manifest,indent=2,ensure_ascii=False))
