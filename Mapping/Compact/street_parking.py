# Stationnement le long des rues principales et des boulevards : voitures du catalogue garées
# en long contre le trottoir, des deux côtés, loin des carrefours, des ponts et du tram.
# Exécuté par build.py après railway.py (plan, dress, H, math, random déjà définis).
from shapely.geometry import Polygon as _SP, Point as _SPt, LineString as _SL
from shapely.ops import unary_union as _SU
from shapely.affinity import rotate as _srot

_sroad = _SU([_SP(t).buffer(.02) for s_ in plan['surfaces'].values() for t in s_.get('road', []) if _SP(t).area > 1e-6]).buffer(-.15)
_slines = [(r, _SL(r['points'])) for r in plan['routes'] if len(r['points']) > 1]
_savoid = [ln.buffer(r['width'] / 2 + 9) for r, ln in _slines if r['kind'] in ('pont', 'tram')]
_savoid += [_SPt(b[0], b[1]).buffer(b[3] + 12) for b in plan.get('bridge_runs', [])]
_savoid = _SU(_savoid) if _savoid else None
_sobst = [(d['x'], d['y']) for d in dressing if d['solid']]
from shapely.strtree import STRtree as _STree
_sobst_tree = _STree([_SPt(x, y).buffer(1.2) for x, y in _sobst]) if _sobst else None

_srng = random.Random(2412)
_SCARS = ['vista_car', 'vista_car', 'vista_car', 'vista_pickup', 'covered_car']
nstreet = 0
for r, ln in _slines:
    if r['kind'] not in ('principale', 'boulevard'):
        continue
    others = _SU([l2.buffer(r2['width'] / 2 + 8) for r2, l2 in _slines if r2 is not r])
    off = r['width'] / 2 - 1.25
    d = 10.0
    while d < ln.length - 10:
        p0 = ln.interpolate(d); p1 = ln.interpolate(min(d + .5, ln.length))
        tx, ty = p1.x - p0.x, p1.y - p0.y; tl = math.hypot(tx, ty) or 1; tx, ty = tx / tl, ty / tl
        for side in (-1, 1):
            if _srng.random() > .32:
                continue
            cx, cy = p0.x - ty * off * side, p0.y + tx * off * side
            yaw = math.degrees(math.atan2(ty, tx)) + (0 if side > 0 else 180)
            foot = _srot(_SP([(-2.4, -1.0), (2.4, -1.0), (2.4, 1.0), (-2.4, 1.0)]), yaw, origin=(0, 0))
            foot = _SP([(cx + x, cy + y) for x, y in foot.exterior.coords])
            if not _sroad.contains(foot) or others.intersects(foot):
                continue
            if _savoid is not None and _savoid.intersects(foot):
                continue
            if _sobst_tree is not None and len(_sobst_tree.query(foot, predicate='intersects')):
                continue
            kind = _srng.choice(_SCARS)
            dress(kind, cx, cy, H(cx, cy) + .05, yaw, 1.0, True, 1.85 if kind == 'vista_pickup' else 1.5, long=True, street=True)
            nstreet += 1
        d += 6.2
print('STREET PARKING', nstreet, flush=True)
