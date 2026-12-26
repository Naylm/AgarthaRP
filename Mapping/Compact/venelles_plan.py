# Petites rues, venelles et placettes (exécuté par plan_compact.py avant le placement des bâtiments).
# (nom, quartier, largeur en m, tracé). Elles traversent les cœurs d'îlots, qui n'étaient que de grandes pelouses.
CV,FB,QG,VB='Centre-ville','Faubourgs','Quartier de la Gare','Vieux-Bourg'
VENELLES=[
 ('Venelle des Mariniers',CV,3.4,[(-192,19),(-187,45),(-194,66),(-192,88),(-199,117)]),
 ('Rue de la Cale',CV,4.4,[(-292,70),(-262,62),(-228,60),(-194,66),(-158,74),(-122,80),(-68,84)]),
 ('Passage Sainte-Anne',CV,2.8,[(-124,30),(-120,55),(-122,80),(-128,102),(-124,140)]),
 ('Passage du Cerf',CV,2.8,[(32,65),(28,92),(32,129)]),
 ('Ruelle de la Poissonnerie',CV,3.2,[(104,79),(100,108),(104,141)]),
 ('Venelle Traversière',CV,2.8,[(-22,52),(-26,88),(-22,132)]),
 ('Venelle du Jardin',CV,3.0,[(-216,174),(-212,200),(-222,222),(-232,254)]),
 ('Passage des Orfèvres',CV,2.8,[(-236,109),(-240,142),(-234,172)]),
 ('Ruelle du Beffroi',CV,3.0,[(-152,202),(-146,226),(-150,263)]),
 ('Cour des Imprimeurs',CV,3.2,[(-196,249),(-206,276),(-196,300),(-202,314)]),
 ('Rue Basse',CV,4.0,[(-89,276),(-58,276),(-20,278),(22,280),(58,274),(92,256),(98,253)]),
 ('Passage de l’Étoile',CV,2.8,[(-14,243),(-20,262),(-20,278),(-14,318)]),
 ('Ruelle aux Loups',CV,3.0,[(-34,184),(-40,210),(-36,238)]),
 ('Rue du Grenier',CV,4.0,[(76,186),(98,206),(126,214),(152,222),(172,222)]),
 ('Venelle du Grenier',CV,2.8,[(126,214),(120,238),(116,264)]),
 ('Rue des Jardiniers',FB,4.6,[(-440,232),(-406,238),(-366,236),(-326,238),(-286,232)]),
 ('Rue du Clos',FB,4.4,[(-366,182),(-370,210),(-366,236),(-352,270),(-342,309)]),
 ('Venelle du Lavandier',FB,3.0,[(-398,72),(-402,104),(-398,139)]),
 ('Venelle des Forges',FB,3.0,[(-400,18),(-404,44),(-400,73)]),
 ('Rue des Cheminots',QG,4.6,[(300,204),(334,214),(366,236),(388,254),(414,258)]),
 ('Rue des Entrepôts',QG,4.4,[(374,291),(366,262),(366,236),(376,210),(382,184)]),
 ('Passage des Ateliers',QG,3.6,[(406,180),(402,150),(406,118),(400,72)]),
 ('Passage du Quai',QG,3.2,[(264,126),(292,132),(338,138)]),
 # rive sud
 ('Rue du Puits',VB,4.2,[(-296,-222),(-262,-224),(-222,-228),(-176,-230),(-132,-230),(-92,-226),(-50,-222)]),
 ('Venelle des Lavandières',VB,2.8,[(-226,-191),(-222,-210),(-222,-228),(-214,-266)]),
 ('Venelle du Passeur',VB,3.0,[(-136,-186),(-134,-208),(-132,-230),(-136,-256),(-132,-284)]),
 ('Venelle aux Chats',VB,2.8,[(2,-165),(6,-190),(2,-212),(6,-242)]),
 ('Rue des Jardins',VB,4.2,[(51,-196),(92,-192),(134,-186),(176,-184),(218,-188),(262,-194),(306,-204),(346,-222)]),
 ('Venelle des Roses',VB,3.0,[(136,-143),(138,-164),(134,-186),(138,-210),(134,-234)]),
 ('Chemin Creux',VB,3.4,[(240,-134),(238,-160),(240,-191),(226,-226),(222,-262),(226,-286)]),
 ('Rue Neuve',VB,4.4,[(34,-245),(38,-272),(42,-296),(46,-330),(44,-389)]),
 ('Rue des Vergers',VB,4.2,[(42,-296),(80,-288),(120,-284),(160,-286),(200,-298),(232,-322)]),
 ('Venelle du Pressoir',VB,3.0,[(98,-239),(102,-262),(100,-286),(104,-320),(100,-352),(104,-384)]),
 ('Chemin des Prés',VB,4.0,[(-206,-271),(-212,-298),(-208,-326),(-214,-360),(-206,-401)]),
 ('Ruelle du Lavoir',VB,3.0,[(-208,-326),(-184,-330),(-158,-328)]),
 ('Venelle de la Chapelle',VB,3.0,[(-155,-360),(-134,-354),(-118,-362),(-112,-389)]),
 ('Impasse des Saules',VB,3.6,[(-213,-346),(-244,-344),(-274,-352),(-292,-372),(-296,-388)]),
]
PLACETTES=[('Placette du Puits',CV,(-194,66),9),('Placette des Imprimeurs',CV,(-201,282),7),('Placette de l’Étoile',CV,(-20,278),7.5),('Cour du Grenier',CV,(126,214),9),
 ('Place du Clos',FB,(-366,236),12),('Place des Cheminots',QG,(366,236),11),('Placette du Passeur',VB,(-132,-230),9),('Placette des Lavandières',VB,(-222,-228),8),
 ('Place des Jardins',VB,(134,-186),11),('Carrefour du Chemin Creux',VB,(240,-191),8),('Place du Pressoir',VB,(100,-286),11),('Placette des Prés',VB,(-208,-326),9),('Placette Neuve',VB,(42,-296),8)]
venelles=[]
for nm,dist_,w,p in VENELLES:
    pp=catmull(p,4);venelles.append({'name':nm,'district':dist_,'width':w,'points':[[round(a,3),round(b,3)] for a,b in pp],'kind':'venelle'})
_vs=None
for v in venelles:
    g=line(v['points']).Buffer(v['width']/2,8);v['line']=line(v['points']);_vs=g if _vs is None else _vs.Union(g)
def _disque(c,r):
    # contour irrégulier : une placette née d'un élargissement, pas un cercle au compas
    k=random.Random(int(c[0]*7+c[1]*3));return poly(catmull([(c[0]+math.cos(t*math.pi/3.5)*r*k.uniform(.82,1.15),c[1]+math.sin(t*math.pi/3.5)*r*k.uniform(.82,1.15)) for t in range(7)],3,True))
for nm,_,c,r in PLACETTES:_vs=_vs.Union(_disque(c,r))
venelle_surf=_vs.Intersection(land).Difference(road.Union(walk)).MakeValid()
