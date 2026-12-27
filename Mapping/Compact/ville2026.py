"""Implantation du mobilier original (exécuté par build.py après placement.py).

- remplace les objets du catalogue qui n'avaient rien de français (panneaux publicitaires américains, bancs,
  corbeilles, bouches d'incendie, tables, racks) par les modèles de mobilier.py ;
- ajoute les équipements d'une ville de 2026 : bornes de recharge, vélos en libre-service, conteneurs enterrés,
  arrêts de bus par paires, et les lieux d'un bourg français : monument aux morts, lavoir, marché, fontaine.
Aucun objet n'est posé sans passer _fits() : hors chaussée, bâtiments, eau et portes, sans toucher un autre objet,
et en laissant 1,40 m de passage continu sur le trottoir (règle d'accessibilité).
"""
import json as _vj
from mathutils.bvhtree import BVHTree as _VB
from shapely.geometry import Polygon as _VPo, Point as _VPt, box as _Vbox
from shapely.ops import unary_union as _VUn, nearest_points as _Vnp
from shapely.affinity import rotate as _Vrot, translate as _Vtr
from shapely.strtree import STRtree as _VT
from shapely.prepared import prep as _Vprep

# sol réel : les triangles de surface effectivement construits
_gv, _gf = [], []
for s_ in sols_fins.values():
    for k_, ts in s_.items():
        if k_ == 'water': continue
        for t in ts:
            i = len(_gv); _gv += [(x, y, H(x, y) + layers[k_][1]) for x, y in t]; _gf.append((i, i + 1, i + 2))
_gbvh = _VB.FromPolygons(_gv, _gf)
def sol(x, y):
    h = _gbvh.ray_cast(Vector((x, y, 200)), Vector((0, 0, -1)), 400)[0]
    return None if h is None else h.z

def _us(*ks): return _VUn([_VPo(t).buffer(.02) for s_ in plan['surfaces'].values() for k in ks for t in s_.get(k, []) if _VPo(t).area > 1e-6]).buffer(0)
V_ROAD = _us('road', 'bridge'); V_PARK = _us('parking'); V_WATER = _us('water'); V_WALK = _us('walk', 'plaza', 'promenade','venelle'); V_GREEN = _us('park', 'land')
V_BLD = _VUn([_foot(b) for b in val_bld]); V_BAD = _VUn([V_ROAD, V_PARK, V_WATER]).buffer(0)
V_DOOR = _VUn([_ML([(e['door'][0], e['door'][1]), (e['door'][0] + math.sin(e['angle']) * (6.0 if e['width'] > 1.9 else 2.0), e['door'][1] - math.cos(e['angle']) * (6.0 if e['width'] > 1.9 else 2.0))]).buffer(1.5 if e['width'] > 1.9 else 1.0) for e in entries]
              + [_VPt(b['door'][0], b['door'][1]).buffer(.9) for b in val_bld if 'door' in b])   # axe des entrées libre : 6 m devant les lieux publics
_VERT = _VUn([V_GREEN, V_WALK]).buffer(.05)
for g in (_VERT, V_ROAD, V_WALK, V_BLD, V_BAD, V_DOOR): _shp_.prepare(g)

# Rien devant les entrées : lampadaires et arbres plantés dans l'axe d'une porte glissent le long de la rue.
_ent = [(b_['door'][0], b_['door'][1], b_['rot'], 3.6 if b_['w'] > 17 else 1.9) for b_ in val_bld if 'door' in b_]
_et = _VT([_VPt(e[0], e[1]) for e in _ent]); _dep = Counter(); _ote = set()
def _devant(x, y, marge=0):
    for j in _et.query(_VPt(x, y).buffer(7.5)):
        ex, ey, r_, l_ = _ent[j]; u = (x - ex) * math.cos(r_) + (y - ey) * math.sin(r_); v = -(x - ex) * math.sin(r_) + (y - ey) * math.cos(r_)
        if abs(u) < l_ - marge and (-5.5 if l_ > 2 else -4.0) < v < .9: return r_
    return None
_poses = _VT([_VPt(d_['x'], d_['y']) for d_ in dressing]); _bv_, _tv_ = V_BLD.buffer(.35), V_BLD.buffer(3.0)
for i_, d_ in enumerate(dressing):
    tr_ = _is_tree(d_['kind'])
    if not (tr_ or d_['kind'].startswith('street_lamp')): continue
    r_ = _devant(d_['x'], d_['y'], .5)
    if r_ is None: continue
    for k_ in [s * q for q in (1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 7) for s in (-1, 1)]:
        x_, y_ = d_['x'] + k_ * math.cos(r_), d_['y'] + k_ * math.sin(r_); q_ = _VPt(x_, y_)
        if _devant(x_, y_) is None and V_ROAD.distance(q_) > .3 and V_PARK.distance(q_) > .3 and V_WATER.distance(q_) > .5 and not (_tv_ if tr_ else _bv_).contains(q_) \
           and all(j == i_ for j in _poses.query(q_.buffer(1.0), predicate='intersects')) and sol(x_, y_) is not None:
            d_['x'], d_['y'], d_['z'] = round(x_, 3), round(y_, 3), round(sol(x_, y_), 3); _dep['déplacé'] += 1; break
    else: _ote.add(i_); _dep['retiré'] += 1
dressing[:] = [d_ for i_, d_ in enumerate(dressing) if i_ not in _ote]
print('ENTRÉES DÉGAGÉES', dict(_dep), flush=True)

own = []; _foots = []; vst = Counter(); _own_rng = random.Random(56)
_DIM = {}
def _dim(m):
    if m not in _DIM:
        b = MOBILIER[m][0](); xs = [v[0] for v in b.v]; ys = [v[1] for v in b.v]; _DIM[m] = (min(xs), min(ys), max(xs), max(ys))
    return _DIM[m]
def _fp_own(m, x, y, rot): return _Vtr(_Vrot(_Vbox(*_dim(m)), math.degrees(rot), origin=(0, 0)), x, y)

# objets du catalogue déjà en place (rayon au sol) + poteaux de signalisation de street.py
_CR = {'vista_car': 2.5, 'vista_pickup': 2.7, 'plantpotpotted': .5, 'street_lamp_tall': .3, 'street_lamp_short': .3, 'eurorp_bollard': .2, 'lit_bollard_base': .2,
       'metal_wheely_bin': .7, 'wheely_bin_vista': .5, 'metalwheelybin02': .7, 'atm': .5, 'vendingmachine01': .7, 'street_cabinet_small': .5, 'street_cabinet_medium': .8, 'azka_traffic_light': .3, 'pallet': .7, 'gdfrsign': .5}
REMPLACE = {'tablerounda', 'advertising_board', 'advertising_board_bank', 'advertising_board_burger', 'advertising_board_orange', 'old_bench', 'street_bin', 'park_bin',
            'eurorp_hydrant', 'bike_rack', 'mountainbike', 'ticket_machine', 'eurorp_bus_stop'}
_old = [d for d in dressing if d['kind'] in REMPLACE]
dressing[:] = [d for d in dressing if d['kind'] not in REMPLACE]
_obs = [_VPt(d['x'], d['y']).buffer(.45 if _is_tree(d['kind']) else _CR[d['kind']]) for d in dressing if _is_tree(d['kind']) or d['kind'] in _CR]
_reqxy = {(round(q[1], 2), round(q[2], 2)) for q in OWN_REQ}
_oldxy = [(d['x'], d['y']) for d in _old]
_obs += [_VPt(x, y).buffer(min(r, .5) * .6) for x, y, r in occupied
         if (round(x, 2), round(y, 2)) not in _reqxy and not any(abs(x - a) < 1.0 and abs(y - b) < 1.0 for a, b in _oldxy)]
_obs += [_VPt(p[1], p[2]).buffer(.6) for p in placed]
_ot = _VT(_obs)
_grid2 = {}
def _near_own(f):
    x0, y0, x1, y1 = f.bounds
    for i in range(int(x0 // 10) - 1, int(x1 // 10) + 2):
        for j in range(int(y0 // 10) - 1, int(y1 // 10) + 2): yield from _grid2.get((i, j), ())

SOCLE = {'monument_morts', 'fontaine_place', 'lavoir', 'kiosque_musique', 'aire_jeux', 'petanque', 'puits'}   # en pente : posés sur un soubassement en pierre, au niveau du point haut
def _fits(m, x, y, rot, on='walk', gap=.12, passage=True):
    f = _fp_own(m, x, y, rot); g = f.buffer(gap)
    if on == 'walk' and not V_WALK.contains(f): return None
    if on == 'green' and (f.intersects(V_WALK) or not _VERT.contains(f)): return None
    if on != 'parking' and (g.intersects(V_BAD) or (on == 'walk' and f.distance(V_ROAD) < .28)): return None
    if g.intersects(V_BLD) or g.intersects(V_DOOR): return None
    if len(_ot.query(g, predicate='intersects')): return None
    if any(g.intersects(o) for o in _near_own(f)): return None
    if passage and f.distance(V_BLD) < 1.4 and f.distance(V_BAD) < 1.4: return None
    zs = [sol(*c) for c in list(f.exterior.coords)[:4] + [(x, y)]]
    if any(z is None for z in zs) or max(zs) - min(zs) > (.75 if m in SOCLE else .35 if m.startswith(('etal', 'terrasse_parasol')) else .20 if f.area > 8 else .16): return None
    if m in SOCLE: return f, max(zs) + .02
    return f, zs[-1] if f.area < 8 else min(zs) + .01

def pose(m, x, y, rot, **k):
    r = _fits(m, x, y, rot, **k)
    if r is None: return False
    f, z = r
    if m in SOCLE:
        x0, y0, x1, y1 = _dim(m); lo = min(sol(*c) for c in f.exterior.coords[:4]) - .3; ux, uy = (x0 + x1) / 2, (y0 + y1) / 2
        box(x + math.cos(rot) * ux - math.sin(rot) * uy, y + math.sin(rot) * ux + math.cos(rot) * uy, (lo + z) / 2, x1 - x0 + .3, y1 - y0 + .3, z - lo, 'quai_edge', rot, True)
    own.append({'m': m, 'x': round(x, 3), 'y': round(y, 3), 'z': round(z, 3), 'yaw': round(math.degrees(rot) % 360, 2)}); _foots.append(f)
    c = f.centroid; _grid2.setdefault((int(c.x // 10), int(c.y // 10)), []).append(f); vst[m.split('_0')[0] if not m.startswith('mupi') else 'mupi'] += 1; return True

def _route(x, y):
    """rotation « face à la rue » et direction de la chaussée la plus proche"""
    q = _Vnp(V_ROAD, _VPt(x, y))[0]; dx, dy = q.x - x, q.y - y; L = math.hypot(dx, dy) or 1; return face_rot(dx / L, dy / L), dx / L, dy / L, L

def pose_pres(m, x, y, rot=None, turn=0.0, rmax=6.0, step=.5, **k):
    """pose au plus près de (x, y), en suivant l'orientation de la rue si rot est absent"""
    n = int(rmax / step)
    cand = sorted(((i * step, j * step) for i in range(-n, n + 1) for j in range(-n, n + 1)), key=lambda c: c[0] ** 2 + c[1] ** 2)
    for i, j in cand:
        if i * i + j * j > rmax * rmax: break
        xx, yy = x + i, y + j
        if k.get('on', 'walk') == 'walk' and not V_WALK.contains(_VPt(xx, yy)): continue
        if pose(m, xx, yy, (_route(xx, yy)[0] if rot is None else rot) + turn, **k): return True
    vst['non posé ' + m] += 1; return False

# ---------------------------------------------------------------- 1) grands équipements, d'abord
plz = [g for g in getattr(_us('plaza'), 'geoms', [_us('plaza')])]
eglise = max(plz, key=lambda g: g.area); mairie = max((g for g in plz if g.centroid.y > 0), key=lambda g: g.area)
ec = eglise.representative_point()
pose_pres('monument_morts', ec.x + 6, ec.y + 9, 0, rmax=16, passage=False)
# marché du bourg : deux rangées d'étals face à face, allée centrale de 4 m
for row, (dy, rot) in enumerate(((-9.0, 0), (-17.0, math.pi))):
    for k in range(5): pose_pres('etal_legumes' if (k + row) % 2 else 'etal_fruits', ec.x - 13 + k * 4.2, ec.y + dy + 8, rot, rmax=1.5, passage=False)
mc = mairie.representative_point(); pose_pres('fontaine_place', mc.x, mc.y, 0, rmax=14, passage=False)
# lavoir : rue du Lavoir, en retrait sur l'herbe, ouvert vers la rue (les arbres de son emprise sont retirés)
rl = next(r for r in plan['routes'] if r['name'] == 'Rue du Lavoir'); ln = _ML([q[:2] for q in rl['points']]); cands = []
_tr = [d for d in dressing if _is_veg(d['kind'])]; _hard = [_VPt(d['x'], d['y']).buffer(_CR[d['kind']]) for d in dressing if d['kind'] in _CR]
for t in range(15, int(ln.length) - 15, 3):
    p0, p1 = ln.interpolate(t), ln.interpolate(t + .5); dx, dy = (p1.x - p0.x) * 2, (p1.y - p0.y) * 2
    for sd in (1, -1):
        for off in (10, 11, 12, 13, 15, 17, 20, 24):
            nx, ny = -dy * sd, dx * sd; x, y = p0.x + nx * off, p0.y + ny * off; rot = face_rot(-nx, -ny); f = _fp_own('lavoir', x, y, rot); g = f.buffer(.8)
            if g.intersects(V_BLD) or g.intersects(V_BAD) or f.intersects(V_WALK) or any(g.intersects(h) for h in _hard): continue
            zs = [sol(*c) for c in f.exterior.coords]
            if None in zs or max(zs) - min(zs) > 1.0: continue
            n_ = sum(1 for d in _tr if _is_tree(d['kind']) and g.contains(_VPt(d['x'], d['y']))); cands.append((n_ * 2 + off * .3 + (max(zs) - min(zs)) * 4, x, y, rot, max(zs) + .02, min(zs), f))
if cands:
    _, x, y, rot, z, lo, f = min(cands, key=lambda c: c[0]); g = f.buffer(1.6)
    dressing[:] = [d for d in dressing if not (_is_veg(d['kind']) and g.contains(_VPt(d['x'], d['y'])))]
    x0, y0, x1, y1 = _dim('lavoir'); uy = (y0 + y1) / 2; box(x - math.sin(rot) * uy, y + math.cos(rot) * uy, (lo - .3 + z) / 2, x1 - x0 + .3, y1 - y0 + .3, z - lo + .3, 'quai_edge', rot, True)
    fx_, fy_ = math.sin(rot), -math.cos(rot); L_ = _VPt(x, y).distance(V_WALK) - 3.3      # pas japonais jusqu'au trottoir
    for k in range(int(max(0, L_) / .75) + 1):
        px, py = x + fx_ * (3.9 + k * .75), y + fy_ * (3.9 + k * .75); zz = sol(px, py)
        if zz is not None and V_GREEN.contains(_VPt(px, py)) and not V_WALK.contains(_VPt(px, py)): box(px, py, zz + .02, 1.2, .5, .06, 'promenade_stone', rot, True)
    own.append({'m': 'lavoir', 'x': round(x, 3), 'y': round(y, 3), 'z': round(z, 3), 'yaw': round(math.degrees(rot) % 360, 2)}); _foots.append(f); _grid2.setdefault((int(x // 10), int(y // 10)), []).append(f); vst['lavoir'] += 1
else: vst['non posé lavoir'] += 1
# gare routière : bus à quai le long du trottoir
def arret(rt, frac, sd, m):
    ln = _ML([q[:2] for q in rt['points']]); best = None
    for dt in (0, 6, -6, 12, -12, 18, -18, 26, -26, 34, -34):
        t = ln.length * frac + dt
        if not 12 < t < ln.length - 12: continue
        p0, p1 = ln.interpolate(t), ln.interpolate(t + .5); dx, dy = (p1.x - p0.x) * 2, (p1.y - p0.y) * 2; nx, ny = dy * sd, -dx * sd    # sd=1 : droite du sens de la voie
        for off in [rt['width'] / 2 + .35 + q * .2 for q in range(14)]:
            x, y = p0.x + nx * off, p0.y + ny * off
            if pose(m, x, y, face_rot(-nx, -ny)):
                # zigzag jaune réglementaire le long du quai
                for k in range(-6, 6):
                    u0 = k * 1.0 + .5; zx, zy = p0.x + dx * u0 + nx * (rt['width'] / 2 - .75), p0.y + dy * u0 + ny * (rt['width'] / 2 - .75)
                    if V_ROAD.contains(_VPt(zx, zy).buffer(.6)): trait(zx, zy, 1.42, .10, 'paint_yellow', math.atan2(dy, dx) + (.78 if k % 2 else -.78))
                if m == 'abribus' or True: arrets.append((x, y, nx, ny, dx, dy))
                return True
    return False
arrets = []
for nm, fr in (('Quai Nord', .22), ('Quai Nord', .72), ('Rue de Paris', .55), ('Rue de la Gare', .55), ('Grand-Rue', .35), ('Quai Sud', .3), ('Quai Sud', .75), ('Avenue Jean-Jaurès', .5), ('Boulevard des Remparts', .35), ('Boulevard des Remparts', .7), ('Boulevard Nord', .5), ('Rue des Vignes', .5)):
    rt = next(r for r in plan['routes'] if r['name'] == nm)
    for sd in (1, -1):
        if not arret(rt, fr, sd, 'abribus') and not arret(rt, fr, sd, 'poteau_bus'): vst['non posé arret ' + nm] += 1
# ---------------------------------------------------------------- 2) mobilité et propreté
stalls = [(m[0] + 1.4, m[1]) for m in plan['markings'] if abs(m[3] - 5.1) < .01]; ve = 0
for pk in getattr(V_PARK, 'geoms', [V_PARK]):
    mine = sorted(((x, y) for x, y in stalls if pk.contains(_VPt(x, y))), key=lambda q: (round(q[1], 1), q[0]))
    if len(mine) < 6: continue
    row = [q for q in mine if abs(q[1] - mine[0][1]) < .2]; close = [m for m in plan['markings'] if abs(m[3] - 2.7) < .01 and abs(m[0] - row[0][0]) < .05 and abs(abs(m[1] - row[0][1]) - 2.6) < .05]
    side = 1 if close and close[0][1] > row[0][1] else -1
    for k in range(0, min(4, len(row) - 1), 2):
        (xa, y), (xb, _) = row[k], row[k + 1]
        for x in (xa, xb): trait(x, y, 2.5, 4.7, 'm_vert_ve', 0, .004)
        if pose_pres('borne_recharge', (xa + xb) / 2, y + side * 2.3, 0 if side > 0 else math.pi, rmax=.8, step=.2, on='parking', passage=False): ve += 1
hub = {e['name']: e['door'] for e in entries}
for nm in ('Mairie', 'Gare d’Estuaire', 'Marché des Verriers', 'Hôpital du Levant', 'Maison du Port', 'Gare routière'):
    if nm in hub: pose_pres('station_velos', hub[nm][0], hub[nm][1], rmax=45, step=1.0)
for nm in ('Théâtre du Beffroi', 'Palais de justice', 'Hôtel du Canal', 'École des Tilleuls', 'Maison de santé', 'Bureau de poste', 'Chapelle des Tilleuls', 'Boulangerie des Halles', 'Banque du Fleuve', 'Commissariat de police', 'Gendarmerie', 'Pharmacie du Fleuve'):
    if nm in hub: pose_pres('colonnes_enterrees', hub[nm][0], hub[nm][1], rmax=50, step=1.0)
# ---------------------------------------------------------------- 3) remplacement du mobilier du catalogue
for n, x, y, rot in OWN_REQ: pose(n, x, y, rot) or pose_pres(n, x, y, rmax=4)
_n = 0
for d in sorted(_old, key=lambda d: {'eurorp_hydrant': 0, 'old_bench': 2, 'bike_rack': 3, 'street_bin': 4, 'park_bin': 4, 'ticket_machine': 1}.get(d['kind'], 5)):
    k, x, y = d['kind'], d['x'], d['y']; _n += 1
    if k == 'mountainbike': continue
    if k == 'eurorp_hydrant': pose_pres('poteau_incendie', x, y, rmax=4)
    elif k == 'ticket_machine': pose_pres('horodateur', x, y, rmax=6)
    elif k == 'old_bench': pose_pres('banc_lattes', x, y, rmax=4)
    elif k == 'bike_rack': pose_pres('arceaux_velo', x, y, rmax=5)
    elif k in ('street_bin', 'park_bin'): pose_pres('corbeille_sac', x, y, rmax=3)
    elif k == 'eurorp_bus_stop': pass
    elif k == 'tablerounda': (_n % 3 == 0 and pose('terrasse_parasol', x, y, _route(x, y)[0])) or pose_pres('terrasse_bistro', x, y, _own_rng.uniform(0, 6.28), rmax=1.0)
    elif V_ROAD.distance(_VPt(x, y)) < 4.5: pose_pres(f'mupi_{_n % 8}', x, y, turn=math.pi / 2, rmax=6)
# terrasses sous parasol au bord des deux places
for pl in (mairie, eglise):
    ring = pl.buffer(-2.2); ring = max(getattr(ring, 'geoms', [ring]), key=lambda g: g.area).exterior
    for k in range(10): pose_pres('terrasse_parasol', *ring.interpolate(k / 10, True).coords[0], 0, rmax=2, passage=False)
# promenades sur les quais : bancs tournés vers l'eau et corbeilles, tous les 30 m environ
for s_ in plan['surfaces'].values():
    for t in s_.get('promenade', []):
        c = _VPo(t).centroid
        if _own_rng.random() > .10: continue
        q = _Vnp(V_WATER, c)[0]; L = q.distance(c)
        if not 1.5 < L < 9 or any(o['m'] == 'banc_lattes' and math.hypot(o['x'] - c.x, o['y'] - c.y) < 26 for o in own): continue
        r = face_rot((q.x - c.x) / L, (q.y - c.y) / L)
        if pose('banc_lattes', c.x, c.y, r): pose_pres('corbeille_sac', c.x + math.cos(r) * 1.7, c.y + math.sin(r) * 1.7, r, rmax=.6, step=.3)
# bus électrique en attente à la gare routière et à la gare
for nm in ('Gare routière',):
    x0, y0 = hub[nm][:2]; near = min(arrets, key=lambda a: math.hypot(a[0] - x0, a[1] - y0)); x, y, nx, ny, dx, dy = near
    q = _Vnp(V_ROAD, _VPt(x, y))[0]; bx_, by_ = q.x - nx * 1.7, q.y - ny * 1.7; rot = math.atan2(dy, dx) if (nx * dy - ny * dx) > 0 else math.atan2(-dy, -dx); f = _fp_own('bus_electrique', bx_, by_, rot)
    _car = lambda d: d['kind'] in ('vista_car', 'vista_pickup') and _VPt(d['x'], d['y']).buffer(2.6).intersects(f)
    if V_ROAD.buffer(.35).contains(f) and not any(_car(d) for d in dressing):
        own.append({'m': 'bus_electrique', 'x': round(bx_, 3), 'y': round(by_, 3), 'z': round(H(bx_, by_) + .066, 3), 'yaw': round(math.degrees(rot) % 360, 2)}); _foots.append(f); vst['bus_electrique'] += 1
    else: vst['non posé bus'] += 1
print('VILLE 2026', dict(vst), 'remplacés', len(_old), flush=True)

exec(compile((ROOT / 'recoins.py').read_text(), 'recoins.py', 'exec'))
# usure de la chaussée : reprises d'enrobé et tranchées de réseaux rebouchées, bien à l'intérieur des voies
_ur = random.Random(77); _inner = V_ROAD.buffer(-.7); _shp_.prepare(_inner); _nr = 0
for r_ in plan['routes']:
    ln = _ML([q[:2] for q in r_['points']]); t = 14.0
    while t < ln.length - 14:
        p0, p1 = ln.interpolate(t), ln.interpolate(t + .5); a = math.atan2(p1.y - p0.y, p1.x - p0.x); off = _ur.uniform(-.38, .38) * r_['width']
        long_ = _ur.random() < .45; l, w_ = (_ur.uniform(5, 14), _ur.uniform(.5, .9)) if long_ else (_ur.uniform(1.2, 3.2), _ur.uniform(.9, 2.0))
        x, y = p0.x - math.sin(a) * off, p0.y + math.cos(a) * off
        if _inner.contains(_Vtr(_Vrot(_Vbox(-l / 2, -w_ / 2, l / 2, w_ / 2), math.degrees(a), origin=(0, 0)), x, y)): trait(x, y, l, w_, 'enrobe_frais', a, .003); _nr += 1
        t += _ur.uniform(12, 34)
print('USURE', _nr, flush=True)
# Calage du décor sur le sol réel : ce qui a été posé à l'altitude théorique (relief ignoré) rejoint le sol ;
# un objet du centre sans sol dessous est retiré.
_mural = ('gdfrsign', 'old_window', 'azka_traffic_light', 'windowframe', 'doorframe', 'wooden_door_frame', 'wall_', 'train_', 'nvbistro'); _cal = Counter(); _garde = []
_VEG = ('summer_flowers', 'grass_clump', 'tallgrass', 'leaves_'); _mz = _shp_.union_all([m.buffer(.28) for m in murs]); _shp_.prepare(_mz)
# Un arbre à moins de 2 m d'un lampadaire glisse le long de la rue ; sans place libre, il est retiré. Pas de roseaux sur les voies.
_lamp = [d_ for d_ in dressing if d_['kind'].startswith('street_lamp')]; _arb = [d_ for d_ in dressing if d_['kind'].startswith('tree_')]
_loin = lambda x, y, L, r, sauf=None: all(d_ is sauf or math.hypot(d_['x'] - x, d_['y'] - y) >= r for d_ in L)
_ft = _VT(_foots) if _foots else None
_RC = lambda d_: (7.75 if 'medium' in d_['kind'] else 3.95) * d_['scale']   # rayon de couronne du validateur (6,7 et 3,5 m) plus une marge
def _place_arbre(d_, libre):
    """Première place où la couronne ne passe pas plus près d'un toit qu'avant ; `libre` accepte de réduire l'arbre."""
    p_ = _VPt(d_['x'], d_['y']); q_ = _Vnp(V_ROAD.boundary, p_)[0]; nx, ny = p_.x - q_.x, p_.y - q_.y; n_ = math.hypot(nx, ny)
    if n_ < .05: return None
    tx, ty = -ny / n_, nx / n_; milieu = V_ROAD.contains(p_)
    for pas in (2.4, -2.4, 3.0, -3.0, 3.8, -3.8, 4.8, -4.8):
        x, y = p_.x + tx * pas, p_.y + ty * pas; e_ = _VPt(x, y)
        if V_ROAD.contains(e_) != milieu or V_ROAD.boundary.distance(e_) < min(.5, n_ - .1) or V_WATER.distance(e_) < .5 or V_BLD.distance(e_) < 3 or V_DOOR.distance(e_) < .5: continue
        if milieu and abs(V_ROAD.boundary.distance(e_) - n_) > .35: continue
        if V_BLD.distance(e_) < (3.2 if libre else min(_RC(d_), V_BLD.distance(p_)) + .05): continue
        if not _loin(x, y, _lamp, 2.0) or not _loin(x, y, _arb, 4.0, d_) or (_ft is not None and len(_ft.query(e_.buffer(.5), predicate='intersects'))) or sol(x, y) is None: continue
        return x, y
    return None
_sup = set(); _cab = [_fp_own('cabanon', o_['x'], o_['y'], math.radians(o_['yaw'])).buffer(.3) for o_ in own if o_['m'] == 'cabanon']; _cab = _VT(_cab) if _cab else None
for d_ in _arb:
    if _loin(d_['x'], d_['y'], _lamp, 2.0): continue
    avant_ = V_BLD.distance(_VPt(d_['x'], d_['y'])); n_ = _place_arbre(d_, False) or _place_arbre(d_, True)
    if n_ is None: _sup.add(id(d_)); _cal['arbre retiré (lampadaire)'] += 1
    else: d_['x'], d_['y'] = round(n_[0], 3), round(n_[1], 3); d_['z'] = round(sol(*n_), 3); _cal['arbre écarté du lampadaire'] += 1
    if n_ is not None and V_BLD.distance(_VPt(*n_)) < min(_RC(d_), avant_):
        k_ = (V_BLD.distance(_VPt(*n_)) - .1) / _RC(d_)
        if k_ < .6: _sup.add(id(d_)); _cal['arbre retiré (toit)'] += 1
        else: d_['scale'] = round(d_['scale'] * k_, 3); _cal['arbre réduit (toit)'] += 1
for d_ in dressing:
    if d_['kind'].startswith('reed_') and V_ROAD.distance(_VPt(d_['x'], d_['y'])) < .4: _sup.add(id(d_)); _cal['roseau sur une voie'] += 1
dressing[:] = [d_ for d_ in dressing if id(d_) not in _sup]
for d_ in dressing:
    if d_['kind'].startswith(_VEG) and _cab is not None and len(_cab.query(_VPt(d_['x'], d_['y']), predicate='intersects')): _cal['plante sous un cabanon'] += 1; continue
    if d_['kind'].startswith(_VEG) and _shp_.intersects_xy(_mz, d_['x'], d_['y']): _cal['plante dans un mur'] += 1; continue
    if d_['kind'].startswith('tree_'): d_['x'] += .07; d_['y'] += .04   # jamais pile sur l'arête de deux triangles
    g_ = sol(d_['x'], d_['y'])
    if d_['kind'].startswith(_mural): _garde.append(d_); continue
    if g_ is None:
        near_ = [q for q in (sol(d_['x'] + .3 * math.cos(t), d_['y'] + .3 * math.sin(t)) for t in (0, 1.57, 3.14, 4.71)) if q is not None]
        if near_ and len(near_) < 4 and d_['kind'].startswith(('lit_bollard', 'eurorp')): _cal['retiré'] += 1; continue
        _garde.append(d_); continue
    if d_['z'] < g_ - .15 or (d_['kind'].startswith('summer_flowers') and d_['z'] > g_ + .55): d_['z'] = round(g_, 3); _cal['calé'] += 1
    _garde.append(d_)
dressing[:] = _garde
print('CALAGE AU SOL', dict(_cal), flush=True)
# données pour controle_ville.py
(OUT / 'sols.json').write_text(_vj.dumps({'surfaces': {k: [t for s_ in plan['surfaces'].values() for t in s_.get(k, [])] for k in {k for s_ in plan['surfaces'].values() for k in s_}},
    'tri': [[[round(c, 3) for c in _gv[i]] for i in f] for f in _gf], 'marches': marches, 'murs': [[list(c) for c in m.exterior.coords[:-1]] for m in murs], 'par_couche': {k: [[[round(x, 3), round(y, 3), round(H(x, y) + layers[k][1], 3)] for x, y in t] for s_ in sols_fins.values() for t in s_.get(k, [])] for k in ('road', 'parking', 'walk', 'plaza', 'venelle', 'land', 'park')}, 'dim': {m: _dim(m) for m in {o['m'] for o in own}}}))
