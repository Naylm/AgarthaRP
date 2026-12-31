# Usure des rues et pieds de murs (exécuté par build.py, après ville2026.py) : regards, avaloirs, taches, traces de pneus,
# feuilles, flaques, mousse et touffes d'herbe. Chaque détail est découpé sur les triangles du sol : il en épouse exactement la pente.
import shapely as _ush
_uR = random.Random(641); _uc = Counter()
_uT = _VT(_ush.polygons([[(_gv[i][0], _gv[i][1]) for i in f] for f in _gf]))
def _coupe(P, ax, s):
    """Sutherland-Hodgman : garde s*P[ax] <= .5"""
    Q = []
    for a, b in zip(P, P[1:] + P[:1]):
        da, db = .5 - s * a[ax], .5 - s * b[ax]
        if da >= 0: Q.append(a)
        if (da > 0 > db) or (da < 0 < db): t = da / (da - db); Q.append(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))
    return Q
def decal(k, x, y, a, w, h, mat='sol', ep=.012, flip=None):
    """case k de l'atlas, w x h mètres, cap a ; le bas de l'image est du côté -y local"""
    c, s = math.cos(a), math.sin(a); flip = _uR.random() < .5 if flip is None else flip
    zone = _VPo([(x + c * u * w - s * v * h, y + s * u * w + c * v * h) for u, v in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]); b = visual[tile(x, y)]; n = 0
    if mat == 'sol': i, j = k % 4, k // 4; e = .003; u0, du, v0, dv = i / 4 + e, .25 - 2 * e, 1 - (j + 1) / 4 + e, .25 - 2 * e
    else: u0, du, v0, dv = 0, 1, 0, 1
    for q in _uT.query(zone, predicate='intersects'):
        T = [_gv[i] for i in _gf[q]]; cx, cy, cz = (sum(p[i] for p in T) / 3 for i in range(3)); g = sol(cx, cy)
        if g is None or g > cz + .02: continue
        P = [(((px - x) * c + (py - y) * s) / w, (-(px - x) * s + (py - y) * c) / h, pz) for px, py, pz in T]
        for ax, sg in ((0, 1), (0, -1), (1, 1), (1, -1)):
            P = _coupe(P, ax, sg)
            if len(P) < 3: break
        if len(P) < 3: continue
        ar = sum(p[0] * r[1] - r[0] * p[1] for p, r in zip(P, P[1:] + P[:1]))
        if abs(ar) < 2e-4: continue
        if ar < 0: P.reverse()
        o = len(b.v); b.v += [(x + c * u * w - s * v * h, y + s * u * w + c * v * h, z + ep) for u, v, z in P]
        b.face(list(range(o, o + len(P))), mat, [(u0 + du * ((-u if flip else u) + .5), v0 + dv * (v + .5)) for u, v, z in P]); n += 1
    if n: _uc[mat if mat != 'sol' else ('regard', 'avaloir', 'regard carré', 'bouche à clé', 'huile', 'huile', 'pneus', 'pneus', 'feuilles', 'feuilles', 'feuilles', 'caniveau', 'fissure', 'chewing-gums', 'mousse', 'reprise')[k]] += 1
    return n
_uB = V_ROAD.boundary; _uW = _VUn([V_WALK, V_PARK]).buffer(0)
for g_ in (_uB, _uW, V_PARK): _ush.prepare(g_)
_u_ok = lambda x, y, r=0: V_ROAD.contains(_VPt(x, y).buffer(r) if r else _VPt(x, y))
def _bord(x, y, nx, ny, w):
    """distance le long de (nx,ny) entre l'axe et la bordure de la chaussée"""
    d = .5
    while d < w and _u_ok(x + nx * d, y + ny * d): d += .1
    return d if .5 < d < w else None
_uPris = []
def _seul(x, y, r):
    if any((x - a) ** 2 + (y - b) ** 2 < r * r for a, b in _uPris): return False
    _uPris.append((x, y)); return True
for r_ in plan['routes']:
    L_ = _ML(r_['points']); w_ = r_['width']; s_ = _uR.uniform(3, 12); nxt = {'regard': 8, 'aval': 5, 'pneu': 20, 'fis': 10, 'rep': 25, 'flaq': 30, 'cle': 14}
    while s_ < L_.length - 3:
        p_, q_ = L_.interpolate(s_), L_.interpolate(s_ + .5); a_ = math.atan2(q_.y - p_.y, q_.x - p_.x); nx_, ny_ = -math.sin(a_), math.cos(a_); x_, y_ = p_.x, p_.y
        def due(k, lo, hi):
            if s_ < nxt[k]: return False
            nxt[k] = s_ + _uR.uniform(lo, hi); return True
        if due('regard', 28, 46):
            o_ = _uR.uniform(-.16, .16) * w_; X, Y = x_ + nx_ * o_, y_ + ny_ * o_
            if _u_ok(X, Y, .5) and _seul(X, Y, 6): decal(0 if _uR.random() < .8 else 2, X, Y, a_, .70, .70)
        if due('pneu', 34, 80):
            o_ = _uR.choice((-1, 1)) * w_ * .23; X, Y = x_ + nx_ * o_, y_ + ny_ * o_
            if _u_ok(X, Y, 1.0): decal(_uR.choice((6, 7)), X, Y, a_ - math.pi / 2, 2.3, _uR.uniform(5, 9))
        if due('fis', 14, 34):
            o_ = _uR.uniform(-.35, .35) * w_; X, Y = x_ + nx_ * o_, y_ + ny_ * o_
            if _u_ok(X, Y, .6): decal(12, X, Y, a_ + (0 if _uR.random() < .4 else math.pi / 2) + _uR.uniform(-.2, .2), 1.3, _uR.uniform(2.4, 4.5))
        if due('rep', 45, 110):
            o_ = _uR.uniform(-.28, .28) * w_; X, Y = x_ + nx_ * o_, y_ + ny_ * o_
            if _u_ok(X, Y, 1.2): decal(15, X, Y, a_, _uR.uniform(1.4, 3.6), _uR.uniform(.9, 1.6), ep=.010)
        av_ = due('aval', 20, 30); fl_ = due('flaq', 55, 120); cl_ = due('cle', 16, 34)
        for sg in (-1, 1):
            D_ = _bord(x_, y_, nx_ * sg, ny_ * sg, w_)
            if D_ is None: continue
            h_ = a_ + (math.pi if sg > 0 else 0)            # bas de l'image contre la bordure
            if _uR.random() < .62: decal(11, x_ + nx_ * sg * (D_ - .42), y_ + ny_ * sg * (D_ - .42), h_, _uR.uniform(3.6, 5), _uR.uniform(.7, .95))
            if av_: X, Y = x_ + nx_ * sg * (D_ - .32), y_ + ny_ * sg * (D_ - .32); _seul(X, Y, 3) and decal(1, X, Y, a_, .55, .42, ep=.016)
            if fl_ and _uR.random() < .5: X, Y = x_ + nx_ * sg * (D_ - .75), y_ + ny_ * sg * (D_ - .75); decal(0, X, Y, a_, _uR.uniform(2, 4.2), _uR.uniform(1.0, 1.5), 'flaque', .018)
            if cl_ and _uR.random() < .6:
                X, Y = x_ + nx_ * sg * (D_ + .9), y_ + ny_ * sg * (D_ + .9)
                if V_WALK.contains(_VPt(X, Y).buffer(.2)): decal(3 if _uR.random() < .6 else 2, X, Y, a_, *((.20, .20) if _uR.random() < .6 else (.42, .42)))
            if _uR.random() < .10: decal(10, x_ + nx_ * sg * (D_ - .5), y_ + ny_ * sg * (D_ - .5), _uR.uniform(0, 6.3), 1.6, 1.6, ep=.019)
        s_ += 4
def _semis(zone, dens, fn):
    x0, y0, x1, y1 = zone.bounds
    for _ in range(int((x1 - x0) * (y1 - y0) * dens)):
        X, Y = _uR.uniform(x0, x1), _uR.uniform(y0, y1)
        if zone.contains(_VPt(X, Y)): fn(X, Y)
_semis(V_PARK, 1 / 22, lambda X, Y: decal(_uR.choice((4, 5)), X, Y, _uR.uniform(0, 6.3), *([_uR.uniform(.6, 1.5)] * 2)))
_semis(V_PARK, 1 / 260, lambda X, Y: decal(0, X, Y, _uR.uniform(0, 6.3), _uR.uniform(1.6, 3), _uR.uniform(1.2, 2.2), 'flaque', .018))
_semis(V_WALK, 1 / 75, lambda X, Y: decal(13, X, Y, _uR.uniform(0, 6.3), 2.2, 2.2))
# feuilles mortes autour des arbres proches des trottoirs, poussées par le vent vers les bordures
for d_ in dressing:
    if not d_['kind'].startswith('tree_') or _uW.distance(_VPt(d_['x'], d_['y'])) > 4: continue
    for _ in range(3):
        t_, r = _uR.uniform(0, 6.3), _uR.uniform(.6, 3.8); X, Y = d_['x'] + r * math.cos(t_), d_['y'] + r * math.sin(t_)
        if not V_BLD.contains(_VPt(X, Y)) and V_WATER.distance(_VPt(X, Y)) > 1: w = _uR.uniform(1.3, 2.4); decal(_uR.choice((8, 9, 9, 10)), X, Y, _uR.uniform(0, 6.3), w, w, ep=.020)
# pieds de murs : mousse et herbes folles là où le pavé touche une façade ou un muret
def touffe(x, y, z, n, H_):
    b = visual[tile(x, y)]
    for _ in range(n):
        a = _uR.uniform(0, 6.3); h = H_ * _uR.uniform(.5, 1.15); p = _uR.uniform(.1, .5) * h; e = _uR.uniform(.005, .010); X, Y = x + _uR.gauss(0, .055), y + _uR.gauss(0, .055); c, s = math.cos(a), math.sin(a); o = len(b.v)
        b.v += [(X - s * e, Y + c * e, z - .01), (X + s * e, Y - c * e, z - .01), (X + c * p, Y + s * p, z + h)]; b.face([o, o + 1, o + 2], 'leaf_light_herbe', [(0, 0), (1, 0), (.5, 1)])
_uM = []
for g_ in (V_BLD, _VUn(murs) if len(murs) else None):
    if g_ is None: continue
    for po_ in getattr(g_, 'geoms', [g_]):
        for ri_ in [po_.exterior, *po_.interiors]: _uM.append(ri_)
for ri_ in _uM:
    s_ = _uR.uniform(0, 2)
    while s_ < ri_.length:
        p_, q_ = ri_.interpolate(s_), ri_.interpolate(min(s_ + .1, ri_.length)); s_ += _uR.uniform(1.2, 2.6)
        t_ = math.atan2(q_.y - p_.y, q_.x - p_.x); nx_, ny_ = -math.sin(t_), math.cos(t_)
        for sg in (1, -1):
            X, Y = p_.x + nx_ * sg * .07, p_.y + ny_ * sg * .07; P = _VPt(X, Y)
            if not V_WALK.contains(P) or V_BLD.contains(P) or V_DOOR.contains(P): continue
            z_ = sol(X, Y); u_ = _uR.random()
            if z_ is None: continue
            if u_ < .50: touffe(X, Y, z_, _uR.randint(12, 24), _uR.uniform(.08, .26)); _uc['touffe'] += 1
            if u_ > .74: h = _uR.uniform(.5, .9); decal(14, p_.x + nx_ * sg * h / 2, p_.y + ny_ * sg * h / 2, t_ + (0 if sg > 0 else math.pi), _uR.uniform(1.5, 2.8), h, ep=.011)
            break
print('USURE', dict(_uc), 'fenêtres de nuit', sum(len(b.f) for b in nuit.values()), flush=True)
