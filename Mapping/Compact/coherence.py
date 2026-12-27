"""Cohérence urbaine, appliquée au plan avant toute géométrie (exécuté par build.py juste après sa lecture).

1. aucun bâtiment sur une chaussée, un trottoir ou l'eau : il recule (ou se resserre) du strict nécessaire ;
2. en ville, le sol est pavé de la bordure à la façade (plus de bande de gazon au pied des immeubles) ;
3. chaque porte est reliée au trottoir par une allée.
Les surfaces ajoutées rejoignent plan['surfaces'][...]['walk'] : rendu, collision, bordures, mobilier et
validateur les voient donc toutes comme du trottoir.
"""
import shapely as _cs
from shapely.geometry import Polygon as _CP, Point as _CPt
from shapely.ops import unary_union as _CU
from shapely.strtree import STRtree as _CT
from shapely.prepared import prep as _Cprep


def _csurf(*keys):
    return _CU([_CP(t).buffer(.02) for s_ in plan['surfaces'].values() for k in keys for t in s_.get(k, [])
                if len(t) >= 3 and _CP(t).area > 1e-6])


def _crect(cx, cy, a, u0, u1, v0, v1):
    c, s = math.cos(a), math.sin(a)
    return _CP([(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])


def _cfoot(b, m=0.0):
    return _crect(*b['center'], b['angle'], -b['w'] / 2 - m, b['w'] / 2 + m, -b['d'] / 2 - m, b['d'] / 2 + m)


def _cparts(g):
    return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > .05]


# 0) boulevard planté : terre-plein central en stabilisé, interrompu aux carrefours
from shapely.geometry import LineString as _CL0
_rt = {q['name']: _CL0([p[:2] for p in q['points']]) for q in plan['routes']}; mails = []
for q in plan['routes']:
    if q['width'] < 20: continue
    g = _rt[q['name']].buffer(3.0, cap_style='flat')
    for o in plan['routes']:
        if o['name'] != q['name']: g = g.difference(_rt[o['name']].buffer(o['width'] / 2 + 7.5))
    for v in plan.get('venelles', []): g = g.difference(_CU([_CPt(v['points'][0]), _CPt(v['points'][-1])]).buffer(11))
    mails += [m.buffer(-.8).buffer(.8) for m in _cparts(g) if m.area > 90]
_mail = _CU(mails) if mails else _CP()
def _cput0(g, kind):
    for q0 in _cparts(g):
        for q in _cs.constrained_delaunay_triangles(_cs.segmentize(q0, 2.0)).geoms:
            if q.area < 1e-4: continue
            t = [list(p) for p in list(q.exterior.coords)[:3]]; t = t if _CP(t).exterior.is_ccw else t[::-1]
            plan['surfaces'].setdefault(f'R{int((q.centroid.x + 1500) // 500)}{int((q.centroid.y + 1250) // 500)}', {}).setdefault(kind, []).append(t)
for s_ in plan['surfaces'].values():
    out = []
    for t in s_.get('road', []):
        P = _CP(t)
        if P.area < 1e-6 or not P.intersects(_mail): out.append(t); continue
        for g in _cparts(P.difference(_mail)): out += [list(z.exterior.coords)[:3] for z in _cs.constrained_delaunay_triangles(g).geoms if z.area > 1e-4]
    if 'road' in s_: s_['road'] = out
_cput0(_mail, 'venelle')
plan['markings'] = [m for m in plan['markings'] if not _mail.buffer(1.5).contains(_CPt(m[0], m[1]))]
_c_road = _csurf('road', 'bridge', 'parking'); _c_water = _csurf('water')
_c_walk = _csurf('walk', 'plaza', 'promenade','venelle'); _c_block = _CU([_c_road, _c_water, _c_walk]).buffer(0)
_bl = plan['buildings']; coh = Counter(); _drop = []

# 1) emprises
for i, b in enumerate(_bl):
    if _cfoot(b).intersection(_c_block).area < .3: continue
    big = b['w'] > 45           # la gare : trop longue pour reculer devant le trottoir, c'est lui qui s'arrête à sa façade
    block = _CU([_c_road, _c_water]).buffer(0) if big else _c_block
    if big: coh['trottoir arrêté à la façade'] += 1
    if _cfoot(b, .05).intersection(block).area < .02: continue
    others = _CU([_cfoot(o) for j, o in enumerate(_bl) if j != i and math.dist(o['center'], b['center']) < 60])
    c, s = math.cos(b['angle']), math.sin(b['angle']); best = None
    for sw in ((1, .98, .96, .94, .9) if big else (1, .9, .8, .7, .6, .5)):
        for sd in (1, .9, .8, .7):
            for dv in [k * .4 for k in range(0, 16)]:
                for du in (0, .6, -.6, 1.2, -1.2, 2, -2, 3, -3, 4, -4, 5.5, -5.5):
                    n = dict(b, w=b['w'] * sw, d=b['d'] * sd, center=[b['center'][0] + c * du - s * dv, b['center'][1] + s * du + c * dv])
                    cost = dv + abs(du) + (1 - sw) * 12 + (1 - sd) * 12
                    if best and cost >= best[0]: continue
                    f = _cfoot(n, .05)
                    if f.intersection(block).area < .02 and f.intersection(others).area < .02: best = (cost, n)
    if best is None: _drop.append(b); coh['parcelle rendue au trottoir'] += 1; continue   # aucune place : le bâtiment gênait la voie
    b.update({k: best[1][k] for k in ('w', 'd', 'center')}); coh['bâtiment reculé'] += 1

_bl[:] = [b for b in _bl if b not in _drop]
_feet = [_cfoot(b) for b in _bl]; _ftree = _CT(_feet); _allf = _CU(_feet)
for s_ in plan['surfaces'].values():          # surfaces découpées au nu des façades
    for k in ('walk', 'plaza', 'promenade','venelle'):
        out = []
        for t in s_.get(k, []):
            P = _CP(t); hit = [_feet[i] for i in _ftree.query(P, predicate='intersects') if _feet[i].intersection(P).area > .001] if P.area > 1e-6 else []
            if not hit: out.append(t); continue
            for g in _cparts(P.difference(_CU(hit))):
                out += [list(q.exterior.coords)[:3] for q in _cs.constrained_delaunay_triangles(g).geoms if q.area > 1e-4]
        if k in s_: s_[k] = out
_c_walk = _csurf('walk', 'plaza', 'promenade','venelle'); _c_block = _CU([_c_road, _c_water, _c_walk]).buffer(0)

# 2) et 3) devantures pavées et allées de porte
URBAN = {'Centre-ville', 'Quartier de la Gare', 'Faubourgs'}
_target = _CU([_c_walk, _c_road]); _strips = []; _paths = []
for b in _bl:
    c, s = math.cos(b['angle']), math.sin(b['angle']); x, y = b['center']; w, d = b['w'], b['d']
    fx, fy = x + s * d / 2, y - c * d / 2
    gap = 0
    while gap < 14 and not _target.contains(_CPt(fx + s * (gap + .05), fy - c * (gap + .05))): gap += .25
    if gap >= 14: coh['porte sans rue'] += 1; continue
    if gap <= 0: continue
    if (b['use'] != 'house' or b.get('venelle')) and gap <= 6.5 and (b.get('venelle') or b['district'] in URBAN or b['use'] in ('commerce', 'cafe', 'market', 'church', 'bakery', 'pharmacy')):
        _strips.append(_crect(x, y, b['angle'], -w / 2 - .7, w / 2 + .7, -d / 2 - gap - 1.2, -d / 2 + .1)); coh['devanture pavée'] += 1
    else:
        pw = 1.6 if b['use'] == 'house' else 3.0
        _paths.append(_crect(x, y, b['angle'], -pw / 2, pw / 2, -d / 2 - gap - .6, -d / 2 + .1)); coh['allée de porte'] += 1
_new = _CU(_strips).buffer(1.2, join_style='mitre').buffer(-1.2, join_style='mitre') if _strips else _CP()
# 4) places jointes au trottoir, et accès voiture de chaque parking jusqu'à la rue
_plaza = _csurf('plaza'); _hard = _CU([_c_walk, _c_road]).buffer(.02)
_joint = _hard.buffer(3.2, join_style='mitre').buffer(-3.2, join_style='mitre').intersection(_plaza.buffer(6))
def _cput(g, kind):
    n = 0
    for q0 in _cparts(g):
        for q in _cs.constrained_delaunay_triangles(_cs.segmentize(q0, 2.0)).geoms:
            if q.area < 1e-4: continue
            t = [list(p) for p in list(q.exterior.coords)[:3]]
            if not _CP(t).exterior.is_ccw: t = t[::-1]
            plan['surfaces'].setdefault(_ctile(q.centroid.x, q.centroid.y), {}).setdefault(kind, []).append(t); n += 1
    return n
def _ctile(x, y): return f'R{int((x + 1500) // 500)}{int((y + 1250) // 500)}'
from shapely.geometry import LineString as _CL
_drive_only = _csurf('road', 'bridge'); _lanes = []
for pk in _cparts(_csurf('parking')):
    if pk.distance(_drive_only) < .3: continue
    best = None; ring = pk.exterior
    for k in range(int(ring.length / 1.5)):
        a = ring.interpolate(k * 1.5)
        for ang in range(0, 360, 5):
            dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang)); L = 1.0
            if pk.contains(_CPt(a.x + dx * .8, a.y + dy * .8)): continue
            while L < 60 and not _drive_only.contains(_CPt(a.x + dx * L, a.y + dy * L)): L += 1.0
            if L >= 60 or best and L >= best[0]: continue
            ln = _CL([(a.x - dx * 4, a.y - dy * 4), (a.x + dx * (L + .8), a.y + dy * (L + .8))]).buffer(2.75, cap_style='flat')
            if ln.intersects(_allf.buffer(.6)) or ln.intersects(_c_water) or ln.intersects(_plaza): continue
            best = (L, ln)
    if best: _lanes.append(best[1]); coh['accès parking'] += 1
    else: coh['PARKING SANS ACCES'] += 1
_lane = _CU(_lanes) if _lanes else _CP()
if _lanes:      # bateau : le trottoir s'interrompt au droit de l'entrée
    for s_ in plan['surfaces'].values():
        out = []
        for t in s_.get('walk', []):
            P = _CP(t)
            if P.area < 1e-6 or not P.intersects(_lane): out.append(t); continue
            for g in _cparts(P.difference(_lane)): out += [list(q.exterior.coords)[:3] for q in _cs.constrained_delaunay_triangles(g).geoms if q.area > 1e-4]
        if 'walk' in s_: s_['walk'] = out
    _cput(_lane.difference(_c_road), 'parking')
    _c_road = _csurf('road', 'bridge', 'parking'); _c_block = _CU([_c_block, _lane]).buffer(0)
_new = _CU([_new, _joint, *_paths]).difference(_CU([_allf, _c_block])).buffer(-.04, join_style='mitre').buffer(.045, join_style='mitre')
_new = _CU([g for g in _cparts(_new.difference(_allf)) if g.distance(_target) < .1 and g.area > .4])
# portes encore isolées : allée vers le point pavé le plus proche qui ne traverse aucun bâtiment
_pave = _CU([_target, _new]).buffer(0); _plus = []
for b in _bl:
    c, s = math.cos(b['angle']), math.sin(b['angle']); x, y = b['center']; dx0, dy0 = x + s * (b['d'] / 2 + .8), y - c * (b['d'] / 2 + .8); p = _CPt(dx0, dy0)
    if _pave.distance(p) < 1.0: continue
    best = None
    for k in range(72):
        a = k * math.pi / 36; L = 1.0
        while L < 30 and not _pave.contains(_CPt(dx0 + math.cos(a) * L, dy0 + math.sin(a) * L)): L += .5
        if L >= 30 or best and L >= best[0]: continue
        g = _CU([_CL([(x + s * b['d'] / 2, y - c * b['d'] / 2), (dx0, dy0)]).buffer(.7), _CL([(dx0, dy0), (dx0 + math.cos(a) * L, dy0 + math.sin(a) * L)]).buffer(.7)])
        if g.difference(_cfoot(b, .02)).intersection(_allf).area < .05 and g.intersection(_c_water).area < .01: best = (L, g)
    if best: _plus.append(best[1]); coh['allée rattrapée'] += 1
    else: coh['PORTE ISOLEE ' + b['name']] += 1
if _plus: _new = _CU([_new, *_plus]).difference(_CU([_allf, _c_block])).buffer(0)
_new = _new.buffer(.08, join_style='mitre').difference(_CU([_allf, _c_road, _c_water])).buffer(0)   # recouvre les joints : aucune fente entre dalles
_cput(_new, 'walk')
_vn = _csurf('venelle').difference(_mail.buffer(.1)); _coin = _vn.buffer(3.4, join_style='mitre').buffer(-.25).difference(_CU([_allf, _c_block, _new, _csurf('walk', 'plaza', 'promenade', 'venelle', 'parking', 'road')]).buffer(.0))
_coin = _CU([g for g in _cparts(_coin.buffer(-.15).buffer(.17, join_style='mitre')) if g.area > .3 and g.distance(_vn) < .6]).difference(_CU([_allf, _c_road, _c_water])); _cput(_coin, 'venelle'); coh['recoins pavés m2'] = round(_coin.area)

# 5) sols assez fins pour suivre le relief : sinon l'herbe coupe droit et laisse les chaussées en surplomb
def _fine(t, lim):
    st, out = [t], []
    while st:
        a, b, c = st.pop(); m = [math.dist(p, q) > lim for p, q in ((a, b), (b, c), (c, a))]
        mid = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a); n = sum(m)
        if n == 0: out.append([a, b, c])
        elif n == 3: st += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
        elif n == 1: st += [(a, ab, c), (ab, b, c)] if m[0] else [(b, bc, a), (bc, c, a)] if m[1] else [(c, ca, b), (ca, a, b)]
        else:
            if not m[0]: st += [(c, ca, bc), (a, b, bc), (a, bc, ca)]
            elif not m[1]: st += [(a, ab, ca), (b, c, ca), (b, ca, ab)]
            else: st += [(b, bc, ab), (c, a, ab), (c, ab, bc)]
    return out
# toutes les faces vers le haut : s&box n'affiche ni ne heurte l'envers d'un triangle
_ret = 0
for s_ in plan['surfaces'].values():
    for k in s_:
        for i, t in enumerate(s_[k]):
            if (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[2][0] - t[0][0]) * (t[1][1] - t[0][1]) < 0: s_[k][i] = [t[0], t[2], t[1]]; _ret += 1
coh['triangles de sol retournés'] = _ret
_n0 = _n1 = 0; sols_fins = {}      # utilisé pour les maillages ; plan['surfaces'] garde ses triangles d'origine
for nm_, s_ in plan['surfaces'].items():
    sols_fins[nm_] = {}
    for k in s_:
        o = [q for t in s_[k] for q in _fine([tuple(p[:2]) for p in t], 9.0)] if k in ('land', 'park', 'parking') else s_[k]
        _n0 += len(s_[k]); _n1 += len(o); sols_fins[nm_][k] = o
coh['terre-plein m2'] = round(_mail.area)
print('COHERENCE', dict(coh), 'pavage ajouté m2', round(_new.area), 'triangles de sol', _n0, '->', _n1, flush=True)
