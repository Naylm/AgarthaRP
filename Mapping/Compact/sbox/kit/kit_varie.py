"""Éléments de façade supplémentaires (v60) : chaque maison d'Estuaire compose sa façade à partir de ces familles.

Même grille que kit_francais.py (travée 3 x 3 m, origine en bas à gauche, extérieur vers -Y).
Usage : python3 sbox/run_bpy.py sbox/kit/kit_varie.py   (après kit_francais.py et kit_moderne.py)
Les ouvertures doivent rester égales à FS_TROUS dans personnalite.py. Modèles originaux, sans marque.
"""
import random
from pathlib import Path
_s = (Path(__file__).with_name('kit_francais.py')).read_text()
exec(_s[:_s.index('def centre(n)')].replace("'fr_zinc']", "'fr_zinc', 'fr_bois', 'fr_brique', 'fr_tuile', 'fr_feuille', 'fr_fleur']"))


class V(F):
    def barre(self, x0, z0, x1, z1, e, y0, y1, m):
        """pièce inclinée (écharpe, contrefiche) dans le plan de la façade"""
        L = math.hypot(x1 - x0, z1 - z0); nx, nz = -(z1 - z0) / L * e / 2, (x1 - x0) / L * e / 2
        P = [(x0 - nx, z0 - nz), (x1 - nx, z1 - nz), (x1 + nx, z1 + nz), (x0 + nx, z0 + nz)]
        if (P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) - (P[1][1] - P[0][1]) * (P[2][0] - P[0][0]) < 0: P = P[::-1]
        self.q([(x, y0, z) for x, z in P], m)
        for (a, b), (c, d) in zip(P, P[1:] + P[:1]): self.q([(a, y0, b), (a, y1, b), (c, y1, d), (c, y0, d)], m)

    def arc(self, x0, x1, zs, zt, m='fr_mur', cadre=None, e=.16, s=.03, n=10):
        """remplit le haut d'une ouverture rectangulaire au-dessus d'un arc surbaissé (naissance zs, sommet zt)"""
        c = (x0 + x1) / 2; w = (x1 - x0) / 2; f = zt - .02 - zs; R = (w * w + f * f) / (2 * f); cz = zs + f - R
        X = [x0 + (x1 - x0) * k / n for k in range(n + 1)]; Z = [cz + math.sqrt(max(0, R * R - (x - c) ** 2)) for x in X]
        for k in range(n):
            self.q([(X[k], 0, Z[k]), (X[k + 1], 0, Z[k + 1]), (X[k + 1], 0, zt), (X[k], 0, zt)], m)
            self.q([(X[k], 0, Z[k]), (X[k], .12, Z[k]), (X[k + 1], .12, Z[k + 1]), (X[k + 1], 0, Z[k + 1])], 'fr_pierre')
        if cadre:
            o = lambda x, z, r: (c + (x - c) * r / R, cz + (z - cz) * r / R)
            for k in range(n):
                a, b_ = (X[k], Z[k]), (X[k + 1], Z[k + 1]); p, q = o(*a, R + e), o(*b_, R + e); t = cadre if cadre != 'alterne' else ('fr_brique' if k % 2 else 'fr_pierre')
                self.q([(a[0], -s, a[1]), (b_[0], -s, b_[1]), (q[0], -s, q[1]), (p[0], -s, p[1])], t); self.q([(p[0], -s, p[1]), (q[0], -s, q[1]), (q[0], 0, q[1]), (p[0], 0, p[1])], t)
                self.q([(a[0], 0, a[1]), (b_[0], 0, b_[1]), (b_[0], -s, b_[1]), (a[0], -s, a[1])], t)

    def jambes(self, x0, x1, z0, z1, m='fr_pierre', alterne=None, e=.15, s=.03):
        n = max(2, round((z1 - z0) / .24)); h = (z1 - z0) / n
        for k in range(n):
            t = m if not alterne or k % 2 else alterne; r = e + (.09 if alterne and not k % 2 else 0)
            self.b(x0 - r, x0, -s, .01, z0 + k * h, z0 + (k + 1) * h, t); self.b(x1, x1 + r, -s, .01, z0 + k * h, z0 + (k + 1) * h, t)

    def appui(self, x0, x1, z0, m='fr_pierre', e=.18): self.b(x0 - e, x1 + e, -.085, .10, z0 - .075, z0, m)

    def volets_pleins(self, x0, x1, z0, z1, e=.05, mode='z'):
        w = (x1 - x0) / 2 - .01
        for g, a in ((1, x0 - e - w), (-1, x1 + e)):
            c = a + w; n = max(3, round(w / .13))
            for k in range(n): self.b(a + w * k / n + .004, a + w * (k + 1) / n - .004, -.062, -.036, z0, z1, 'fr_volet')
            if mode == 'z':
                for zz in (z0 + .28, z1 - .28): self.b(a + .02, c - .02, -.086, -.062, zz - .05, zz + .05, 'fr_volet')
                self.barre(a + .08 if g > 0 else c - .08, z0 + .33, c - .08 if g > 0 else a + .08, z1 - .33, .09, -.086, -.062, 'fr_volet')
            else:
                for u, v in ((z0 + .06, (z0 + z1) / 2 - .05), ((z0 + z1) / 2 + .05, z1 - .06)): self.b(a + .07, c - .07, -.082, -.062, u, v, 'fr_volet')
            for zz in (z0 + .28, z1 - .28): self.b(a + (w - .30 if g > 0 else 0), a + (w if g > 0 else .30), -.094, -.086, zz - .016, zz + .016, 'fr_fer')

    def feuillage(self, P, r, n, rng, fleur=None, taux=.0):
        """touffe de petites feuilles autour de chaque point (x, z)"""
        for x, z in P:
            for _ in range(n):
                a, d = rng.uniform(0, 6.283), r * math.sqrt(rng.random()); cx, cz, y = x + d * math.cos(a), z + d * math.sin(a), -rng.uniform(.03, .16); t = rng.uniform(.055, .10); k = rng.uniform(0, 6.283); p = rng.uniform(-.05, .05)
                m = fleur if fleur and rng.random() < taux else 'fr_feuille'
                self.q([(cx + t * math.cos(k + j * 1.5708) * (1 if j % 2 else .6), y + p * (1 if j < 2 else -1), cz + t * math.sin(k + j * 1.5708)) for j in range(4)], m)

    def save(self, name, **k):
        super().save(name)


def f(name, fn): b = V(); fn(b); b.save(name)
N, H_ = (.62, 2.46), (.88, 2.32)      # allège et linteau : étage courant, dernier étage


def cintree(b, z, w=.58, cadre='fr_pierre', alterne=None, volet=None):
    z0, z1 = z; x0, x1 = 1.5 - w, 1.5 + w; b.mur([(x0, x1, z0, z1)]); b.arc(x0, x1, z1 - .20, z1, cadre='alterne' if alterne else cadre)
    b.jambes(x0, x1, z0, z1 - .18, 'fr_pierre', alterne); b.appui(x0, x1, z0); b.fenetre(x0, x1, z0, z1, 4 if z is N else 3, imposte=.42)
    if volet: b.volets_pleins(x0, x1, z0, z1 - .2, e=.17, mode=volet)
f('km_fs_cin_n', lambda b: cintree(b, N)); f('km_fs_cin_h', lambda b: cintree(b, H_, .52))
f('km_fs_bri_n', lambda b: cintree(b, N, .56, alterne='fr_brique')); f('km_fs_bri_h', lambda b: cintree(b, H_, .52, alterne='fr_brique'))


def nu(b, z, w=.56, poutre=True):
    """maison simple : enduit nu, linteau en bois apparent, volets pleins à écharpe"""
    z0, z1 = z; x0, x1 = 1.5 - w, 1.5 + w; b.mur([(x0, x1, z0, z1)]); b.fenetre(x0, x1, z0, z1, 3)
    b.b(x0 - .24, x1 + .24, -.03, .02, z1, z1 + .20, 'fr_bois' if poutre else 'fr_pierre'); b.appui(x0, x1, z0, e=.08); b.volets_pleins(x0, x1, z0 + .01, z1)
f('km_fs_nu_n', lambda b: nu(b, N)); f('km_fs_nu_h', lambda b: nu(b, H_, .50))


def lisse(b, z, w=.60):
    """encadrement mince peint, volets à panneaux"""
    z0, z1 = z; x0, x1 = 1.5 - w, 1.5 + w; b.mur([(x0, x1, z0, z1)]); b.fenetre(x0, x1, z0, z1, 2); b.jambes(x0, x1, z0, z1, e=.09, s=.018); b.b(x0 - .09, x1 + .09, -.018, .01, z1, z1 + .10, 'fr_pierre')
    b.appui(x0, x1, z0, e=.12); b.volets_pleins(x0, x1, z0 + .01, z1, e=.10, mode='panneau')
f('km_fs_lis_n', lambda b: lisse(b, N)); f('km_fs_lis_h', lambda b: lisse(b, H_, .54))


def noble(b, z, w=.60, fronton=True):
    """fenêtre d'hôtel particulier : pilastres, corniche sur consoles, fronton"""
    z0, z1 = z; x0, x1 = 1.5 - w, 1.5 + w; b.mur([(x0, x1, z0, z1)]); b.fenetre(x0, x1, z0, z1, 5 if z is N else 3); b.jambes(x0, x1, z0 - .05, z1 + .06, e=.17, s=.05)
    b.b(x0 - .17, x1 + .17, -.05, .01, z1, z1 + .14, 'fr_pierre'); b.b(x0 - .26, x1 + .26, -.15, .01, z1 + .14, z1 + .21, 'fr_pierre')
    for x in (x0 - .10, x1 + .10): b.b(x - .06, x + .06, -.12, .0, z1 - .12, z1 + .14, 'fr_pierre')
    if fronton:
        a, c, zz, t = x0 - .28, x1 + .28, z1 + .21, z1 + .50; b.q([(a, -.09, zz), (c, -.09, zz), (1.5, -.09, t)], 'fr_pierre')
        b.barre(a, zz + .03, 1.5, t + .03, .07, -.16, 0, 'fr_pierre'); b.barre(1.5, t + .03, c, zz + .03, .07, -.16, 0, 'fr_pierre')
    b.appui(x0, x1, z0, e=.26)
    for x in (x0 - .04, x1 + .04): b.b(x - .06, x + .06, -.07, .0, z0 - .24, z0 - .075, 'fr_pierre')
    if z is N: b.garde_corps(x0, x1, z0 + .01, .40, -.03, False)
f('km_fs_nob_n', lambda b: noble(b, N)); f('km_fs_nob_h', lambda b: noble(b, H_, .54, False))


def pan_de_bois(b, z, m, motif):
    """maison à pans de bois : sablières, poteaux, écharpes ou croix de Saint-André"""
    z0, z1 = z; x0, x1 = 1.02, 1.98; b.mur([(x0, x1, z0, z1)]); y = -.045; e = .17; B = lambda a, c, u, v: b.b(a, c, y, .005, u, v, m)
    S_ = lambda a, c, u, v: b.b(a, c, y - .005, .005, u, v, m); S_(0, 3, 0, .22); S_(0, 3, 2.80, 3.0); b.b(-.0, 3, -.085, y, .04, .16, m)
    for x in (0, .92 - e / 2, 2.08 - e / 2, 3 - e): B(x, x + e, .22, 2.80)
    S_(.92, 2.08, z0 - .15, z0); S_(.92, 2.08, z1, z1 + .15)
    for a, c in ((e, .92 - e / 2), (2.08 + e / 2, 3 - e)):
        S_(a, c, 1.42, 1.56)
        if motif == 'x':
            for u, v in ((.22, 1.42), (1.56, 2.80)): b.barre(a, u + .05, c, v - .05, .13, y, 0, m); b.barre(a, v - .05, c, u + .05, .13, y - .004, 0, m)
        else:
            g = a < 1; b.barre(a if g else c, .27, c if g else a, 1.37, .14, y, 0, m); b.barre(c if g else a, 1.62, a if g else c, 2.75, .14, y, 0, m)
    for x in (1.26, 1.5, 1.74): B(x - .05, x + .05, .22, z0 - .15)
    b.fenetre(x0, x1, z0, z1, 4)
for k, m, q in (('pdb', 'fr_bois', 'x'), ('pde', 'fr_bois', 'e'), ('pdc', 'fr_volet', 'x')):
    f(f'km_fs_{k}_n', lambda b: pan_de_bois(b, N, m, q)); f(f'km_fs_{k}_h', lambda b: pan_de_bois(b, H_, m, q))
def pan_plein(b, m, q):
    b.mur([]); y = -.045; B = lambda a, c, u, v: b.b(a, c, y, .005, u, v, m); S_ = lambda a, c, u, v: b.b(a, c, y - .005, .005, u, v, m); S_(0, 3, 0, .22); S_(0, 3, 2.80, 3.0); S_(0, 3, 1.42, 1.56)
    for x in (0, 1.0, 2.0, 2.83): B(x - (0 if x == 0 else .0), x + .17, .22, 2.80)
    for a, c in ((.17, 1.0), (1.17, 2.0), (2.17, 2.83)):
        for u, v in ((.22, 1.42), (1.56, 2.80)):
            b.barre(a, u + .05, c, v - .05, .13, y, 0, m)
            if q == 'x': b.barre(a, v - .05, c, u + .05, .13, y - .004, 0, m)
for k, m, q in (('pdb', 'fr_bois', 'x'), ('pde', 'fr_bois', 'e'), ('pdc', 'fr_volet', 'x')): f(f'km_fs_{k}_p', lambda b: pan_plein(b, m, q))


def triple(b, z):
    """large baie d'atelier à trois vantaux, linteau en brique"""
    z0, z1 = z; O = [(.52, 1.10, z0, z1), (1.20, 1.80, z0, z1), (1.90, 2.48, z0, z1)]; b.mur([(.52, 2.48, z0, z1)])
    for x in (1.10, 1.80): b.b(x, x + .10, .0, .22, z0, z1, 'fr_pierre')
    for x0, x1, *_ in O: b.fenetre(x0, x1, z0, z1, 4, rideau=False)
    n = 14; w = 2.2 / n
    for k in range(n): b.b(.40 + k * w + .006, .40 + (k + 1) * w - .006, -.03, .01, z1, z1 + .24, 'fr_brique' if k % 7 else 'fr_pierre')
    b.appui(.52, 2.48, z0, e=.12)
f('km_fs_tri_n', lambda b: triple(b, N)); f('km_fs_tri_h', lambda b: triple(b, H_))


def jardiniere(b, z, w=.58):
    z0, z1 = z; x0, x1 = 1.5 - w, 1.5 + w; b.mur([(x0, x1, z0, z1)]); b.encadrement(x0, x1, z0, z1, clef=False, e=.13); b.fenetre(x0, x1, z0, z1, 3); b.persiennes(x0, x1, z0, z1, e=.15)
    b.b(x0 + .02, x1 - .02, -.27, -.07, z0 - .02, z0 + .16, 'fr_bois'); r = random.Random(5)
    for x in (x0 + .12, x1 - .12): b.b(x - .012, x + .012, -.29, .0, z0 - .06, z0 - .035, 'fr_fer')
    for _ in range(90):
        x, y, zz, t, k = r.uniform(x0 + .02, x1 - .02), r.uniform(-.32, -.08), z0 + r.uniform(.08, .34), r.uniform(.03, .055), r.uniform(0, 6.28); b.q([(x + t * math.cos(k + j * 1.5708), y + r.uniform(-.02, .02), zz + t * math.sin(k + j * 1.5708)) for j in range(4)], 'fr_fleur' if r.random() < .5 else 'fr_feuille')
f('km_fs_jar_n', lambda b: jardiniere(b, N)); f('km_fs_jar_h', lambda b: jardiniere(b, H_, .52))


def balcon(b, bombe):
    """porte-fenêtre et balcon en pierre, garde-corps droit ou galbé"""
    x0, x1, z0, z1 = .90, 2.10, .06, 2.50; b.mur([(x0, x1, z0, z1)]); b.encadrement(x0, x1, z0, z1, appui=False); b.fenetre(x0, x1, z0, z1, 5); b.persiennes(x0, x1, z0, z1) if not bombe else None
    b.b(.45, 2.55, -.58, .02, -.10, .05, 'fr_pierre'); b.b(.40, 2.60, -.62, .02, .0, .05, 'fr_pierre')
    for x in (.7, 2.3): b.b(x - .09, x + .09, -.42, .0, -.36, -.10, 'fr_pierre'); b.b(x - .09, x + .09, -.22, .0, -.52, -.36, 'fr_pierre')
    if not bombe: b.garde_corps(.50, 2.50, .03, .98, -.54); return
    prof = [(-.50, .06), (-.60, .22), (-.62, .40), (-.55, .62), (-.52, 1.0)]
    for k in range(21):
        x = .50 + k * .10
        for (a, u), (c, v) in zip(prof, prof[1:]): i = len(b.v); b.v += [(x - .008, a, u), (x + .008, a, u), (x + .008, c, v), (x - .008, c, v), (x - .008, a + .016, u), (x + .008, a + .016, u), (x + .008, c + .016, v), (x - .008, c + .016, v)]; [b.face([i + j for j in t], 'fr_fer') for t in ((0, 1, 2, 3), (1, 5, 6, 2), (5, 4, 7, 6), (4, 0, 3, 7))]
    b.b(.48, 2.52, -.545, -.50, 1.0, 1.03, 'fr_fer'); b.b(.48, 2.52, -.52, -.49, .05, .075, 'fr_fer')
    for x in (.49, 2.51): b.b(x - .012, x + .012, -.52, .0, 1.0, 1.03, 'fr_fer'); [b.b(x - .008, x + .008, -y - .008, -y + .008, .05, 1.0, 'fr_fer') for y in (.12, .24, .36)]
f('km_fs_bal_n', lambda b: balcon(b, False)); f('km_fs_gal_n', lambda b: balcon(b, True))


def oriel(b, m):
    """bow-window à la française (1900) : avancée de 70 cm, trois faces vitrées, console et toit en zinc"""
    b.mur([(.75, 2.25, .30, 2.55)]); y = -.70; P = [(.45, 0), (.80, y), (2.20, y), (2.55, 0)]
    for (xa, ya), (xb, yb) in zip(P, P[1:]):
        L = math.hypot(xb - xa, yb - ya); ux, uy = (xb - xa) / L, (yb - ya) / L; nx, ny = uy, -ux
        at = lambda s, d, z: (xa + ux * s + nx * d, ya + uy * s + ny * d, z)
        def pan(s0, s1, u, v, d, mm): b.q([at(s0, d, u), at(s1, d, u), at(s1, d, v), at(s0, d, v)], mm)
        def cad(s0, s1, u, v, d, mm):
            pan(s0, s1, u, v, d, mm); b.q([at(s0, 0, u), at(s0, d, u), at(s0, d, v), at(s0, 0, v)], mm); b.q([at(s1, d, u), at(s1, 0, u), at(s1, 0, v), at(s1, d, v)], mm); b.q([at(s0, d, v), at(s1, d, v), at(s1, 0, v), at(s0, 0, v)], mm); b.q([at(s0, 0, u), at(s1, 0, u), at(s1, d, u), at(s0, d, u)], mm)
        pan(0, L, -.02, .74, 0, m); pan(0, L, 2.40, 2.80, 0, m); pan(0, L, .74, 2.40, -.03, 'fr_verre'); pan(.03, L - .03, .74, 2.40, -.09, 'fr_rideau') if L < 1 else None
        k = 1 if L < 1 else 3; cad(.10, L - .10, .12, .60, .025, m); cad(-.02, L + .02, .70, .78, .06, m); cad(-.02, L + .02, 2.36, 2.46, .06, m); cad(-.03, L + .03, 2.72, 2.84, .09, m)
        for j in range(k + 1): s = .045 + (L - .09) * j / k; cad(s - .045, s + .045, .78, 2.36, .02, 'fr_menuiserie')
        cad(.04, L - .04, 1.82, 1.88, .015, 'fr_menuiserie')
    f0 = [(.45, 0), (.80, y), (2.20, y), (2.55, 0)]; T_ = [(.80, 0), (1.0, -.30), (2.0, -.30), (2.20, 0)]
    for (a, c), (e, g) in zip(zip(f0, T_), list(zip(f0, T_))[1:]):
        b.q([(a[0], a[1] * 1.12, 2.84), (e[0], e[1] * 1.12, 2.84), (g[0], g[1] * .2, 3.12), (c[0], c[1] * .2, 3.12)], 'fr_zinc')
        b.q([(g[0], g[1] * .3, -.50), (e[0], e[1], -.02), (a[0], a[1], -.02), (c[0], c[1] * .3, -.50)], 'fr_pierre')
f('km_fs_ori_n', lambda b: oriel(b, 'fr_volet')); f('km_fs_orp_n', lambda b: oriel(b, 'fr_pierre'))


def oculus(b, r=.42, n=16):
    c, z = 1.5, 1.60; P = [(c + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]; o = r + .02; b.mur([(c - o, c + o, z - o, z + o)])
    S = lambda x, zz: (c + (x - c) * o / max(abs(x - c), abs(zz - z)), z + (zz - z) * o / max(abs(x - c), abs(zz - z)))
    for k in range(n):
        p, q = P[k], P[(k + 1) % n]; s, t = S(*p), S(*q); b.q([(p[0], 0, p[1]), (s[0], 0, s[1]), (t[0], 0, t[1]), (q[0], 0, q[1])], 'fr_mur')
        if abs(s[0] - t[0]) > 1e-6 and abs(s[1] - t[1]) > 1e-6: b.q([(s[0], 0, s[1]), (c + math.copysign(o, s[0] + t[0] - 2 * c), 0, z + math.copysign(o, s[1] + t[1] - 2 * z)), (t[0], 0, t[1])], 'fr_mur')
        E = lambda v, g: (c + (v[0] - c) * g, z + (v[1] - z) * g); u, w = E(p, 1.32), E(q, 1.32)
        b.q([(p[0], -.04, p[1]), (u[0], -.04, u[1]), (w[0], -.04, w[1]), (q[0], -.04, q[1])], 'fr_pierre'); b.q([(u[0], -.04, u[1]), (u[0], 0, u[1]), (w[0], 0, w[1]), (w[0], -.04, w[1])], 'fr_pierre'); b.q([(q[0], -.04, q[1]), (q[0], .12, q[1]), (p[0], .12, p[1]), (p[0], -.04, p[1])], 'fr_pierre')
    b.q([(x, .12, zz) for x, zz in P], 'fr_verre'); b.b(c - .02, c + .02, .09, .12, z - r, z + r, 'fr_menuiserie'); b.b(c - r, c + r, .09, .12, z - .02, z + .02, 'fr_menuiserie')
f('km_fs_ocu_h', oculus)


# ------------------------------------------------------------------ portes
def p_cochere(b):
    x0, x1, h = .55, 2.45, 2.86; b.mur([(x0, x1, 0, h)]); b.arc(x0, x1, 2.10, h, cadre='fr_pierre', e=.22, s=.05, n=14); b.jambes(x0, x1, 0, 2.12, e=.22, s=.05); b.porte(x0, x1, h, 2, .70)
    for x in (x0 - .02, x1 + .02): b.b(x - .12, x + .12, -.22, -.05, 0, .45, 'fr_pierre')
def p_rustique(b):
    x0, x1, h = 1.02, 1.98, 2.18; b.mur([(x0, x1, 0, h)]); b.b(x0 - .28, x1 + .28, -.04, .02, h, h + .24, 'fr_bois'); y = .08
    for k in range(7): w = (x1 - x0) / 7; b.b(x0 + k * w + .004, x0 + (k + 1) * w - .004, y, y + .05, .02, h, 'fr_volet')
    for z in (.32, 1.75): b.b(x0 + .03, x1 - .12, y - .012, y, z - .03, z + .03, 'fr_fer')
    b.b(x1 - .13, x1 - .08, y - .06, y, 1.0, 1.05, 'fr_fer'); b.b(1.36, 1.64, y - .015, y + .0, 1.45, 1.78, 'fr_menuiserie'); b.q([(1.40, y - .017, 1.49), (1.60, y - .017, 1.49), (1.60, y - .017, 1.74), (1.40, y - .017, 1.74)], 'fr_verre'); b.b(x0 - .15, x1 + .15, -.30, .10, -.02, .04, 'fr_pierre')
def p_classique(b):
    x0, x1, h = .95, 2.05, 2.56; b.mur([(x0, x1, 0, h)]); b.porte(x0, x1, h, 2, .40)
    for x in (x0 - .16, x1 + .16): b.b(x - .13, x + .13, -.10, .01, 0, h + .04, 'fr_pierre'); b.b(x - .17, x + .17, -.14, .01, 0, .20, 'fr_pierre'); b.b(x - .17, x + .17, -.14, .01, h - .08, h + .04, 'fr_pierre')
    b.b(x0 - .36, x1 + .36, -.20, .01, h + .04, h + .14, 'fr_pierre'); a, c, z = x0 - .34, x1 + .34, h + .14; b.q([(a, -.10, z), (c, -.10, z), (1.5, -.10, z + .27)], 'fr_pierre'); b.barre(a, z, 1.5, z + .29, .06, -.2, 0, 'fr_pierre'); b.barre(1.5, z + .29, c, z, .06, -.2, 0, 'fr_pierre')
def p_vitree(b):
    x0, x1, h = .92, 2.08, 2.50; b.mur([(x0, x1, 0, h)]); b.arc(x0, x1, 2.22, h, cadre='alterne', e=.18); b.jambes(x0, x1, 0, 2.24, 'fr_pierre', 'fr_brique'); y = .10; m = 1.5
    b.fenetre(x0, x1, .62, h, 3, y=y, rideau=True); b.b(x0, x1, y, y + .05, .0, .64, 'fr_menuiserie')
    for a, c in ((x0 + .10, m - .06), (m + .06, x1 - .10)): b.b(a, c, y - .025, y, .10, .54, 'fr_volet')
    b.b(x0 - .15, x1 + .15, -.28, .10, -.02, .04, 'fr_pierre')
for n_, g in (('cochere', p_cochere), ('rustique', p_rustique), ('classique', p_classique), ('vitree', p_vitree)): f('km_fp_' + n_, g)


# ------------------------------------------------------------------ corniches (posées à ht - 0,75 ; dessus à 0,75)
def profil(b, prof, m, bouts=True):
    for (y0, z0), (y1, z1) in zip(prof, prof[1:]): b.q([(0, y0, z0), (3, y0, z0), (3, y1, z1), (0, y1, z1)], m)
    if bouts:
        for x in (0, 3): b.q([(x, y, z) for y, z in (prof if x == 0 else prof[::-1])], m)
def cheneau(b, y=-.30, m='fr_zinc'):
    g = [(y, .60), (y - .06, .62), (y - .08, .74), (y - .06, .75), (-.02, .75)]
    for (y0, z0), (y1, z1) in zip(g, g[1:]): b.q([(0, y0, z0), (3, y0, z0), (3, y1, z1), (0, y1, z1)], m)
def c_simple(b): profil(b, [(0, .36), (-.05, .36), (-.05, .46), (-.14, .54), (-.14, .60), (0, .60)], 'fr_pierre'); cheneau(b, -.16)
def c_genoise(b):
    """génoise : rangs de tuiles canal en encorbellement (maisons du sud de la Loire)"""
    for rg, (y, z) in enumerate(((-.12, .24), (-.24, .42), (-.36, .60))):
        b.b(0, 3, y + .03, .0, z + .12, z + .165, 'fr_pierre')
        for k in range(15):
            cx = .1 + k * .2 + (0 if rg % 2 else .0); P = [(cx + .092 * math.cos(math.pi * j / 6), z + .115 * math.sin(math.pi * j / 6)) for j in range(7)]
            for (a, u), (c, v) in zip(P, P[1:]): [b.q(t, 'fr_tuile') for t in ([(a, y, u), (a, .0, u), (c, .0, v), (c, y, v)], [(c, y + .002, v - .012), (c, .0, v - .012), (a, .0, u - .012), (a, y + .002, u - .012)])]
            b.q([(x, y + .06, u) for x, u in P], 'fr_pierre')
def c_brique(b):
    b.b(0, 3, -.05, .01, .20, .28, 'fr_brique'); b.b(0, 3, -.17, .01, .46, .60, 'fr_brique')
    for k in range(20): b.b(.02 + k * .15, .10 + k * .15, -.12, .01, .28, .46, 'fr_brique')
    cheneau(b, -.18)
def c_chevrons(b):
    """avant-toit : chevrons et volige apparents"""
    for k in range(6): b.b(.20 + k * .5, .30 + k * .5, -.52, .0, .50, .62, 'fr_bois'); b.b(.21 + k * .5, .29 + k * .5, -.16, .0, .30, .50, 'fr_bois')
    b.b(0, 3, -.54, .0, .62, .65, 'fr_bois'); b.b(0, 3, -.56, -.53, .56, .70, 'fr_bois'); cheneau(b, -.56)
def c_consoles(b):
    profil(b, [(0, .02), (-.04, .02), (-.04, .12), (0, .12)], 'fr_pierre'); profil(b, [(0, .46), (-.30, .46), (-.34, .54), (-.34, .60), (0, .60)], 'fr_pierre'); cheneau(b, -.36)
    for k in range(5): x = .3 + k * .6; b.b(x - .07, x + .07, -.26, .0, .30, .46, 'fr_pierre'); b.b(x - .07, x + .07, -.14, .0, .14, .30, 'fr_pierre')
for n_, g in (('simple', c_simple), ('genoise', c_genoise), ('brique', c_brique), ('chevrons', c_chevrons), ('consoles', c_consoles)): f('kc_c_' + n_, g)


# ------------------------------------------------------------------ angles
def a_brique(b):
    h = 3 / 12
    for k in range(12):
        lx, ly = (.40, .22) if k % 2 else (.22, .40); z0, z1 = k * h + .004, (k + 1) * h - .004; m = 'fr_pierre' if k % 4 == 0 else 'fr_brique'; b.b(-.026, lx, -.026, 0, z0, z1, m); b.b(-.026, 0, 0, ly, z0, z1, m)
def a_pilastre(b): b.b(-.045, .36, -.045, 0, 0, 3, 'fr_pierre'); b.b(-.045, 0, 0, .36, 0, 3, 'fr_pierre'); b.b(-.02, .28, -.058, -.045, .15, 2.85, 'fr_pierre')
def a_bois(b): b.b(-.05, .20, -.05, 0, 0, 3, 'fr_bois'); b.b(-.05, 0, 0, .20, 0, 3, 'fr_bois')
f('kc_a_brique', a_brique); f('kc_a_pilastre', a_pilastre); f('kc_a_bois', a_bois)


# ------------------------------------------------------------------ fenêtres normalisées (1 x 1) des rez-de-chaussée et des maisons basses
def kf(nm, corps):
    b = V(); W, Hh = 1.36, 2.04; corps(b, .12, W - .12, .08, Hh - .12); b.v = [(x / W, y, z / Hh) for x, y, z in b.v]; b.save(nm)
def kf_cin(b, *o): b.fenetre(*o, 3, y=.0, imposte=.4); b.jambes(o[0], o[1], o[2], o[3] - .16, e=.13, s=.06); b.arc(*o[:2], o[3] - .18, o[3] + .03, 'fr_pierre', 'fr_pierre', .13, .06); b.appui(*o[:3])
def kf_bri(b, *o): b.fenetre(*o, 3, y=.0, imposte=.4); b.jambes(o[0], o[1], o[2], o[3] - .16, 'fr_pierre', 'fr_brique', e=.09, s=.06); b.arc(*o[:2], o[3] - .18, o[3] + .03, 'fr_pierre', 'alterne', .15, .06); b.appui(*o[:3])
def kf_nu(b, *o): b.fenetre(*o, 3, y=.0); b.b(o[0] - .22, o[1] + .22, -.07, .02, o[3], o[3] + .18, 'fr_bois'); b.appui(*o[:3], e=.08); b.volets_pleins(*o)
def kf_lis(b, *o): b.fenetre(*o, 2, y=.0); b.jambes(*o, e=.09, s=.05); b.b(o[0] - .09, o[1] + .09, -.05, .01, o[3], o[3] + .10, 'fr_pierre'); b.appui(*o[:3], e=.12); b.volets_pleins(*o, e=.10, mode='panneau')
def kf_nob(b, *o): b.fenetre(*o, 4, y=.0); b.jambes(*o, e=.15, s=.07); b.b(o[0] - .15, o[1] + .15, -.07, .01, o[3], o[3] + .12, 'fr_pierre'); b.b(o[0] - .24, o[1] + .24, -.16, .01, o[3] + .12, o[3] + .19, 'fr_pierre'); b.appui(*o[:3], e=.22)
for n_, g in (('cin', kf_cin), ('bri', kf_bri), ('nu', kf_nu), ('lis', kf_lis), ('nob', kf_nob)): kf('kf_' + n_, g)


# ------------------------------------------------------------------ plantes grimpantes (3 m de large, hauteur réelle)
def grimpante(b, graine, h, larg, fleur=None, taux=0.0, dens=34):
    r = random.Random(graine); P = []; x = larg * r.uniform(.15, .35)
    def tige(x, z, a, n, e):
        for _ in range(n):
            q = .22; nx, nz = min(larg, max(0, x + q * math.sin(a))), min(h, z + q * math.cos(a)); b.barre(x, z, nx + 1e-4, nz + 1e-3, e, -.04, -.01, 'fr_bois'); x, z = nx, nz; a += r.uniform(-.35, .35); P.append((x, z)); e = max(.012, e * .93)
            if r.random() < .30 and n > 3: tige(x, z, a + r.choice((-1, 1)) * r.uniform(.7, 1.3), n // 2, e * .7)
    tige(x, 0, .1, int(h / .2), .055); b.feuillage(P, .24, max(3, min(dens, int(2600 / max(1, len(P))))), r, fleur, taux)
f('kv_lierre', lambda b: grimpante(b, 3, 5.4, 3.0)); f('kv_vigne', lambda b: grimpante(b, 8, 2.9, 3.4)); f('kv_glycine', lambda b: grimpante(b, 14, 3.6, 4.2, 'fr_fleur', .38)); f('kv_rosier', lambda b: grimpante(b, 21, 2.7, 1.5, 'fr_fleur', .22))
