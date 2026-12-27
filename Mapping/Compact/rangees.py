"""v61 : les maisons sont posées en vraies rangées (exécuté par build.py, avant coherence.py).

Avant, chaque maison était posée seule le long de sa rue : retraits au hasard, fentes de 1 à 5 m entre voisines, coins de rue vides.
Ici, sur les rues du centre, du quartier de la gare, du bourg et des venelles :
1. une seule ligne de façade par rue : toutes les portes donnent sur la rue, à la même distance du trottoir ;
2. les maisons se touchent ; la rangée commence et finit au coin de la rue ;
3. deux voisines n'ont jamais plus d'un étage d'écart ;
4. 1,6 m au moins derrière chaque maison : aucune façade arrière collée à un pignon ;
5. les vides restants (moins de 7 m) sont fermés par un mur de jardin, les fentes d'angle par un raccord de maçonnerie.
Les bâtiments publics, les villas des quais et les grands immeubles du boulevard Nord ne bougent pas.
"""
import shapely as _shrg
from shapely.geometry import Polygon as _RP, LineString as _RL, Point as _RPt
from shapely.ops import unary_union as _RU
_rg = random.Random(6161); _nbs = plan['manifest']['landmark_count']
RANGEES = {'Boulevard des Remparts': 'boulevard', 'Quai Nord': 'boulevard', 'Rue de Paris': 'rue', 'Rue du Pont': 'rue', 'Grande-Rue': 'rue', 'Rue des Halles': 'rue', 'Rue des Tanneurs': 'rue', 'Rue Saint-Michel': 'rue', 'Rue du Château': 'rue', 'Rue des Cordiers': 'rue', 'Rue Mercière': 'rue',
           'Rue de l’Horloge': 'rue', 'Rue du Marché-au-Blé': 'rue', 'Ruelle des Tisserands': 'rue', 'Rue de la Gare': 'gare', 'Rue du Canal': 'gare', 'Avenue de la Prairie': 'gare', 'Avenue Jean-Jaurès': 'faubourg', 'Rue Victor-Hugo': 'faubourg', 'Rue des Lilas': 'faubourg', 'Quai du Canal': 'faubourg',
           'Grand-Rue': 'bourg', 'Rue de l’Église': 'bourg', 'Rue du Lavoir': 'bourg', 'Ruelle du Four': 'bourg', 'Ruelle des Pêcheurs': 'bourg'}
#          largeur     profondeur    étages de base, mini, maxi   part de commerces
GABARIT = {'boulevard': ((8, 12.5), (11, 13.5), 4, 3, 5, .45), 'rue': ((7, 11), (10, 13), 3, 3, 5, .35), 'gare': ((9, 13), (10.5, 13), 3, 2, 4, .25), 'faubourg': ((8, 12), (9.5, 12), 2, 2, 3, .08), 'bourg': ((7, 11), (9, 11.5), 2, 2, 3, .22), 'venelle_n': ((5.8, 8.4), (7.6, 9.4), 3, 2, 4, .12), 'venelle_s': ((5.8, 8.6), (7.4, 9.2), 2, 1, 3, .07)}
_STYLES = ['cream', 'stone', 'brick', 'plaster', 'ochre', 'rose', 'sage', 'bluegrey', 'whitewash', 'sun_yellow', 'brick_dark']
def _rsurf(*keys): return _RU([_RP(t).buffer(.01) for s_ in plan['surfaces'].values() for k in keys for t in s_.get(k, []) if len(t) >= 3 and _RP(t).area > 1e-6]).buffer(0)
def _rrect(x, y, a, u0, u1, v0, v1):
    c, s = math.cos(a), math.sin(a); return _RP([(x + c * u - s * v, y + s * u + c * v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
def _rfoot(b, m=0): return _rrect(*b['center'], b['angle'], -b['w'] / 2 - m, b['w'] / 2 + m, -b['d'] / 2 - m, b['d'] / 2 + m)
_venom = {v['name'] for v in plan['venelles']}
_garde = [b for i, b in enumerate(plan['buildings']) if i < _nbs or not (b['road'] in RANGEES or b['road'] in _venom)]
# Immeubles isolés du boulevard Nord : même retrait pour tous ceux d'un même côté de la rue
_libres_ = {}
for b in _garde[_nbs:]:
    if b['road'] == 'Boulevard Nord' and b.get('type') is None:
        r = next(q for q in plan['routes'] if q['name'] == b['road']); L = _RL(r['points']); c, s = math.cos(b['angle']), math.sin(b['angle']); f = _RPt(b['center'][0] + s * b['d'] / 2, b['center'][1] - c * b['d'] / 2); t = L.project(f); u, v = L.interpolate(max(0, t - .5)), L.interpolate(min(L.length, t + .5))
        _libres_.setdefault((b['road'], (v.x - u.x) * (f.y - u.y) - (v.y - u.y) * (f.x - u.x) > 0), []).append((L.distance(f), b))
for q in _libres_.values():
    m = sorted(e for e, _ in q)[len(q) // 2]
    for e, b in q: c, s = math.cos(b['angle']), math.sin(b['angle']); b['center'] = [round(b['center'][0] - s * (m - e), 3), round(b['center'][1] + c * (m - e), 3)]
_avant = len(plan['buildings']); _voie = _rsurf('road', 'bridge', 'parking', 'water', 'walk', 'plaza', 'promenade', 'venelle')
_sol_ = _rsurf('land', 'park', 'yard'); _ligne = _RL(plan['railway']['line']).buffer(9) if plan.get('railway') else _RP()
_interdit = _RU([_voie, _ligne] + [_rfoot(b, 2.2) for i, b in enumerate(_garde)]).buffer(0); _shrg.prepare(_interdit); _shrg.prepare(_sol_)
_poses = []; _pf = []; _arr = []                              # bâtiments, emprises, emprises + 1,6 m derrière
def _essai(F, t, w, d, side, rang, prec):
    """Maison dont la façade va de F(t) à F(t+w) ; None si elle gêne."""
    if t + w > F.length: return None
    p, q = F.interpolate(t), F.interpolate(t + w); a = math.atan2(q.y - p.y, q.x - p.x); L = math.dist((p.x, p.y), (q.x, q.y)); rot = a if side > 0 else a + math.pi; nx, ny = -math.sin(a) * side, math.cos(a) * side
    cx, cy = (p.x + q.x) / 2 + nx * d / 2, (p.y + q.y) / 2 + ny * d / 2; f = _rrect(cx, cy, rot, -L / 2, L / 2, -d / 2, d / 2)
    if _interdit.intersects(f) or not _sol_.contains(f.buffer(-.2)): return None
    if prec is not None and f.intersection(_pf[prec]).area > .03: return None
    e = _rrect(cx, cy, rot, -L / 2 + .3, L / 2 - .3, -d / 2, d / 2 + 2.4)
    for k in range(len(_poses)):
        if k == prec or math.dist(_poses[k]['center'], (cx, cy)) > 32: continue
        if f.intersects(_pf[k]): return None
        if _poses[k]['_rang'] != rang and (f.intersects(_arr[k]) or e.intersects(_pf[k])): return None
    return {'center': [round(cx, 3), round(cy, 3)], 'w': round(L, 3), 'd': round(d, 2), 'angle': round(rot, 6)}, f, t + w
def _rangee(road, pts, larg, retrait, side, dist, kind):
    F = _RL(pts).offset_curve((larg / 2 + retrait) * side, join_style='round')
    if F.geom_type != 'LineString': F = max(F.geoms, key=lambda g: g.length) if len(getattr(F, 'geoms', ())) else _RL()
    if F.length < 6: return
    (w0, w1), (d0, d1), nb, n0, n1, com = GABARIT[kind]; rang = (road, side); t = 0; fin = None; prec = None; n = nb; ven = kind.startswith('venelle')
    while t < F.length - 5:
        w = _rg.uniform(w0, w1); d = _rg.uniform(d0, d1); ok = None
        for ww in (w, (w + w0) / 2, w0, w0 * .86):
            for dd in (d, d0, d0 * .85, max(6.4, d0 * .72)):
                for dt in ((0, .12, .25, .4, .6, .85) if prec is not None else (0,)):
                    ok = _essai(F, t + dt, ww, dd, side, rang, prec)
                    if ok: break
                if ok: break
            if ok: break
        if not ok: t += .25; prec = None if fin is not None and t - fin > 1.1 else prec; continue
        if fin is not None and 1.0 < t - fin < 4.5:            # petit vide : la maison s'élargit jusqu'à sa voisine
            for k in (0, .15, .35, .6):
                z = _essai(F, fin + k, ok[2] - fin - k, ok[0]['d'], side, rang, len(_poses) - 1)
                if z and z[0]['w'] < 14.5: ok = z; break
        r, f, t = ok; n = max(n0, min(n1, n + _rg.choice((-1, 0, 0, 1, 1) if n < nb else (-1, -1, 0, 0, 1) if n > nb else (-1, 0, 0, 1))))
        if r['w'] < 6 : n = min(n, 4)
        use = 'commerce' if _rg.random() < com * .7 else 'cafe' if _rg.random() < com * .4 else 'office' if kind in ('boulevard', 'rue') and _rg.random() < .06 else 'house' if n == 1 or (dist == 'Vieux-Bourg' and _rg.random() < .3) else 'housing'
        if n == 1 and use != 'house': use = 'house'
        b = {'name': f'{dist} R{len(_poses) + 1:03d}', 'use': use, 'district': dist, **r, 'floors': n, 'road': road, 'style': _rg.choice(_STYLES), '_rang': rang}
        if kind in ('bourg', 'venelle_n', 'venelle_s'): b['type'] = 'bourg'
        if ven: b['venelle'] = True
        c, s = math.cos(b['angle']), math.sin(b['angle']); b['lot'] = [[round(r['center'][0] + u * c - v * s, 2), round(r['center'][1] + u * s + v * c, 2)] for u, v in ((-r['w'] / 2, -r['d'] / 2), (r['w'] / 2, -r['d'] / 2), (r['w'] / 2, r['d'] / 2 + 6), (-r['w'] / 2, r['d'] / 2 + 6))]
        _poses.append(b); _pf.append(f); _arr.append(_rrect(*b['center'], b['angle'], -b['w'] / 2, b['w'] / 2, -b['d'] / 2, b['d'] / 2 + 1.6)); prec = len(_poses) - 1; fin = t
_R = {r['name']: r for r in plan['routes']}
for _nom, _k in RANGEES.items():
    for _s in (1, -1): _rangee(_nom, _R[_nom]['points'], _R[_nom]['width'], 4.3, _s, _R[_nom]['district'], _k)
for _v in sorted(plan['venelles'], key=lambda v: -v['width']):
    for _s in (1, -1): _rangee(_v['name'], _v['points'], _v['width'], .45, _s, _v['district'], 'venelle_s' if _v['district'] == 'Vieux-Bourg' else 'venelle_n')
# une maison sans voisine à moins de 9 m n'a pas de sens en ville : elle disparaît
_seules = [k for k, f in enumerate(_pf) if not any(j != k and f.distance(g) < 9 for j, g in enumerate(_pf)) and not any(f.distance(_rfoot(b)) < 9 for b in _garde)]
_poses = [b for k, b in enumerate(_poses) if k not in _seules]; plan['buildings'][:] = _garde + _poses

# Raccords entre voisines : [index a, index b, x, y, angle, largeur, profondeur, genre]
def raccords():
    B = plan['buildings']; T = _shrg.STRtree([_rfoot(b) for b in B]); out = []; vus = set(); rue = _RU([_rsurf('road', 'bridge', 'parking', 'venelle', 'water', 'plaza')]); _shrg.prepare(rue)
    for i, b in enumerate(B):
        if '_rang' not in b: continue
        c, s = math.cos(b['angle']), math.sin(b['angle'])
        for e in (1, -1):
            P = lambda u, v: (b['center'][0] + c * u - s * v, b['center'][1] + s * u + c * v)
            ray = _RL([P(e * (b['w'] / 2 + .01), -b['d'] / 2 + .3), P(e * (b['w'] / 2 + 7), -b['d'] / 2 + .3)]); H_ = [(ray.intersection(T.geometries[j]).distance(_RPt(ray.coords[0])), int(j)) for j in T.query(ray, predicate='intersects') if j != i]
            if not H_: continue
            g, j = min(H_)
            if g < .03 or (min(i, j), max(i, j)) in vus or rue.intersects(_RL([ray.coords[0], P(e * (b['w'] / 2 + g), -b['d'] / 2 + .3)])): continue
            vus.add((min(i, j), max(i, j))); plein = g <= 1.1 and B[j].get('_rang') == b['_rang']; dp = min(b['d'], B[j]['d']) - .5 if plein else .30
            m = P(e * (b['w'] / 2 + g / 2), -b['d'] / 2 + (.08 + dp / 2 if plein else .30)); out.append([i, j, m[0], m[1], b['angle'], g, dp, 'plein' if plein else 'mur'])
    return out
print('RANGEES', _avant, '->', len(plan['buildings']), 'dont en rangée', len(_poses), 'isolées retirées', len(_seules))
