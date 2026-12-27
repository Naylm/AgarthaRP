# Vie des venelles, placettes et jardins (exécuté par ville2026.py). Même règle que le reste : rien n'est posé sans _fits().
_rr = random.Random(2027); murs = []; _lum = []
# 1) placettes : une pièce centrale, un arbre, des bancs et des pots contre les façades
_sud = lambda y: y < -100
for k, pl in enumerate(plan['placettes']):
    (cx, cy), R = pl['c'], pl['r']
    m = 'puits' if k % 3 != 1 else None
    if m: pose_pres(m, cx, cy, _rr.uniform(0, 6.28), rmax=R * .6, step=.4, passage=False)
    for t in range(12):                       # arbre d'ombrage, 3 m des façades
        a = _rr.uniform(0, 6.28); x, y = cx + math.cos(a) * R * .45, cy + math.sin(a) * R * .45; p = _VPt(x, y); z = sol(x, y)
        if z is not None and V_WALK.contains(p) and p.distance(V_BLD) > 3.6 and p.distance(V_BAD) > 1 and not any(f.distance(p) < 1.2 for f in _foots) and not p.buffer(1.2).intersects(V_DOOR):
            dressing.append({'kind': 'tree_oak_small_a', 'x': round(x, 3), 'y': round(y, 3), 'z': round(z, 3), 'yaw': round(_rr.uniform(0, 360), 1), 'scale': .8, 'solid': True, 'h': 0, 'arm': False, 'long': False, 'w': 0, 'dp': 0})
            _foots.append(p.buffer(.4)); _grid2.setdefault((int(x // 10), int(y // 10)), []).append(p.buffer(.4)); vst['arbre de placette'] += 1; break
    for q in range(3):
        a = _rr.uniform(0, 6.28); pose_pres('banc_pierre' if q else 'banc_lattes', cx + math.cos(a) * R * .7, cy + math.sin(a) * R * .7, a + math.pi / 2 + math.pi, rmax=R * .4, step=.4, passage=False)
    if k % 2 == 0: pose_pres('terrasse_bistro', cx + R * .4, cy - R * .4, rmax=R * .5, step=.4); pose_pres('terrasse_bistro', cx + R * .1, cy - R * .5, rmax=R * .5, step=.4)
# 2) venelles : lanternes au mur, pots au pied des façades, plaque de rue
_vb = [(b, f) for b, f in zip(val_bld, _pfeet)]; _vt = _VT([f for _, f in _vb]); _nl = 0
def _facade_pres(x, y, r):
    best = None
    for i in _vt.query(_VPt(x, y).buffer(r)):
        b = _vb[i][0]
        if b['kind'] != 'plan': continue
        c, s_ = math.cos(b['rot']), math.sin(b['rot']); dx, dy = x - b['x'], y - b['y']; u = c * dx + s_ * dy; v = -s_ * dx + c * dy
        if v > -b['d'] / 2: continue             # seulement la façade avant
        dist = -b['d'] / 2 - v
        if abs(u) < b['w'] / 2 - .5 and dist < r and (best is None or dist < best[0]): best = (dist, b, u)
    return best
for v in plan['venelles']:
    ln = _ML(v['points']); t = 5.0; side = 1
    while t < ln.length - 3:
        p0, p1 = ln.interpolate(t), ln.interpolate(t + .3); L = math.hypot(p1.x - p0.x, p1.y - p0.y) or 1; nx, ny = -(p1.y - p0.y) / L * side, (p1.x - p0.x) / L * side
        f = _facade_pres(p0.x + nx * v['width'] / 2 * .6, p0.y + ny * v['width'] / 2 * .6, 3.2)
        if f:
            _, b, u = f; c, s_ = math.cos(b['rot']), math.sin(b['rot']); u = max(-b['w'] / 2 + .45, min(b['w'] / 2 - .45, (1 if u > 0 else -1) * (b['w'] / 2 - .55))); vv = -b['d'] / 2 - .03
            x, y = b['x'] + c * u - s_ * vv, b['y'] + s_ * u + c * vv; z = sol(x + s_ * .4, y - c * .4)
            if z is not None and b['z1'] - z > 5 and not any(abs(q['x'] - x) < 2 and abs(q['y'] - y) < 2 for q in own):
                own.append({'m': 'lanterne_murale', 'x': round(x, 3), 'y': round(y, 3), 'z': round(z, 3), 'yaw': round(math.degrees(b['rot']) % 360, 2)}); vst['lanterne_murale'] += 1; _nl += 1
                if _nl % 2 == 0: _lum.append([round(x + s_ * .62, 3), round(y - c * .62, 3), round(z + 3.0, 3), 'warm'])
            t += 15.0; side = -side
        else: t += 2.5; side = -side
    for t in [3 + q * 4.5 for q in range(int((ln.length - 4) / 4.5))]:
        if _rr.random() < .35: continue
        p0, p1 = ln.interpolate(t), ln.interpolate(t + .3); L = math.hypot(p1.x - p0.x, p1.y - p0.y) or 1; sd = _rr.choice((-1, 1)); f = _facade_pres(p0.x - (p1.y - p0.y) / L * sd, p0.y + (p1.x - p0.x) / L * sd, 3.5)
        if not f: continue
        _, b, u = f; c, s_ = math.cos(b['rot']), math.sin(b['rot']); vv = -b['d'] / 2 - .62; x, y = b['x'] + c * u - s_ * vv, b['y'] + s_ * u + c * vv
        m = 'banc_pierre' if _rr.random() < .14 else f'pots_fleurs_{_rr.randrange(3)}'; pose(m, x, y, b['rot'], passage=False, gap=.05)
    for e, done in ((1.6, 0), (ln.length - 1.6, 0)):             # plaque bleue sur poteau fin à chaque entrée
      for de in (0, 1.4, 2.8, 4.2, 6):
        if done: break
        e_ = e + (de if e < 5 else -de)
        q = ln.interpolate(e_); q2 = ln.interpolate(e_ + (.4 if e < 5 else -.4)); dx, dy = q2.x - q.x, q2.y - q.y; L = math.hypot(dx, dy) or 1; dx, dy = dx / L, dy / L
        for sd in (1, -1):
            for off in (v['width'] / 2 - .15, v['width'] / 2 + .2, v['width'] / 2 + .6):
                x, y = q.x - dy * sd * off, q.y + dx * sd * off; p = _VPt(x, y).buffer(.12); z = sol(x, y)
                if done or z is None or not V_WALK.contains(p) or p.intersects(V_DOOR) or p.intersects(V_BLD) or any(p.intersects(o) for o in _near_own(p)) or len(_ot.query(p, predicate='intersects')): continue
                nm = tex_material('pl_' + ''.join(ch for ch in v['name'].lower() if ch.isalnum())[:28], img_plate(v['name']), .35); b, c = Batch(), Batch(); pole(b, c, 2.65, .03); panel(b, rect(.9, .25), 2.5, nm, y0=-.035); place(b, x, y, z, face_rot(-dx, -dy), c)
                _foots.append(p); _grid2.setdefault((int(x // 10), int(y // 10)), []).append(p); vst['plaque de venelle'] += 1; done = True
# boulevard planté : alignement d'arbres tous les 12 m, un banc sur trois intervalles
for q in plan['routes']:
    if q['width'] < 20: continue
    ln = _ML([p[:2] for p in q['points']]); t = 6.0; k = 0
    while t < ln.length - 6:
        p = ln.interpolate(t); p2 = ln.interpolate(t + .4); z = sol(p.x, p.y); d_ = p.buffer(1.6)
        if z is not None and V_WALK.contains(d_) and not any(d_.intersects(o) for o in _near_own(d_)) and not len(_ot.query(d_, predicate='intersects')):
            k += 1
            if k % 4 == 3: pose('banc_lattes', p.x, p.y, math.atan2(p2.y - p.y, p2.x - p.x) + (math.pi if k % 8 == 3 else 0), passage=False); t += 5; continue
            dressing.append({'kind': 'tree_oak_medium_a', 'x': round(p.x, 3), 'y': round(p.y, 3), 'z': round(z, 3), 'yaw': round(_rr.uniform(0, 360), 1), 'scale': round(_rr.uniform(.85, 1.0), 3), 'solid': True, 'h': 0, 'arm': False, 'long': False, 'w': 0, 'dp': 0}); _foots.append(p.buffer(.4)); _grid2.setdefault((int(p.x // 10), int(p.y // 10)), []).append(p.buffer(.4)); vst['arbre de boulevard'] += 1; t += 9
        t += 2.5
# 3) grands lieux de l'île et des parcs
def au_vert(m, x, y, rot, rmax=30):
    for r in range(0, rmax + 1, 2):
        for q in range(max(1, r * 2)):
            a = 2 * math.pi * q / max(1, r * 2); xx, yy = x + r * math.cos(a), y + r * math.sin(a); f = _fp_own(m, xx, yy, rot)
            keep = [d for d in dressing if _is_veg(d['kind']) and f.buffer(1.0).contains(_VPt(d['x'], d['y']))]
            if len(keep) > 6: continue
            old = globals()['_ot']; globals()['_ot'] = _VT([o for o in _obs if not any(o.contains(_VPt(d['x'], d['y'])) for d in keep)]) if keep else old
            ok = pose(m, xx, yy, rot, on='green', gap=.5, passage=False); globals()['_ot'] = old
            if ok:
                ids = {id(d) for d in keep}; dressing[:] = [d for d in dressing if id(d) not in ids]; return xx, yy
    vst['non posé ' + m] += 1; return None
for m, x, y, r in (('kiosque_musique', -130, -62, 0), ('aire_jeux', 20, -72, .3), ('petanque', -210, -66, 0), ('petanque', 210, 262, 1.2), ('aire_jeux', 222, 240, .8), ('petanque', -270, -318, .4), ('aire_jeux', 146, -326, 0),
                   *[('table_pique_nique', x_, y_, x_ * .1) for x_, y_ in ((-160, -100), (-148, -104), (-90, -92), (60, -62), (74, -58), (120, -52), (190, -50), (-236, -62), (-20, -30), (30, -12), (230, 258), (-262, 226))]): au_vert(m, x, y, r)
for k in range(9): au_vert(('potager', 'cabanon', 'potager')[k % 3], -262 + (k % 3) * 7.5, -100 - (k // 3) * 6 + 8, .02 if k % 3 != 1 else math.pi, 10)      # jardins familiaux de l'île
# 4) jardins clos derrière les maisons : murs enduits chaperonnés, portillon, potager, linge, table
_vois = _VUn([V_WALK, V_BAD]).buffer(.12); _shp_.prepare(_vois); _jard = []; _jg = {}
_ownT = _VT(_foots)
def _libre_j(P):
    x0, y0, x1, y1 = P.bounds
    return not any(P.intersects(o) for i in range(int(x0 // 12) - 1, int(x1 // 12) + 2) for j in range(int(y0 // 12) - 1, int(y1 // 12) + 2) for o in _jg.get((i, j), ()))
_nb = len(plan['buildings'])
for i, b in enumerate(val_bld[:_nb]):
    rec = plan['buildings'][i]
    if i < plan['manifest']['landmark_count'] or b['kind'] != 'plan' or rec['use'] in ('fuel', 'industrial') or b['w'] > 18: continue
    c, s_ = math.cos(b['rot']), math.sin(b['rot']); W = b['w']; T = lambda u, v: (b['x'] + c * u - s_ * v, b['y'] + s_ * u + c * v); ok = None
    for D in (9, 7.5, 6, 4.8, 3.6):
        P = _VPo([T(-W / 2, b['d'] / 2 + .05), T(W / 2, b['d'] / 2 + .05), T(W / 2, b['d'] / 2 + D), T(-W / 2, b['d'] / 2 + D)]); g = P.buffer(.18, join_style='mitre')
        if g.intersects(_vois) or any(_pfeet[j].intersects(P.buffer(.05)) for j in _ptree.query(g) if j != i) or len(_ownT.query(g, predicate='intersects')) or not _libre_j(g) or not _VERT.contains(g): continue
        ok = (D, P); break
    if not ok: continue
    D, P = ok; mm = 'terracotta' if b['y'] < -100 else 'stone'; ep = .20; hm = _rr.choice((1.5, 1.7, 1.9)); v0 = b['d'] / 2; gate = _rr.uniform(-W / 2 + 1.2, W / 2 - 1.2) if W > 3.2 else None
    segs = [((-W / 2 + ep / 2, v0), (-W / 2 + ep / 2, v0 + D)), ((W / 2 - ep / 2, v0), (W / 2 - ep / 2, v0 + D))] + ([((-W / 2, v0 + D - ep / 2), (gate - .5, v0 + D - ep / 2)), ((gate + .5, v0 + D - ep / 2), (W / 2, v0 + D - ep / 2))] if gate is not None else [((-W / 2, v0 + D - ep / 2), (W / 2, v0 + D - ep / 2))])
    for (u0, w0), (u1, w1) in segs:
        L = math.hypot(u1 - u0, w1 - w0); n = max(1, round(L / 2.2)); a = b['rot'] + math.atan2(w1 - w0, u1 - u0)
        for k in range(n):
            um, wm = u0 + (u1 - u0) * (k + .5) / n, w0 + (w1 - w0) * (k + .5) / n; x, y = T(um, wm); e0, e1 = T(u0 + (u1 - u0) * k / n, w0 + (w1 - w0) * k / n), T(u0 + (u1 - u0) * (k + 1) / n, w0 + (w1 - w0) * (k + 1) / n); zz = [q for q in (sol(*e0), sol(*e1), sol(x, y)) if q is not None]
            if not zz: continue
            lo, hi = min(zz) - .25, max(zz) + hm; box(x, y, (lo + hi) / 2, L / n + .01, ep, hi - lo, 'souche', a, True); box(x, y, hi + .035, L / n + .02, ep + .12, .07, mm, a)
        x, y = T((u0 + u1) / 2, (w0 + w1) / 2); murs.append(_Vtr(_Vrot(_Vbox(-L / 2, -ep / 2, L / 2, ep / 2), math.degrees(a), origin=(0, 0)), x, y))
    if gate is not None:      # portillon en bois peint
        x, y = T(gate, v0 + D - ep / 2); z = sol(x, y); box(x, y, z + .62, .96, .05, 1.1, 'dev_vert' if i % 2 else 'dev_bleu', b['rot'], True)
    ob = P.buffer(.18); x, y = P.centroid.coords[0]; vst['jardin clos'] += 1; _jg.setdefault((int(x // 12), int(y // 12)), []).append(P.buffer(-.05)); ring = P.exterior.buffer(.55)
    _jard.append(P.buffer(.6))
    inn = P.buffer(-.45); items = _rr.sample(['potager', 'corde_linge', 'table_pique_nique', 'terrasse_bistro', 'pots_fleurs_0', 'pots_fleurs_1', 'cabanon'], 3)
    for m in items:
        for t in range(7):
            u, w = _rr.uniform(-W / 2 + .8, W / 2 - .8), _rr.uniform(v0 + .8, v0 + D - .8); x, y = T(u, w); r_ = b['rot'] + _rr.choice((0, math.pi / 2, math.pi)); f = _fp_own(m, x, y, r_)
            if inn.contains(f) and (gate is None or f.distance(_VPt(*T(gate, v0 + D - .2))) > 1.0) and pose(m, x, y, r_, on='green', gap=.02, passage=False): break
_jt = _VT(_jard)      # végétation et objets du catalogue pris dans un mur ou un petit jardin : retirés
dressing[:] = [d for d in dressing if not ((_is_tree(d['kind']) or d['kind'] in _BUSH or d['kind'] in _CR) and len(_jt.query(_VPt(d['x'], d['y']), predicate='intersects')))]
(OUT / 'landmark_lights.json').write_text(json.dumps(json.loads((OUT / 'landmark_lights.json').read_text()) + _lum))
print('RECOINS', {k: v for k, v in vst.items() if k in ('jardin clos', 'lanterne_murale', 'plaque de venelle', 'arbre de boulevard', 'arbre de placette', 'puits', 'kiosque_musique', 'aire_jeux', 'petanque', 'potager', 'cabanon', 'corde_linge', 'table_pique_nique', 'banc_pierre', 'pots_fleurs') or k.startswith(('non posé k', 'non posé a', 'non posé p'))}, 'lumières', len(_lum), flush=True)
