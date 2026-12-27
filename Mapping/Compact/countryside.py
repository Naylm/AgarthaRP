# Campagne autour d'Estuaire et bords de carte naturels (exécuté par build.py avant les bâtiments).
# - un terrain extérieur raccordé sans marche au bord de la ville, qui monte doucement en collines boisées ;
# - le fleuve et son affluent continuent jusqu'à l'horizon dans leur vallée ;
# - champs en lanières (labours, terre, prairies), haies, bosquets, vergers ;
# - cinq fermes reliées à la ville par des routes de campagne, pour qu'il y ait de l'activité au loin ;
# - murs invisibles au bord du domaine, cachés derrière les collines et la forêt.
import math, random
from shapely.geometry import Polygon as _CP, Point as _CPt, LineString as _CL, box as _CB
from shapely.ops import unary_union as _CU, triangulate as _CT
from shapely.prepared import prep as _cprep

_cr = random.Random(2026)
material('furrows', (.40, .32, .24), .95, 0, 'soil'); material('farmsoil', (.45, .36, .27), .95, 0, 'soil')
material('forest_floor', (.30, .27, .18), .95, 0, 'soil'); material('gravel_road', (.55, .52, .47), .9, 0, 'paving')
material('straw', (.83, .70, .40), .9, 0)

XA, XB, YA, YB = -1800, 1800, -1700, 1750      # domaine du terrain extérieur (m)
WALL = 1700                                     # murs invisibles
_cland = _CU([_CP(t).buffer(.02) for s_ in plan['surfaces'].values() for ts in s_.values() for t in ts
             if len(t) >= 3 and _CP(t).area > 1e-6])
_landx = _CP(max(getattr(_cland, 'geoms', [_cland]), key=lambda g: g.area).exterior)
_lp = _cprep(_landx); _lb = _landx.exterior

def ctile(x, y): return f'C{int((x + 2000) // 800)}{int((y + 2000) // 800)}'

# Fleuve prolongé (mêmes fonctions de rive que plan_city.py, coordonnées réduites à 48 %) et affluent nord.
def _N(x): X = x / .48; return (65 + 77 * math.sin((X + 140) / 470) + 17 * math.sin(X / 190)) * .48
def _S(x): X = x / .48; return (-305 + 49 * math.sin((X - 90) / 430) + 18 * math.sin(X / 250)) * .48
_xs = list(range(XA - 60, XB + 61, 10))
_riv = _CP([(x, _N(x)) for x in _xs] + [(x, _S(x)) for x in _xs[::-1]])
_trib_pts = [(p[0] * .48, p[1] * .48) for p in [(405, 0), (390, 222), (465, 365), (560, 500), (610, 658), (735, 830), (815, 1120), (840, 1350), (900, 2200), (980, 3700)]]
_trib_pts[0] = (_trib_pts[0][0], _N(_trib_pts[0][0]) - 10)
_water_all = _CU([_riv, _CL(_trib_pts).buffer(12, 8)])
_cwater = _water_all.difference(_landx).intersection(_CB(XA, YA, XB, YB)).buffer(0)
_wp = _cprep(_cwater)

# Routes de campagne : départ sur une route de la ville, passage par une ferme, fuite vers l'horizon.
def _rN(x, off): return (x, _N(x) + off)
ROADS = [
    ('Route du Moulin', [(-335, -372), (-430, -420), (-560, -470), (-720, -560), (-900, -680), (-1060, -760), (-1300, -880), (-1560, -960), (-1800, -1010)]),
    ('Route des Vignes', [(330, -250), (390, -350), (430, -540), (540, -650), (660, -790), (820, -960), (1000, -1160), (1180, -1420), (1300, -1700)]),
    ('Route du Haut-Bois', [(258, 340), (250, 430), (205, 560), (225, 700), (270, 840), (330, 1000), (360, 1200), (380, 1450), (390, 1750)]),
    ('Chemin du Halage ouest', [(-475, 17)] + [_rN(x, 30) for x in (-560, -720, -840, -980, -1120, -1300, -1500, -1800)]),
    ('Chemin du Halage est', [(452, 66)] + [_rN(x, 28) for x in (540, 760, 900, 1060, 1240, 1450, 1800)]),
]
_croads = []
for nm, pts in ROADS:
    # lissage léger (Chaikin) pour des courbes de route de campagne
    p = pts
    for _ in range(2):
        q = [p[0]]
        for a, b in zip(p, p[1:]): q += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
        q.append(p[-1]); p = q
    _croads.append((nm, _CL(p)))
_croad_u = _CU([l for _, l in _croads])

FARMS = [('Ferme du Moulin', (-1010, -735), 'Route du Moulin'), ('Ferme des Vignes', (700, -830), 'Route des Vignes'),
         ('Ferme du Haut-Bois', (285, 900), 'Route du Haut-Bois'), ('Ferme de la Saulaie', (-1120, None), 'Chemin du Halage ouest'),
         ('Ferme des Aulnes', (1150, None), 'Chemin du Halage est')]
_farms = []
for nm, (fx, fy), rn in FARMS:
    line = next(l for n_, l in _croads if n_ == rn)
    if fy is None: fy = _N(fx) + 95
    p = _CPt(fx, fy); q = line.interpolate(line.project(p))
    dx, dy = fx - q.x, fy - q.y; L = math.hypot(dx, dy) or 1
    # la ferme se pose à 32 m de la route, façade tournée vers elle
    cx, cy = q.x + dx / L * 32, q.y + dy / L * 32
    _farms.append((nm, cx, cy, math.atan2(-dx, dy) + math.pi, (q.x, q.y)))

# Sites du catalogue : le Bistro (rue parisienne, metalheart.nvbistro) le long de la route du Moulin,
# et des hameaux de fermes « vista » (silhouettes très légères) loin sur les collines.
_sites = []   # (nom, x, y, rayon aplani, cap)
_rm = next(l for n_, l in _croads if n_ == 'Route du Moulin')
for _t in (.42, .36, .5, .3, .56):
    _q = _rm.interpolate(_t, normalized=True); _qn = _rm.interpolate(_t + .01, normalized=True)
    _ang = math.atan2(_qn.y - _q.y, _qn.x - _q.x)
    _bx, _by = _q.x - math.sin(_ang) * 95, _q.y + math.cos(_ang) * 95
    _bp = _CPt(_bx, _by)
    if _lb.distance(_bp) > 140 and _cwater.distance(_bp) > 140 and all(math.hypot(_bx - f[1], _by - f[2]) > 220 for f in _farms):
        _sites.append(('Bistro', _bx, _by, 120, math.degrees(_ang))); break
def _smooth(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)
def _base(x, y, d):
    hill = 5 * (1 - math.cos(math.pi * min(d, 420) / 420)) / 2 + (max(0, d - 520) / 650) ** 1.7 * 11
    n = (math.sin(x / 170) * math.cos(y / 210) * 3.2 + math.sin(x / 61 + y / 83) * .9) * min(1, d / 260)
    return hill + n
# Raccord avec le relief de la ville : le bord de la ville est à la hauteur de T_rel, qui s'estompe sur 350 m.
_base0 = _base
def _base(x, y, d):
    q = _lb.interpolate(_lb.project(_CPt(x, y)))
    return _base0(x, y, d) + T_rel(q.x, q.y) * (1 - _smooth(d / 350))
# Voie ferrée (plan compact) : profil en long lissé (rampes douces), remblais et déblais autour.
_rl = [tuple(q) for q in plan['railway']['line']]
_rail_l = _CL(_rl).intersection(_CB(-WALL + 8, YA, WALL - 8, YB)) if 'WALL' in globals() else _CL(_rl)
if _rail_l.geom_type != 'LineString': _rail_l = max(getattr(_rail_l, 'geoms', [_rail_l]), key=lambda g: g.length)
_rL = _rail_l.length; _rs = [i * 10.0 for i in range(int(_rL // 10) + 1)] + [_rL]
def _rz0(t):
    q = _rail_l.interpolate(t)
    if _lp.contains(q): return H(q.x, q.y) - .045, True
    return max(_base(q.x, q.y, _lb.distance(q)) - .045, .05), False
_rprof = [_rz0(t) for t in _rs]
# vallées (fleuve, canal, affluent) : la voie les franchit en viaduc au lieu de plonger
_rwat_all = _CU([_cwater, _TW])
_rval = [_rwat_all.distance(_rail_l.interpolate(t)) < 90 for t in _rs]
_rz = [z for z, _ in _rprof]
_ok = [i for i in range(len(_rs)) if not _rval[i]]
for i in range(len(_rs)):
    if _rval[i] and _ok:
        lo = max([k for k in _ok if k < i], default=None); hi = min([k for k in _ok if k > i], default=None)
        if lo is None: _rz[i] = _rz[hi]
        elif hi is None: _rz[i] = _rz[lo]
        else: _rz[i] = _rz[lo] + (_rz[hi] - _rz[lo]) * (i - lo) / (hi - lo)
_pin = [_rprof[i][1] and not _rval[i] for i in range(len(_rs))]
for _ in range(6):   # moyenne glissante sur ±120 m ; en ville la voie suit le sol (hors vallées)
    _rz = [(_rz[i] if _pin[i] else sum(_rz[max(0, i - 12):i + 13]) / len(_rz[max(0, i - 12):i + 13])) for i in range(len(_rz))]
def rail_z(t):
    t = max(0., min(_rL, t)); i = min(len(_rs) - 2, int(t // 10)); f = (t - _rs[i]) / max(1e-6, _rs[i + 1] - _rs[i])
    return _rz[i] + (_rz[i + 1] - _rz[i]) * f
_hcache = {}
def Hc(x, y):
    k = (round(x, 2), round(y, 2))
    if k in _hcache: return _hcache[k]
    p = _CPt(x, y)
    if _lp.contains(p): z = H(x, y) - .045
    else:
        d = _lb.distance(p); z = _base(x, y, d) - .045
        # vallée du fleuve : berges qui descendent jusqu'à l'eau, lit sous l'eau
        dw = 0 if _wp.contains(p) else _cwater.distance(p)
        if dw == 0: z = -1.03 - 2.12 * _smooth(_cwater.boundary.distance(p) / 14)   # lit continu, sans marche à la rive
        elif dw < 45: z = -1.03 + (max(z, .1) + 1.03) * _smooth(dw / 45)
        else: z = max(z, .05)
        # routes et cours de ferme aplanies
        dr = _croad_u.distance(p)
        if dr < 16:
            ln = min((l for _, l in _croads), key=lambda l: l.distance(p)); c = ln.interpolate(ln.project(p))
            dc = _lb.distance(c); zc = 0 if _lp.contains(c) else max(_base(c.x, c.y, dc) - .045, .05)
            z = zc + (z - zc) * _smooth((dr - 4.5) / 11)
        drl = _rail_l.distance(p)
        if drl < 26 and dw > 0:
            zr = rail_z(_rail_l.project(p))
            z = zr + (z - zr) * _smooth((drl - 6.5) / 19)
        for _, sx, sy, sr, _ in _sites:
            ds = math.hypot(x - sx, y - sy)
            if ds < sr:
                zs = max(_base(sx, sy, _lb.distance(_CPt(sx, sy))) - .045, .05)
                z = zs + (z - zs) * _smooth((ds - sr * .7) / (sr * .3))
        for _, fx, fy, _, _ in _farms:
            df = math.hypot(x - fx, y - fy)
            if df < 52:
                zf = max(_base(fx, fy, _lb.distance(_CPt(fx, fy))) - .045, .05)
                z = zf + (z - zf) * _smooth((df - 34) / 18)
    _hcache[k] = z; return z

# Parcelles agricoles en lanières orientées, chacune avec sa culture.
_PA = .32
def _parcel(x, y):
    u = x * math.cos(_PA) + y * math.sin(_PA); v = -x * math.sin(_PA) + y * math.cos(_PA)
    return int(math.floor(u / 140)), int(math.floor(v / 85))
def _ph(pu, pv): return ((pu * 73856093) ^ (pv * 19349663)) & 0xffff
CROPS = ['furrows', 'furrows', 'farmsoil', 'field', 'grass', 'field', 'furrows', 'grass']
def _ground(x, y):
    p = _CPt(x, y)
    if _wp.contains(p): return 'riverbed', 4
    d = _lb.distance(p)
    pass
    if d < 30 or _cwater.distance(p) < 30: return 'grass', 2.5
    if d > 760 + 90 * math.sin(x / 210 + y / 170): return 'forest_floor', 4
    if any(math.hypot(x - fx, y - fy) < 36 for _, fx, fy, _, _ in _farms): return 'grass', 2.5
    h = _ph(*_parcel(x, y))
    if h % 11 == 0: return 'forest_floor', 4          # bosquet
    return CROPS[h % len(CROPS)], 6

# Maillage du terrain extérieur : grille de 20 m, affinée à 5 m près des rives, des routes et des cours de ferme
# (sinon les berges et les talus font des marches), découpée au ras du bord de la ville.
_STEP = 20; _tris = 0
_lpoly = _landx
_cwb = _cwater.boundary
_csub = {}
for gx in range(XA, XB, _STEP):
    for gy in range(YA, YB, _STEP):
        cell = _CB(gx, gy, gx + _STEP, gy + _STEP)
        fine = _cwb.distance(cell) < 50 or _croad_u.distance(cell) < 18 or _rail_l.distance(cell) < 30 \
            or any(math.hypot(gx + 10 - fx, gy + 10 - fy) < 70 for _, fx, fy, _, _ in _farms) \
            or any(math.hypot(gx + 10 - sx, gy + 10 - sy) < sr + 15 for _, sx, sy, sr, _ in _sites)
        _csub[(gx, gy)] = 4 if fine else 1
def _cells():
    for (gx, gy), n in _csub.items():
        st = _STEP / n
        for i in range(n):
            for j in range(n):
                yield gx + i * st, gy + j * st, st
def Hmesh(x, y):
    """Hauteur exacte du maillage de terrain extérieur au point (x, y) (interpolation dans le triangle)."""
    gx = XA + math.floor((x - XA) / _STEP) * _STEP; gy = YA + math.floor((y - YA) / _STEP) * _STEP
    n = _csub.get((gx, gy), 1); st = _STEP / n
    x0 = gx + math.floor((x - gx) / st) * st; y0 = gy + math.floor((y - gy) / st) * st
    u, v = (x - x0) / st, (y - y0) / st
    z00, z11 = Hc(x0, y0), Hc(x0 + st, y0 + st)
    if u >= v: return z00 + u * (Hc(x0 + st, y0) - z00) + v * (z11 - Hc(x0 + st, y0))
    return z00 + v * (Hc(x0, y0 + st) - z00) + u * (z11 - Hc(x0, y0 + st))
for gx, gy, st in _cells():
        cell = _CB(gx, gy, gx + st, gy + st)
        if _lp.contains(cell): continue
        if _lp.intersects(cell):
            g = cell.difference(_lpoly)
            parts = []
            for gg in getattr(g, 'geoms', [g]):
                if gg.is_empty or gg.area < .01 or gg.geom_type != 'Polygon': continue
                parts += [list(t.exterior.coords)[:3] for t in _CT(gg) if gg.contains(t.representative_point())]
        else:
            parts = [[(gx, gy), (gx + st, gy), (gx + st, gy + st)], [(gx, gy), (gx + st, gy + st), (gx, gy + st)]]
        for t in parts:
            if _CP(t).exterior.is_ccw is False: t = t[::-1]
            cx_, cy_ = sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3
            mat, uv = _ground(cx_, cy_)
            pts = [(x, y, Hc(x, y)) for x, y in t]
            s_ = ctile(cx_, cy_)
            tri(visual[s_], pts, mat, uv); tri(collision[s_], pts, mat, uv); _tris += 1
# Eau du fleuve prolongé, au même niveau que dans la ville.
for gg in getattr(_cwater, 'geoms', [_cwater]):
    if gg.geom_type != 'Polygon': continue
    for t in _CT(gg.simplify(.5)):
        if not gg.contains(t.representative_point()): continue
        c = list(t.exterior.coords)[:3]
        if _CP(c).exterior.is_ccw is False: c = c[::-1]
        cx_, cy_ = sum(p[0] for p in c) / 3, sum(p[1] for p in c) / 3
        tri(visual[ctile(cx_, cy_)], [(x, y, -1.0) for x, y in c], 'eau_fleuve', 18)

# Chaussées des routes de campagne (enrobé usé, 6 m), avec flancs pour ne jamais voir sous la route.
_rw = 3.1; _rseg = 0
for nm, ln in _croads:
    L = ln.length; n = max(2, int(L / 4))
    prev = None
    for i in range(n + 1):
        p = ln.interpolate(L * i / n); q = ln.interpolate(min(L, L * i / n + .5)); r_ = ln.interpolate(max(0, L * i / n - .5))
        tx, ty = q.x - r_.x, q.y - r_.y; tl = math.hypot(tx, ty) or 1; nx, ny = -ty / tl, tx / tl
        z = (H(p.x, p.y) + .065) if _lp.contains(p) else Hc(p.x, p.y) + .08
        cur = ((p.x + nx * _rw, p.y + ny * _rw, z), (p.x - nx * _rw, p.y - ny * _rw, z))
        if prev:
            a, b = prev; s_ = ctile(p.x, p.y)
            for B_ in (visual[s_], collision[s_]):
                tri(B_, [a, b, cur[1]], 'asphalt', 4.04); tri(B_, [a, cur[1], cur[0]], 'asphalt', 4.04)
            for e0, e1 in ((a, cur[0]), (cur[1], b)):
                polygon_strip(visual[s_], e0[:2], e1[:2], e0[2], e1[2], min(e0[2], e1[2]) - .6, 'stone')
            _rseg += 1
        prev = cur

# Fermes : maison, grange, hangar à foin, silo, cour, clôture et panneau au bord de la route.
def _gable(b, w, d, z, rise, m):
    a = len(b.v)
    b.v.extend([(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, d / 2, z), (-w / 2, d / 2, z), (-w / 2, 0, z + rise), (w / 2, 0, z + rise)])
    for f in [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]: b.face([a + i for i in f], m)
def farm(nm, x, y, rot, road_pt, idx):
    z = Hc(x, y) + .02; b = Batch(); c = Batch()
    rr_ = random.Random(idx * 991)
    wall = rr_.choice(['cream', 'ochre', 'stone']); roofm = rr_.choice(['terracotta', 'slate'])
    b.box(0, 0, .05, 46, 34, .14, 'concrete'); c.box(0, 0, .05, 46, 34, .14, 'concrete')
    # maison d'habitation
    hx, hy = -12, -6
    t = Batch(); t.box(0, 0, 3.2, 12, 9, 6.4, wall); _gable(t, 12.8, 9.8, 6.4, 3.2, roofm)
    t.box(0, -4.56, 1.1, 1.1, .12, 2.2, 'wood'); t.box(3.6, 9.8 / 2 - 4.9 + 4.9 + .02, 9, .8, .8, 2, 'brick')  # porte, cheminée
    for ux in (-3.8, 3.8):
        for zz in (1.5, 4.4):
            t.box(ux, -4.55, zz, 1.1, .1, 1.3, 'win_dark')
            for k in (-1, 1): t.box(ux + k * .8, -4.6, zz, .45, .08, 1.3, rr_.choice(['facade_green', 'shutter_blue', 'paint_white']))
    t.box(0, -4.55, 4.4, 1.1, .1, 1.3, 'win_dark')
    b.add(t, hx, hy, 0, 0); c.box(hx, hy, 3.2, 12, 9, 6.4, wall)
    # grange
    gx_, gy_ = 9, 7
    t = Batch(); t.box(0, 0, 3.6, 22, 13, 7.2, rr_.choice(['brick', 'stone', 'wood'])); _gable(t, 23, 14, 7.2, 4.2, rr_.choice(['metal_dark', roofm]))
    t.box(0, -6.56, 2.4, 4.6, .14, 4.8, 'wood'); t.box(0, -6.6, 2.4, .12, .1, 4.8, 'metal_dark')
    b.add(t, gx_, gy_, 0, 0); c.box(gx_, gy_, 3.6, 22, 13, 7.2, 'concrete')
    # hangar à foin ouvert
    sx, sy = 13, -9
    for px in (-7, 0, 7):
        for py in (-3.5, 3.5): b.cylinder(sx + px, sy + py, 2.8, .14, 5.6, 'wood', 8); c.box(sx + px, sy + py, 2.8, .3, .3, 5.6, 'wood')
    b.box(sx, sy, 5.7, 15.5, 8.5, .12, 'metal_dark'); c.box(sx, sy, 5.7, 15.5, 8.5, .12, 'metal_dark')
    for i in range(10):
        bx_, by_ = sx - 6 + (i % 5) * 2.9, sy - 1.3 + (i // 5) * 2.7
        b.box(bx_, by_, .7 + (i % 2) * 0, 2.4, 1.2, 1.2, 'straw'); c.box(bx_, by_, .7, 2.4, 1.2, 1.2, 'straw')
    # silo
    b.cylinder(-14, 10, 6.5, 2.9, 13, 'concrete', 16); b.cylinder(-14, 10, 13.6, 2.95, 1.6, 'metal_dark', 16, .4)
    c.box(-14, 10, 6.5, 5.6, 5.6, 13, 'concrete')
    # clôture de la cour (poteaux et lisses), ouverte côté route
    for (ax_, ay_), (bx2, by2) in [((-23, -17), (-6, -17)), ((6, -17), (23, -17)), ((23, -17), (23, 17)), ((23, 17), (-23, 17)), ((-23, 17), (-23, -17))]:
        Lf = math.hypot(bx2 - ax_, by2 - ay_); k = int(Lf / 2.5)
        for j in range(k + 1): b.box(ax_ + (bx2 - ax_) * j / k, ay_ + (by2 - ay_) * j / k, .6, .12, .12, 1.2, 'wood')
        for zz in (.45, .95):
            t = Batch(); t.box(0, 0, 0, Lf, .06, .1, 'wood'); b.add(t, (ax_ + bx2) / 2, (ay_ + by2) / 2, zz, math.atan2(by2 - ay_, bx2 - ax_))
    visual[ctile(x, y)].add(b, x, y, z, rot); collision[ctile(x, y)].add(c, x, y, z, rot)
    # panneau au bord de la route
    px, py = road_pt; dx, dy = x - px, y - py; L = math.hypot(dx, dy) or 1
    sx_, sy_ = px + dx / L * 5.5 - dy / L * 6, py + dy / L * 5.5 + dx / L * 6; zs = Hc(sx_, sy_); ang = math.atan2(dy, dx) - math.pi / 2
    t = Batch(); t.box(-1.3, 0, 1.1, .12, .12, 2.2, 'wood'); t.box(1.3, 0, 1.1, .12, .12, 2.2, 'wood'); t.box(0, 0, 2.05, 3.0, .08, .8, 'sign_green')
    visual[ctile(sx_, sy_)].add(t, sx_, sy_, zs, ang)
    lx, ly = sx_ + math.cos(ang - math.pi / 2) * .06, sy_ + math.sin(ang - math.pi / 2) * .06
    label(nm.upper(), lx, ly, zs + 2.05, ang, .26)
for i, (nm, fx, fy, rot, rp) in enumerate(_farms): farm(nm, fx, fy, rot, rp, i)

# Végétation : forêt sur les collines, bosquets, haies le long des parcelles, vergers près des fermes.
_cveg = Counter()
def _clear(x, y, r):
    p = _CPt(x, y)
    return (not _lp.contains(p)) and _croad_u.distance(p) > r + 3.5 and _rail_l.distance(p) > r + 7 and not _wp.contains(p) and _cwater.distance(p) > r + 2 \
        and all(math.hypot(x - fx, y - fy) > 30 + r for _, fx, fy, _, _ in _farms) \
        and all(math.hypot(x - sx, y - sy) > sr * .75 + r for _, sx, sy, sr, _ in _sites) and abs(x) < WALL - 5 and abs(y) < WALL - 5
for gx in range(XA, XB, 28):
    for gy in range(YA, YB, 28):
        x, y = gx + _cr.uniform(0, 28), gy + _cr.uniform(0, 28)
        mat, _ = _ground(x, y)
        if mat != 'forest_floor': continue
        d = _lb.distance(_CPt(x, y)); pr = .2 + .35 * _smooth((d - 700) / 500)
        if _cr.random() > pr or not _clear(x, y, 3): continue
        k = _cr.choice(['tree_oak_big_a', 'tree_oak_big_b', 'oak_tree_3', 'tree_oak_medium_a', 'tree_oak_medium_a', 'pine_shrub_tall_a', 'pine_shrub_tall_b'])
        dress(k, x, y, Hc(x, y), None, _cr.uniform(.85, 1.3), True); _cveg['arbres'] += 1
# haies bocagères sur une partie des limites de parcelles
for gx in range(XA, XB, 13):
    for gy in range(YA, YB, 13):
        if _cr.random() < .22: continue   # trouées : pas de rangée régulière
        x, y = gx + _cr.uniform(-3.5, 3.5), gy + _cr.uniform(-3.5, 3.5)
        u = x * math.cos(_PA) + y * math.sin(_PA); v = -x * math.sin(_PA) + y * math.cos(_PA)
        on_u = abs(u - round(u / 140) * 140) < 4.5; on_v = abs(v - round(v / 85) * 85) < 4.5
        if not (on_u or on_v): continue
        key = (round(u / 140), 0) if on_u else (0, round(v / 85))
        if _ph(*key) % 10 > 2: continue
        mat, _ = _ground(x, y)
        if mat in ('forest_floor', 'riverbed', 'gravel_road') or _lb.distance(_CPt(x, y)) < 35 or not _clear(x, y, 1.5): continue
        if _cr.random() < .12: dress(_cr.choice(['tree_oak_medium_a', 'tree_oak_small_a']), x, y, Hc(x, y), None, _cr.uniform(.9, 1.2), True); _cveg['arbres de haie'] += 1
        else: dress(_cr.choice(['beech_bush_medium', 'beech_bush_large', 'beech_shrub_wide_medium', 'pine_bush_regular_a']), x, y, Hc(x, y), None, _cr.uniform(.9, 1.4), True); _cveg['haies'] += 1
# un verger à côté de chaque ferme
for nm, fx, fy, rot, rp in _farms:
    ca, sa = math.cos(rot), math.sin(rot)
    for i in range(6):
        for j in range(4):
            u, v = -18 + i * 7, 32 + j * 7
            x, y = fx + ca * u - sa * v, fy + sa * u + ca * v
            if _clear(x, y, 1) or math.hypot(x - fx, y - fy) <= 33:
                if _croad_u.distance(_CPt(x, y)) > 5: dress('tree_oak_small_a', x, y, Hc(x, y), None, _cr.uniform(.7, .9), True); _cveg['verger'] += 1

# Murs invisibles au bord du domaine (collision seule), cachés par les collines et la forêt.
for (wx, wy, ww, wd) in [(0, WALL, 2 * WALL, 2), (0, -WALL, 2 * WALL, 2), (WALL, 0, 2, 2 * WALL), (-WALL, 0, 2, 2 * WALL)]:
    for k in range(-2, 3):
        cx_ = wx + (k * ww / 5 if ww > 2 else 0); cy_ = wy + (k * wd / 5 if wd > 2 else 0)
        collision[ctile(cx_, cy_)].box(cx_, cy_, 100, ww / 5 if ww > 2 else 2, wd / 5 if wd > 2 else 2, 260, 'concrete')
print('CAMPAGNE', {'triangles': _tris, 'segments de route': _rseg, 'fermes': len(_farms), **_cveg}, flush=True)

# ---- Bâtiments du catalogue : Bistro et hameaux vista ----
for nm, sx, sy, sr, cap in _sites:
    dress('nvbistro', sx, sy, Hc(sx, sy), cap, 1.0, True, street=True)
# Hameaux et banlieue « vista » retirés (19/12, décision de Melvin) : maisons britanniques posées sans rue ni parcelle.
_hamlets = 0; _vb = 0
print('CATALOGUE', {'bistro': len(_sites), 'hameaux': _hamlets, 'batiments vista': _vb, 'site': [(round(x), round(y)) for _, x, y, _, _ in _sites]})
