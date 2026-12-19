# Rangement final du mobilier urbain (exécuté en dernier par build.py) :
# - aucune voiture de décor : seules restent les voitures conduisibles des parkings (vista_car, vista_pickup) ;
# - poubelles et bancs alignés sur la bordure du trottoir, plus de poubelles au milieu des places ;
# - aucun objet solide qui en chevauche un autre ni devant une porte ;
# - quelques modèles du catalogue en plus (bacs à fleurs, conteneurs à roulettes, distributeurs, panneau de gendarmerie).
from shapely.geometry import Point as _KP
from shapely.ops import nearest_points as _knp

_before = len(dressing)
dressing[:] = [d for d in dressing if d['kind'] != 'covered_car']

def _edge(x, y):
    """Distance à la chaussée la plus proche et direction (unitaire) qui s'en éloigne."""
    p = _KP(x, y); q = _knp(_roads, p)[0]
    dx, dy = x - q.x, y - q.y; dist = math.hypot(dx, dy)
    if dist < 1e-6: return 0.0, q, (0.0, 0.0)
    return dist, q, (dx / dist, dy / dist)

def _move(d, nx, ny):
    d['z'] = round(d['z'] + H(nx, ny) - H(d['x'], d['y']), 3); d['x'] = round(nx, 3); d['y'] = round(ny, 3)

kept = []
for d in dressing:
    k = d['kind']
    if k in ('eurorp_bin', 'street_bin'):
        dist, q, (ux, uy) = _edge(d['x'], d['y'])
        if dist > 7.0:  # poubelle perdue au milieu d'une place ou d'un parc : supprimée
            continue
        if dist > 0.2:
            _move(d, q.x + ux * .65, q.y + uy * .65)
            d['yaw'] = round(math.degrees(math.atan2(-uy, -ux)), 1)
            d['_t'] = (-uy, ux)
        d['kind'] = 'street_bin'
    elif k == 'old_bench':
        dist, q, (ux, uy) = _edge(d['x'], d['y'])
        if 0.2 < dist < 7.0:
            # banc parallèle à la bordure, à 1,6 m, assise tournée vers la rue
            _move(d, q.x + ux * 1.6, q.y + uy * 1.6)
            d['yaw'] = round(math.degrees(math.atan2(-uy, -ux)) + 90, 1)
    kept.append(d)
dressing[:] = kept

# Portes : rien de solide à moins de 2,2 m devant une entrée.
_doors = [(e['door'][0], e['door'][1]) for e in entries]
from shapely.strtree import STRtree as _KT
_door_tree = _KT([_KP(x, y).buffer(2.2) for x, y in _doors]) if _doors else None

# Chevauchements : on garde par ordre de priorité, et on retire ce qui touche un objet déjà gardé.
_PRIO = {'street_lamp_tall': 0, 'street_lamp_short': 0, 'azka_traffic_light': 0, 'eurorp_bus_stop': 0,
         'tree_oak_big_a': 1, 'tree_oak_big_b': 1, 'oak_tree_3': 1, 'tree_oak_medium_a': 1, 'tree_oak_small_a': 1,
         'vista_car': 1, 'vista_pickup': 1, 'train_dv12': 0,
         'eurorp_hydrant': 2, 'street_cabinet_small': 2, 'street_cabinet_medium': 2, 'advertising_board': 3,
         'advertising_board_bank': 3, 'advertising_board_burger': 3, 'advertising_board_orange': 3,
         'old_bench': 4, 'bike_rack': 4, 'tablerounda': 5, 'street_bin': 6, 'eurorp_bollard': 7}
_RAD = {'old_bench': 1.0, 'bike_rack': .9, 'tablerounda': .8, 'eurorp_bus_stop': 1.8, 'vista_car': 1.1, 'vista_pickup': 1.2,
        'advertising_board': .8, 'street_cabinet_medium': .7}
_solid = [d for d in dressing if d['kind'] in _PRIO]
_other = [d for d in dressing if d['kind'] not in _PRIO]
_solid.sort(key=lambda d: _PRIO[d['kind']])
_grid = {}
def _cells(x, y):
    cx, cy = int(x // 4), int(y // 4)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): yield (cx + i, cy + j)
_ok = []; _drop = Counter()
for d in _solid:
    r = _RAD.get(d['kind'], .45)
    if d['kind'] not in ('street_lamp_tall', 'street_lamp_short', 'azka_traffic_light', 'train_dv12', 'vista_car', 'vista_pickup') and \
       _door_tree is not None and len(_door_tree.query(_KP(d['x'], d['y']), predicate='intersects')):
        _drop[d['kind']] += 1; continue
    def _clash(x, y):
        return any(math.hypot(x - ox, y - oy) < r + orad + .15 for c in _cells(x, y) for (ox, oy, orad) in _grid.get(c, ()))
    clash = _clash(d['x'], d['y'])
    if clash and '_t' in d:
        # poubelle : on la fait glisser le long de la bordure jusqu'à une place libre
        tx, ty = d['_t']
        for sft in (1.2, -1.2, 2.4, -2.4, 3.6, -3.6):
            nx, ny = d['x'] + tx * sft, d['y'] + ty * sft
            if not _clash(nx, ny) and _roads.distance(_KP(nx, ny)) > .3:
                _move(d, nx, ny); clash = False; break
    if clash and d['kind'] not in ('street_lamp_tall', 'street_lamp_short'):
        _drop[d['kind']] += 1; continue
    _ok.append(d); _grid.setdefault((int(d['x'] // 4), int(d['y'] // 4)), []).append((d['x'], d['y'], r))
for d in _ok: d.pop('_t', None)
dressing[:] = _ok + _other

def _free(x, y, r):
    return not any(math.hypot(x - ox, y - oy) < r + orad + .2 for c in _cells(x, y) for (ox, oy, orad) in _grid.get(c, ()))
def _add(kind, x, y, yaw, h, r, solid=True):
    if not _free(x, y, r): return False
    dress(kind, x, y, H(x, y) + .17, yaw, 1.0, solid, h, long=True, street=True)
    _grid.setdefault((int(x // 4), int(y // 4)), []).append((x, y, r)); return True

# Bacs à fleurs aux angles des places et parvis, contre la bordure.
_krng = random.Random(1812); added = Counter()
for s_ in plan['surfaces'].values():
    for t in s_.get('plaza', []) + s_.get('promenade', []):
        if _krng.random() > .08: continue
        x, y = sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3
        dist, q, (ux, uy) = _edge(x, y)
        if dist < 1.2 or dist > 30: continue
        if _add('plantpotpotted', x, y, _krng.uniform(0, 360), .9, .6): added['bacs'] += 1

# Conteneurs à roulettes derrière les immeubles d'habitation (côté cour).
for e in entries:
    if _krng.random() > .35: continue
    a = e['angle']; bx_, by_ = e['x'], e['y']
    # face arrière : +d/2 dans le repère du bâtiment, décalé sur le côté
    for k in (-1, 1):
        u, v = k * (e['w'] / 2 - 1.2), e['d'] / 2 + .9
        x = bx_ + math.cos(a) * u - math.sin(a) * v; y = by_ + math.sin(a) * u + math.cos(a) * v
        if _roads.distance(_KP(x, y)) < .5 or _blds.distance(_KP(x, y)) < .4: continue
        if _add(_krng.choice(['metal_wheely_bin', 'wheely_bin_vista', 'metalwheelybin02']), x, y, math.degrees(a), 1.2, .55):
            added['conteneurs'] += 1; break

# Distributeurs de boissons à la gare et devant l'hôpital, panneau devant la gendarmerie.
def _front(name, off, side):
    for e in entries:
        if e['name'] == name:
            a = e['angle']; dx_, dy_ = e['door'][0], e['door'][1]
            fx, fy = math.sin(a), -math.cos(a)
            return dx_ + fx * off + fy * side, dy_ + fy * off - fx * side, math.degrees(math.atan2(-fy, -fx))
    return None
for name, kind, off, side, h in [('Hôpital du Levant', 'vendingmachine01', 1.2, 3.2, 1.9), ('Gare routière', 'vendingmachine01', 1.2, 3.4, 1.9),
                                 ('Gendarmerie', 'gdfrsign', 3.0, 3.2, 2.2), ('Commissariat', 'gdfrsign', 3.0, 3.2, 2.2)]:
    f = _front(name, off, side)
    if f and _add(kind, f[0], f[1], f[2], h, .7): added[kind] += 1
if 'PY1' in globals():  # quai de la voie ferrée (désactivée dans le plan compact)
    for gx in (-10, 60):
        if _add('vendingmachine01', gx, PY1 - .9, 180, 1.9, .7): added['distributeurs gare'] += 1

# --- Enrichissement (v43) : nouveaux modèles du catalogue, posés au sol par EstuaireCloudProp ---
def _flat(kind, x, y, yaw, h):
    # décor plat non solide (feuilles, détritus) : pas de collision, pas de réservation de place
    dress(kind, x, y, H(x, y) + .17, yaw, 1.0, False, h, street=True)

# Feuilles mortes au pied des arbres des parcs et des places.
_TREES = ('tree_oak_big_a', 'tree_oak_big_b', 'oak_tree_3', 'tree_oak_medium_a', 'tree_oak_small_a')
for d in [d for d in dressing if d['kind'] in _TREES and abs(d['x']) < 650 and abs(d['y']) < 560]:
    if _krng.random() > .45: continue
    a = _krng.uniform(0, 6.283); r = _krng.uniform(1.2, 2.8)
    x, y = d['x'] + math.cos(a) * r, d['y'] + math.sin(a) * r
    if _roads.distance(_KP(x, y)) < 1.0 or _blds.distance(_KP(x, y)) < .5: continue
    _flat(_krng.choice(['leaves_pile_a4', 'leaves_strt_a1', 'leaves_strt_a2', 'leaves_strt_a3']), x, y, _krng.uniform(0, 360), .3)
    added['feuilles'] += 1

# Corbeilles de parc et bornes lumineuses le long des allées des parcs et des places.
for s_ in plan['surfaces'].values():
    for t in s_.get('park', []):
        if _krng.random() > .035: continue
        x, y = sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3
        dist, q, (ux, uy) = _edge(x, y)
        if not 2.0 < dist < 12: continue
        if _add('park_bin', x, y, math.degrees(math.atan2(-uy, -ux)), 1.0, .45): added['corbeilles parc'] += 1
    for t in s_.get('plaza', []) + s_.get('promenade', []):
        if _krng.random() > .05: continue
        x, y = sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3
        dist, q, (ux, uy) = _edge(x, y)
        if not .8 < dist < 6: continue
        if _add('lit_bollard_base', q.x + ux * .9, q.y + uy * .9, 0, .9, .3): added['bornes lumineuses'] += 1
    # Horodateurs à l'entrée des parkings.
    for t in s_.get('parking', []):
        if _krng.random() > .02: continue
        x, y = sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3
        dist, q, (ux, uy) = _edge(x, y)
        if dist > 6: continue
        if _add('ticket_machine', x, y, math.degrees(math.atan2(-uy, -ux)), 1.6, .4): added['horodateurs'] += 1

# Distributeurs de billets devant la banque et quelques commerces.
for e in entries:
    n = e['name']
    if not ('Banque' in n or (_krng.random() < .04 and e.get('width', 0) < 2.5)): continue
    f = _front(n, .45, 2.2 if 'Banque' in n else -2.0)
    if f and _add('atm', f[0], f[1], f[2], 1.8, .5): added['distributeurs billets'] += 1

# Palettes et sacs-poubelle à côté des conteneurs, côté cour.
for d in [d for d in dressing if d['kind'] in ('metal_wheely_bin', 'wheely_bin_vista', 'metalwheelybin02')]:
    if _krng.random() > .5: continue
    a = math.radians(d['yaw']); x, y = d['x'] + math.cos(a) * 1.3, d['y'] + math.sin(a) * 1.3
    if _krng.random() < .5:
        if _add('pallet', x, y, d['yaw'] + _krng.uniform(-10, 10), .15, .6): added['palettes'] += 1
    else:
        _flat(_krng.choice(['binbag_pile_a2', 'binbag_a3', 'trash_pile_c_01', 'trash_pile_c_03']), x, y, _krng.uniform(0, 360), .5)
        added['sacs'] += 1

# Lierre sur une partie des façades d'habitation (angle avant).
for e in entries:
    if _krng.random() > .14: continue
    a = e['angle']; k = _krng.choice((-1, 1))
    u, v = k * (e['w'] / 2 - .5), -e['d'] / 2 - .08
    x = e['x'] + math.cos(a) * u - math.sin(a) * v; y = e['y'] + math.sin(a) * u + math.cos(a) * v
    if _roads.distance(_KP(x, y)) < .8: continue
    _flat(_krng.choice(['ivy_fresh_05a', 'ivy_fresh_07a', 'ivy_fresh_010a', 'ivy_fresh_012a']), x, y, math.degrees(a) + 180, 0)
    added['lierre'] += 1
print('TIDY', _before, '->', len(dressing), 'retirés', dict(_drop), 'ajoutés', dict(added), flush=True)

# Véhicules jouables supplémentaires garés contre la bordure près de chaque point d'arrivée,
# pour atteindre au moins un véhicule par joueur (64) et en avoir partout.
from shapely.geometry import Polygon as _KPoly, LineString as _KL
from shapely.ops import unary_union as _KU
from shapely.affinity import rotate as _krot
_kroad = _KU([_KPoly(t).buffer(.02) for s_ in plan['surfaces'].values() for t in s_.get('road', []) if _KPoly(t).area > 1e-6]).buffer(-.15)
_klines = [(r, _KL(r['points'])) for r in plan['routes'] if len(r['points']) > 1]
_kavoid = _KU([ln.buffer(r['width'] / 2 + 9) for r, ln in _klines if r['kind'] in ('pont', 'tram')])
_hubdoors = {e['name']: (e['door'][0], e['door'][1]) for e in entries if e['name'] in ('Mairie', 'Gare routière', 'Hôpital du Levant', 'Gendarmerie')}
_vrng = random.Random(64)
for hub, (hx, hy) in _hubdoors.items():
    have = sum(1 for d in dressing if d['kind'] in ('vista_car', 'vista_pickup') and math.hypot(d['x'] - hx, d['y'] - hy) < 150)
    want = max(0, 16 - have); cands = []
    for r, ln in _klines:
        if r['kind'] in ('pont', 'tram', 'périphérique') or ln.distance(_KP(hx, hy)) > 150: continue
        others = _KU([l2.buffer(r2['width'] / 2 + 8) for r2, l2 in _klines if r2 is not r])
        off = r['width'] / 2 - 1.25; dd = 8.0
        while dd < ln.length - 8:
            p0 = ln.interpolate(dd); p1 = ln.interpolate(min(dd + .5, ln.length))
            tx, ty = p1.x - p0.x, p1.y - p0.y; tl = math.hypot(tx, ty) or 1; tx, ty = tx / tl, ty / tl
            for side in (-1, 1):
                cx, cy = p0.x - ty * off * side, p0.y + tx * off * side
                if math.hypot(cx - hx, cy - hy) > 150: continue
                yaw = math.degrees(math.atan2(ty, tx)) + (0 if side > 0 else 180)
                foot = _krot(_KPoly([(-2.4, -1.0), (2.4, -1.0), (2.4, 1.0), (-2.4, 1.0)]), yaw, origin=(0, 0))
                foot = _KPoly([(cx + x, cy + y) for x, y in foot.exterior.coords])
                if _kroad.contains(foot) and not others.intersects(foot) and not _kavoid.intersects(foot):
                    cands.append((math.hypot(cx - hx, cy - hy), cx, cy, yaw))
            dd += 9.0
    cands.sort()
    for _, cx, cy, yaw in cands:
        if want <= 0: break
        kind = 'vista_pickup' if _vrng.random() < .3 else 'vista_car'
        if _free(cx, cy, 2.6):
            dress(kind, cx, cy, H(cx, cy) + .05, yaw, 1.0, True, 1.85 if kind == 'vista_pickup' else 1.5, long=True, street=True)
            _grid.setdefault((int(cx // 4), int(cy // 4)), []).append((cx, cy, 2.6)); want -= 1; added['vehicules ' + hub] += 1
print('TIDY VEHICULES', {k: v for k, v in added.items() if k.startswith('vehicules')}, flush=True)
(OUT / 'landmark_lights.json').write_text(json.dumps(landmark_lights_world()))
print('LANDMARK LIGHTS', len(lm_lights), flush=True)
