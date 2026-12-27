# Bâtiments phares d'Estuaire : silhouettes qui se remarquent de loin.
# Exécuté par build.py avant la boucle des bâtiments ; appelé depuis building() pour les bâtiments
# « spéciaux ». Repère local du bâtiment : u le long de la façade, v vers l'arrière (façade avant
# en v = -d/2), z depuis le rez-de-chaussée.
lm_lights = []      # éclairage de façade (allumé la nuit)
LM_HANDLED = {'Mairie', 'Palais de justice', 'Théâtre du Beffroi', 'Banque du Fleuve'}

def _q2(b, pts, mat):
    """Face visible des deux côtés (géométrie sur mesure : on évite tout souci d'orientation)."""
    a = len(b.v); b.v.extend(pts); n = len(pts)
    # UV planaires (une valeur par sommet, faces à plus de quatre côtés comprises)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
    hor = (max(zs) - min(zs)) < .05
    uv = [((p[0] + p[1]) / 2, p[1]) if hor else ((p[0] + p[1]) / 2, p[2] / 2) for p in pts]
    b.face([a + i for i in range(n)], mat, uv); b.face([a + i for i in reversed(range(n))], mat, list(reversed(uv)))

def pediment(b, u0, v, z, width, rise, depth, mat='stone'):
    """Fronton triangulaire : face avant en v, profondeur vers l'arrière."""
    A, B, C = (u0 - width / 2, v, z), (u0 + width / 2, v, z), (u0, v, z + rise)
    A2, B2, C2 = (u0 - width / 2, v + depth, z), (u0 + width / 2, v + depth, z), (u0, v + depth, z + rise)
    _q2(b, [A, B, C], mat); _q2(b, [A2, B2, C2], mat)
    _q2(b, [A, C, C2, A2], mat); _q2(b, [C, B, B2, C2], mat)
    # corniche rampante qui déborde, en pierre
    for s in (-1, 1):
        L = math.hypot(width / 2, rise); n = 10
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            p0 = (u0 + s * width / 2 * (1 - t0), z + rise * t0); p1 = (u0 + s * width / 2 * (1 - t1), z + rise * t1)
            _q2(b, [(p0[0], v - .12, p0[1] + .02), (p1[0], v - .12, p1[1] + .02), (p1[0], v - .12, p1[1] + .26), (p0[0], v - .12, p0[1] + .26)], mat)

def disc_front(b, u, v, z, r, mat, n=24):
    """Disque vertical dans le plan de la façade (horloge, rosace)."""
    pts = [(u + r * math.cos(2 * math.pi * i / n), v, z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    _q2(b, pts, mat)

def clock(b, u, v, z, r):
    disc_front(b, u, v - .02, z, r + .14, 'stone'); disc_front(b, u, v - .05, z, r, 'clock_face')
    for k in range(12):
        a = k * math.pi / 6; cu, cz = u + math.cos(a) * r * .82, z + math.sin(a) * r * .82
        b.box(cu, v - .08, cz, .07, .02, .07, 'metal_dark')
    b.box(u, v - .1, z + r * .3, .06, .02, r * .6, 'metal_dark'); b.box(u + r * .22, v - .11, z, r * .45, .02, .06, 'metal_dark')

def column(b, u, v, z0, h, r=.36, mat='stone'):
    b.box(u, v, z0 + .18, r * 2.6, r * 2.6, .36, mat)                     # socle
    b.cylinder(u, v, z0 + .36 + (h - .8) / 2, r, h - .8, mat, 14, r * .86)  # fût légèrement galbé
    b.cylinder(u, v, z0 + h - .3, r * .9, .2, mat, 14, r * 1.35)          # échine
    b.box(u, v, z0 + h - .1, r * 2.8, r * 2.8, .2, mat)                   # abaque

def balustrade(b, u0, u1, v, z, mat='stone'):
    b.box((u0 + u1) / 2, v, z + .06, u1 - u0, .42, .12, mat)
    b.box((u0 + u1) / 2, v, z + .95, u1 - u0 + .1, .45, .14, mat)
    k = u0 + .25
    while k < u1 - .2:
        b.cylinder(k, v, z + .5, .1, .78, mat, 8, .07); k += .34

def portico(b, rec, w, d, ncol, span, height, frieze, pedi=True, steps=True, mat='stone', c=None):
    """Portique monumental : colonnes, entablement avec inscription, balustrade ou fronton, emmarchement."""
    front = -d / 2; vcol = front - 2.1
    xs = [-span / 2 + span * k / (ncol - 1) for k in range(ncol)]
    for u in xs:
        column(b, u, vcol, 0, height)
        if c is not None: c.box(u, vcol, height / 2, .8, .8, height, mat)
    b.box(0, front - 1.25, height + .45, span + 1.4, 2.7, .9, mat)          # entablement
    b.box(0, front - 2.62, height + .2, span + 1.5, .1, .16, mat)           # architrave en saillie
    b.box(0, front - 1.25, height + .97, span + 1.8, 2.95, .16, mat)        # corniche
    b.box(0, front - 1.2, -.05, span + 2.4, 2.8, .14, mat)                  # dallage du portique
    if steps:
        for k in range(3):
            b.box(0, front - 2.85 - k * .38, -.12 - k * .12, span + 3.2 + k * .6, .38, .3, mat)
    sign(rec, frieze, 0, vcol - .52, height + .45, .8 if len(frieze) < 16 else .62, 'paint_white')
    if pedi:
        pediment(b, 0, vcol - .5, height + 1.05, span + 1.6, min(3.2, (span + 1.6) * .2), 1.6, mat)
    else:
        balustrade(b, -span / 2 - .6, span / 2 + .6, front - 2.4, height + 1.05, mat)
    for u in (-span / 2 + 1, 0, span / 2 - 1):
        lm_lights.append((rec, u, vcol - 1.6, .35, 'warm'))
    return vcol

def quoins(b, w, d, ht, mat='stone'):
    """Chaînages d'angle en pierre, harpés (blocs alternés long / court)."""
    z = .3; k = 0
    while z < ht - .3:
        L = .95 if k % 2 == 0 else .58
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.box(sx * (w / 2 - L / 2 + .06), sy * (d / 2 + .02), z, L, .16, .5, mat)
                b.box(sx * (w / 2 + .02), sy * (d / 2 - L / 2 + .06), z, .16, L, .5, mat)
        z += .56; k += 1

def courses(b, w, d, gh, fh, n, ht, mat='stone'):
    """Bandeaux d'étage et corniche moulurée à deux ressauts."""
    for lvl in range(n):
        z = gh + lvl * fh if lvl < n - 1 else None
        if z is None: break
        for s in (-1, 1):
            b.box(0, s * (d / 2 + .06), z, w + .24, .14, .18, mat); b.box(s * (w / 2 + .06), 0, z, .14, d + .24, .18, mat)
    b.box(0, 0, ht - .32, w + .36, d + .36, .2, mat); b.box(0, 0, ht - .1, w + .62, d + .62, .24, mat)

def belfry(b, u, v, z, size, mat='stone', rec=None):
    """Beffroi : souche avec horloges, lanterne ajourée à arcades, dôme d'ardoise, lanternon, girouette."""
    s = size
    b.box(u, v, z + 1.7, s, s, 3.4, mat); b.box(u, v, z + 3.5, s + .5, s + .5, .25, mat)
    for k in range(4):
        a = k * math.pi / 2
        t = Batch(); clock(t, 0, -s / 2 - .01, z + 2.0, s * .3); b.add(t, u, v, 0, a)
    zl = z + 3.62; hl = 3.4
    for sx in (-1, 1):
        for sy in (-1, 1): b.box(u + sx * (s / 2 - .35), v + sy * (s / 2 - .35), zl + hl / 2, .7, .7, hl, mat)
    for k in range(4):   # arcs en plein cintre de la lanterne
        a = k * math.pi / 2; t = Batch(); r = (s - 1.4) / 2; n = 9
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
            p0 = (r * math.cos(a0), zl + hl - r - .3 + r * math.sin(a0)); p1 = (r * math.cos(a1), zl + hl - r - .3 + r * math.sin(a1))
            _q2(t, [(p0[0], -s / 2 + .02, p0[1]), (p1[0], -s / 2 + .02, p1[1]), (p1[0], -s / 2 + .02, zl + hl), (p0[0], -s / 2 + .02, zl + hl)], mat)
        t.box(0, -s / 2 + .2, zl + .5, s - 1.4, .4, .12, mat)   # garde-corps bas
        b.add(t, u, v, 0, a)
    b.cylinder(u, v, zl + 1.6, .65, 1.1, 'metal_dark', 14, .25)      # cloche
    b.box(u, v, zl + hl + .15, s + .4, s + .4, .3, mat)
    b.cylinder(u, v, zl + hl + 1.5, s * .62, 2.5, 'slate', 8, .55)   # dôme à pans
    b.cylinder(u, v, zl + hl + 3.2, .55, .9, mat, 8, .5)             # lanternon
    b.cylinder(u, v, zl + hl + 4.6, .45, 1.9, 'slate', 8, .03)       # flèche
    b.cylinder(u, v, zl + hl + 6.0, .03, 1.0, 'metal_dark', 6)
    b.box(u + .25, v, zl + hl + 6.3, .55, .02, .28, 'paint_yellow')   # girouette dorée
    lm_lights.append((rec, u, v, zl + 1.0, 'warm'))

def eu_flag(b, u, v, z):
    b.box(u, v, z, 1.5, .03, 1.0, 'flag_blue')
    for k in range(12):
        a = k * math.pi / 6; b.box(u + math.cos(a) * .3, v - .02, z + math.sin(a) * .3, .07, .01, .07, 'paint_yellow')

def flagpole(b, u, v, z0, kind='fr'):
    b.cylinder(u, v, z0 + 3.0, .05, 6.0, 'metal_rail', 8); b.cylinder(u, v, z0 + 6.05, .09, .14, 'paint_yellow', 8)
    if kind == 'eu': eu_flag(b, u + .8, v, z0 + 5.4)
    else:
        for k, m in enumerate(['flag_blue', 'canopy_white', 'flag_red']): b.box(u + .3 + k * .5, v, z0 + 5.4, .5, .03, 1.0, m)

def helipad(b, z, r):
    b.cylinder(0, 0, z + .05, r, .1, 'grey', 32); b.cylinder(0, 0, z + .11, r - .2, .02, 'paint_white', 32); b.cylinder(0, 0, z + .12, r - .45, .02, 'grey', 32)
    for su in (-1, 1): b.box(su * .9, 0, z + .14, .4, 3.0, .02, 'paint_white')
    b.box(0, 0, z + .14, 1.4, .4, .02, 'paint_white')
    for k in range(8):
        a = k * math.pi / 4; b.box(math.cos(a) * (r + .1), math.sin(a) * (r + .1), z + .2, .25, .25, .2, 'lamp')

def glass_canopy(b, u0, u1, v0, v1, z, rise, nrib=12):
    """Marquise en verre en berceau, nervures métalliques (gare)."""
    for k in range(nrib + 1):
        u = u0 + (u1 - u0) * k / nrib
        b.box(u, v0 + .15, z / 2, .25, .25, z, 'metal_dark')
        pts = [(v0 + (v1 - v0) * i / 10, z + rise * math.sin(math.pi * i / 10)) for i in range(11)]
        for (va, za), (vb, zb) in zip(pts, pts[1:]): b.box(u, (va + vb) / 2, (za + zb) / 2, .12, abs(vb - va) + .06, abs(zb - za) + .12, 'metal_dark')
    pts = [(v0 + (v1 - v0) * i / 10, z + rise * math.sin(math.pi * i / 10)) for i in range(11)]
    for (va, za), (vb, zb) in zip(pts, pts[1:]):
        _q2(b, [(u0, va, za + .05), (u1, va, za + .05), (u1, vb, zb + .05), (u0, vb, zb + .05)], 'glass_light')
    b.box((u0 + u1) / 2, v0 + .15, z, u1 - u0, .3, .3, 'metal_dark')

def landmark(b, c, bx, rec, index, w, d, n, ht, gh, fh, doorw, doorh, base):
    name = rec['name']; use = rec['use']; front = -d / 2
    if use not in ('police', 'gendarmerie'): quoins(b, w, d, ht)
    courses(b, w, d, gh, fh, n, ht)
    if name == 'Mairie':
        vcol = portico(b, rec, w, d, 6, 15.0, gh + fh, 'MAIRIE D\'ESTUAIRE', pedi=True, c=c)
        clock(b, 0, vcol - .6, gh + fh + 2.0, .8)                      # horloge dans le tympan
        belfry(b, 0, 0, ht, 6.6, rec=rec)
        for u, k in ((-4.5, 'fr'), (-.6, 'eu'), (3.3, 'fr')): flagpole(b, u, front - .4, gh + fh + 1.1, k)
        sign(rec, 'LIBERTÉ ÉGALITÉ FRATERNITÉ', 0, vcol - .55, gh + fh - .3, .3, 'metal_dark')   # devant les colonnes, sous l'architrave
    elif name == 'Palais de justice':
        portico(b, rec, w, d, 8, 19.0, gh + fh, 'PALAIS DE JUSTICE', pedi=True, c=c)
        # dôme sur tambour à colonnettes, au-dessus du faîtage
        b.cylinder(0, 0, ht + 3.0, 5.2, 6.0, 'stone', 20)
        for k in range(16):
            a = k * math.pi / 8; b.cylinder(math.cos(a) * 5.35, math.sin(a) * 5.35, ht + 3.3, .22, 4.6, 'stone', 8)
            b.box(math.cos(a) * 5.21, math.sin(a) * 5.21, ht + 3.6, .9, .9, 2.0, 'win_dark') if k % 2 else None
        b.cylinder(0, 0, ht + 6.15, 5.8, .3, 'stone', 20)
        b.cylinder(0, 0, ht + 7.8, 5.6, 3.0, 'slate', 20, 2.6); b.cylinder(0, 0, ht + 9.9, 2.6, 1.2, 'slate', 20, .8)
        b.cylinder(0, 0, ht + 10.9, .7, .9, 'stone', 8, .6); b.cylinder(0, 0, ht + 11.6, .5, .5, 'paint_yellow', 8, .05)
        flagpole(b, 0, 0, ht + 11.8, 'fr')
        lm_lights.append((rec, 0, -6.2, ht + 2, 'warm'))
    elif name == 'Théâtre du Beffroi':
        portico(b, rec, w, d, 6, 13.0, gh + fh, 'THÉÂTRE', pedi=False, c=c)
        b.box(0, front - 3.6, 3.1, 13.5, 2.2, .25, 'red_boat')            # marquise rouge
        for k in range(24): b.box(-6.5 + k * 13 / 23, front - 4.68, 2.96, .1, .1, .1, 'lamp')
        sign(rec, 'THÉÂTRE DU BEFFROI', 0, front - 4.75, 3.35, .45, 'paint_yellow')
        b.cylinder(0, 0, ht + 2.0, 4.2, 4.0, 'slate', 12, 1.0); b.cylinder(0, 0, ht + 4.4, .3, .9, 'paint_yellow', 8, .05)
    elif name == 'Banque du Fleuve':
        portico(b, rec, w, d, 4, 9.0, gh + fh, 'BANQUE DU FLEUVE', pedi=True, c=c)
    elif use == 'station':
        glass_canopy(b, -w / 2 + 2, w / 2 - 1, front - 7.5, front - .1, 4.2, 1.6)
        tu, tv = w / 2 + 2.4, front + 2.6      # tour de l'horloge accolée au pignon
        b.box(tu, tv, 8.5, 4.4, 4.4, 17, 'brick_dark'); c.box(tu, tv, 8.5, 4.4, 4.4, 17, 'brick_dark'); b.box(tu, tv, 17.1, 5.0, 5.0, .3, 'stone')
        for zz in (4.0, 8.0, 12.0): b.box(tu, tv, zz, 4.6, 4.6, .25, 'stone')
        for k in range(4):
            a = k * math.pi / 2; t = Batch(); clock(t, 0, -2.21, 15.2, 1.2); b.add(t, tu, tv, 0, a)
        t = Batch(); hip(t, 5.0, 5.0, 17.25, 3.0, 'slate'); b.add(t, tu, tv, 0, 0)
        b.cylinder(tu, tv, 20.8, .04, 1.2, 'metal_dark', 6)
        lm_lights.append((rec, tu, tv - 3.0, .4, 'warm'))
        sign(rec, 'GARE ROUTIÈRE', -4, front - 7.7, 6.4, 1.1)
        for u in range(-int(w / 2) + 4, int(w / 2) - 2, 6): lm_lights.append((rec, u, front - 4, 3.6, 'cool'))
    elif use == 'hospital' and name == 'Hôpital du Levant':
        helipad(b, ht + 3.46, min(4.2, d * .3))
        b.box(0, -d * .31 - .3, ht + 4.6, w * .55, .25, 1.3, 'white')
        sign(rec, 'HÔPITAL DU LEVANT', 0, -d * .31 - .45, ht + 4.6, .85, 'flag_red')
        lm_lights.append((rec, 0, 0, ht + 4.5, 'cool'))
    elif use in ('police', 'gendarmerie'):
        col = 'police_blue'
        # portique : les montants descendent jusqu'au trottoir, même en pente
        for s in (-1, 1):
            pied_ = min(H(*transform(*rec['center'], rec['angle'], s * (doorw / 2 + 1.0) + du, front - dv)) for du in (-.3, .3) for dv in (0, 1.8)) - base - .15
            for q in (b, c): q.box(s * (doorw / 2 + 1.0), front - .9, (4.4 + pied_) / 2, .6, 1.8, 4.4 - pied_, col)
        b.box(0, front - .9, 4.7, doorw + 2.6, 1.8, .7, col)
        sign(rec, 'POLICE' if use == 'police' else 'GENDARMERIE', 0, front - 1.85, 4.7, .5)
        for k, m in enumerate(['flag_blue', 'canopy_white', 'flag_red']):
            b.box(w / 2 - .25 - (2 - k) * .22, front - .08, ht / 2, .22, .08, ht - .6, m)       # bande tricolore verticale
        b.box(0, front - 1.9, 5.25, .6, .3, .3, 'awning_blue'); lm_lights.append((rec, 0, front - 2.4, 5.2, 'blue'))
        for u in (-w / 2 + 2, w / 2 - 4): lm_lights.append((rec, u, front - 1.5, .3, 'cool'))
    elif use == 'fire':
        tu, tv = w / 2 + 2.4, d * .1
        b.box(tu, tv, 8, 4.2, 4.2, 16, 'brick_dark'); c.box(tu, tv, 8, 4.2, 4.2, 16, 'brick_dark')
        for lvl in range(5):
            z = 2.6 + lvl * 3
            for s in (-1, 1):
                b.box(tu, tv - 2.12, z, 1.2, .05, 1.6, 'win_dark'); b.box(tu + s * 2.12, tv, z, .05, 1.2, 1.6, 'win_dark')
            b.box(tu, tv - 2.6, z - .9, 2.0, 1.0, .12, 'metal_dark'); b.box(tu, tv - 3.08, z - .4, 2.0, .05, .9, 'metal_rail')
        b.box(tu, tv, 16.25, 4.6, 4.6, .5, 'fire_red'); b.cylinder(tu, tv, 16.9, .35, .8, 'metal_dark', 10)
        b.box(0, front - .07, gh - .25, w + .1, .12, .5, 'fire_red')
        for k in (-1, 0, 1):
            b.box(k * w * .3, front - .1, 2.15, 4.8, .1, 4.4, 'white'); b.box(k * w * .3, front - .14, 2.1, 4.4, .1, 4.2, 'fire_red')
        sign(rec, '18', -w * .38, front - .25, gh - .25, .45)
        for k in (-1, 0, 1): lm_lights.append((rec, k * w * .3, front - 2, 4.6, 'warm'))
    elif use == 'church':
        for s in (-1, 1):
            for v in [front + 3 + k * 5 for k in range(int((d - 4) / 5))]:
                b.box(s * (w / 2 + .45), v, ht * .45, .9, 1.0, ht * .9, 'stone'); b.box(s * (w / 2 + .3), v, ht * .92, .6, 1.0, .5, 'stone')
        b.box(0, -d * .27, ht + 12.9, .1, .1, 1.2, 'metal_dark'); b.box(0, -d * .27, ht + 13.15, .6, .1, .1, 'metal_dark')
        lm_lights.append((rec, 0, front - 2, .3, 'warm'))
    # éclairage de façade générique : quelques lumières chaudes au pied de chaque bâtiment phare
    for u in (-w / 2 + 1.5, w / 2 - 1.5): lm_lights.append((rec, u, front - 1.0, .3, 'warm'))

def landmark_lights_world():
    out = []
    for rec, u, v, z, kind in lm_lights:
        if rec is None: continue
        x, y = rec['center']; xx, yy = transform(x, y, rec['angle'], u, v)
        out.append([round(xx, 3), round(yy, 3), round(rec.get('_base', 0) + z, 3), kind])
    return out
