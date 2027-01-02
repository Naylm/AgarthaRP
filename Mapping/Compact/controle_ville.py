"""Contrôle indépendant de la ville générée : relit les fichiers produits (pas les variables du générateur).

Usage : python3 controle_ville.py   (après build.py)   -> generated/controle.json, code retour 1 s'il reste une erreur.
"""
import json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import Polygon as P, Point, box
from shapely.affinity import rotate, translate
from shapely.ops import unary_union as U
from shapely.strtree import STRtree
G = Path(__file__).resolve().parent / 'generated'
v = json.loads((G / 'validation.json').read_text()); mob = json.loads((G / 'mobilier.json').read_text()); dr = json.loads((G / 'dressing.json').read_text())
ent = json.loads((G / 'entrances.json').read_text()); sols = json.loads((G / 'sols.json').read_text())
err = defaultdict(list)
poly = lambda ls: U([P(q['ext'], q['holes']).buffer(0) for q in ls]).buffer(0)
water, road = poly(v['water']), poly(v['roads'])
S = {k: U([P(t).buffer(.02) for t in ts if P(t).area > 1e-6]).buffer(0) for k, ts in sols['surfaces'].items()}
walk = U([S[k] for k in ('walk', 'plaza', 'promenade','venelle') if k in S]).buffer(0); troad = U([S[k] for k in ('road', 'bridge', 'parking') if k in S]).buffer(0)
def rect(x, y, a, x0, y0, x1, y1): return translate(rotate(box(x0, y0, x1, y1), math.degrees(a), origin=(0, 0)), x, y)
B = v['buildings']; F = [rect(b['x'], b['y'], b['rot'], -b['w'] / 2, -b['d'] / 2, b['w'] / 2, b['d'] / 2) for b in B]; T = STRtree(F)
for g in (walk, troad, water): shapely.prepare(g)
# bâtiments
for i, f in enumerate(F):
    if B[i]['kind'] == 'farm': continue
    for j in T.query(f):
        if j > i and f.intersection(F[j]).area > .3: err['bâtiments qui se chevauchent'].append((B[i]['name'], B[j]['name']))
    for n, g in (('la chaussée', troad), ('le trottoir', walk), ('l’eau', S['water'])):
        if f.buffer(-.05).intersection(g).area > .1: err['bâtiment sur ' + n].append((B[i]['name'], round(f.intersection(g).area, 1)))
    if 'door' in B[i]:
        d = Point(B[i]['door'])
        if walk.distance(d) > 1.5 and troad.distance(d) > 1.5: err['porte sans accès pavé'].append((B[i]['name'], round(walk.distance(d), 1)))
# arbres et lampadaires au même endroit, roseaux sur une voie
_la = [d for d in dr if d['kind'].startswith('street_lamp')]; _lt = STRtree([Point(d['x'], d['y']) for d in _la])
for d in dr:
    if d['kind'].startswith('tree_') and len(_lt.query(Point(d['x'], d['y']).buffer(1.8), predicate='intersects')): err['arbre sur un lampadaire'].append((round(d['x'], 1), round(d['y'], 1)))
    if d['kind'].startswith('reed_') and troad.intersects(Point(d['x'], d['y'])): err['roseau sur une voie'].append((round(d['x'], 1), round(d['y'], 1)))
# sol : lancer de rayon sur les triangles construits
tri = np.array(sols['tri']); st = STRtree([P(t[:, :2]) for t in tri])
def ground(x, y):
    best = None
    for i in st.query(Point(x, y), predicate='intersects'):
        a, b, c = tri[i]; d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9: continue
        l = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d; m = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d
        z = l * a[2] + m * b[2] + (1 - l - m) * c[2]; best = z if best is None else max(best, z)
    return best
# parkings reliés à la rue, et chaussées au ras du terrain
rd = U([S[k] for k in ('road', 'bridge') if k in S]).buffer(.05)
for g in getattr(S['parking'].buffer(.05), 'geoms', [S['parking'].buffer(.05)]):
    if g.area > 100 and g.intersection(rd).area < .1: err['parking sans accès à la rue'].append([round(c) for c in g.centroid.coords[0]])
lay = {k: np.array(t) for k, t in sols['par_couche'].items()}
def zc(k, tree, x, y):
    for i in tree.query(Point(x, y), predicate='intersects'):
        a, b, c = lay[k][i]; d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9: continue
        l = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d; m = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d; return l * a[2] + m * b[2] + (1 - l - m) * c[2]
TL = {k: STRtree([P(t[:, :2]) for t in lay[k]]) for k in lay}
for k in ('road', 'parking', 'walk', 'plaza', 'venelle'):
    for g in getattr(S[k], 'geoms', [S[k]]):
        for d in np.arange(0, g.exterior.length, 6.0):
            p = g.exterior.interpolate(d); a = zc(k, TL[k], p.x, p.y)
            for q in ('land', 'park'):
                b = zc(q, TL[q], p.x, p.y)
                if a is not None and b is not None and not -.02 < a - b < .36: err['marche anormale entre ' + k + ' et herbe'].append((round(p.x), round(p.y), round(a - b, 2)))
# perrons, marches : aucune partie de bâtiment ne doit flotter
for n, x, y, zb in sols['marches']:
    g = ground(x, y)
    if g is not None and not -.8 < zb - g < .06: err['marche qui flotte ou enterrée'].append((n, round(zb - g, 2)))
# mobilier original
dims = sols['dim']; O = mob['objets']; FO = [rect(o['x'], o['y'], math.radians(o['yaw']), *dims[o['m']]) for o in O]; TO = STRtree(FO)
doors = [Point(e['door'][0] + math.sin(e['angle']) * .8, e['door'][1] - math.cos(e['angle']) * .8) for e in ent]; TD = STRtree(doors)
SOCLE = ('monument_morts', 'fontaine_place', 'lavoir', 'kiosque_musique', 'aire_jeux', 'petanque', 'puits', 'lanterne_murale')
for i, (o, f) in enumerate(zip(O, FO)):
    n = f"{o['m']} ({o['x']:.0f}, {o['y']:.0f})"
    if o['m'] == 'lanterne_murale':
        if min((F[j].distance(Point(o['x'], o['y'])) for j in T.query(Point(o['x'], o['y']).buffer(2))), default=9) > .25: err['lanterne sans mur'].append(n)
        continue
    if any(F[j].intersects(f) for j in T.query(f)): err['mobilier dans un bâtiment'].append(n)
    if f.intersects(S['water']): err['mobilier dans l’eau'].append(n)
    if o['m'] not in ('bus_electrique', 'borne_recharge') and f.intersects(troad): err['mobilier sur la chaussée'].append(n)
    for j in TO.query(f, predicate='intersects'):
        if j > i and f.intersection(FO[j]).area > .001: err['mobilier qui se touche'].append((n, O[j]['m']))
    if len(TD.query(f.buffer(.6), predicate='intersects')): err['porte bloquée'].append(n)
    g = ground(o['x'], o['y'])
    if o['m'] not in SOCLE and (g is None or not -.18 < o['z'] - g < .05): err['mobilier flottant ou enterré'].append((n, None if g is None else round(o['z'] - g, 3)))
# grands ouvrages (vivant.py) : pied libre, hors des voies, rien dedans
_R = json.load(open(G / 'reperes.json'))
for r in _R:
    f = P(r['pied']); g_ = f.buffer(-.05)
    if any(F[j].intersects(g_) for j in T.query(g_)): err['ouvrage dans un bâtiment'].append(r['nom'])
    if g_.intersects(troad) or g_.intersects(S['water']): err['ouvrage sur la chaussée ou dans l’eau'].append(r['nom'])
    if any(FO[j].intersects(g_) for j in TO.query(g_)): err['ouvrage contre un objet'].append((r['nom'], [O[j]['m'] for j in TO.query(g_) if FO[j].intersects(g_)]))
    if any(g_.contains(Point(d['x'], d['y'])) for d in dr if d['kind'].startswith(('tree_', 'oak', 'street_', 'beech', 'pine', 'metal_wheely'))): err['décor dans un ouvrage'].append(r['nom'])
# murs de jardin
MU = [P(m) for m in sols['murs']]
for m in MU:
    c = [round(q) for q in m.centroid.coords[0]]; g = m.buffer(-.03)
    if g.intersects(troad) or g.intersects(walk) or g.intersects(S['water']): err['mur sur une voie'].append(c)
    if any(F[j].intersection(g).area > .06 for j in T.query(g)): err['mur dans un bâtiment'].append(c)
    if any(FO[j].intersects(g) for j in TO.query(g)): err['mur contre un objet'].append(c)
    if len(TD.query(m.buffer(.5), predicate='intersects')): err['mur devant une porte'].append(c)
_mu = U(MU)
for d in dr:
    if d['kind'].startswith(('summer_flowers', 'grass_clump', 'tallgrass', 'leaves_')) and _mu.contains(Point(d['x'], d['y'])): err['plante dans un mur'].append((d['kind'], round(d['x'], 1), round(d['y'], 1)))
# décor du catalogue contre le mobilier original
R = {'vista_car': (2.3, .95), 'vista_pickup': (2.6, 1.0)}; SOL = ('street_lamp', 'tree_', 'oak_tree', 'plantpot', 'eurorp_bollard', 'metal_wheely', 'street_cabinet')
for d in dr:
    k = d['kind']; p = Point(d['x'], d['y'])
    if not k.startswith(('gdfrsign', 'old_window', 'azka', 'windowframe', 'doorframe', 'wooden_door', 'wall_', 'train_', 'nvbistro', 'reed_')):
        g = ground(d['x'], d['y'])
        if g is not None and d['z'] < g - .3: err['décor enterré'].append((k, round(d['x']), round(d['y']), round(g - d['z'], 2)))
    if k in R: g = rect(d['x'], d['y'], math.radians(d['yaw']), -R[k][0], -R[k][1], R[k][0], R[k][1])
    elif k.startswith(SOL): g = p.buffer(.18)
    else: continue
    for j in TO.query(g, predicate='intersects'):
        if O[j]['m'] != 'lanterne_murale' and (O[j]['m'] != 'borne_recharge' or k not in R): err['décor contre mobilier'].append((k, O[j]['m'], round(d['x']), round(d['y'])))
    if k.startswith(('tree_', 'oak')):
        if road.contains(p) or water.contains(p): err['arbre sur route ou eau'].append((k, round(d['x']), round(d['y'])))
        if any(F[j].distance(p) < 2.95 for j in T.query(p.buffer(3))): err['tronc à moins de 3 m d’une façade'].append((k, round(d['x']), round(d['y'])))
# entrées : ni lampadaire ni arbre dans l'axe d'une porte
for d in dr:
    if not d['kind'].startswith(('street_lamp', 'tree_', 'oak')): continue
    for j in TD.query(Point(d['x'], d['y']).buffer(5)):
        e = ent[j]; dx, dy = d['x'] - e['door'][0], d['y'] - e['door'][1]; c_, s_ = math.cos(e['angle']), math.sin(e['angle']); u, v = dx * c_ + dy * s_, -dx * s_ + dy * c_
        if abs(u) < e['width'] / 2 + .2 and -4.5 < v < 0: err['lampadaire ou arbre devant une porte'].append((d['kind'], e['name']))
# le fleuve est un plan unique à -1 m : aucun sol ne doit passer dessous hors de l'eau
from shapely.geometry import Point as _Pt
from shapely.prepared import prep as _prep
_eau = _prep(water.buffer(6))
for x, y, z in json.load(open(G / 'bas.json')):
    if not _eau.contains(_Pt(x, y)): err['sol sous le niveau du fleuve'].append((x, y, z))
# trottoir : 1,40 m libres d'un côté ou de l'autre de chaque objet
FB = U(F)
for o, f in zip(O, FO):
    if o['m'].startswith(('lanterne', 'pots', 'banc_pierre', 'puits', 'potager', 'cabanon', 'corde', 'table', 'kiosque', 'aire', 'petanque', 'bus', 'borne', 'etal', 'lavoir', 'monument', 'fontaine', 'terrasse_parasol')): continue
    if f.distance(FB) < 1.38 and f.distance(troad.union(S['water'])) < 1.38: err['passage piéton inférieur à 1,40 m'].append((o['m'], round(o['x']), round(o['y'])))
# ressemblances entre maisons (personnalite.py) : aucune jumelle dans la ville, aucune voisine avec le même mur et les mêmes fenêtres
import math as _m
_P = json.load(open(G / 'personnalites.json')) if 'G' in globals() else json.load(open('generated/personnalites.json')); _vu = {}
for q in _P: _vu.setdefault(q['sig'], []).append(q['nom'])
for v in _vu.values():
    if len(v) > 1: err['maisons jumelles'].append(v) if hasattr(err, 'default_factory') else err.setdefault('maisons jumelles', []).append(v)
for i, a_ in enumerate(_P):
    for b_ in _P[i + 1:]:
        if a_['wv'] == b_['wv'] and a_['fen'] == b_['fen'] and _m.dist((a_['x'], a_['y']), (b_['x'], b_['y'])) < 30: err['voisines trop semblables'].append((a_['nom'], b_['nom'])) if hasattr(err, 'default_factory') else err.setdefault('voisines trop semblables', []).append((a_['nom'], b_['nom']))
for d in list(dr) + list(O):
    if (d.get('kind') or d.get('m')) in ('vista_car', 'vista_pickup', 'bus_electrique', 'sedana'): err['véhicule sur la carte'].append((round(d['x']), round(d['y'])))
# placement des maisons : face à la rue, alignées, sans fente ni maison isolée
from placements import mesurer
for k, x in mesurer(json.loads((G / 'plan_final.json').read_text()))[0].items(): err[k] += x
print(json.dumps({'bâtiments': len(B), 'objets originaux': len(O), 'décor': len(dr), 'erreurs': {k: len(x) for k, x in err.items()}}, ensure_ascii=False))
for k, x in err.items(): print(' -', k, len(x), x[:6])
(G / 'controle.json').write_text(json.dumps(err, ensure_ascii=False, indent=1)); sys.exit(1 if err else 0)
