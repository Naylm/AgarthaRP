"""Mobilier original d'Estuaire (France, 2026) : modèles dessinés pour le projet, aucune marque, aucun asset tiers.

Repère de chaque modèle : mètres, Z vers le haut, origine au sol au centre, face avant vers -Y.
MOBILIER[nom] = (fonction, liste de boîtes de collision (x, y, z, l, p, h), rayon au sol)
Exécuté par build.py (via ville2026.py) ; utilise Batch, material, tex_material, font, centered, img_poster de street.py.
"""
import math as _m


class Mod(Batch):
    """Batch enrichi : tubes, tournages, extrusions. Les arêtes vives sont chanfreinées à l'export."""
    def tube(self, pts, r, mat, n=8, closed=False, caps=True):
        P = [Vector(p) for p in pts]; k = len(P); a = len(self.v); up = None; rings = []
        for i in range(k):
            q0 = P[(i - 1) % k] if closed or i else P[0]; q1 = P[(i + 1) % k] if closed or i < k - 1 else P[-1]
            t = (q1 - q0).normalized()
            if up is None:
                up = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized()
            up = (up - t * up.dot(t)).normalized(); w = t.cross(up)
            rings.append(len(self.v))
            self.v += [tuple(P[i] + (up * _m.cos(2 * _m.pi * j / n) + w * _m.sin(2 * _m.pi * j / n)) * r) for j in range(n)]
        for i in range(k if closed else k - 1):
            A, B = rings[i], rings[(i + 1) % k]
            for j in range(n):
                l = (j + 1) % n; self.face([A + j, A + l, B + l, B + j], mat)
        if caps and not closed:
            self.face([rings[0] + j for j in range(n)][::-1], mat); self.face([rings[-1] + j for j in range(n)], mat)

    def lathe(self, prof, mat, n=20, x=0, y=0):
        """prof : [(rayon, z)] de bas en haut."""
        rows = []
        for r, z in prof:
            rows.append(len(self.v)); self.v += [(x + r * _m.cos(2 * _m.pi * j / n), y + r * _m.sin(2 * _m.pi * j / n), z) for j in range(n)]
        for A, B in zip(rows, rows[1:]):
            for j in range(n):
                l = (j + 1) % n; self.face([A + j, A + l, B + l, B + j], mat)
        if prof[0][0] > 1e-4: self.face([rows[0] + j for j in range(n)][::-1], mat)
        if prof[-1][0] > 1e-4: self.face([rows[-1] + j for j in range(n)], mat)

    def prism(self, poly, x0, x1, mat, end=None):
        """Profil (y, z) dans le sens direct vu depuis +X, extrudé de x0 à x1."""
        n = len(poly); A = len(self.v); self.v += [(x0, y, z) for y, z in poly]; B = len(self.v); self.v += [(x1, y, z) for y, z in poly]
        for j in range(n):
            l = (j + 1) % n; self.face([A + j, A + l, B + l, B + j], mat)
        self.face([A + j for j in range(n)][::-1], end or mat); self.face([B + j for j in range(n)], end or mat)

    def slab(self, poly, z0, z1, mat):
        """Contour (x, y) direct, extrudé en hauteur."""
        n = len(poly); A = len(self.v); self.v += [(x, y, z0) for x, y in poly]; B = len(self.v); self.v += [(x, y, z1) for x, y in poly]
        for j in range(n):
            l = (j + 1) % n; self.face([A + j, A + l, B + l, B + j], mat)
        self.face([A + j for j in range(n)][::-1], mat); self.face([B + j for j in range(n)], mat)

    def bar(self, p, q, w, t, mat):
        """Barre rectangulaire entre deux points."""
        self.tube([p, q], w / 2, mat, 4) if abs(w - t) < 1e-6 else self.tube([p, q], (w + t) / 4, mat, 6)

    def pic(self, x, y, z, w, h, mat, back=False):
        """Image plane tournée vers -Y (ou +Y si back)."""
        s = -1 if back else 1; a = len(self.v)
        self.v += [(x - s * w / 2, y, z - h / 2), (x + s * w / 2, y, z - h / 2), (x + s * w / 2, y, z + h / 2), (x - s * w / 2, y, z + h / 2)]
        self.face([a, a + 1, a + 2, a + 3], mat, [(0, 0), (1, 0), (1, 1), (0, 1)])

    def two(self, P, mat, uv=None):
        """Toile visible des deux côtés (2 mm d'épaisseur, pour des normales propres)."""
        A, B, C = (Vector(P[i]) for i in (0, 1, 2)); n = (B - A).cross(C - A).normalized() * .002
        for s, q in ((1, P), (-1, P[::-1])):
            i = len(self.v); self.v += [tuple(Vector(p) + n * s) for p in q]; self.face(list(range(i, i + len(q))), mat)

    def ring(self, x, y, z, R, r, mat, axis='y', n=24, m=8):
        f = {'y': lambda t: (x + R * _m.cos(t), y, z + R * _m.sin(t)), 'x': lambda t: (x, y + R * _m.cos(t), z + R * _m.sin(t)),
             'z': lambda t: (x + R * _m.cos(t), y + R * _m.sin(t), z)}[axis]
        self.tube([f(2 * _m.pi * k / n) for k in range(n)], r, mat, m, closed=True)

    def turned(self, other, x=0, y=0, z=0, rot=0): self.add(other, x, y, z, rot)


def arc(cx, cz, r, a0, a1, n, y=0):
    return [(cx + r * _m.cos(_m.radians(a0 + (a1 - a0) * k / n)), y, cz + r * _m.sin(_m.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def rrect(w, d, r, n=4):
    out = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        out += [(cx + r * _m.cos(_m.radians(a0 + 90 * k / n)), cy + r * _m.sin(_m.radians(a0 + 90 * k / n))) for k in range(n + 1)]
    return out


# --------------------------------------------------------------------------- matériaux
for n, c, r, m in [('m_anthracite', (.045, .05, .055), .42, .3), ('m_alu', (.62, .64, .65), .32, .9), ('m_inox', (.55, .56, .57), .22, 1.0),
                   ('m_caoutchouc', (.02, .02, .022), .85, 0), ('m_blanc_laque', (.86, .87, .87), .28, 0), ('m_vert_ve', (.03, .42, .20), .4, 0),
                   ('m_turquoise', (.02, .36, .38), .32, .1), ('m_jaune_postal', (.90, .55, .02), .32, 0), ('m_bleu_nuit', (.03, .07, .20), .35, .1),
                   ('m_rouge_incendie', (.55, .02, .015), .32, .05), ('m_vert_fonte', (.02, .09, .055), .42, .3), ('m_rotin', (.52, .33, .16), .7, 0),
                   ('m_marbre', (.80, .79, .76), .25, 0), ('m_toile_ecru', (.80, .73, .60), .9, 0), ('m_toile_rouge', (.42, .04, .04), .9, 0),
                   ('m_toile_verte', (.05, .22, .12), .9, 0), ('m_bronze', (.13, .10, .06), .45, .8), ('m_dore', (.70, .48, .15), .35, .9),
                   ('m_led_verte', (.10, .95, .35), .3, 0), ('m_sac', (.75, .80, .82), .35, 0), ('m_orange_fruit', (.90, .35, .03), .55, 0),
                   ('m_vert_legume', (.16, .38, .06), .6, 0), ('m_tomate', (.65, .05, .02), .4, 0), ('m_pomme_terre', (.50, .36, .18), .85, 0),
                   ('m_feu_rouge', (.60, .01, .01), .25, 0), ('m_phare', (.92, .94, .96), .12, .1)]:
    material(n, c, r, m)
material('m_chene', (.42, .27, .15), .7, 0, 'wood', .8)
material('m_granit_poli', (.95, .94, .92), .5, 0, 'plaster', .9)


def _plaque(title, lines, w, h, bg, fg=(250, 250, 248), size=.2, accent=None):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im)
    f = int(h * size)
    while d.textlength(title, font=font(f)) > w * .88: f -= 2
    y = h * (.5 if not lines else .24); centered(d, title, font(f), w / 2, y, fg)
    if accent: d.rectangle((w * .1, y + f * .8, w * .9, y + f * .8 + max(3, h * .012)), fill=accent)
    for k, ln in enumerate(lines):
        g = int(h * size * .55)
        while d.textlength(ln, font=font(g, False)) > w * .88: g -= 1
        centered(d, ln, font(g, False), w / 2, h * (.46 + .5 * (k + .5) / max(1, len(lines))), fg)
    return im


def _img_borne():
    im = _plaque('RECHARGE', ['2 × 22 kW', 'Type 2 · badge ou carte'], 512, 640, (18, 24, 28), accent=(40, 220, 110)); d = ImageDraw.Draw(im)
    return im
tex_material('sg_borne', _img_borne(), .2)
tex_material('sg_velo', _plaque('BICLOIRE', ['Vélos en libre-service', '1 · Choisissez un vélo', '2 · Scannez le code', '3 · Bonne route !'], 512, 1024, (6, 110, 116), size=.09, accent=(255, 255, 255)), .35)
tex_material('sg_tri_verre', _plaque('VERRE', ['Bouteilles, bocaux'], 512, 384, (20, 110, 60)), .4)
tex_material('sg_tri_emballage', _plaque('EMBALLAGES', ['Papiers, cartons,', 'plastiques, métal'], 512, 384, (215, 165, 0), (30, 30, 30)), .4)
tex_material('sg_tri_ordures', _plaque('ORDURES', ['Sacs fermés'], 512, 384, (70, 74, 78)), .4)
tex_material('sg_horodateur', _plaque('P', ['PAYEZ ICI', 'Lun. – sam. 9h – 19h', 'Pause gratuite 12h – 14h'], 512, 512, (0, 72, 160), size=.3), .35)
tex_material('sg_courrier', _plaque('COURRIER', ['Levée 16h00'], 512, 256, (245, 178, 12), (10, 30, 90), size=.3), .35)
tex_material('sg_ligne_bus', _plaque('BUS', ['1  Gare ⇄ Vieux-Bourg', '2  Hôpital ⇄ Prairie', 'N  Navette de nuit'], 512, 768, (250, 250, 248), (12, 40, 90), size=.13, accent=(6, 110, 116)), .35)
tex_material('sg_girouette', _plaque('1  VIEUX-BOURG', [], 1024, 160, (12, 12, 14), (255, 170, 30), size=.75), .3)
tex_material('sg_morts', _plaque('AUX ENFANTS', ["D'ESTUAIRE", 'MORTS POUR LA FRANCE', '1914 – 1918', '1939 – 1945'], 512, 768, (150, 148, 142), (120, 88, 26), size=.11), .55)
tex_material('sg_lavoir', _plaque('LAVOIR', ['1868'], 512, 256, (196, 184, 160), (70, 62, 50), size=.32), .8)
tex_material('sg_prix', _plaque('PRODUITS', ['du Pays de Retz'], 512, 256, (28, 40, 34), (240, 236, 220), size=.3), .8)


# --------------------------------------------------------------------------- modèles
def borne_recharge():
    b = Mod(); b.slab(rrect(.62, .5, .05), 0, .10, 'concrete')
    b.slab(rrect(.42, .28, .07, 5), .10, 1.52, 'm_blanc_laque'); b.slab(rrect(.43, .29, .07, 5), 1.52, 1.62, 'm_vert_ve')
    b.slab(rrect(.435, .295, .07, 5), 1.505, 1.52, 'm_led_verte')
    b.box(0, -.142, 1.23, .34, .012, .44, 'm_anthracite'); b.pic(0, -.1495, 1.23, .31, .39, 'sg_borne')
    for sx in (-1, 1):
        b.box(sx * .213, 0, .92, .02, .17, .22, 'm_anthracite')
        t = Mod(); t.lathe([(.048, 0), (.05, .03), (.036, .035), (.036, .012)], 'm_caoutchouc', 14)
        b.v += [(sx * (.222 + vz), vy, .93 + vx * sx) for vx, vy, vz in t.v]; o = len(b.v) - len(t.v)
        b.f += [tuple(i + o for i in f) for f in t.f]; b.mat += t.mat; b.uv += t.uv
        b.tube([(sx * .25, 0, .93), (sx * .30, -.01, .90), (sx * .325, -.03, .72), (sx * .31, -.06, .46), (sx * .27, -.09, .36), (sx * .235, -.08, .42), (sx * .225, -.05, .62)], .013, 'm_caoutchouc', 8)
    for sx in (-1, 1):   # arceaux de protection
        b.tube([(sx * .62, -.22, 0), (sx * .62, -.22, .62), (sx * .62, -.17, .70), (sx * .62, .17, .70), (sx * .62, .22, .62), (sx * .62, .22, 0)], .03, 'm_inox', 10)
    return b


def velo_libre():
    b = Mod(); R = .325; xa, xf = -.52, .52
    for x in (xa, xf):
        b.ring(x, 0, R + .02, R, .022, 'm_caoutchouc', 'y', 28, 8); b.ring(x, 0, R + .02, R - .025, .009, 'm_alu', 'y', 28, 6)
        b.tube([(x, -.05, R + .02), (x, .05, R + .02)], .028, 'm_alu', 10)
        for k in range(12):
            t = 2 * _m.pi * k / 12; b.tube([(x, .02 * (-1) ** k, R + .02), (x + (R - .03) * _m.cos(t), 0, R + .02 + (R - .03) * _m.sin(t))], .0022, 'm_alu', 3, caps=False)
        b.tube([(x + (R + .04) * _m.cos(_m.radians(a)), 0, R + .02 + (R + .04) * _m.sin(_m.radians(a))) for a in range(15, 176, 16)], .022, 'm_turquoise', 6)
    z = R + .02
    b.tube([(xf, 0, z), (.44, 0, .72), (.38, 0, .96)], .024, 'm_turquoise', 10)          # fourche
    b.tube([(.43, 0, .74), (.20, 0, .48), (-.08, 0, .34), (-.16, 0, .34)], .034, 'm_turquoise', 10)   # col de cygne
    b.tube([(-.13, 0, .30), (-.24, 0, .78), (-.265, 0, .90)], .022, 'm_turquoise', 10)
    for sy in (-.045, .045): b.tube([(xa, sy, z), (-.14, sy, .32)], .012, 'm_turquoise', 6); b.tube([(xa, sy, z), (-.22, sy * .6, .68)], .010, 'm_turquoise', 6)
    b.slab([(-.42, -.09), (-.30, -.075), (-.14, -.022), (-.14, .022), (-.30, .075), (-.42, .09)], .90, .955, 'm_caoutchouc')
    b.tube([(.26, -.30, 1.02), (.34, -.20, 1.05), (.38, 0, 1.0), (.34, .20, 1.05), (.26, .30, 1.02)], .012, 'm_anthracite', 8)
    for sy in (-1, 1): b.tube([(.26, sy * .30, 1.02), (.20, sy * .33, 1.01)], .018, 'm_caoutchouc', 8)
    # panier, carter, pédalier, antivol
    for zz, w in ((.74, .13), (.84, .15), (.94, .165)): b.tube([(.50 + sx * w, sy * w, zz) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .006, 'm_anthracite', 5, closed=True)
    for k in range(8):
        a = _m.pi * 2 * k / 8 + .39; cx, cy = _m.cos(a), _m.sin(a); q = 1 / max(abs(cx), abs(cy)); b.tube([(.50 + cx * q * .13, cy * q * .13, .74), (.50 + cx * q * .165, cy * q * .165, .94)], .004, 'm_anthracite', 4)
    b.box(.50, 0, .74, .26, .26, .012, 'm_anthracite'); b.box(-.32, -.055, .335, .46, .02, .10, 'm_anthracite')
    b.tube([(-.14, -.07, .33), (-.14, .07, .33)], .05, 'm_alu', 10)
    for s in (-1, 1): b.tube([(-.14, s * .08, .33), (-.14 + s * .10, s * .085, .33 - s * .13)], .010, 'm_alu', 6); b.box(-.14 + s * .10, s * .135, .33 - s * .13, .09, .09, .02, 'm_caoutchouc')
    b.box(-.885, 0, .50, .03, .06, .05, 'm_feu_rouge')
    return b


def station_velos(taken=(1, 1, 0, 1, 1, 0)):
    b = Mod(); n = len(taken); L = n * .72
    b.box(0, .62, .02, L + .5, .34, .04, 'm_alu')
    for k in range(n):
        x = -L / 2 + (k + .5) * .72
        b.slab([(x + px, .62 + py) for px, py in rrect(.17, .24, .05)], .04, .74, 'm_blanc_laque'); b.slab([(x + px, .62 + py) for px, py in rrect(.18, .25, .05)], .74, .80, 'm_turquoise')
        b.box(x, .495, .56, .07, .03, .16, 'm_anthracite'); b.box(x, .5, .70, .03, .012, .03, 'm_led_verte' if taken[k] else 'm_feu_rouge')
        if taken[k]: b.add(velo_libre(), x, -.36, 0, _m.pi / 2)
    x = L / 2 + .75                     # totem
    b.slab([(x + px, .62 + py) for px, py in rrect(.62, .16, .05)], 0, 2.15, 'm_blanc_laque'); b.slab([(x + px, .62 + py) for px, py in rrect(.63, .17, .05)], 2.15, 2.27, 'm_turquoise')
    b.pic(x, .534, 1.25, .54, 1.08, 'sg_velo'); b.pic(x, .706, 1.25, .54, 1.08, 'sg_velo', True)
    return b


def colonnes_enterrees():
    b = Mod()
    for k, (m, col, face) in enumerate((('m_vert_ve', 'v', 'sg_tri_verre'), ('m_jaune_postal', 'j', 'sg_tri_emballage'), ('m_anthracite', 'o', 'sg_tri_ordures'))):
        x = (k - 1) * 1.9
        b.box(x, 0, .015, 1.78, 1.78, .03, 'm_alu'); b.box(x, 0, .034, 1.66, 1.66, .012, 'paving')
        b.slab([(x + px, py) for px, py in rrect(.66, .66, .12, 5)], .04, 1.02, 'm_inox'); b.slab([(x + px, py) for px, py in rrect(.68, .68, .12, 5)], 1.02, 1.10, m)
        b.pic(x, -.334, .42, .50, .375, face)
        if col == 'v':
            t = [(x + .15 * _m.cos(a), -.345, .84 + .11 * _m.sin(a)) for a in [2 * _m.pi * q / 16 for q in range(16)]]
            i = len(b.v); b.v += t; b.face(list(range(i, i + 16)), 'm_caoutchouc'); b.tube(t, .012, m, 6, closed=True)
        else:
            b.box(x, -.335, .83, .50, .03, .24, 'm_anthracite'); b.tube([(x - .17, -.36, .76), (x - .17, -.39, .76), (x + .17, -.39, .76), (x + .17, -.36, .76)], .010, 'm_alu', 6)
    return b


def abribus():
    b = Mod(); W, D, Hh = 4.2, 1.5, 2.45
    for x in (-W / 2, -W / 6, W / 6, W / 2): b.box(x, D / 2 - .05, Hh / 2, .07, .07, Hh, 'm_anthracite')
    for x in (-W / 2, W / 2): b.box(x, -D / 2 + .25, Hh / 2, .07, .07, Hh, 'm_anthracite')
    b.box(0, 0, Hh + .04, W + .5, D + .35, .10, 'm_anthracite'); b.box(0, 0, Hh + .105, W + .3, D + .15, .03, 'm_alu'); b.box(0, -.1, Hh - .025, W * .8, .06, .025, 'lamp')
    for k in range(3): b.box(-W / 3 + k * W / 3, D / 2 - .05, 1.22, W / 3 - .11, .012, 1.95, 'glass_tint')
    b.box(-W / 2, .1, 1.22, .012, .95, 1.95, 'glass_tint')
    for zz in (.22, 2.22): b.box(0, D / 2 - .05, zz, W, .045, .045, 'm_anthracite')
    # caisson d'affichage double face sur le côté droit
    b.box(W / 2, .1, 1.24, .14, 1.0, 2.0, 'm_anthracite')
    for s in (-1, 1):
        a = len(b.v); y0, y1 = (.1 - .43, .1 + .43)[::s], None; xx = W / 2 + s * .072; ya, yb = y0
        b.v += [(xx, ya, .40), (xx, yb, .40), (xx, yb, 2.08), (xx, ya, 2.08)]; b.face([a, a + 1, a + 2, a + 3], 'sg_poster0' if s > 0 else 'sg_poster5', [(0, 0), (1, 0), (1, 1), (0, 1)])
    # banc et plan des lignes
    for x in (-1.35, .15): b.box(x, .42, .22, .06, .30, .44, 'm_anthracite')
    for k in range(4): b.box(-.6, .29 + k * .085, .455, 2.1, .068, .03, 'm_chene')
    b.box(1.35, D / 2 - .085, 1.45, .62, .03, .92, 'm_alu'); b.pic(1.35, D / 2 - .103, 1.45, .56, .84, 'sg_ligne_bus')
    return b


def poteau_bus():
    b = Mod(); b.lathe([(.12, 0), (.12, .02), (.035, .03), (.035, 2.75)], 'm_anthracite', 14); b.box(.24, 0, 2.45, .42, .035, .56, 'm_alu')
    for bk in (False, True): b.pic(.24, .0185 if bk else -.0185, 2.45, .38, .52, 'sg_ligne_bus', bk)
    b.box(0, -.045, 1.45, .28, .03, .40, 'm_alu'); b.pic(0, -.0615, 1.45, .25, .37, 'sg_ligne_bus'); return b


def boite_lettres():
    b = Mod(); b.slab(rrect(.34, .30, .03), 0, .04, 'm_anthracite'); b.box(0, 0, .30, .12, .12, .54, 'm_anthracite')
    prof = [(-.19, .56), (.19, .56), (.19, 1.22)] + [(.19 * _m.cos(a), 1.22 + .10 * _m.sin(a)) for a in [_m.pi * k / 10 for k in range(1, 10)]] + [(-.19, 1.22)]
    b.prism(prof, -.28, .28, 'm_jaune_postal')
    b.box(0, -.197, 1.15, .42, .018, .05, 'm_anthracite'); b.box(0, -.21, 1.19, .46, .045, .014, 'm_jaune_postal')
    b.pic(0, -.1915, .97, .42, .21, 'sg_courrier'); b.box(0, -.193, .73, .44, .008, .22, 'm_jaune_postal'); b.tube([(.17, -.20, .73), (.17, -.215, .73)], .014, 'm_inox', 8)
    return b


def horodateur():
    b = Mod(); b.slab(rrect(.30, .26, .03), 0, .04, 'm_anthracite'); b.slab(rrect(.22, .18, .05, 5), .04, .82, 'm_anthracite')
    b.prism([(-.15, .82), (.13, .82), (.13, 1.62), (-.06, 1.62), (-.15, 1.40)], -.16, .16, 'm_bleu_nuit')
    a = len(b.v); b.v += [(-.13, -.146, 1.425), (.13, -.146, 1.425), (.13, -.068, 1.615), (-.13, -.068, 1.615)]; b.face([a, a + 1, a + 2, a + 3], 'win_dark')
    b.pic(0, -.1515, 1.21, .25, .25, 'sg_horodateur'); b.box(0, -.155, .96, .20, .015, .09, 'm_inox'); b.box(.09, -.157, 1.055, .05, .012, .03, 'm_led_verte')
    b.tube([(0, .05, 1.62), (0, .05, 1.78)], .02, 'm_anthracite', 8)
    b.prism([(-.14, 1.76), (.20, 1.90), (.193, 1.918), (-.147, 1.778)], -.20, .20, 'win_dark', 'm_alu'); return b


def _chaise():
    b = Mod()
    for sx in (-1, 1):
        b.tube([(sx * .19, -.19, 0), (sx * .18, -.18, .44)], .012, 'm_rotin', 6)
        b.tube([(sx * .20, .24, 0), (sx * .18, .19, .44), (sx * .185, .25, .70), (sx * .13, .29, .86), (0, .30, .90)], .012, 'm_rotin', 6)
        b.tube([(sx * .185, -.185, .22), (sx * .19, .215, .22)], .008, 'm_rotin', 5)
    b.slab(rrect(.42, .42, .10, 4), .435, .46, 'm_toile_verte'); b.tube([(x, y, .447) for x, y in rrect(.42, .42, .10, 3)], .014, 'm_rotin', 6, closed=True)
    a = len(b.v); P = [(-.165, .205, .52), (.165, .205, .52), (.175, .25, .70), (.12, .285, .84), (-.12, .285, .84), (-.175, .25, .70)]
    b.v += P + [(x, y + .012, z) for x, y, z in P]
    for f in ((0, 1, 2, 5), (5, 2, 3, 4)): b.face([a + i for i in f], 'm_toile_verte'); b.face([a + 6 + i for i in f[::-1]], 'm_toile_verte')
    return b


def _table():
    b = Mod(); b.lathe([(.02, .02), (.02, .70)], 'm_vert_fonte', 10)
    for k in range(3):
        t = 2 * _m.pi * k / 3 + .5; b.tube([(0, 0, .16), (.10 * _m.cos(t), .10 * _m.sin(t), .12), (.24 * _m.cos(t), .24 * _m.sin(t), .015)], .016, 'm_vert_fonte', 6)
    b.lathe([(.30, .705), (.31, .71), (.31, .735), (.30, .74)], 'm_marbre', 24); b.ring(0, 0, .722, .312, .008, 'm_dore', 'z', 24, 5); return b


def terrasse_bistro():
    b = _table()
    for t in (_m.pi / 2 + .25, -_m.pi / 2 + .25): b.add(_chaise(), .60 * _m.cos(t), .60 * _m.sin(t), 0, t - _m.pi / 2)
    b.lathe([(.028, .74), (.034, .80), (.036, .83)], 'm_marbre', 10, .12, .08); b.box(-.1, -.06, .745, .10, .07, .008, 'm_anthracite'); return b


def parasol(toile):
    b = Mod(); b.box(0, 0, .04, .55, .55, .08, 'm_granit_poli'); b.lathe([(.026, .08), (.024, 2.62), (.04, 2.64), (.0, 2.72)], 'm_chene', 10)
    n = 8; R = 1.45; R_ = [(0, 2.66), (R * .5, 2.46), (R, 2.20), (R, 2.03)]
    P = lambda r, z, k: (r * _m.cos(2 * _m.pi * k / n), r * _m.sin(2 * _m.pi * k / n), z)
    for k in range(n):
        b.two([(0, 0, 2.66), P(*R_[1], k), P(*R_[1], k + 1)], toile)
        for ro, m in ((1, toile), (2, 'm_toile_ecru')): b.two([P(*R_[ro], k), P(*R_[ro + 1], k), P(*R_[ro + 1], k + 1), P(*R_[ro], k + 1)], m)
        t = 2 * _m.pi * k / n; b.tube([(0, 0, 2.60), (R * _m.cos(t), R * _m.sin(t), 2.185)], .008, 'm_chene', 4)
    return b


def terrasse_parasol():
    b = parasol('m_toile_rouge')
    for sx in (-1, 1):
        b.add(_table(), sx * .78, 0, 0)
        for sy in (-1, 1): b.add(_chaise(), sx * .80, sy * .60, 0, 0 if sy > 0 else _m.pi)
    return b


def banc_lattes():
    b = Mod()
    for x in (-.78, 0, .78):
        b.tube([(x, -.26, 0), (x, -.23, .20), (x, -.24, .40), (x, .02, .40), (x, .15, .42), (x, .22, .62), (x, .30, .86)], .022, 'm_vert_fonte', 8)
        b.tube([(x, .27, 0), (x, .20, .22), (x, .14, .41)], .022, 'm_vert_fonte', 8)
        for y in (-.26, .27): b.lathe([(.05, 0), (.05, .015), (.025, .03)], 'm_vert_fonte', 10, x, y)
    for k in range(5): b.box(0, -.21 + k * .083, .437 - .012 * _m.sin(k / 4 * _m.pi), 1.9, .068, .032, 'm_chene')
    for k in range(4):
        z = .52 + k * .095; y = .165 + (z - .45) * .33; b.prism([(y - .016, z - .036), (y + .014, z - .042), (y + .038, z + .034), (y + .008, z + .040)], -.95, .95, 'm_chene')
    return b


def corbeille_sac():
    b = Mod(); b.lathe([(.05, 0), (.05, .015), (.028, .03), (.028, 1.18), (.0, 1.20)], 'm_anthracite', 12, 0, .27)
    b.tube([(0, .27, 1.02), (0, .20, 1.02)], .014, 'm_anthracite', 6); b.ring(0, 0, 1.02, .205, .014, 'm_anthracite', 'z', 24, 8); b.ring(0, 0, .16, .17, .008, 'm_anthracite', 'z', 20, 6)
    b.tube([(0, .27, .16), (0, .17, .16)], .010, 'm_anthracite', 6)
    b.lathe([(.12, .20), (.165, .24), (.18, .42), (.175, .62), (.192, .86), (.200, 1.03), (.212, 1.045), (.214, .96)], 'm_sac', 18)
    b.lathe([(.23, 1.22), (.21, 1.25), (.0, 1.29)], 'm_anthracite', 24)
    for t in (.9, 2.24, 4.71): b.tube([(.205 * _m.cos(t), .205 * _m.sin(t), 1.02), (.21 * _m.cos(t), .21 * _m.sin(t), 1.23)], .007, 'm_anthracite', 5)
    return b


def poteau_incendie():
    b = Mod(); b.lathe([(.17, 0), (.17, .03), (.10, .04), (.10, .12), (.125, .14), (.125, .82), (.115, .90), (.07, .97), (.035, .98), (.035, 1.02), (.0, 1.02)], 'm_rouge_incendie', 24)
    b.lathe([(.13, .74), (.132, .76), (.132, .79), (.13, .81)], 'm_blanc_laque', 24); b.lathe([(.022, 1.0), (.022, 1.06)], 'm_inox', 4)
    for t, r in ((-_m.pi / 2, .058), (-_m.pi / 2 + 1.15, .042), (-_m.pi / 2 - 1.15, .042)):
        dx, dy = _m.cos(t), _m.sin(t); b.tube([(dx * .09, dy * .09, .46), (dx * .165, dy * .165, .46)], r, 'm_rouge_incendie', 14); b.tube([(dx * .165, dy * .165, .46), (dx * .20, dy * .20, .46)], r * 1.12, 'm_alu', 14)
    return b


def mupi(k):
    def f():
        b = Mod(); b.box(0, 0, .05, .70, .28, .10, 'm_granit_poli'); b.slab(rrect(.36, .14, .04), .10, .62, 'm_anthracite'); b.slab(rrect(1.34, .20, .06), .62, 2.62, 'm_anthracite')
        b.pic(0, -.1015, 1.62, 1.20, 1.72, f'sg_poster{k}'); b.pic(0, .1015, 1.62, 1.20, 1.72, f'sg_poster{(k + 3) % 8}', True); b.slab(rrect(1.38, .24, .06), 2.62, 2.68, 'm_alu'); return b
    return f


def arceaux_velo():
    b = Mod()
    for k in range(4):
        x = (k - 1.5) * .95; b.tube([(x, -.38, 0), (x, -.38, .66)] + [(x, -.38 + .14 - .14 * _m.cos(a), .66 + .14 * _m.sin(a)) for a in (.4, .8, 1.2, 1.57)] + [(x, .38 - .14 + .14 * _m.sin(a), .66 + .14 * _m.cos(a)) for a in (0, .4, .8, 1.2, 1.57)] + [(x, .38, 0)], .025, 'm_inox', 10)
        for y in (-.38, .38): b.lathe([(.06, 0), (.06, .012), (.027, .014)], 'm_inox', 12, x, y)
        b.tube([(x, -.36, .40), (x, .36, .40)], .012, 'm_inox', 8)
    return b


def monument_morts():
    b = Mod()
    for k, (s, z0, z1) in enumerate(((3.2, 0, .18), (2.5, .18, .36), (1.8, .36, .54))): b.box(0, 0, (z0 + z1) / 2, s, s, z1 - z0, 'm_granit_poli')
    b.box(0, 0, 1.14, 1.15, 1.15, 1.20, 'm_granit_poli'); b.box(0, 0, 1.80, 1.32, 1.32, .14, 'm_granit_poli')
    a = len(b.v)
    for s, z in ((.40, 1.87), (.27, 5.1), (0, 5.55)): b.v += [(x * s, y * s, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for r in (0, 1):
        for j in range(4): l = (j + 1) % 4; b.face([a + r * 4 + j, a + r * 4 + l, a + r * 4 + 4 + l, a + r * 4 + 4 + j], 'm_granit_poli')
    b.pic(0, -.578, 1.14, .74, 1.05, 'sg_morts')
    b.tube([(0, -.42, 2.1), (.02, -.40, 2.7), (0, -.375, 3.35)], .012, 'm_dore', 6)          # palme
    for k in range(11):
        z = 2.25 + k * .10; L = .20 * _m.sin(_m.pi * (k + 1.5) / 13)
        for s in (-1, 1):
            i = len(b.v); y = -.425 + (z - 2.1) * .038; b.v += [(0, y, z), (s * L, y - .015, z + .12), (s * L * .7, y - .01, z + .16), (0, y, z + .05)]; b.face([i, i + 1, i + 2, i + 3] if s > 0 else [i + 3, i + 2, i + 1, i], 'm_dore')
    for x in (-1, 1):
        for y in (-1, 1): b.lathe([(.11, 0), (.11, .08), (.075, .12), (.085, .66), (.10, .72), (.06, .84), (0, .90)], 'm_bronze', 14, x * 2.15, y * 2.15)
    for i, (p, q) in enumerate((((-2.15, 2.15), (2.15, 2.15)), ((-2.15, -2.15), (-2.15, 2.15)), ((2.15, -2.15), (2.15, 2.15)))):
        b.tube([(p[0] + (q[0] - p[0]) * t / 10, p[1] + (q[1] - p[1]) * t / 10, .66 - 1.0 * (t / 10) * (1 - t / 10)) for t in range(11)], .018, 'm_bronze', 6)
    for sx in (-1, 1): b.box(sx * .95, -1.05, .30 + .32, .50, .32, .26, 'm_granit_poli'); b.crown(sx * .95, -1.05, .84, .27, .18, .16, 'm_vert_legume', 10); b.crown(sx * .95, -1.08, .92, .20, .14, .09, 'm_tomate', 9)
    return b


def fontaine_place():
    b = Mod(); b.lathe([(2.7, 0), (2.7, .14), (2.35, .15), (2.32, .24), (2.40, .52), (2.46, .60), (2.40, .66), (2.12, .66), (2.08, .60), (2.08, .20)], 'stone', 40)
    b.lathe([(2.085, .50), (0.0, .502)], 'water', 40); b.lathe([(.55, .2), (.50, .62), (.30, .78), (.24, 1.1), (.27, 1.5), (.20, 1.58), (.85, 1.72), (1.0, 1.86), (.98, 1.90), (.85, 1.82), (.25, 1.76)], 'stone', 32)
    b.lathe([(.86, 1.835), (0.0, 1.836)], 'water', 32); b.lathe([(.18, 1.8), (.13, 2.2), (.15, 2.42), (.48, 2.56), (.52, 2.62), (.12, 2.60), (.10, 2.86), (.16, 2.98), (.08, 3.12), (0, 3.2)], 'stone', 24)
    for k in range(8):
        t = 2 * _m.pi * k / 8; b.tube([(_m.cos(t) * (.92 + .16 * q), _m.sin(t) * (.92 + .16 * q), 1.84 - .10 * q - .115 * q * q + .06 * (q > 0)) for q in (0, .8, 1.6, 2.4, 3.1)], .012, 'm_phare', 5)
    return b


def lavoir():
    b = Mod(); W, D = 9.0, 6.0
    b.box(0, 0, .03, W + .6, D + .6, .06, 'promenade_stone')
    b.box(0, D / 2 - .2, 1.35, W, .4, 2.7, 'stone')
    for sx in (-1, 1): b.box(sx * (W / 2 - .2), D / 4, 1.35, .4, D / 2 - .0, 2.7, 'stone')
    # bassin à margelle inclinée
    for y, s in ((-1.35, 1), (1.35, -1)): b.prism([(y + s * .28, .06), (y - .28 * s, .06), (y - .34 * s, .52), (y + .28 * s, .66)][::(1 if s < 0 else -1)], -3.2, 3.2, 'promenade_stone')
    for sx in (-1, 1): b.box(sx * 3.05, 0, .33, .32, 2.45, .56, 'promenade_stone')
    b.box(0, 0, .10, 5.8, 2.2, .08, 'stone'); b.box(0, 0, .46, 5.8, 2.15, .02, 'water')
    b.box(0, D / 2 - .5, .95, .34, .25, .34, 'promenade_stone'); b.tube([(0, D / 2 - .6, .98), (0, 1.55, .97), (0, 1.40, .90)], .03, 'm_bronze', 8); b.tube([(0, 1.40, .88), (0, 1.33, .7), (0, 1.05, .47)], .014, 'm_phare', 6)
    # charpente
    for x in (-W / 2 + .2, -1.45, 1.45, W / 2 - .2):
        b.box(x, -D / 2 + .2, 1.38, .20, .20, 2.64, 'm_chene'); b.box(x, -D / 2 + .2, .12, .32, .32, .24, 'promenade_stone'); b.box(x, 0, 2.80, .18, D, .20, 'm_chene')
        b.tube([(x, -D / 2 + .2, 2.75), (x, 0, 4.25), (x, D / 2 - .2, 2.75)], .07, 'm_chene', 4); b.box(x, 0, 3.5, .14, .14, 1.4, 'm_chene')
        for s in (-1, 1):
            if abs(x + s * .7) < W / 2: b.tube([(x, -D / 2 + .2, 2.15), (x + s * .6, -D / 2 + .2, 2.72)], .05, 'm_chene', 4)
    b.box(0, -D / 2 + .2, 2.80, W, .20, .20, 'm_chene'); b.box(0, 0, 4.28, W + .4, .14, .18, 'm_chene')
    t = .09
    for s in (-1, 1):
        e, r = s * (D / 2 + .45), 0; pr = [(e, 2.62), (r, 4.40), (r, 4.40 + t), (e, 2.62 + t)]; b.prism(pr if s < 0 else pr[::-1], -W / 2 - .35, W / 2 + .35, 'terracotta', 'm_chene')
    b.tube([(-W / 2 - .36, 0, 4.49), (W / 2 + .36, 0, 4.49)], .11, 'terracotta', 10)
    for sx in (-1, 1):
        a = len(b.v); x = sx * (W / 2 - .2)
        for dx in (-.15, .15): b.v += [(x + dx, .0, 2.7), (x + dx, D / 2, 2.7), (x + dx, 0, 4.33)]
        for f in ((0, 2, 1), (3, 4, 5), (0, 3, 5, 2), (0, 1, 4, 3), (1, 2, 5, 4)): b.face([a + i for i in f], 'stone')
    b.box(0, D / 2 - .42, 1.95, .9, .04, .45, 'stone'); b.pic(0, D / 2 - .441, 1.95, .84, .42, 'sg_lavoir'); return b


def etal_marche(toile, produits):
    def f():
        b = Mod(); W, D = 3.0, 2.2
        for x in (-W / 2, W / 2):
            for y, h in ((-D / 2, 2.25), (D / 2, 2.6)): b.tube([(x, y, 0), (x, y, h)], .022, 'm_alu', 8); b.box(x, y, .01, .12, .12, .02, 'm_alu')
            b.tube([(x, -D / 2, 2.25), (x, D / 2, 2.6)], .018, 'm_alu', 6)
        for y, h in ((-D / 2, 2.25), (D / 2, 2.6)): b.tube([(-W / 2, y, h), (W / 2, y, h)], .018, 'm_alu', 6)
        for k in range(12):
            x0, x1 = -W / 2 - .06 + k * (W + .12) / 12, -W / 2 - .06 + (k + 1) * (W + .12) / 12; m = toile if k % 2 else 'm_toile_ecru'
            for P in ([(x0, -D / 2 - .5, 2.13), (x1, -D / 2 - .5, 2.13), (x1, D / 2 + .1, 2.66), (x0, D / 2 + .1, 2.66)], [(x0, -D / 2 - .5, 1.92), (x1, -D / 2 - .5, 1.92), (x1, -D / 2 - .5, 2.13), (x0, -D / 2 - .5, 2.13)]):
                b.two(P, m)
        for x in (-1.2, 1.2):
            for y in (-.85, -.05): b.box(x, y, .36, .05, .05, .72, 'm_chene')
        b.prism([(-1.05, .70), (.15, .84), (.15, .88), (-1.05, .74)], -1.42, 1.42, 'm_chene')
        b.two([(-1.42, -1.056, .10), (1.42, -1.056, .10), (1.42, -1.056, .72), (-1.42, -1.056, .72)], toile)
        r = random.Random(toile)
        for c in range(5):
            for q in range(2):
                x, y = -1.12 + c * .56, -.75 + q * .56; z = .74 + (y + 1.05) * .117 + .01; m = produits[(c + q * 2) % len(produits)]
                for dy in (-.24, .24): b.box(x, y + dy, z + .07, .50, .015, .14, 'm_chene')
                for dx in (-.24, .24): b.box(x + dx, y, z + .07, .015, .48, .14, 'm_chene')
                b.box(x, y, z + .05, .47, .46, .07, m)
                for u in range(3):
                    for v in range(3): b.crown(x - .15 + u * .15, y - .15 + v * .15, z + .10 + r.uniform(0, .025), .078, .078, .065, m, 6)
        b.box(0, -1.07, .42, .92, .02, .46, 'm_chene'); b.pic(0, -1.082, .42, .84, .42, 'sg_prix'); return b
    return f


def bus_electrique():
    b = Mod(); L, W = 12.0, 2.5; w = W / 2
    sec = [(-w, .32), (w, .32), (w, 2.72), (w - .07, 2.90), (w - .25, 2.98), (-w + .25, 2.98), (-w + .07, 2.90), (-w, 2.72)]
    wheels = (-3.35, 3.05); r = .50
    # caisse : tronçons autour des passages de roue
    cuts = sorted([-L / 2] + [x + s * .62 for x in wheels for s in (-1, 1)] + [L / 2])
    for i, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
        z0 = .32 if i % 2 == 0 else 1.02
        b.prism([(y, max(z, z0)) for y, z in sec], x0, x1, 'm_blanc_laque')
    for s in (-1, 1):
        for i, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
            z0, z1 = (.34, .62) if i % 2 == 0 else (1.03, 1.12); b.box((x0 + x1) / 2, s * (w + .004), (z0 + z1) / 2, x1 - x0 - .01, .012, z1 - z0, 'm_turquoise')
        b.box(0, s * (w + .003), 1.86, L - .5, .014, 1.30, 'win_dark')
        for x in [-5.0 + k * 1.43 for k in range(8)]: b.box(x, s * (w + .012), 1.86, .045, .012, 1.30, 'm_anthracite')
    for x in (-4.95, -.15, 4.85):          # portes côté trottoir (droite = -Y)
        b.box(x, -w - .012, 1.42, 1.22, .03, 2.12, 'm_anthracite')
        for d in (-.29, .29): b.box(x + d, -w - .03, 1.45, .50, .012, 1.92, 'win_dark'); b.tube([(x + d * .35, -w - .05, 1.0), (x + d * .35, -w - .05, 1.7)], .014, 'm_jaune_postal', 6)
    b.box(L / 2 + .004, 0, 1.83, .02, W - .22, 1.36, 'win_dark'); b.box(-L / 2 - .004, 0, 2.05, .02, W - .5, .85, 'win_dark')
    a = len(b.v); b.v += [(L / 2 + .022, -.95, 2.56), (L / 2 + .022, .95, 2.56), (L / 2 + .022, .95, 2.84), (L / 2 + .022, -.95, 2.84)]; b.face([a, a + 1, a + 2, a + 3], 'sg_girouette', [(0, 0), (1, 0), (1, 1), (0, 1)])
    b.pic(3.0, -w - .026, 2.66, 1.7, .2, 'sg_girouette')
    b.box(L / 2 + .03, 0, .52, .08, W - .1, .34, 'm_turquoise'); b.box(-L / 2 - .03, 0, .52, .08, W - .1, .34, 'm_turquoise')
    for s in (-1, 1):
        b.box(L / 2 + .012, s * .93, .86, .03, .40, .14, 'm_phare'); b.box(-L / 2 - .012, s * 1.08, 1.12, .03, .14, .62, 'm_feu_rouge')
        b.tube([(L / 2 - .05, s * (w - .05), 2.60), (L / 2 + .28, s * (w + .10), 2.56), (L / 2 + .30, s * (w + .12), 2.30)], .018, 'm_anthracite', 6); b.box(L / 2 + .30, s * (w + .12), 2.12, .08, .20, .36, 'm_anthracite')
    for x, l in ((-2.6, 3.2), (1.6, 3.4)): b.slab([(x + px, py) for px, py in rrect(l, 1.75, .2)], 2.97, 3.24, 'm_blanc_laque')
    for x in wheels:
        for s in (-1, 1):
            for m, rr, y0, y1 in (('m_caoutchouc', r, .80, 1.17), ('m_alu', .30, 1.17, 1.19), ('m_anthracite', .10, 1.19, 1.215)): b.tube([(x, s * y0, r), (x, s * y1, r)], rr, m, 28)
        b.box(x, 0, .95, 1.24, 2.3, .16, 'm_anthracite')
    b.box(0, 0, .30, L - .4, W - .3, .06, 'm_anthracite'); b.box(L / 2 + .072, 0, .52, .01, .52, .11, 'm_blanc_laque'); b.box(-L / 2 - .072, 0, .62, .01, .52, .11, 'm_blanc_laque'); return b


def lanterne_murale():
    """Lanterne à potence, fixée au mur (le mur est en y = 0, la lanterne avance vers -Y)."""
    b = Mod(); b.box(0, -.015, 3.35, .10, .03, .46, 'm_anthracite'); b.tube([(0, -.02, 3.50), (0, -.30, 3.56), (0, -.62, 3.50)], .016, 'm_anthracite', 8)
    b.tube([(0, -.02, 3.18), (0, -.16, 3.24), (0, -.28, 3.40), (0, -.34, 3.54)], .011, 'm_anthracite', 6); b.ring(0, -.17, 3.42, .07, .008, 'm_anthracite', 'x', 14, 5)
    P = lambda r, z: [(r * x, -.62 + r * y, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    a = len(b.v); b.v += P(.085, 3.02) + P(.145, 3.32)
    for k in range(4): l = (k + 1) % 4; b.face([a + k, a + l, a + 4 + l, a + 4 + k], 'lamp')
    for k in range(4): b.tube([P(.088, 3.02)[k], P(.150, 3.33)[k]], .008, 'm_anthracite', 4)
    b.lathe([(.12, 2.985), (.125, 3.02)], 'm_anthracite', 4, 0, -.62); a = len(b.v); b.v += P(.19, 3.325) + P(.05, 3.45)
    for k in range(4): l = (k + 1) % 4; b.face([a + k, a + l, a + 4 + l, a + 4 + k], 'm_anthracite')
    b.face([a + 3, a + 2, a + 1, a], 'm_anthracite'); b.lathe([(.05, 3.45), (.03, 3.50), (0, 3.55)], 'm_anthracite', 8, 0, -.62); return b


def puits():
    b = Mod(); b.lathe([(1.25, 0), (1.25, .12), (.88, .13), (.86, .78), (.98, .80), (.98, .92), (.62, .92), (.62, .10)], 'promenade_stone', 28); b.lathe([(.62, .30), (0, .301)], 'win_dark', 20)
    for s in (-1, 1): b.box(s * .84, 0, 1.55, .12, .14, 1.9, 'm_chene'); b.tube([(s * .84, 0, 2.05), (s * .84, .62, 2.55)], .035, 'm_chene', 4); b.tube([(s * .84, 0, 2.05), (s * .84, -.62, 2.55)], .035, 'm_chene', 4)
    b.tube([(-.95, 0, 1.75), (.95, 0, 1.75)], .07, 'm_chene', 12); b.tube([(.95, 0, 1.75), (1.08, 0, 1.75), (1.08, 0, 1.45), (1.24, 0, 1.45)], .016, 'm_bronze', 6)
    for k in range(5): b.ring(-.12 + k * .06, 0, 1.75, .082, .012, 'm_rotin', 'x', 12, 5)
    b.tube([(0, .08, 1.75), (0, .08, 1.10)], .010, 'm_rotin', 5); b.lathe([(.10, .82), (.14, 1.06), (.145, 1.08)], 'm_alu', 14, 0, .08)
    for s in (-1, 1): e = s * .85; pr = [(e, 2.36), (0, 3.02), (0, 3.09), (e, 2.43)]; b.prism(pr if s < 0 else pr[::-1], -1.08, 1.08, 'terracotta', 'm_chene')
    b.tube([(-1.1, 0, 3.08), (1.1, 0, 3.08)], .07, 'terracotta', 8); return b


def _fleurs(b, x, y, z, r, m, k):
    q = random.Random(k); b.crown(x, y, z + r * .55, r, r, r * .75, 'm_vert_legume', 8)
    for _ in range(9): t = q.uniform(0, 6.28); u = q.uniform(.3, .95); b.crown(x + _m.cos(t) * r * u, y + _m.sin(t) * r * u, z + r * (.57 + .75 * _m.sqrt(1 - u * u)), r * .17, r * .17, r * .13, m, 5)


def pots_fleurs(v):
    def f():
        b = Mod(); C = ['m_tomate', 'm_blanc_laque', 'm_toile_rouge', 'm_orange_fruit']
        for k, (x, y, r, h) in enumerate((((-.30, 0, .19, .36), (.12, .02, .24, .46), (.48, -.03, .15, .28)), ((-.18, 0, .26, .50), (.32, 0, .17, .32)), ((0, 0, .28, .55),))[v]):
            b.lathe([(r * .66, 0), (r * .95, h - .05), (r * 1.06, h - .05), (r * 1.06, h), (r * .92, h), (r * .88, h - .06)], 'terracotta', 16, x, y); b.lathe([(r * .9, h - .05), (0, h - .045)], 'm_chene', 12, x, y); _fleurs(b, x, y, h - .06, r * 1.15, C[(k + v) % 4], k + v * 7)
        return b
    return f


def banc_pierre():
    b = Mod()
    for x in (-.55, .55): b.box(x, 0, .20, .22, .36, .40, 'promenade_stone')
    b.box(0, 0, .46, 1.6, .44, .12, 'bandeau'); return b


def potager():
    b = Mod()
    for c, (x, m) in enumerate(((-1.0, 'm_vert_legume'), (1.0, 'm_vert_ve'))):
        for y in (-.62, .62): b.box(x, y, .15, 1.6, .05, .30, 'm_chene')
        for dx in (-.78, .78): b.box(x + dx, 0, .15, .05, 1.24, .30, 'm_chene')
        b.box(x, 0, .13, 1.52, 1.2, .22, 'soil')
        for i in range(5):
            for j in range(3): b.crown(x - .60 + i * .30, -.36 + j * .36, .32, .11, .11, .09 + .03 * (c), 'm_vert_legume' if (j + c) % 2 else 'm_vert_ve', 6)
    for i in range(3): x = .45 + i * .5; b.tube([(x, -.3, .2), (x + .18, 0, 1.6)], .012, 'm_rotin', 5); b.tube([(x + .36, -.3, .2), (x + .18, 0, 1.6)], .012, 'm_rotin', 5); b.crown(x + .18, -.1, .85, .15, .13, .42, 'm_vert_legume', 6); b.crown(x + .10, -.22, .8, .05, .05, .05, 'm_tomate', 6)
    return b


def cabanon():
    b = Mod(); b.box(0, 0, .06, 2.6, 2.1, .12, 'concrete'); b.box(0, 0, 1.12, 2.4, 1.9, 2.0, 'deck')
    for x in (-1.2, 1.2):
        for y in (-.95, .95): b.box(x, y, 1.12, .10, .10, 2.02, 'm_chene')
    b.box(-.45, -.965, 1.02, .82, .04, 1.78, 'm_chene'); b.box(-.45, -.99, .55, .82, .02, .10, 'deck'); b.box(-.45, -.99, 1.55, .82, .02, .10, 'deck'); b.box(-.12, -1.0, 1.05, .03, .03, .14, 'm_bronze')
    b.box(.62, -.96, 1.35, .62, .04, .56, 'm_chene'); b.box(.62, -.985, 1.35, .50, .01, .44, 'win_dark'); b.box(.62, -.99, 1.35, .03, .02, .44, 'm_chene')
    for s in (-1, 1): e = s * 1.18; pr = [(e, 2.02), (0, 2.72), (0, 2.79), (e, 2.09)]; b.prism(pr if s < 0 else pr[::-1], -1.42, 1.42, 'terracotta', 'm_chene')
    for x in (-1.2, 1.2): a = len(b.v); b.v += [(x, -.95, 2.1), (x, .95, 2.1), (x, 0, 2.68)]; b.face([a, a + 1, a + 2] if x > 0 else [a + 2, a + 1, a], 'deck')
    return b


def corde_linge():
    b = Mod(); C = ['m_blanc_laque', 'm_toile_ecru', 'm_toile_rouge', 'm_bleu_nuit', 'm_blanc_laque', 'm_turquoise']; W = 4.2
    for s in (-1, 1): b.tube([(s * W / 2, 0, 0), (s * W / 2, 0, 1.95)], .035, 'm_chene', 8); b.tube([(s * W / 2, -.45, 1.9), (s * W / 2, .45, 1.9)], .025, 'm_chene', 6)
    q = random.Random(5)
    for y in (-.4, .4):
        b.tube([(-W / 2 + W * k / 8, y, 1.9 - .10 * (1 - (k / 4 - 1) ** 2)) for k in range(9)], .004, 'm_blanc_laque', 4); x = -W / 2 + .25; k = 0
        while x < W / 2 - .8:
            w = q.uniform(.4, .95); h = q.uniform(.5, 1.1); n = 4; z = 1.82
            for u in range(n):
                xa, xb = x + w * u / n, x + w * (u + 1) / n; da, db = .025 * (-1) ** u, .025 * (-1) ** (u + 1); b.two([(xa, y + da, z - h), (xb, y + db, z - h), (xb, y, z), (xa, y, z)], C[(k + (y > 0) * 2) % 6])
            x += w + q.uniform(.10, .3); k += 1
    return b


def table_pique_nique():
    b = Mod()
    for k in range(5): b.box(0, -.30 + k * .15, .74, 1.8, .135, .04, 'm_chene')
    for s in (-1, 1):
        for k in range(2): b.box(0, s * (.68 + k * .13), .45, 1.8, .12, .04, 'm_chene')
    for x in (-.65, .65): b.tube([(x, -.62, 0), (x, -.22, .72)], .04, 'm_chene', 4); b.tube([(x, .62, 0), (x, .22, .72)], .04, 'm_chene', 4); b.box(x, 0, .41, .05, 1.7, .09, 'm_chene'); b.box(x, 0, .70, .05, .70, .06, 'm_chene')
    return b


def kiosque_musique():
    b = Mod(); n = 8; R = 3.6; pt = lambda r, k: (r * _m.cos(2 * _m.pi * (k + .5) / n), r * _m.sin(2 * _m.pi * (k + .5) / n))
    b.slab([pt(R + .25, k) for k in range(n)], 0, .85, 'stone'); b.slab([pt(R + .38, k) for k in range(n)], .85, .97, 'bandeau'); b.slab([pt(R, k) for k in range(n)], .97, 1.0, 'm_chene')
    for k in range(5): b.box(0, -R - .10 - (4 - k) * .30, .085 + k * .097 * 0 + (k * .19) / 2, 1.7, .32, .17 + k * .19, 'bandeau')
    for k in range(n):
        x, y = pt(R - .12, k); b.lathe([(.11, .97), (.11, 1.15), (.055, 1.25), (.045, 3.6), (.09, 3.75), (.12, 3.85)], 'm_vert_fonte', 10, x, y); x2, y2 = pt(R - .12, k + 1)
        b.tube([(x, y, 3.9), (x2, y2, 3.9)], .06, 'm_vert_fonte', 6)
        for t in range(1, 8): f = t / 8; b.lathe([(.05, 3.62), (.05, 3.66)], 'm_vert_fonte', 6, x + (x2 - x) * f, y + (y2 - y) * f); b.tube([(x + (x2 - x) * f, y + (y2 - y) * f, 3.64), (x + (x2 - x) * f, y + (y2 - y) * f, 3.88)], .010, 'm_vert_fonte', 4)
        if k != 5:
            for z in (1.18, 1.95): b.tube([(x, y, z), (x2, y2, z)], .022, 'm_vert_fonte', 6)
            for t in range(1, 14): f = t / 14; b.tube([(x + (x2 - x) * f, y + (y2 - y) * f, 1.18), (x + (x2 - x) * f, y + (y2 - y) * f, 1.95)], .009, 'm_vert_fonte', 4)
    P = [(R + .45, 3.88), (R * .62, 4.55), (R * .28, 5.35), (.16, 5.9)]
    for (r0, z0), (r1, z1) in zip(P, P[1:]):
        for k in range(n): a = len(b.v); b.v += [(*pt(r0, k), z0), (*pt(r0, k + 1), z0), (*pt(r1, k + 1), z1), (*pt(r1, k), z1)]; b.face([a, a + 1, a + 2, a + 3], 'metal_skin')
    b.slab([pt(R + .45, k) for k in range(n)], 3.86, 3.89, 'm_blanc_laque'); b.lathe([(.16, 5.88), (.20, 6.0), (.08, 6.15), (.03, 6.7), (0, 6.75)], 'm_vert_fonte', 10); return b


def aire_jeux():
    b = Mod(); b.slab(rrect(11, 7, 1.2, 5), 0, .05, 'm_caoutchouc'); b.slab(rrect(10.6, 6.6, 1.1, 5), .05, .06, 'terracotta')
    for x in (-3.9, -2.7):       # tour et toboggan
        for y in (-.6, .6): b.box(x, y, 1.35, .10, .10, 2.7, 'm_chene')
    b.box(-3.3, 0, 1.40, 1.3, 1.3, .08, 'm_chene'); b.prism([(-.85, 2.6), (.85, 2.6), (0, 3.4)], -4.05, -2.55, 'm_vert_ve')
    for k in range(6): b.tube([(-3.95 - .30 + k * .05, -.35, .22 + k * .22), (-3.95 - .30 + k * .05, .35, .22 + k * .22)], .025, 'm_jaune_postal', 8)
    for y in (-.4, .4): b.tube([(-4.32, y, .05), (-3.92, y, 1.95)], .03, 'm_jaune_postal', 8); b.tube([(-2.68, y * .9, 1.75), (-2.2, y * .9, 1.62), (-.6, y * .9, .42), (-.1, y * .9, .38)], .03, 'm_jaune_postal', 8)
    b.two([(-2.68, -.34, 1.45), (-.6, -.34, .28), (-.6, .34, .28), (-2.68, .34, 1.45)], 'm_inox'); b.two([(-.6, -.34, .28), (-.1, -.34, .24), (-.1, .34, .24), (-.6, .34, .28)], 'm_inox')
    for x in (1.2, 4.2):         # portique
        for y in (-1.0, 1.0): b.tube([(x, y, 0.05), (x, 0, 2.4)], .045, 'm_turquoise', 10)
    b.tube([(1.1, 0, 2.4), (4.3, 0, 2.4)], .05, 'm_turquoise', 10)
    for x in (2.0, 3.4):
        for d in (-.22, .22): b.tube([(x + d, 0, 2.38), (x + d, 0, .55)], .008, 'm_alu', 5)
        b.box(x, 0, .53, .50, .20, .04, 'm_caoutchouc')
    b.box(2.7, 2.4, .42, .9, .28, .30, 'm_toile_rouge'); b.crown(3.2, 2.4, .72, .18, .14, .2, 'm_toile_rouge', 8); b.lathe([(.09, .05), (.09, .28)], 'm_inox', 12, 2.7, 2.4); return b


def petanque():
    b = Mod(); W, D = 14, 4.2; b.box(0, 0, .02, W, D, .04, 'gravel_road')
    for y in (-D / 2, D / 2): b.box(0, y, .09, W + .2, .16, .18, 'm_chene')
    for x in (-W / 2, W / 2): b.box(x, 0, .09, .16, D, .18, 'm_chene')
    for x, y in ((3.2, .3), (3.5, -.2), (2.8, -.5), (3.9, .5), (3.1, -.05), (-5.2, .9)): b.crown(x, y, .078, .038, .038, .038, 'm_inox', 10)
    b.crown(3.35, .08, .056, .016, .016, .016, 'm_orange_fruit', 8); return b


MOBILIER = {
    'lanterne_murale': (lanterne_murale, [], .5),
    'puits': (puits, [(0, 0, .46, 1.9, 1.9, .92), (0, 0, 2.7, 2.1, 1.6, .6)], 1.3),
    **{f'pots_fleurs_{k}': (pots_fleurs(k), [(0, 0, .25, [1.0, .75, .55][k], .4, .5)], .6) for k in range(3)},
    'banc_pierre': (banc_pierre, [(0, 0, .26, 1.6, .44, .52)], .85),
    'potager': (potager, [(-1, 0, .15, 1.65, 1.3, .3), (1, 0, .15, 1.65, 1.3, .3)], 1.9),
    'cabanon': (cabanon, [(0, 0, 1.2, 2.6, 2.1, 2.4)], 1.7),
    'corde_linge': (corde_linge, [(-2.1, 0, 1, .1, .1, 2), (2.1, 0, 1, .1, .1, 2)], 2.2),
    'table_pique_nique': (table_pique_nique, [(0, 0, .38, 1.8, .75, .76), (0, .74, .23, 1.8, .26, .46), (0, -.74, .23, 1.8, .26, .46)], 1.2),
    'kiosque_musique': (kiosque_musique, [(0, 0, .5, 7.0, 7.0, 1.0), *[(0, -3.7 - (4 - k) * .30, (.17 + k * .19) / 2, 1.7, .32, .17 + k * .19) for k in range(5)]], 5.2),
    'aire_jeux': (aire_jeux, [(0, 0, .03, 11, 7, .06), (-3.3, 0, 1.4, 1.3, 1.3, .1), *[(x, y, 1.2, .12, .12, 2.4) for x in (1.2, 4.2) for y in (-.5, .5)]], 6.2),
    'petanque': (petanque, [(0, 0, .02, 14, 4.2, .04)], 7.2),
    'borne_recharge': (borne_recharge, [(0, 0, .8, .6, .5, 1.6)], .75),
    'velo_libre': (velo_libre, [(0, 0, .5, 1.6, .4, 1.0)], .9),
    'station_velos': (station_velos, [(0, 0, .5, 4.5, 1.7, 1.0), (2.91, .62, 1.13, .64, .2, 2.26)], 3.0),
    'colonnes_enterrees': (colonnes_enterrees, [(x, 0, .55, .68, .68, 1.1) for x in (-1.9, 0, 1.9)], 2.9),
    'abribus': (abribus, [(0, .70, 1.25, 4.3, .1, 2.5), (-2.1, .1, 1.25, .1, 1.0, 2.5), (2.1, .1, 1.25, .16, 1.0, 2.5), (-.6, .42, .23, 2.1, .36, .46), (0, 0, 2.5, 4.7, 1.85, .14)], 2.4),
    'poteau_bus': (poteau_bus, [(0, 0, 1.4, .12, .12, 2.8)], .35),
    'boite_lettres': (boite_lettres, [(0, 0, .67, .56, .4, 1.34)], .4),
    'horodateur': (horodateur, [(0, 0, .82, .34, .3, 1.64)], .3),
    'terrasse_bistro': (terrasse_bistro, [(0, 0, .37, .62, .62, .74)], .95),
    'terrasse_parasol': (terrasse_parasol, [(-.78, 0, .37, .62, .62, .74), (.78, 0, .37, .62, .62, .74), (0, 0, 1.35, .1, .1, 2.7)], 1.5),
    'banc_lattes': (banc_lattes, [(0, 0, .22, 1.9, .5, .45), (0, .25, .65, 1.9, .16, .45)], 1.0),
    'corbeille_sac': (corbeille_sac, [(0, .05, .62, .42, .5, 1.24)], .35),
    'poteau_incendie': (poteau_incendie, [(0, 0, .52, .3, .3, 1.04)], .3),
    **{f'mupi_{k}': (mupi(k), [(0, 0, 1.34, 1.36, .24, 2.68)], .75) for k in range(8)},
    'arceaux_velo': (arceaux_velo, [((k - 1.5) * .95, 0, .4, .06, .8, .8) for k in range(4)], 1.6),
    'monument_morts': (monument_morts, [(0, 0, .09, 3.2, 3.2, .18), (0, 0, .27, 2.5, 2.5, .18), (0, 0, .45, 1.8, 1.8, .18), (0, 0, 2.9, 1.0, 1.0, 4.8)], 3.1),
    'fontaine_place': (fontaine_place, [(0, 0, .33, 4.0, 4.0, .66), (0, 0, .33, 4.8, 2.0, .66), (0, 0, .33, 2.0, 4.8, .66), (0, 0, 1.6, .9, .9, 3.2)], 2.8),
    'lavoir': (lavoir, [(0, 2.8, 1.35, 9, .4, 2.7), (-4.3, 1.5, 1.35, .4, 3, 2.7), (4.3, 1.5, 1.35, .4, 3, 2.7), (0, -1.35, .33, 6.4, .5, .6), (0, 1.35, .33, 6.4, .5, .6), (-3.05, 0, .33, .32, 2.45, .56), (3.05, 0, .33, .32, 2.45, .56),
                        *[(x, -2.8, 1.35, .22, .22, 2.7) for x in (-4.3, -1.45, 1.45, 4.3)], (0, 0, .03, 9.6, 6.6, .06)], 5.6),
    'etal_legumes': (etal_marche('m_toile_verte', ['m_tomate', 'm_vert_legume', 'm_pomme_terre', 'm_orange_fruit']), [(0, -.45, .44, 2.9, 1.25, .88)], 2.0),
    'etal_fruits': (etal_marche('m_toile_rouge', ['m_orange_fruit', 'm_tomate', 'm_vert_legume']), [(0, -.45, .44, 2.9, 1.25, .88)], 2.0),
    'bus_electrique': (bus_electrique, [(0, 0, 1.62, 12.1, 2.55, 2.7)], 6.3),
}
