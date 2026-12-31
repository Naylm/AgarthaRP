"""v59 : rez-de-chaussée réellement percés, vitrines garnies et immeubles modernes (exécuté par build.py).

1. fenetres_rdc : liste unique des ouvertures du rez-de-chaussée, partagée par les murs, les doublages et l'habillage ;
2. vitrine / rayonnage : étalage derrière chaque vitre et agencement de la boutique, selon le métier de l'enseigne ;
3. plan_moderne : façades des immeubles des années 1960-1970, contemporains et de bureaux (sbox/kit/kit_moderne.py).
Aucune marque, aucun texte repris : tout est modélisé pour le projet.
"""
for _n, _c, _r in (('lum_vitrine', (1.0, .86, .62), .5), ('lum_affiche', (.96, .95, .90), .5), ('ag_bois', (.42, .27, .15), .6), ('ag_blanc', (.88, .87, .83), .5), ('ag_noir', (.045, .045, .05), .5),
                   ('pain', (.58, .30, .10), .8), ('pain_clair', (.78, .52, .24), .8), ('carton', (.55, .40, .25), .9), ('fruit_rouge', (.62, .05, .035), .45), ('fruit_orange', (.88, .33, .03), .5), ('fruit_vert', (.24, .42, .07), .5),
                   ('bouteille', (.03, .10, .045), .15), ('bouteille_ambre', (.25, .10, .02), .15), ('fleur_rose', (.78, .20, .36), .7), ('fleur_jaune', (.90, .66, .08), .7), ('fleur_blanche', (.90, .89, .84), .7), ('feuille', (.07, .19, .05), .8),
                   ('couv_bleu', (.05, .14, .34), .6), ('couv_rouge', (.45, .05, .05), .6), ('couv_vert', (.05, .24, .14), .6), ('couv_ocre', (.68, .43, .12), .6), ('viande', (.55, .11, .10), .5), ('rideau_lin', (.80, .74, .62), .95),
                   ('beton_clair', (.62, .61, .58), .85), ('alu_sombre', (.075, .08, .088), .4), ('gravillon', (.45, .44, .41), .95), ('panneau_solaire', (.012, .022, .055), .12), ('sedum', (.20, .26, .10), .95)):
    material(_n, _c, _r, 0)
COUV = ('couv_bleu', 'couv_rouge', 'couv_vert', 'couv_ocre', 'ag_blanc', 'ag_noir')


# ---------------------------------------------------------------- ouvertures du rez-de-chaussée
def fenetres_rdc(rec, w, d, doorw, boutique, francaise):
    """{face: (z0, z1, [(centre, largeur)], genre)} ; genre : vitrine, baie ou francaise."""
    out = {}
    for face in (-1, 1):
        if boutique and face == -1:
            A, Z = doorw / 2 + .24, w / 2 - .12; L = []
            if Z - A > .85:
                n = max(1, round((Z - A) / 2.6)); q = (Z - A) / n
                for s in (-1, 1): L += [(s * (A + (k + .5) * q), q - .40) for k in range(n)]
            out[face] = (.48, 2.82, sorted(L), 'vitrine'); continue
        div = max(2, int(w / 3.3)); fr = francaise or boutique
        ww = min(w / div * .68, 1.45) if fr else min(w / div * .86, 2.5)
        L = [(-w / 2 + (j + .5) * w / div, ww) for j in range(div)]
        if face == -1: L = [(x, a) for x, a in L if abs(x) - a / 2 > doorw / 2 + .32]
        L = [(x, a) for x, a in L if abs(x) + a / 2 < w / 2 - .36]
        out[face] = (.73, 2.45, L, 'francaise') if fr else (.48, 2.82, L, 'baie')
    return out


def murs_rdc(bx, w, d, gh, doorw, doorh, fen, mat):
    """Murs avant et arrière du rez-de-chaussée avec de vraies ouvertures (rendu et collision)."""
    z0, z1, L, _ = fen[1]; wall_holes(bx, 'x', d / 2 - .14, -w / 2, w / 2, 0, gh, [(x, a - (.14 if _ == 'francaise' else 0)) for x, a in L], z0, z1, .28, mat)
    z0, z1, L, g = fen[-1]; L = [(x, a - (.14 if g == 'francaise' else 0)) for x, a in L]
    bx(0, -d / 2 + .14, (gh + doorh) / 2, doorw, .28, gh - doorh, mat, True)
    for s in (-1, 1):
        a, c = sorted((s * doorw / 2, s * w / 2)); wall_holes(bx, 'x', -d / 2 + .14, a, c, 0, gh, [q for q in L if a < q[0] < c], z0, z1, .28, mat)


def doublage_rdc(bx, w, d, ih, doorw, fen, wall):
    """Doublage intérieur percé aux mêmes endroits."""
    for face in (-1, 1):
        z0, z1, L, g = fen[face]; L = [(x, a - (.14 if g == 'francaise' else 0)) for x, a in L]; q = lambda *a: bx(*a[:7])
        if face == 1: wall_holes(q, 'x', d / 2 - .3, -w / 2 + .33, w / 2 - .33, 0, ih, L, z0, min(z1, ih - .03), .02, wall)
        else:
            for s in (-1, 1):
                a, c = sorted((s * doorw / 2, s * (w / 2 - .33))); wall_holes(q, 'x', -d / 2 + .3, a, c, 0, ih, [p for p in L if a < p[0] < c], z0, min(z1, ih - .03), .02, wall)


def habille_rdc(rec, bx, w, d, doorw, fen, base, wcol):
    x, y = rec['center']; rot = rec['angle']
    for face in (-1, 1):
        z0, z1, L, g = fen[face]; yy = face * d / 2
        for xx, a in L:
            if g == 'francaise':
                W, Hh = a + .18, z1 - z0 + .17; wx, wy = transform(x, y, rot, xx, yy + face * .115)
                cat_windows.append((wx, wy, base + z0 - .08, math.degrees(rot) + (180 if face == 1 else 0), W, Hh)); continue
            zc, h = (z0 + z1) / 2, z1 - z0
            bx(xx, yy - face * .06, zc, a, .02, h, 'glass_tint')
            if g == 'baie':
                for s in (-1, 1): bx(xx + s * (a / 2 - .03), yy - face * .05, zc, .06, .10, h, 'alu_sombre')
                for zz in (z0 + .03, z1 - .03, z0 + h * .73): bx(xx, yy - face * .05, zz, a - .12, .09, .06, 'alu_sombre')
                bx(xx, yy - face * .05, zc, .05, .09, h - .1, 'alu_sombre'); bx(xx, yy + face * .04, z0 - .04, a + .16, .16, .07, 'stone')
            else:
                k = max(1, round(a / 1.25))
                for j in range(1, k): bx(xx - a / 2 + a * j / k, yy - face * .05, zc, .04, .06, h, 'alu_sombre')


# ---------------------------------------------------------------- vitrines
def _metier(name):
    for k, l in (('pain', ('BOULANGERIE',)), ('fleur', ('FLEURISTE',)), ('livre', ('LIBRAIRIE', 'TABAC')), ('soin', ('PHARMACIE', 'OPTIQUE', 'COIFFURE')), ('primeur', ('ÉPICERIE', 'SUPÉRETTE')), ('viande', ('BOUCHERIE',)),
                 ('annonce', ('AGENCE',)), ('linge', ('PRESSING', 'LAVERIE', 'CORDONNERIE'))):
        if name.startswith(l): return k
    return 'table'


def vitrine(b, rr, metier, u, a, d):
    """Étalage de 60 cm de profondeur derrière une vitre centrée en u, large de a."""
    f = -d / 2 + .31; zp = .46; B = b.box
    B(u, f + .28, zp / 2, a + .10, .56, zp, 'ag_bois' if metier in ('pain', 'livre', 'primeur', 'table') else 'ag_blanc')
    B(u, f + .10, 2.70, a, .07, .05, 'lum_vitrine')
    n = max(2, int(a / .34)); X = [u - a / 2 + (i + .5) * a / n for i in range(n)]
    def gradins(m, zs=((.18, .16), (.40, .36))):
        for y_, h in zs: B(u, f + y_, zp + h / 2, a * .94, .22, h, m)
        return [(f + y_, zp + h) for y_, h in zs]
    if metier == 'pain':
        G = gradins('ag_bois')
        for k, (y_, z) in enumerate(G):
            for i, x in enumerate(X):
                if (i + k) % 2: b.crown(x, y_, z + .055, .13, .085, .065, 'pain', 6)
                else:
                    for q in (-.07, .07): b.crown(x + q, y_, z + .04, .055, .085, .045, 'pain_clair', 5)
        B(u + a * .32, f + .47, zp + .30, .30, .16, .60, 'ag_bois')
        for i in range(5): b.cylinder(u + a * .32 - .10 + i * .05, f + .47, zp + .72, .028, .56, 'pain_clair', 5, .02)
    elif metier == 'libre':                 # local à prendre : présentoirs vides, voilage à mi-hauteur ou plantes, rien qui impose un métier
        k = rr.randrange(3)
        if k == 0: gradins('ag_bois')
        elif k == 1:
            for x in X[::2]: B(x, f + .30, zp + .20, .30, .30, .40, 'ag_blanc')
        if k == 2 or rr.random() < .4:
            for s in (-1, 1): x = u + s * (a / 2 - .24); b.cylinder(x, f + .34, zp + .15, .11, .30, 'carton', 8, .14); b.crown(x, f + .34, zp + .52, .19, .19, .24, 'feuille', 7)
    elif metier == 'fleur':
        for i, x in enumerate(X):
            for y_, h in ((.15, .20), (.42, .34)):
                r = rr.uniform(.075, .10); b.cylinder(x, f + y_, zp + h / 2, r * .8, h, 'metal_skin', 7, r); z = zp + h + rr.uniform(.14, .24)
                b.crown(x, f + y_, z - .06, .13, .12, .14, 'feuille', 5); b.crown(x, f + y_, z + .06, .12, .11, .10, rr.choice(('fleur_rose', 'fleur_jaune', 'fleur_blanche')), 6)
    elif metier == 'livre':
        for y_, z in gradins('ag_bois'):
            for x in X: B(x, y_, z + .125, .17, .035, .25, rr.choice(COUV)); B(x, y_ - .019, z + .15, .12, .004, .06, 'ag_blanc')
    elif metier == 'soin':
        for y_, z in gradins('ag_blanc'):
            for x in X:
                m = rr.choice(('ag_blanc', 'couv_vert', 'couv_bleu', 'pain_clair'))
                if rr.random() < .5: b.cylinder(x, y_, z + .09, .035, .18, m, 7, .028); b.cylinder(x, y_, z + .20, .016, .05, 'ag_noir', 6)
                else: B(x, y_, z + .07, .13, .08, .14, m)
        B(u, f + .53, 1.55, a * .5, .02, .9, 'lum_affiche')
    elif metier == 'primeur':
        for y_, z in gradins('ag_bois', ((.16, .06), (.42, .26))):
            for x in X:
                B(x, y_, z + .05, .30, .22, .10, 'carton'); m = rr.choice(('fruit_rouge', 'fruit_orange', 'fruit_vert'))
                for q in (-.09, 0, .09): b.crown(x + q, y_ + rr.uniform(-.05, .05), z + .11, .05, .05, .045, m, 5)
    elif metier == 'viande':
        B(u, f + .30, zp + .10, a * .94, .46, .20, 'ag_blanc')
        for x in X: B(x, f + .28, zp + .215, .24, .30, .03, 'ag_blanc'); b.crown(x, f + .24, zp + .26, .09, .07, .04, 'viande', 6); b.crown(x, f + .38, zp + .26, .08, .06, .035, 'viande', 5)
    elif metier == 'annonce':
        for i in range(n):
            for z in (1.05, 1.50, 1.95): B(X[i], f + .12, z, .25, .012, .35, 'lum_affiche'); B(X[i], f + .113, z + .05, .21, .004, .17, rr.choice(COUV[:4])); B(X[i], f + .113, z - .10, .17, .004, .025, 'ag_noir')
            b.cylinder(X[i], f + .12, 1.75, .003, 1.75, 'metal_rail', 4)
    elif metier == 'linge':
        B(u, f + .50, 1.95, a * .96, .03, .03, 'metal_rail')
        for i in range(n): m = rr.choice(COUV); B(X[i], f + .50, 1.48, .06, .36, .86, m); B(X[i], f + .50, 1.915, .015, .34, .02, 'ag_noir')
        b.cylinder(u - a * .3, f + .22, zp + .16, .13, .32, 'carton', 8, .16)
    else:                                   # café, bar, restaurant : brise-bise, bouteilles et plante
        B(u, f + .03, 1.30, a, .012, .035, 'metal_rail')
        k = max(6, int(a / .11)); P = [(u - a / 2 + a * i / k, f + .03 + (.018 if i % 2 else -.004)) for i in range(k + 1)]
        for (p, q), (r, s) in zip(P, P[1:]):
            i = len(b.v); b.v += [(p, q, .52), (r, s, .52), (r, s, 1.29), (p, q, 1.29)]; b.face([i, i + 1, i + 2, i + 3], 'rideau_lin'); i = len(b.v); b.v += [(p, q + .003, .52), (r, s + .003, .52), (r, s + .003, 1.29), (p, q + .003, 1.29)]; b.face([i + 3, i + 2, i + 1, i], 'rideau_lin')
        for x in X[::2]: b.cylinder(x, f + .36, zp + .13, .037, .26, rr.choice(('bouteille', 'bouteille_ambre')), 7); b.cylinder(x, f + .36, zp + .30, .014, .10, 'bouteille', 5)


def agencement(b, c, rr, metier, w, d, gh, u1):
    """Rayonnage le long du mur gauche, comptoir à droite, luminaires : la boutique se lit depuis la rue, le passage reste libre."""
    B = b.box; v0 = -d / 2 + 1.15; v1 = min(d * .18 - .35, v0 + 4.2); L = v1 - v0; ul = -w / 2 + .35 + .17
    if L > 1.0:
        vm = (v0 + v1) / 2; m = 'ag_bois' if metier not in ('soin', 'linge', 'annonce', 'viande') else 'ag_blanc'
        B(ul - .15, vm, 1.10, .03, L, 2.2, m); c.box(ul, vm, 1.10, .34, L, 2.2, 'concrete')
        for v in (v0, v1): B(ul, v, 1.10, .34, .03, 2.2, m)
        for z in (.10, .60, 1.06, 1.52, 1.98):
            B(ul, vm, z, .32, L - .03, .03, m)
            if z > 1.9 or metier == 'libre': continue
            n = max(2, int(L / .42))
            for i in range(n):
                v = v0 + (i + .5) * L / n; h = rr.uniform(.18, .34)
                if metier == 'table' or metier == 'fleur': b.cylinder(ul, v, z + .015 + h / 2, .05, h, rr.choice(('bouteille', 'bouteille_ambre', 'ag_blanc')), 6)
                elif metier == 'pain': b.crown(ul, v, z + .085, .12, .15, .075, rr.choice(('pain', 'pain_clair')), 6)
                elif metier == 'primeur' and z < 1: B(ul, v, z + .08, .28, .32, .13, 'carton'); b.crown(ul, v, z + .15, .10, .12, .05, rr.choice(('fruit_rouge', 'fruit_orange', 'fruit_vert')), 6)
                else: B(ul - .02, v, z + .015 + h / 2, .24, .30, h, rr.choice(COUV))
    cl = min(1.8, L - .3); uc = u1 - .95
    if cl > .9 and uc - .30 > .95:
        vc = v0 + .5 + cl / 2; m = rr.choice(('ag_bois', 'ag_blanc')); B(uc, vc, .50, .55, cl, 1.0, m); B(uc, vc, 1.02, .64, cl + .08, .04, 'ag_noir' if m == 'ag_blanc' else 'ag_bois'); c.box(uc, vc, .52, .64, cl + .08, 1.04, 'concrete')
        if metier != 'libre': B(uc + .05, vc + cl * .28, 1.13, .26, .30, .18, 'ag_noir')
    for v in (v0 + .4, v0 + 2.6):
        if v < d * .18 - .3: B(0, v, gh - .30, min(1.2, w * .3), .10, .04, 'lum_vitrine')


# ---------------------------------------------------------------- immeubles modernes
MOD_TROUS = {'a': (1.5, 2.20, .98, 2.40), 'b': (1.5, 2.10, .10, 2.28), 'c': (1.5, 1.06, .14, 2.44), 'e': (1.5, 1.96, .92, 2.40), 'd': (1.5, 2.72, .82, 2.58)}
def est_moderne(rec, n, kit):
    dq = rec['district']
    return bool(kit and not rec.get('venelle') and ((dq in ('Faubourgs', 'Quartier de la Gare') and n >= 4) or rec.get('type') == 'eco'))


def plan_moderne(rec, w, n, fh, rr):
    """Un immeuble moderne se lit d'un coup d'oeil : balcons superposés, deux teintes, une cage d'escalier vitrée ou un attique."""
    use = rec['use']; fam = 'bureau' if use == 'office' else 'eco' if rec.get('type') == 'eco' else 'barre'; count = max(1, round(w / 3)); mw = w / count; r = random.Random(int(rec['center'][0] * 7 + rec['center'][1] * 13))
    # composition des travées, toujours symétrique ; les balcons se superposent d'un étage à l'autre
    comp = {'bureau': ('d',), 'eco': ('bce', 'cb', 'ceb', 'bec'), 'barre': ('aab', 'ab', 'baa', 'abb', 'b', 'aaab')}[fam]; pat = r.choice(comp); bal = r.choice((1, 2)); decale = fam == 'eco' and r.random() < .3
    cage = count // 2 if fam == 'barre' and count >= 5 and r.random() < .55 else None; grid = {}
    for lv in range(1, n):
        for i in range(count):
            j = min(i, count - 1 - i); t = pat[(j + (lv if decale else 0)) % len(pat)]
            grid[lv, i] = None if i == cage else 'mod_' + t + str({'a': rr.choice((1, 1, 1, 1, 2, 2, 3)), 'b': bal, 'c': 1 + (lv + i) % 2 if decale else 1 + i % 2, 'e': 1, 'd': 1 + i % 2}[t])
    wv, bis = r.choice({'bureau': (('grey', 'perle'), ('white', 'ardoise_claire'), ('stucco', 'brick')), 'eco': (('white', 'ardoise_claire'), ('stucco', 'terra'), ('cream', 'sage'), ('white', 'miel')),
                        'barre': (('white', 'terra'), ('cream', 'brick'), ('stucco', 'bluegrey'), ('perle', 'brique_rose'), ('lin', 'sage'), ('white', 'ochre'), ('sable', 'brick'), ('perle', 'saumon'))}[fam])
    fv = r.choice({'bureau': ('dark', 'anthracite'), 'eco': ('anthracite', 'sapin', 'wood', 'taupe'), 'barre': ('white', 'taupe', 'sapin', 'marine', 'anthracite', 'bordeaux')}[fam])
    mode = r.choice(('bouts', 'haut', 'socle') if fam == 'eco' else ('balcons', 'bouts', 'haut', 'socle')); teinte = {}
    for lv in range(n):
        for i in range(count):
            g = grid.get((max(lv, 1), i)); teinte[lv, i] = bis if (mode == 'balcons' and g and g[4] in 'bc') or (mode == 'bouts' and i in (0, count - 1)) or (mode == 'haut' and lv == n - 1) or (mode == 'socle' and lv == 0) else wv
    toit = r.choice({'bureau': ('plat', 'attique'), 'eco': ('attique', 'attique', 'plat'), 'barre': ('plat', 'attique', 'zinc', 'zinc') if n <= 5 else ('plat', 'attique')}[fam])
    return {'kind': fam, 'mod': True, 'tint': (1, 1, 1), 'wv': wv, 'bis': bis, 'teinte': teinte, 'cage': cage, 'toit': toit, 'fv': fv, 'door': 'mod_hall1', 'count': count, 'mw': mw, 'sx': mw / 3, 'sz': fh / 3, 'grid': grid}


def cage_escalier(bx, kp, w, d, gh, ht):
    """Cage d'escalier en saillie de 45 cm, percée d'une bande vitrée, au-dessus du hall et sur la façade arrière."""
    if kp.get('cage') is None: return
    u0 = -w / 2 + (kp['cage'] + .5) * kp['mw']; z0 = gh + .05; z1 = ht + .95; L = kp['mw'] - .10; g = .95
    for face in (-1, 1):
        u = -u0 * face; f = face * d / 2; y = f + face * .225
        for s in (-1, 1): bx(u + s * (L + g) / 4, y, (z0 + z1) / 2, (L - g) / 2, .45, z1 - z0, 'mur_' + kp['bis'])
        bx(u, y, z0 + .20, g, .45, .40, 'mur_' + kp['bis']); bx(u, y, z1 - .45, g, .45, .90, 'mur_' + kp['bis']); bx(u, y, z1 + .03, L + .12, .57, .06, 'alu_sombre')
        a, b = z0 + .40, z1 - .90; bx(u, f + face * .16, (a + b) / 2, g, .04, b - a, 'win_dark'); m = max(2, round((b - a) / 1.0))
        for k in range(m + 1): bx(u, f + face * .21, a + (b - a) * k / m, g, .08, .05, 'alu_sombre')
        for s in (-1, 1): bx(u + s * (g / 2 - .03), f + face * .21, (a + b) / 2, .06, .08, b - a, 'alu_sombre')


def trous_etage(kp, w, face, level, n, z0):
    """Ouvertures réelles d'un étage habillé : (centre, largeur, bas, haut)."""
    if kp.get('P'): return trous_perso(kp, w, face, level, z0)
    if not kp.get('mod'):
        a, h = (.88, 2.32) if level == n - 1 and n >= 4 else (.64, 2.46)
        return [(c, wd, z0 + a, z0 + h) for c, wd in kit_holes(kp, w, face, level)]
    out = []
    for i in range(kp['count']):
        if not kp['grid'][level, i]: continue
        c, wd, a, h = MOD_TROUS[kp['grid'][level, i][4]]; u = i * kp['mw'] + c * kp['sx']
        out.append(((-w / 2 + u) if face == -1 else (w / 2 - u), wd * kp['sx'], z0 + a * kp['sz'], z0 + h * kp['sz']))
    return out


def mur_perce(bx, pos, s0, s1, z0, z1, trous, t, mat):
    """Mur percé d'ouvertures de hauteurs différentes ; les fonds identiques sont regroupés."""
    zs = {(a, h) for _, _, a, h in trous}
    if len(zs) <= 1:
        a, h = next(iter(zs), (z0, z1)); wall_holes(bx, 'x', pos, s0, s1, z0, z1, [q[:2] for q in trous], a, h, t, mat); return
    e = s0
    for c, wd, a, h in sorted(trous):
        if c - wd / 2 - e > .02: bx((e + c - wd / 2) / 2, pos, (z0 + z1) / 2, c - wd / 2 - e, t, z1 - z0, mat, True)
        if a - z0 > .02: bx(c, pos, (z0 + a) / 2, wd, t, a - z0, mat, True)
        if z1 - h > .02: bx(c, pos, (h + z1) / 2, wd, t, z1 - h, mat, True)
        e = c + wd / 2
    if s1 - e > .02: bx((e + s1) / 2, pos, (z0 + z1) / 2, s1 - e, t, z1 - z0, mat, True)


def toit_moderne(b, bx, rr, w, d, ht, fam, kp):
    if kp['toit'] == 'zinc':                 # immeuble des années 1980 : toit à quatre pans peu pentu et débord de toit
        q = Batch(); hip(q, w + 1.0, d + 1.0, ht + .16, min(3.4, d * .24), 'slate'); b.add(q); bx(0, 0, ht + .08, w + 1.0, d + 1.0, .16, 'beton_clair'); bx(w * .18, d * .10, ht + min(3.4, d * .24) * .8 + .5, 1.1, .6, 1.4, 'mur_' + kp['bis']); return
    """Toit-terrasse : acrotère en béton, couvertine, édicule d'ascenseur, ventilations, panneaux solaires, sedum."""
    bx(0, 0, ht + .06, w - .5, d - .5, .12, 'sedum' if fam == 'eco' else 'gravillon', True)
    for s in (-1, 1):
        for ww, dd, u, v in ((.26, d + .06, s * (w / 2 - .10), 0), (w + .06, .26, 0, s * (d / 2 - .10))):
            bx(u, v, ht + .22, ww, dd, .56, 'beton_clair', True); bx(u, v, ht + .52, ww + .06, dd + .06, .04, 'alu_sombre')
    if kp['toit'] == 'attique' and w > 13 and d > 11:      # dernier étage en retrait, bardé, avec sa terrasse et son garde-corps
        W, D, h0, H_ = w - 5.0, d - 4.6, ht + .12, 2.85; bard = 'mur_' + kp['bis']; bx(0, 0, h0 + H_ / 2, W, D, H_, bard, True); bx(0, 0, h0 + H_ + .08, W + .9, D + .9, .16, 'beton_clair', True); bx(0, 0, h0 + H_ + .18, W + .96, D + .96, .04, 'alu_sombre')
        m = max(2, int(W / 3.2)); p = W / m
        for face in (-1, 1):
            for i in range(m):
                u = -W / 2 + (i + .5) * p; y = face * (D / 2 + .015); bx(u, y, h0 + 1.18, 2.1, .03, 2.2, 'win_dark')
                for k in (-1.05, 0, 1.05): bx(u + k, y + face * .02, h0 + 1.18, .06, .06, 2.26, 'alu_sombre')
                for z in (.08, 2.28): bx(u, y + face * .02, h0 + z, 2.16, .06, .06, 'alu_sombre')
        for face in (-1, 1):
            bx(0, face * (d / 2 - .10), ht + 1.10, w - .1, .04, .04, 'alu_sombre'); bx(face * (w / 2 - .10), 0, ht + 1.10, .04, d - .1, .04, 'alu_sombre')
            for i in range(int(w / 1.5) + 1): bx(-w / 2 + .1 + i * (w - .2) / int(w / 1.5), face * (d / 2 - .10), ht + .82, .03, .03, .56, 'alu_sombre')
            for i in range(1, int(d / 1.5)): bx(face * (w / 2 - .10), -d / 2 + i * d / int(d / 1.5), ht + .82, .03, .03, .56, 'alu_sombre')
        for i in range(3): b.cylinder((i - 1) * W * .25, D * .2, h0 + H_ + .55, .16, .7, 'metal_skin', 8)
        return
    s = rr.choice((-1, 1)); bx(s * w * .22, d * .12, ht + 1.35, 3.4, 3.0, 2.5, 'beton_clair', True); bx(s * w * .22, d * .12, ht + 2.64, 3.7, 3.3, .10, 'alu_sombre'); bx(s * w * .22, d * .12 - 1.51, ht + 1.15, .9, .04, 2.0, 'door_steel')
    for i in range(3): b.cylinder(-s * w * (.08 + .09 * i), d * .30, ht + .50, .14, .8, 'metal_skin', 8); b.cylinder(-s * w * (.08 + .09 * i), d * .30, ht + .95, .20, .10, 'metal_skin', 8)
    if fam != 'barre' or rr.random() < .5:
        for r_ in range(2):
            for i in range(max(2, int(w * .36 / 1.15))):
                u = -s * (w * .06 + i * 1.15); v = -d * .28 + r_ * 2.0
                if abs(u) > w / 2 - 1.2: break
                k = len(b.v); b.v += [(u - .53, v - .75, ht + .28), (u + .53, v - .75, ht + .28), (u + .53, v + .65, ht + .95), (u - .53, v + .65, ht + .95)]; b.face([k, k + 1, k + 2, k + 3], 'panneau_solaire')
                k = len(b.v); b.v += [(u + .53, v - .75, ht + .25), (u - .53, v - .75, ht + .25), (u - .53, v + .65, ht + .92), (u + .53, v + .65, ht + .92)]; b.face([k, k + 1, k + 2, k + 3], 'metal_skin'); b.box(u, v + .62, ht + .52, .9, .05, .80, 'metal_skin')
    elif rr.random() < .6: rateau(b, s * w * .22, d * .12, ht + 2.6)
