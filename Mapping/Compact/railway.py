# Voie ferrée du plan compact : ballast continu, traverses, rails, pont sur le canal, quai de la gare
# d'Estuaire (à verrière, bâtiment construit avec les autres) et passages à niveau aux croisements de routes.
# Le profil en long (rail_z) et le corridor dégagé viennent de countryside.py (_rail_l).
from shapely.geometry import Point as _RPt, LineString as _RL, Polygon as _RPoly
from shapely.ops import unary_union as _RU
G_ = 1.435
_town_bb = (-480, -460, 460, 430)
def _rtile(x, y):
    return tile(x, y) if _town_bb[0] < x < _town_bb[2] and _town_bb[1] < y < _town_bb[3] else ctile(x, y)
_rwater = _RU([_WATER, _cwater])
def rbox(x, y, z, w, d, h, mat, angle=0, col=False):
    s_ = _rtile(x, y); b_ = Batch(); b_.box(0, 0, 0, w, d, h, mat); visual[s_].add(b_, x, y, z, angle)
    if col: collision[s_].add(b_, x, y, z, angle)
# routes qui croisent la voie : passage à niveau (rails noyés dans la chaussée, pas de ballast)
_xroads = [(_RL([tuple(q[:2]) for q in r['points']]), r['width']) for r in plan['routes']] + [(l, 6.2) for _, l in _croads]
_crossings = []
for l, w in _xroads:
    g = l.intersection(_rail_l)
    for pnt in getattr(g, 'geoms', [g]):
        if pnt.is_empty or pnt.geom_type != 'Point': continue
        _crossings.append((_rail_l.project(pnt), w, l))
def _at_crossing(t, pad=1.5):
    return any(abs(t - tc) < w / 2 + pad + 2.5 for tc, w, _ in _crossings)

def _frame(t):
    q = _rail_l.interpolate(t); q2 = _rail_l.interpolate(min(_rL, t + .5)); q1 = _rail_l.interpolate(max(0, t - .5))
    a = math.atan2(q2.y - q1.y, q2.x - q1.x); return q.x, q.y, rail_z(t), a

STEP = 5.0; t = 0.0; n_sl = 0; n_br = 0
while t < _rL - .01:
    t1 = min(_rL, t + STEP); tm = (t + t1) / 2
    xa, ya, za, aa = _frame(t); xb, yb, zb, ab = _frame(t1); xm, ym, zm, am = _frame(tm)
    s = _rtile(xm, ym)
    over_water = _rwater.contains(_RPt(xm, ym))
    gnd = BED_Z if over_water else (H(xm, ym) - .045 if _lp.contains(_RPt(xm, ym)) else Hmesh(xm, ym))
    elevated = over_water or zm - gnd > 1.0
    if _at_crossing(tm):
        # chaussée continue : platelage en caoutchouc entre les rails, rails affleurants
        rbox(xm, ym, zm + .02, t1 - t, 3.4, .06, 'grey', am, True)
        for side in (-1, 1):
            rbox(xm - math.sin(am) * side * (G_ / 2 + .035), ym + math.cos(am) * side * (G_ / 2 + .035), zm + .055, t1 - t, .07, .02, 'metal_rail', am, False)
        t = t1; continue
    if elevated:
        # pont / viaduc à poutres latérales en acier, piles en pierre tous les 15 m
        n_br += 1
        rbox(xm, ym, zm + .1, t1 - t + .05, 4.6, .4, 'metal_dark', am, True)
        for side in (-1, 1):
            ox, oy = -math.sin(am) * side * 2.45, math.cos(am) * side * 2.45
            rbox(xm + ox, ym + oy, zm + .75, t1 - t + .05, .35, 1.3, 'metal_dark', am, True)
        if int(t // 15) != int(t1 // 15):
            rbox(xm, ym, (zm - .1 + gnd - .5) / 2, 2.2, 5.2, zm - .1 - gnd + .5, 'stone', am, True)
        zb_top = zm + .3
    else:
        # ballast : prisme trapézoïdal continu (sommet 3,2 m, pied 5 m), visible et solide
        def off(x, y, a, d, z): return (x - math.sin(a) * d, y + math.cos(a) * d, z)
        top_a = [off(xa, ya, aa, -1.6, za + .3), off(xa, ya, aa, 1.6, za + .3)]; top_b = [off(xb, yb, ab, -1.6, zb + .3), off(xb, yb, ab, 1.6, zb + .3)]
        foot_a = [off(xa, ya, aa, -2.5, za - .15), off(xa, ya, aa, 2.5, za - .15)]; foot_b = [off(xb, yb, ab, -2.5, zb - .15), off(xb, yb, ab, 2.5, zb - .15)]
        for bb in (visual[s], collision[s]):
            quad(bb, [top_a[0], top_b[0], top_b[1], top_a[1]], 'gravel_road', 2)
            quad(bb, [foot_a[0], top_a[0], top_b[0], foot_b[0]], 'gravel_road', 2, True)
            quad(bb, [top_a[1], foot_a[1], foot_b[1], top_b[1]], 'gravel_road', 2, True)
        zb_top = zm + .3
    # traverses en bois tous les 65 cm
    k = t + .3
    while k < t1:
        x_, y_, z_, a_ = _frame(k)
        rbox(x_, y_, z_ + (.4 if elevated else .3) + .08, .24, 2.6, .16, 'wood', a_, False)
        k += .65; n_sl += 1
    for side in (-1, 1):
        rbox(xm - math.sin(am) * side * (G_ / 2 + .035), ym + math.cos(am) * side * (G_ / 2 + .035), zb_top + .16 + .075 + (.1 if elevated else 0), t1 - t + .02, .07, .15, 'metal_rail', am, False)
    t = t1

# passages à niveau : croix de Saint-André, feux rouges clignotants, barrières levées
for tc, w, l in _crossings:
    x, y, z, a = _frame(tc)
    for side in (-1, 1):
        # poteau côté droit de chaque approche
        d = w / 2 + 1.6
        px, py = x + math.cos(a) * side * 4.2 - math.sin(a) * side * d, y + math.sin(a) * side * 4.2 + math.cos(a) * side * d
        rbox(px, py, z + 1.6, .12, .12, 3.2, 'white', 0, True)
        for rot in (a + math.pi / 2 + .7, a + math.pi / 2 - .7):
            rbox(px, py, z + 2.9, 1.2, .05, .16, 'flag_red', rot, False); rbox(px, py, z + 2.9, .9, .06, .1, 'white', rot, False)
        for o in (-.22, .22):
            rbox(px + math.cos(a + math.pi / 2) * o, py + math.sin(a + math.pi / 2) * o, z + 2.3, .2, .12, .2, 'flag_red', a, False)
        # barrière (levée) rayée rouge et blanc
        rbox(px, py, z + .6, .35, .35, 1.2, 'grey', a, True)
        for k in range(5):
            rbox(px, py, z + 1.4 + k * .9 + .45, .09, .09, .9, 'flag_red' if k % 2 else 'white', a, False)

# quai de la gare d'Estuaire : entre le bâtiment voyageurs et la voie, 110 m, bande d'éveil, abris
st = plan['railway']['station']
tc = _rail_l.project(_RPt(st['x'], st['y'])); n_q = 0
for k in range(-11, 11):
    t0 = tc + k * 5; x, y, z, a = _frame(t0 + 2.5)
    if _rwater.distance(_RPt(x, y)) < 6 or _at_crossing(t0 + 2.5, 4): continue
    # côté du bâtiment
    side = 1 if ((st['x'] - x) * -math.sin(a) + (st['y'] - y) * math.cos(a)) > 0 else -1
    nx, ny = -math.sin(a) * side, math.cos(a) * side
    qx, qy = x + nx * (1.75 + 2.6), y + ny * (1.75 + 2.6)
    if _rwater.distance(_RPt(qx, qy)) < 4.5: continue
    rbox(qx, qy, z + .3, 5.02, 5.2, .9, 'paving', a, True)
    rbox(x + nx * 1.78, y + ny * 1.78, z + .74, 5.02, .06, .02, 'stone', a, False)
    rbox(x + nx * 2.2, y + ny * 2.2, z + .755, 5.02, .5, .012, 'paint_yellow', a, False)
    if k % 5 == 0:
        dress('old_bench', qx + nx * 1.2, qy + ny * 1.2, z + .75, math.degrees(a) + (180 if side > 0 else 0), 1.0, True, .9, long=True, street=True)
    if k % 3 == 0:
        dress('street_lamp_short', qx + nx * 2.2, qy + ny * 2.2, z + .75, math.degrees(a), 1.0, True, 4.6, arm=True, street=True)
    n_q += 1
xq, yq, zq, aq = _frame(tc)
dress('train_dv12', xq, yq, zq + .3 + .16 + .3, math.degrees(aq), 1.0, True, 4.3, long=True, street=True)
print('RAILWAY', round(_rL), 'm, traverses', n_sl, 'pont/viaduc', n_br * 5, 'm, passages a niveau', len(_crossings), 'quai', n_q * 5, 'm', flush=True)
