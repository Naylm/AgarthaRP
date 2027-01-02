# Estuaire vivant (v65) : repères visibles de loin, quais, guinguette, réseau électrique, fresques (exécuté par ville2026.py après abords.py).
# Sources d'inspiration : port de Paimbœuf (phare sur jetée, estacades, tours de balisage), Trentemoult (poulies de grenier contre les crues,
# palmiers rapportés par les capitaines), grues Titan de Nantes. Tous les modèles et toutes les images sont originaux.
import numpy as _vnp
_vr = random.Random(65); _vc = Counter(); reperes = []; _lum65 = []
for n_, c_, r_, m_ in (('m_grue', (.34, .085, .035), .5, .3), ('m_balise_rouge', (.52, .025, .02), .45, .1), ('m_balise_verte', (.02, .26, .10), .45, .1), ('m_filet', (.05, .20, .19), .95, 0), ('m_cordage', (.48, .38, .23), .95, 0),
                       ('m_beton_poteau', (.50, .49, .46), .9, 0), ('m_tole', (.40, .42, .43), .5, .6), ('leaf_light_palme', (.10, .19, .045), .8, 0), ('m_fibre_palme', (.17, .105, .055), .98, 0), ('lum_guirlande', (1, .70, .32), .4, 0), ('lum_phare', (1, .93, .75), .3, 0), ('m_phare_vert', (.02, .22, .12), .4, .1)):
    material(n_, c_, r_, m_)

def _oter_deco(zone):
    """retire la végétation basse et les arbres que l'ouvrage remplace"""
    n = len(dressing); dressing[:] = [d for d in dressing if not (_is_veg(d['kind']) and zone.contains(_VPt(d['x'], d['y'])))]; return n - len(dressing)
def _tous_libres(f, arbres=12):
    g = f.buffer(.4)
    if g.intersects(V_BLD) or g.intersects(V_BAD) or g.intersects(V_DOOR) or any(g.intersects(o) for o in _near_own(g)): return False
    dur = [d for d in dressing if (_is_tree(d['kind']) or d['kind'] in _CR) and g.contains(_VPt(d['x'], d['y']))]
    return all(_is_veg(d['kind']) for d in dur) and len(dur) <= arbres and not any(g.contains(_VPt(p[1], p[2])) for p in placed)
def _reserver(nom, f, z):
    _foots.append(f); x0, y0, x1, y1 = f.bounds
    for i in range(int(x0 // 10), int(x1 // 10) + 1):
        for j in range(int(y0 // 10), int(y1 // 10) + 1): _grid2.setdefault((i, j), []).append(f)
    reperes.append({'nom': nom, 'pied': [list(c) for c in f.exterior.coords[:-1]], 'z': round(z, 3)}); _vc[nom] += 1
def ouvrage(nom, b, boites, x, y, z, rot, f):
    visual[tile(x, y)].add(b, x, y, z, rot); c = Batch()
    for q in boites: c.box(*q, 'concrete')
    if c.f: collision[tile(x, y)].add(c, x, y, z, rot)
    if f is not None: _reserver(nom, f, z)
def _rect65(x, y, rot, x0, y0, x1, y1): return _Vtr(_Vrot(_Vbox(x0, y0, x1, y1), math.degrees(rot), origin=(0, 0)), x, y)

# ------------------------------------------------------------------ grue de port à flèche horizontale
def grue_port():
    b = Mod(); M = 'm_grue'; L = lambda p, q, r=.07: b.tube([p, q], r, M, 4, caps=False)
    def treillis(z0, z1, a0, a1, n, r=.13):
        q = lambda k: ((z0 + (z1 - z0) * k / n), a0 + (a1 - a0) * k / n); C = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for sx, sy in C: L((sx * a0, sy * a0, z0), (sx * a1, sy * a1, z1), r)
        for k in range(n):
            (za, aa), (zb, ab) = q(k), q(k + 1)
            for i in range(4):
                (x0, y0), (x1, y1) = C[i], C[(i + 1) % 4]; L((x0 * ab, y0 * ab, zb), (x1 * ab, y1 * ab, zb)); L((x0 * aa, y0 * aa, za), (x1 * ab, y1 * ab, zb)) if k % 2 else L((x1 * aa, y1 * aa, za), (x0 * ab, y0 * ab, zb))
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box(sx * 4, sy * 4, .35, 1.5, 1.5, 1.3, 'concrete'); b.tube([(sx * 4, sy * 4, 1), (sx * 2.1, sy * 2.1, 9)], .26, M, 6)
    for z, a in ((3.4, 3.43), (6.3, 2.74)):
        for i in range(4): C = ((-a, -a), (a, -a), (a, a), (-a, a)); L((*C[i], z), (*C[(i + 1) % 4], z), .12)
    for s in (-1, 1): L((-4 * s, -4, 1), (3.43 * s, -3.43, 3.4), .09); L((-4 * s, 4, 1), (3.43 * s, 3.43, 3.4), .09); L((-4, -4 * s, 1), (-3.43, 3.43 * s, 3.4), .09); L((4, -4 * s, 1), (3.43, 3.43 * s, 3.4), .09)
    b.box(0, 0, 9.15, 5.2, 5.2, .3, M); treillis(9.3, 24, 2.0, 1.55, 7)
    for k in range(4): a = 2.58; C = ((-a, -a), (a, -a), (a, a), (-a, a)); [L((*C[k], z), (*C[(k + 1) % 4], z), .03) for z in (9.85, 10.4)]
    b.lathe([(2.3, 24), (2.3, 24.5), (1.9, 24.5), (1.9, 25.1)], 'metal_dark', 20)
    # flèche : poutre en treillis de 34 m, contrepoids, cabine, tirants
    for y in (-1, 1):
        for z in (25.3, 27.3): L((-11, y, z), (23 if z < 26 else 20.5, y, z), .14)
        for k in range(17):
            x0 = -11 + k * 2; L((x0, y, 25.3), (x0 + 1, y, 27.3)); L((x0 + 1, y, 27.3), (min(x0 + 2, 23), y, 25.3))
    for k in range(18): x0 = -11 + k * 2; L((x0, -1, 25.3), (x0, 1, 25.3)); L((min(x0, 20), -1, 27.3), (min(x0, 20), 1, 27.3))
    treillis(27.3, 33, 1.0, .25, 3, .11)
    for y in (-.25, .25): L((0, y, 33), (16, y * 4, 27.3), .05); L((0, y, 33), (-10, y * 4, 27.3), .05)
    b.box(-9.2, 0, 24.5, 3.0, 2.4, 1.9, 'concrete'); b.box(-5.2, 0, 28.3, 4.2, 2.3, 1.9, 'm_tole'); b.box(-5.2, 0, 29.33, 4.5, 2.6, .12, 'metal_dark')
    b.box(2.9, -1.9, 24.3, 1.7, 1.6, 2.0, 'm_tole'); b.box(3.77, -1.9, 24.6, .05, 1.4, 1.1, 'win_dark'); b.box(2.9, -2.72, 24.6, 1.4, .05, 1.1, 'win_dark')
    b.box(14, 0, 25.05, 1.6, 2.4, .35, 'metal_dark')
    for s in (-.25, .25): b.tube([(14, s, 25), (14, s * .5, 14.4)], .025, 'metal_dark', 4, caps=False)
    b.box(14, 0, 14.1, .5, .35, .7, M); b.tube(arc(14, 13.45, .24, 90, -200, 9), .05, 'metal_dark', 6)
    for k in range(44): b.box(-1.75, -2.2, 1.1 + k * .18 + .8, .4, .03, .03, 'metal_dark') if k % 2 == 0 else None
    return b
# ------------------------------------------------------------------ petit phare en granit (7,2 m, comme au bord de la Loire)
def phare():
    b = Mod(); b.lathe([(1.75, -.1), (1.75, .28), (1.38, .30), (1.32, .62), (1.16, .74), (1.04, 4.75), (1.10, 4.85), (1.34, 5.0), (1.42, 5.02), (1.42, 5.16)], 'm_blanc_laque', 28)
    b.lathe([(1.76, -.3), (1.76, .24)], 'quay_granite', 28); b.lathe([(.74, 5.16), (.74, 5.62)], 'm_phare_vert', 20)
    b.lathe([(.66, 5.62), (.66, 6.42)], 'glass_light', 16); b.lathe([(.20, 5.62), (.26, 5.8), (.26, 6.2), (.20, 6.4)], 'lum_phare', 12)
    for k in range(8): t = k * _m.pi / 4; b.tube([(.68 * _m.cos(t), .68 * _m.sin(t), 5.62), (.68 * _m.cos(t), .68 * _m.sin(t), 6.42)], .025, 'm_phare_vert', 5)
    b.lathe([(.86, 6.42), (.84, 6.50), (.60, 6.82), (.16, 7.02), (.14, 7.14), (0, 7.24)], 'm_phare_vert', 20); b.tube([(0, 0, 7.2), (0, 0, 7.9)], .015, 'm_bronze', 5)
    for k in range(14): t = k * _m.pi / 7; b.tube([(1.34 * _m.cos(t), 1.34 * _m.sin(t), 5.16), (1.34 * _m.cos(t), 1.34 * _m.sin(t), 5.95)], .016, 'm_phare_vert', 4)
    for z in (5.55, 5.95): b.ring(0, 0, z, 1.34, .018, 'm_phare_vert', 'z', 28, 5)
    b.box(0, -1.13, 1.62, .86, .22, 1.98, 'm_phare_vert'); b.box(0, -1.17, 1.60, 1.06, .16, .10, 'stone') if False else None
    for s in (-1, 1): b.box(s * .52, -.98, 1.66, .18, .46, 2.12, 'promenade_stone')
    b.box(0, -.98, 2.80, 1.26, .48, .20, 'promenade_stone'); b.box(0, -1.62, .36, 1.3, .5, .16, 'promenade_stone'); b.box(0, -1.08, 3.75, .34, .10, .55, 'win_dark'); return b
# ------------------------------------------------------------------ château d'eau en béton (31 m) avec antennes
def chateau_eau():
    b = Mod(); b.lathe([(3.3, -.6), (3.3, .1), (2.75, .2), (2.35, 6), (2.25, 15), (2.5, 19), (3.6, 21.6), (5.6, 24.4), (6.7, 26.2), (6.9, 26.5), (6.9, 29.3), (6.6, 29.6), (4.4, 30.3), (1.2, 30.7), (0, 30.75)], 'beton_clair', 40)
    for k in range(20): t = k * _m.pi / 10; r = 6.93; b.tube([(r * _m.cos(t), r * _m.sin(t), 26.5), (r * _m.cos(t), r * _m.sin(t), 29.3)], .09, 'beton_clair', 4)
    b.box(0, -2.68, 1.25, 1.0, .25, 2.2, 'm_tole'); b.box(0, -2.9, .1, 1.6, .7, .2, 'concrete')
    for z in (8, 13, 18): b.box(0, -2.28 if z < 16 else -2.42, z, .3, .12, .9, 'win_dark')
    for t in (.4, 2.5, 4.6):
        x, y = 5.4 * _m.cos(t), 5.4 * _m.sin(t); b.tube([(x, y, 29.9), (x, y, 33.2)], .05, 'm_alu', 6)
        for dz in (0, .0): b.box(x + .16 * _m.cos(t), y + .16 * _m.sin(t), 32.4, .28, .16, 1.5, 'm_blanc_laque')
    b.tube([(0, 0, 30.7), (0, 0, 34.5)], .04, 'm_alu', 6); b.ring(0, 0, 30.9, 6.2, .025, 'm_alu', 'z', 32, 4); b.ring(0, 0, 30.4, 6.2, .025, 'm_alu', 'z', 32, 4)
    for k in range(16): t = k * _m.pi / 8; b.tube([(6.2 * _m.cos(t), 6.2 * _m.sin(t), 29.75), (6.2 * _m.cos(t), 6.2 * _m.sin(t), 30.9)], .02, 'm_alu', 4)
    return b
# ------------------------------------------------------------------ guinguette : platelage, comptoir, guirlandes d'ampoules (aucun nom : au joueur de la reprendre)
def guinguette():
    b = Mod(); W, D = 15, 10; b.box(0, 0, .0, W, D, .36, 'deck'); b.box(0, -D / 2 - .2, -.05, 3.2, .42, .18, 'deck')
    b.box(0, 3.35, 1.45, 6.2, 2.3, 2.5, 'dev_bois'); b.box(0, 2.19, 1.72, 4.6, .04, 1.15, 'm_anthracite'); [b.box(0, 2.10, zz, 4.5, .18, .03, 'm_chene') for zz in (1.55, 1.95)]; [b.lathe([(.035, zz), (.04, zz + .16), (.015, zz + .22), (.015, zz + .28)], ('bottle' if k % 3 else 'm_phare_vert') if False else ('m_phare_vert', 'm_grue', 'm_marbre')[k % 3], 8, -2.1 + k * .2, 2.09) for zz in (1.565, 1.965) for k in range(22) if (k * 7 + int(zz * 10)) % 5]; b.box(0, 2.02, 1.08, 5.0, .5, .08, 'm_chene'); b.prism([(1.55, 2.66), (4.75, 2.66), (4.75, 2.80), (1.55, 3.12)], -3.5, 3.5, 'terracotta', 'm_chene')
    for s in (-1, 1): b.box(s * 2.45, 2.14, 1.72, .12, .12, 1.2, 'm_chene')
    for k in range(4): b.tube([(-1.8 + k * 1.2, 1.35, .18), (-1.8 + k * 1.2, 1.35, .84)], .035, 'm_anthracite', 6); b.lathe([(.19, .84), (.19, .90)], 'm_chene', 12, -1.8 + k * 1.2, 1.35)
    P = [(-7.2, -4.7), (0, -4.7), (7.2, -4.7), (7.2, 1.2), (-7.2, 1.2), (0, 2.0)]
    for x, y in P[:5]: b.tube([(x, y, .1), (x, y, 3.7)], .06, 'm_chene', 8)
    lam = []
    for (x0, y0), (x1, y1), h1 in [(P[i], P[j], 3.6) for i, j in ((0, 1), (1, 2), (2, 3), (4, 0), (0, 5), (1, 5), (2, 5), (3, 5), (4, 5))]:
        n = 12; h1 = 3.2 if (x1, y1) == P[5] else 3.6; q = [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, 3.6 + (h1 - 3.6) * k / n - .55 * 4 * (k / n) * (1 - k / n)) for k in range(n + 1)]
        b.tube(q, .010, 'm_caoutchouc', 3, caps=False)
        for k in range(1, n): b.crown(q[k][0], q[k][1], q[k][2] - .07, .045, .045, .055, 'lum_guirlande', 6)
    for x, y, r in ((-5, -2.9, .3), (-2.2, -2.2, 1.1), (2.4, -2.5, -.4), (5.2, -3, .8), (-5.2, .0, 2), (5, -.1, .1)): b.turned(MOBILIER['terrasse_bistro'][0](), x, y, .18, r)
    for s in (-1, 1): b.turned(MOBILIER['pots_fleurs_1'][0](), s * 2.3, -D / 2 + .5, .18, 0)
    for s in (-1, 1): b.box(s * W / 2 - s * .05, 0, .62, .06, D - 1, .06, 'm_chene'); [b.box(s * W / 2 - s * .05, -4.4 + k * 2.2, .40, .07, .07, .5, 'm_chene') for k in range(5)]
    return b
# ------------------------------------------------------------------ petits modèles
def casiers(v):
    def f():
        b = Mod(); q = random.Random(v)
        for k, (x, y, z, r) in enumerate(((-.55, 0, 0, .1), (.35, .05, 0, -.15), (-.1, .02, .42, .05)) if v == 0 else ((-.5, 0, 0, 0), (-.5, .02, .42, .2))):
            t = Mod(); a, c, h = .40, .26, .40
            for sx in (-1, 0, 1): t.tube([(sx * a, -c, .02), (sx * a, -c, h * .6), (sx * a, 0, h), (sx * a, c, h * .6), (sx * a, c, .02)], .012, 'm_rotin', 4, closed=True)
            for u, w in ((-c, .02), (c, .02), (-c, h * .6), (c, h * .6), (0, h)): t.tube([(-a, u, w), (a, u, w)], .011, 'm_rotin', 4)
            for s in (-1, 1): t.two([(s * a, -c, .02), (s * a, c, .02), (s * a, c, h * .6), (s * a, 0, h), (s * a, -c, h * .6)], 'm_toile_filet')
            for u0, w0, u1, w1 in ((-c, .02, -c, h * .6), (-c, h * .6, 0, h), (0, h, c, h * .6), (c, h * .6, c, .02)): t.two([(-a, u0, w0), (a, u0, w0), (a, u1, w1), (-a, u1, w1)], 'm_toile_filet')
            b.turned(t, x, y, z, r)
        if v == 1:                                          # filet en tas, bouées et caisse
            for k in range(3): b.crown(.45 + .06 * k, .02, .08 + .10 * k, .48 - .10 * k, .36 - .07 * k, .13, 'm_filet', 12)
            for k in range(5): t = q.uniform(0, 6.3); b.crown(.45 + .38 * _m.cos(t), .28 * _m.sin(t), .22, .07, .07, .07, 'm_orange_fruit', 8)
        for k in range(4): b.ring(1.05 if v == 0 else -1.1, -.02, .04 + k * .055, .24 - .012 * (k % 2), .028, 'm_cordage', 'z', 18, 5)
        return b
    return f
def stele_crue():
    b = Mod(); b.box(0, 0, .95, .46, .22, 1.9, 'promenade_stone'); b.box(0, 0, 1.94, .54, .30, .08, 'promenade_stone'); b.pic(0, -.113, .98, .34, 1.50, 'sg_crue'); return b
def poteau_elec():
    b = Mod(); a = len(b.v); b.prism([(-.15, -.3), (.15, -.3), (.09, 8.6), (-.09, 8.6)], -.10, .10, 'm_beton_poteau')
    b.box(0, 0, 8.25, .5, .10, .10, 'm_tole'); [b.lathe([(.035, 8.30), (.045, 8.36), (.03, 8.44)], 'm_marbre', 8, x, 0) for x in (-.20, .20)]; b.box(0, -.13, 1.5, .22, .10, .34, 'm_tole'); return b
def palmier():
    b = Mod(); q = random.Random(4); b.lathe([(.24, -.1), (.20, .25), (.16, .6), (.165, 1.6), (.19, 2.7), (.20, 3.15), (.11, 3.45)], 'm_fibre_palme', 12)
    for k in range(70): t = q.uniform(0, 6.28); z = q.uniform(.4, 3.1); b.tube([(.16 * _m.cos(t), .16 * _m.sin(t), z), (.27 * _m.cos(t + .2), .27 * _m.sin(t + .2), z + q.uniform(.10, .2))], .012, 'm_fibre_palme', 3)
    for k in range(34):                                     # palmes en éventail (palmier de Chine, rustique sur la façade atlantique)
        t = k * 2.39996; e = _m.radians(82 - k * 3.6); c, s = _m.cos(t), _m.sin(t); L = .62 + .012 * k; o = Vector((.10 * c, .10 * s, 3.35)); d = Vector((c * _m.cos(e), s * _m.cos(e), _m.sin(e))); m = o + d * L
        b.tube([tuple(o), tuple(m)], .013, 'leaf_light_palme', 3, caps=False); u = Vector((-s, c, 0)); w = d.cross(u)
        for j in range(15):
            a = _m.radians(-112 + 224 * j / 14); g = d * _m.cos(a) + u * _m.sin(a); R_ = .58 * (.72 + .28 * _m.cos(a * .8)); p1 = m + g * R_ * .6 + w * .03; p2 = m + g * R_ + Vector((0, 0, -.14)); h = g.cross(w).normalized() * .026
            i = len(b.v); b.v += [tuple(m), tuple(p1 - h), tuple(p2), tuple(p1 + h)]; b.face([i, i + 1, i + 2, i + 3], 'leaf_light_palme', [(0, 0), (1, 0), (1, 1), (0, 1)])
    return b
material('m_bache_chantier', (.235, .345, .29), .95, 0); material('m_toile_filet', (.045, .17, .15), .95, 0)
_im = Image.new('RGB', (272, 1200), (238, 236, 226)); _d = ImageDraw.Draw(_im); _f1, _f2 = font(40), font(30); _d.rectangle((6, 6, 265, 1193), outline=(20, 60, 120), width=8); centered(_d, 'CRUES', _f1, 136, 56, (20, 60, 120))
for k in range(0, 41): _d.line([(16, 1160 - k * 25), (16 + (70 if k % 5 == 0 else 34), 1160 - k * 25)], fill=(30, 30, 34), width=5)
for h_, t_ in ((1.42, '1910'), (1.20, '1936'), (.98, '1872'), (.66, '1982')): _y = 1160 - int(h_ * 700); _d.rectangle((96, _y - 22, 256, _y + 22), fill=(20, 60, 120)); centered(_d, t_, _f2, 176, _y, (250, 250, 248))
tex_material('sg_crue', _im, .35)
MOBILIER.update({'casiers_0': (casiers(0), [(0, 0, .4, 1.9, .6, .8)], 1.3), 'casiers_1': (casiers(1), [(0, 0, .3, 1.9, .7, .6)], 1.3), 'stele_crue': (stele_crue, [(0, 0, .95, .46, .22, 1.9)], .4),
                 'poteau_elec': (poteau_elec, [(0, 0, 4.2, .2, .3, 8.4)], .25), 'palmier': (palmier, [(0, 0, 1.6, .4, .4, 3.4)], 1.0)})
_DIM['palmier'] = (-.3, -.3, .3, .3); _DIM['poteau_elec'] = (-.16, -.12, .16, .12); _fun = Counter()

# ================================================================== placement
# grue : pointe ouest de l'île, vue des deux rives et des deux ponts
def _chercher(x, y, rmax, test):
    for r in range(0, rmax + 1, 2):
        for k in range(max(1, r * 2)):
            t = 2 * math.pi * k / max(1, r * 2); X, Y = x + r * math.cos(t), y + r * math.sin(t); v = test(X, Y)
            if v is not None: return X, Y, v
def _plat(f, dz):
    zs = [sol(*c) for c in list(f.exterior.coords)[:-1] + [f.centroid.coords[0]]]
    return None if any(z is None for z in zs) or max(zs) - min(zs) > dz else max(zs)
_GR = .35
def _t(X, Y):
    f = _rect65(X, Y, _GR, -4.9, -4.9, 4.9, 4.9)
    return _plat(f, .9) if V_GREEN.contains(f) and f.distance(V_WATER) > 2 and f.distance(V_BLD) > 5 and not f.intersects(V_WALK) and _tous_libres(f) else None
q_ = _chercher(-356, -82, 46, _t)
if q_:
    X, Y, z = q_; f = _rect65(X, Y, _GR, -4.9, -4.9, 4.9, 4.9); _oter_deco(f.buffer(1.5)); _oter_deco(_rect65(X, Y, _GR, 11, -3, 17, 3))
    ouvrage('grue', grue_port(), [(sx * 3.9, sy * 3.9, 2, 1.5, 1.5, 4.2) for sx in (-1, 1) for sy in (-1, 1)] + [(0, 0, 9.15, 5.2, 5.2, .3)], X, Y, z, _GR, f); _lum65 += [[round(X, 2), round(Y, 2), round(z + 11, 2), 'cool']]
# château d'eau : point haut de la ceinture verte nord
_cand = sorted(((-H(x, y), x, y) for x in range(-330, 260, 10) for y in range(376, 416, 4)))
for _, x, y in _cand:
    f = _VPt(x, y).buffer(3.4, 6)
    if V_GREEN.contains(f) and f.distance(V_BLD) > 9 and f.distance(V_ROAD) > 9 and not f.intersects(V_WALK) and _plat(f, 1.1) is not None and _tous_libres(f):
        r_ = 0; _oter_deco(_VPt(x, y).buffer(8)); ouvrage("château d'eau", chateau_eau(), [(0, 0, 10, 4.2, 4.2, 20.5), (0, 0, 27.5, 10, 10, 6)], x, y, _plat(f, 1.1), r_, f); break
# phare au bout d'une jetée en granit, rive sud
_obst = _VUn([_VPt(p[1], p[2]).buffer(1.5) for p in placed] + [V_ROAD])
for (p, q, (nx, ny)) in sorted(quay_runs, key=lambda r: abs(r[0][0] + 150) + abs(r[0][1] + 178) * 1.0):
    x0, y0 = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; J = 17.0; ang = math.atan2(ny, nx); jet = _rect65(x0, y0, ang, .3, -1.7, J, 1.7); tete = _VPt(x0 + nx * (J - .6), y0 + ny * (J - .6)).buffer(2.9, 6)
    if y0 > -120: continue
    w_ = [math.dist(p, q) < .8, not V_WATER.buffer(.5).contains(jet), not V_WATER.contains(tete.buffer(5)), jet.union(tete.buffer(4)).intersects(_obst), abs(x0 + 60) < 30 or abs(x0 + 330) < 30]; _fun.update(f'jetée {k}' for k, v_ in enumerate(w_) if v_); _fun['jetée essais'] += 1
    if any(w_): continue
    zt = H(x0, y0) - .045; s = tile(x0, y0)
    for dz, mat, w, L0, h in ((0, 'quay_granite', 3.4, .0, zt - BED_Z - .18), (1, 'promenade_stone', 3.7, .0, .18)):
        zc = (BED_Z + zt - .18) / 2 if dz == 0 else zt - .09; box(x0 + nx * (L0 + J) / 2, y0 + ny * (L0 + J) / 2, zc, J, w, h, mat, ang, True)
    b = Mod(); b.lathe([(3.0, BED_Z), (2.8, zt - .18)], 'quay_granite', 20); b.lathe([(2.95, zt - .18), (2.95, zt + .02)], 'promenade_stone', 20); hx, hy = x0 + nx * (J - .6), y0 + ny * (J - .6)
    visual[s].add(b, hx, hy, 0, ang); collision[s].add(b, hx, hy, 0, ang); phr = ang - math.pi / 2 + math.pi
    visual[s].add(phare(), hx, hy, zt + .02, ang - math.pi / 2); c = Batch(); c.cylinder(0, 0, 2.6, 1.3, 5.2, 'concrete', 12); collision[s].add(c, hx, hy, zt + .02, 0)
    for u in (4, 9.5):
        for sd in (-1, 1): prop('bitte_amarrage', x0 + nx * u - ny * sd * 1.45, y0 + ny * u + nx * sd * 1.45, zt, ang, .6, 'Jetée')
    _vc['phare'] += 1; _JETEE = jet.union(tete); _lum65 += [[round(hx, 2), round(hy, 2), round(zt + 6.6, 2), 'warm']]; print('PHARE', round(hx), round(hy), round(zt, 2)); break
else: _JETEE = _VPt(0, 9999).buffer(1)
# guinguette : rive de l'île tournée vers le bourg
_GA = .12
def _t(X, Y):
    f = _rect65(X, Y, _GA, -7.7, -5.6, 7.7, 5.1)
    return _plat(f, .55) if V_GREEN.contains(f) and not f.intersects(V_WALK) and f.distance(V_WATER) > 2 and _tous_libres(f, 8) else None
q_ = _chercher(-128, -108, 40, _t)
if q_:
    X, Y, z = q_; f = _rect65(X, Y, _GA, -7.7, -5.6, 7.7, 5.1); _oter_deco(f.buffer(1)); ouvrage('guinguette', guinguette(), [(0, 0, 0, 15, 10, .36), (0, 3.35, 1.45, 6.2, 2.3, 2.5), (0, 2.02, .6, 5, .5, 1.0)], X, Y, z + .02, _GA, f)
    c, s_ = math.cos(_GA), math.sin(_GA); _lum65 += [[round(X + c * u - s_ * v, 2), round(Y + s_ * u + c * v, 2), round(z + 2.9, 2), 'warm'] for u, v in ((-4.5, -2), (4.5, -2), (0, .8))]
# balises de chenal : bouées rouges cylindriques (bâbord) et vertes coniques (tribord), jamais sous un pont
def bouee(v):
    b = Mod(); m = 'm_balise_rouge' if v else 'm_balise_verte'; b.lathe([(.35, -.5), (.95, -.25), (1.0, .18), (.85, .30), (.30, .36)], m, 20); b.lathe([(.96, .10), (1.02, .12), (1.02, .20), (.96, .22)], 'm_caoutchouc', 20)
    for k in range(4): t = k * _m.pi / 2 + .4; b.tube([(.55 * _m.cos(t), .55 * _m.sin(t), .32), (.20 * _m.cos(t), .20 * _m.sin(t), 2.1)], .035, m, 6)
    b.ring(0, 0, 1.2, .385, .025, m, 'z', 16, 5); b.lathe([(.24, 2.1), (.24, 2.16)], m, 14)
    b.lathe([(.22, 2.3), (.22, 2.78)], m, 14) if v else b.lathe([(.26, 2.3), (0, 2.85)], m, 14); b.tube([(0, 0, 2.1), (0, 0, 2.3)], .03, 'm_alu', 6); return b
_pont = _us('bridge').buffer(16)
for x in range(-420, 440, 62):
    for yc, nom in (((_nm(x) + _icm(x)) / 2, 'nord'), ((_sm(x) + _icm(x)) / 2, 'sud')):
        v = (x // 62) % 2
        for dy in (9, -9) if v else (-9, 9):
            p_ = _VPt(x, yc + dy)
            if V_WATER.contains(p_.buffer(6)) and not _pont.contains(p_) and _JETEE.distance(p_) > 9 and _obst.distance(p_) > 5:
                t = _vr.uniform(0, 6.3); visual[tile(x, p_.y)].add(bouee(v), x, p_.y, WATER_Z, t); c = Batch(); c.cylinder(0, 0, .5, .95, 2, 'concrete', 10); collision[tile(x, p_.y)].add(c, x, p_.y, WATER_Z, 0); _vc['bouée'] += 1; break
# quais : casiers, filets et cordages contre la bordure, stèles de crue
_qi = 0; _dern = []
for (p, q, (nx, ny)) in quay_runs:
    x0, y0 = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    if any(math.hypot(x0 - a, y0 - b_) < 30 + 45 * ((x0 * .37) % 1) for a, b_ in _dern): continue
    r_ = math.atan2(ny, nx) - math.pi / 2
    for dd in (1.1, 1.4, 1.8):
        m = 'stele_crue' if _qi % 7 == 3 else f'casiers_{_vr.randint(0, 1)}'
        if pose(m, x0 - nx * dd, y0 - ny * dd, r_ + (_vr.uniform(-.25, .25) if m != 'stele_crue' else 0), passage=False, gap=.25): _qi += 1; _dern.append((x0, y0)); break
# palmiers des capitaines : jardins des maisons du quai Sud
for b in val_bld:
    if _vc['palmier'] >= 12 or not -235 < b['y'] < -125 or b['w'] < 10: continue
    c, s_ = math.cos(b['rot']), math.sin(b['rot'])
    for u, v in ((b['w'] / 2 - 1.5, -b['d'] / 2 - 3.6), (-b['w'] / 2 + 1.5, -b['d'] / 2 - 3.6), (b['w'] / 2 + 3.4, 0), (-b['w'] / 2 - 3.4, 0), (b['w'] / 2, b['d'] / 2 + 4)):
        X, Y = b['x'] + c * u - s_ * v, b['y'] + s_ * u + c * v
        if V_BLD.distance(_VPt(X, Y)) > 3 and pose('palmier', X, Y, _vr.uniform(0, 6.3), on='green', gap=.6, passage=False): _vc['palmier'] += 1; break
# réseau électrique aérien du bourg : poteaux en béton et câbles tendus, hors des toits et des houppiers
_houp = [(_VPt(d['x'], d['y']), _RC(d) if '_RC' in globals() else 2.5) for d in dressing if _is_tree(d['kind'])]; _hT = _VT([a.buffer(r) for a, r in _houp])
for r_ in plan['routes']:
    if r_['name'] not in ('Grand-Rue', 'Rue des Vignes', 'Chemin du Moulin', 'Rue du Lavoir', 'Rue de l’Église', 'Ruelle des Pêcheurs', 'Ruelle du Four'): continue
    ln = _ML(r_['points']); best = None
    for sg in (1, -1):
        L_ = []; t = 6.0
        while t < ln.length - 5:
            for dt in (0, 2, -2, 4, -4, 6):
                a, e = ln.interpolate(t + dt), ln.interpolate(t + dt + .5); h = math.atan2(e.y - a.y, e.x - a.x); ok = False
                for ex in (.5, .7, 1.0, 1.4, 1.9, 2.4):
                    off = r_['width'] / 2 + ex; X, Y = a.x - math.sin(h) * off * sg, a.y + math.cos(h) * off * sg; R_ = _fits('poteau_elec', X, Y, h + math.pi / 2, gap=.1, passage=False); dm = _VPt(X, Y).distance(V_BLD); _fun['pot libre' if R_ else 'pot refusé'] += 1
                    if R_ and (dm > 1.6 or (.25 < dm < .8 and _VPt(X, Y).distance(V_ROAD) > 1.6)): L_.append((X, Y, R_[1], h + math.pi / 2)); ok = True; break
                if ok: break
            t += 29
        if best is None or len(L_) > len(best): best = L_
    prev = None
    for X, Y, z, h in best:
        if not pose('poteau_elec', X, Y, h, gap=.1, passage=False): prev = None; continue
        if prev and math.hypot(X - prev[0], Y - prev[1]) < 48:
            sg_ = _ML([(prev[0], prev[1]), (X, Y)])
            if sg_.distance(V_BLD) > .35 and not len(_hT.query(sg_, predicate='intersects')):
                b = Mod()
                for o in (-.20, .20):
                    dx, dy = math.cos(h) * o, math.sin(h) * o; n = 10; L = sg_.length
                    b.tube([(prev[0] + dx + (X - prev[0]) * k / n, prev[1] + dy + (Y - prev[1]) * k / n, prev[2] + 8.45 + (z - prev[2]) * k / n - (.012 * L + .15) * 4 * (k / n) * (1 - k / n)) for k in range(n + 1)], .016, 'm_caoutchouc', 3, caps=False)
                visual[tile(X, Y)].add(b, 0, 0, 0, 0); _vc['câble'] += 1
        prev = (X, Y, z)
# poulies de grenier : potence en chêne sous la corniche des maisons du bourg
_kg = {}
for k in kit_items: _kg.setdefault((int(k['x'] // 8), int(k['y'] // 8)), []).append(k)
def _modules(b, pre):
    R_ = max(b['w'], b['d']) / 2 + .6; c, s_ = math.cos(b['rot']), math.sin(b['rot'])
    for i in range(int((b['x'] - R_) // 8), int((b['x'] + R_) // 8) + 1):
        for j in range(int((b['y'] - R_) // 8), int((b['y'] + R_) // 8) + 1):
            for k in _kg.get((i, j), ()):
                u, v = (k['x'] - b['x']) * c + (k['y'] - b['y']) * s_, -(k['x'] - b['x']) * s_ + (k['y'] - b['y']) * c
                if abs(u) < b['w'] / 2 + .4 and abs(v) < b['d'] / 2 + .4 and any(q in k['m'] for q in pre): yield u, v, k
def poulie():
    b = Mod(); b.box(0, -.55, 0, .12, 1.3, .14, 'm_chene'); b.tube([(0, -.02, -.55), (0, -.62, -.06)], .04, 'm_chene', 5); b.ring(0, -1.02, -.24, .10, .022, 'metal_dark', 'x', 14, 5); b.box(0, -1.02, -.17, .07, .05, .22, 'metal_dark')
    for s in (-1, 1): b.tube([(0, -1.02 + s * .10, -.24), (0, -1.02 + s * .10, -1.0 - (.5 if s > 0 else 0))], .011, 'm_cordage', 4)
    b.tube(arc(0, -1.62, .06, 90, -200, 6, -.92), .012, 'metal_dark', 4); return b
for i, b in enumerate(val_bld[:len(plan['buildings'])]):
    rec = plan['buildings'][i]
    if rec['district'] != 'Vieux-Bourg' or b['kind'] != 'plan' or i < plan['manifest']['landmark_count'] or _vr.random() > .16 or 'door' not in b: continue
    if any(v < 0 and abs(u) < 3.2 for u, v, k in _modules(b, ('ori', 'orp'))) : continue
    X, Y = transform(b['x'], b['y'], b['rot'], 0, -b['d'] / 2); visual[tile(X, Y)].add(poulie(), X, Y, b['z1'] - .42, b['rot']); _vc['poulie'] += 1

# ------------------------------------------------------------------ fresques originales sur pignons aveugles
def _fresque(k):
    N = 1024; im = Image.new('RGB', (N, N)); d = ImageDraw.Draw(im); q = random.Random(900 + k); sin = math.sin
    def bandes(cs, y0, y1):
        for j, c in enumerate(cs): d.rectangle((0, y0 + (y1 - y0) * j / len(cs), N, y0 + (y1 - y0) * (j + 1) / len(cs) + 1), fill=c)
    def vague(y, a, l, ph, c): d.polygon([(0, N)] + [(x, y + a * sin(x / l + ph) + a * .4 * sin(x / l * 2.3 + ph)) for x in range(0, N + 8, 8)] + [(N, N)], fill=c)
    if k == 0:     # carrelet au couchant
        bandes([(44, 62, 92), (78, 84, 112), (136, 104, 116), (196, 126, 104), (226, 158, 104), (238, 190, 122)], 0, 640); d.ellipse((600, 430, 800, 630), fill=(250, 226, 160))
        for j in range(5): vague(620 + j * 84, 10 + j * 3, 70 + j * 14, j, [(70, 104, 120), (54, 88, 106), (42, 72, 92), (32, 58, 78), (24, 44, 62)][j])
        for x in (210, 270, 330, 390): d.line([(x, 470), (x, 820)], fill=(30, 26, 30), width=12)
        d.rectangle((190, 340, 410, 480), fill=(132, 54, 42)); d.polygon([(170, 344), (300, 262), (430, 344)], fill=(36, 32, 38)); d.rectangle((270, 388, 330, 446), fill=(246, 210, 130)); d.line([(400, 330), (690, 250)], fill=(30, 26, 30), width=10)
        for x in (560, 820): d.line([(690, 250), (x, 560)], fill=(30, 26, 30), width=5)
        for j in range(9): d.line([(560 + j * 32, 560), (575 + j * 28, 610)], fill=(30, 26, 30), width=3)
        d.line([(560, 560), (820, 560)], fill=(30, 26, 30), width=7); d.line([(575, 610), (800, 610)], fill=(30, 26, 30), width=4)
    elif k == 1:   # héron dans les roseaux
        bandes([(178, 206, 198), (190, 212, 196), (204, 218, 190), (218, 222, 180)], 0, 760); d.ellipse((90, 90, 290, 290), fill=(232, 168, 84)); vague(740, 8, 60, 0, (86, 134, 140)); vague(840, 8, 50, 1, (64, 110, 122))
        g = (92, 110, 130); d.polygon([(380, 520), (470, 400), (640, 400), (800, 560), (620, 590), (460, 590)], fill=g); d.polygon([(560, 430), (820, 590), (600, 560)], fill=(54, 66, 86))
        d.line([(440, 470), (380, 360), (450, 250), (410, 170)], fill=(122, 138, 156), width=44, joint='curve'); d.ellipse((360, 120, 470, 200), fill=(122, 138, 156)); d.ellipse((366, 146, 440, 198), fill=(238, 238, 230)); d.polygon([(372, 146), (190, 176), (376, 184)], fill=(222, 150, 50)); d.polygon([(430, 128), (600, 150), (450, 160)], fill=(40, 48, 62)); d.ellipse((392, 142, 410, 160), fill=(20, 20, 24))
        for x in (540, 600): d.line([(x, 580), (x - 16, 720), (x, 900)], fill=(188, 140, 70), width=14)
        for _ in range(60):
            x = q.choice((q.randint(0, 260), q.randint(740, 1024))); h = q.randint(300, 700); c = q.choice(((70, 104, 62), (96, 126, 66), (52, 84, 60))); d.line([(x, 1024), (x + q.randint(-50, 50), 1024 - h)], fill=c, width=q.randint(6, 13))
            if q.random() < .3: d.ellipse((x - 12, 1024 - h - 40, x + 12, 1024 - h + 70), fill=(112, 70, 42))
    elif k == 2:   # poissons du fleuve, aplats géométriques
        d.rectangle((0, 0, N, N), fill=(28, 66, 92))
        for j in range(11): vague(40 + j * 96, 16, 62, j * .9, [(28, 66, 92), (34, 84, 108), (46, 106, 122)][j % 3])
        for j, (x, y, s, c) in enumerate(((280, 220, 1, (232, 132, 66)), (700, 340, -1, (240, 196, 96)), (330, 520, 1, (206, 84, 70)), (740, 640, -1, (226, 226, 210)), (360, 830, 1, (240, 164, 84)))):
            d.ellipse((x - 150, y - 62, x + 150, y + 62), fill=c); d.polygon([(x - s * 130, y), (x - s * 230, y - 66), (x - s * 200, y), (x - s * 230, y + 66)], fill=c); d.polygon([(x - 50, y - 56), (x + 30, y - 104), (x + 60, y - 50)], fill=tuple(int(v * .8) for v in c))
            d.ellipse((x + s * 96 - 13, y - 26, x + s * 96 + 13, y), fill=(20, 26, 34)); [d.arc((x + s * (o - 30) - 34, y - 46, x + s * (o - 30) + 34, y + 46), -60 if s < 0 else 120, 60 if s < 0 else 240, fill=tuple(int(v * .72) for v in c), width=7) for o in (-50, 0, 50)]
    else:          # voile et mouettes
        bandes([(238, 226, 200), (236, 214, 180), (234, 200, 160)], 0, 700); vague(660, 12, 90, 0, (70, 124, 138)); vague(780, 14, 70, 2, (48, 98, 118)); vague(900, 14, 60, 1, (32, 72, 96))
        d.polygon([(300, 700), (760, 700), (690, 800), (370, 800)], fill=(150, 46, 40)); d.rectangle((514, 190, 530, 700), fill=(70, 48, 34)); d.polygon([(540, 210), (540, 640), (790, 640)], fill=(196, 92, 50)); d.polygon([(504, 260), (504, 640), (300, 640)], fill=(222, 146, 78)); d.rectangle((300, 700, 760, 722), fill=(240, 232, 214))
        for x, y in ((180, 200), (300, 130), (800, 180), (880, 300)): d.arc((x - 50, y, x, y + 46), 190, 350, fill=(60, 66, 78), width=9); d.arc((x, y, x + 50, y + 46), 190, 350, fill=(60, 66, 78), width=9)
    a = _vnp.asarray(im.filter(ImageFilter.GaussianBlur(1.2)), _vnp.float32); g = _vnp.random.default_rng(70 + k); n1 = _vnp.asarray(Image.fromarray((g.random((32, 32)) * 255).astype('uint8')).resize((N, N), Image.BICUBIC), _vnp.float32) / 255; n2 = _vnp.asarray(Image.fromarray((g.random((170, 170)) * 255).astype('uint8')).resize((N, N), Image.BICUBIC), _vnp.float32) / 255
    use = _vnp.clip((n1 * .85 + n2 * .18 - .74) * 5, 0, .55)[..., None]; a = (a * .90 + 16) * (.93 + .10 * n1 + .05 * n2)[..., None]; a = a * (1 - use) + _vnp.array((206, 198, 182), _vnp.float32) * use * (.94 + .1 * n2[..., None])      # peinture passée, enduit qui réapparaît
    return tex_material(f'sg_fresque_{k}', Image.fromarray(_vnp.clip(a, 0, 255).astype('uint8')), .9)
from PIL import ImageFilter
_pts = {s: _vnp.array(m.v, _vnp.float32) for s, m in visual.items() if len(m.v)}
_cands = []
for i, b in enumerate(val_bld[:len(plan['buildings'])]):
    rec = plan['buildings'][i]
    if b['kind'] != 'plan' or i < plan['manifest']['landmark_count'] or not 7.5 <= b['d'] or b['z1'] - rec.get('_z', b['z1']) < 5.5: continue
    for sg in (-1, 1):
        g = b['rot'] + sg * math.pi / 2; X, Y = transform(b['x'], b['y'], b['rot'], sg * b['w'] / 2, 0); fx, fy = X - b['x'], Y - b['y']; L = math.hypot(fx, fy); fx, fy = fx / L, fy / L
        de = _ML([(X + fx * .3, Y + fy * .3), (X + fx * 6, Y + fy * 6)]).buffer(2.6, cap_style='flat')
        _fun['pignon'] += 1
        if de.intersects(V_BLD): continue
        _fun['dégagé'] += 1
        if _VPt(X + fx * 8, Y + fy * 8).distance(V_ROAD) > 30 and _VPt(X + fx * 5, Y + fy * 5).distance(V_WALK) > 6: continue
        _fun['visible'] += 1
        zb = rec['_z'] + 1.0; S_ = min(b['d'] - 1.5, b['z1'] - zb - .6, 7.5)
        if S_ < 4.2: continue
        P = _pts.get(tile(X, Y)); dx, dy = P[:, 0] - X, P[:, 1] - Y; dn = dx * fx + dy * fy; dt = -dx * fy + dy * fx       # rien ne doit dépasser du mur (fenêtre, lierre, descente)
        _in = (abs(dn) < .8) & (abs(dt) < S_ / 2 + .1) & (P[:, 2] > zb) & (P[:, 2] < zb + S_ + .1); _fun['assez grand'] += 1
        if ((dn > .056) & (dn < .8) & (abs(dt) < S_ / 2 + .1) & (P[:, 2] > zb) & (P[:, 2] < zb + S_ + .1)).any(): continue
        _fun['lisse'] += 1
        if any(abs(u - sg * b['w'] / 2) < .35 and abs(v) < S_ / 2 + .3 and abs(v) < b['d'] / 2 - .2 for u, v, k in _modules(b, ('kf_', 'kv_', 'km_'))): continue
        _cands.append((-S_, i, sg, X, Y, fx, fy, zb, S_))
_fp = []
for c_ in sorted(_cands):
    _, i, sg, X, Y, fx, fy, zb, S_ = c_
    if len(_fp) >= 4: break
    if any(math.hypot(X - a, Y - b_) < 110 for a, b_ in _fp): continue
    m = _fresque(len(_fp) % 4); s = tile(X, Y); tx, ty = -fy, fx; n = .062; a = len(visual[s].v)       # vu de dehors, la droite de l'image est vers (tx, ty)
    visual[s].v += [(X + fx * n + tx * u * S_ / 2, Y + fy * n + ty * u * S_ / 2, zb + w * S_) for u, w in ((-1, 0), (1, 0), (1, 1), (-1, 1))]; visual[s].face([a, a + 1, a + 2, a + 3], m, [(0, 0), (1, 0), (1, 1), (0, 1)]); _fp.append((X, Y)); _vc['fresque'] += 1; print('FRESQUE', round(X, 1), round(Y, 1), round(zb, 1), round(S_, 1), (round(fx, 2), round(fy, 2)))

# ------------------------------------------------------------------ façade en travaux : échafaudage de pied (2 chantiers)
def _bache(b, x0, x1, y, z0, z1):
    # filet de protection : lés plissés, gonflés entre les attaches, bas relevé de travers
    nx, nz = max(8, int((x1 - x0) / .16)), max(6, int((z1 - z0) / .5)); G_ = []
    for j in range(nz + 1):
        for i in range(nx + 1):
            u, w = i / nx, j / nz; x = x0 + (x1 - x0) * u; z = z0 + (z1 - z0) * w - (1 - w) * .0 + (.35 * u * u if j == 0 else 0)
            G_.append((x, y - .035 * math.sin(x * 19) - .10 * abs(math.sin(math.pi * (z - z0) / 2)) * (.5 + .5 * math.sin(x * 2.3 + z)), z))
    for dos in (0, 1):                                      # deux peaux à 1 cm : jamais de faces confondues
        a = len(b.v); b.v += [(x, y + .010 * dos, z) for x, y, z in G_]
        for j in range(nz):
            for i in range(nx):
                q = [a + j * (nx + 1) + i, a + j * (nx + 1) + i + 1, a + (j + 1) * (nx + 1) + i + 1, a + (j + 1) * (nx + 1) + i]; uv = [(i * .08, j * .25), (i * .08 + .08, j * .25), (i * .08 + .08, j * .25 + .25), (i * .08, j * .25 + .25)]
                b.face(q[::-1] if dos else q, 'm_bache_chantier', uv[::-1] if dos else uv)
def echafaudage(w, h, d=1.05):
    b = Mod(); c = []; nb = max(2, round(w / 2.5)); nb += 1 - nb % 2; p = w / nb; X = [-w / 2 + p * k for k in range(nb + 1)]; niv = [2.35 + 2 * k for k in range(int((h - 2.3) / 2) + 1)]; top = niv[-1] + 1.05; T_ = lambda q, r, rr=.024: b.tube([q, r], rr, 'm_alu', 5, caps=False)
    for x in X:
        for y in (0, -d): T_((x, y, .02), (x, y, top)); b.box(x, y, .03, .16, .16, .05, 'm_chene'); c.append((x, y, h / 2, .08, .08, h))
        for z in niv: T_((x, 0, z - .06), (x, -d, z - .06))
    for k, z in enumerate(niv):
        b.box(0, -d / 2, z, w, d - .12, .05, 'm_chene'); c.append((0, -d / 2, z, w, d, .06)); b.box(0, -d - .01, z + .09, w, .025, .15, 'm_jaune_postal')
        for g in (.5, 1.0): T_((X[0], -d, z + g), (X[-1], -d, z + g), .02); T_((X[0], 0, z + g), (X[0], -d, z + g), .02); T_((X[-1], 0, z + g), (X[-1], -d, z + g), .02)
        if k + 1 < len(niv): i = k % nb; T_((X[i], -d, z), (X[i + 1], -d, niv[k + 1])); T_((X[-1 - i], -d, z), (X[-2 - i], -d, niv[k + 1]))
    i = nb - 1; _bache(b, X[0], X[nb // 2], -d - .07, niv[0], top)
    b.box(X[1] * .5 + X[0] * .5, -d / 2, niv[0] + .2, .5, .4, .32, 'm_sac'); b.lathe([(.13, niv[0] + .03), (.16, niv[0] + .32)], 'm_caoutchouc', 12, X[-1] - .6, -d / 2); return b, c
_ech = 0; _pb = []
for i, b in sorted(enumerate(val_bld[:len(plan['buildings'])]), key=lambda t: (t[0] * 7919) % 1009):
    rec = plan['buildings'][i]; h = b['z1'] - rec.get('_z', 0)
    if _ech >= 3: break
    if rec['use'] != 'housing' or rec['district'] != 'Centre-ville' or b['kind'] != 'plan' or 'door' not in b or not 7 < b['w'] < 13 or not 8 < h < 16 or any(math.hypot(b['x'] - a, b['y'] - c_) < 120 for a, c_ in _pb): continue
    if any(v < 0 for u, v, k in _modules(b, ('ori', 'orp', 'bal', 'fp_cochere', 'kv_'))): continue
    f = _rect65(b['x'], b['y'], b['rot'], -b['w'] / 2 + .3, -b['d'] / 2 - 1.55, b['w'] / 2 - .3, -b['d'] / 2 - .25); z = _plat(f, .35)
    if z is None or not V_WALK.contains(f) or f.distance(V_ROAD) < 1.0 or any(f.intersects(o) for o in _near_own(f)) or any(f.buffer(.3).contains(_VPt(d['x'], d['y'])) for d in dressing if not d['kind'].startswith(('leaves', 'wooden_door'))): continue
    e, c_ = echafaudage(b['w'] - .6, h); X, Y = transform(b['x'], b['y'], b['rot'], 0, -b['d'] / 2 - .36); ouvrage('échafaudage', e, c_, X, Y, z - .02, b['rot'], f); _pb.append((b['x'], b['y'])); _ech += 1; print('ECHAF', round(X, 1), round(Y, 1), round(z, 1), round(b['rot'], 2), round(h, 1))
(OUT / 'reperes.json').write_text(json.dumps(reperes)); (OUT / 'landmark_lights.json').write_text(json.dumps(json.loads((OUT / 'landmark_lights.json').read_text()) + _lum65))
for r in reperes: print('REPERE', r['nom'], [round(sum(c[i] for c in r['pied']) / len(r['pied']), 1) for i in (0, 1)], r['z'])
print('ENTONNOIR', dict(_fun)); print('VIVANT', dict(_vc), 'casiers et stèles', _qi, 'poteaux', sum(o['m'] == 'poteau_elec' for o in own), flush=True)
