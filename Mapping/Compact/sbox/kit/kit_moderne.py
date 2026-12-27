"""Façades modernes originales pour les faubourgs (AgarthaRP) : barres des années 1960-1970, immeubles contemporains, bureaux.

Même grille que kit_francais.py (travée 3 x 3 m, origine en bas à gauche, extérieur vers -Y).
Usage : python3 sbox/run_bpy.py sbox/kit/kit_moderne.py   (après kit_francais.py) -> /tmp/kit/fr/km_mod_*.fbx, kf_moderne.fbx
Les ouvertures doivent rester égales à MOD_TROUS dans rdc_moderne.py.
"""
from pathlib import Path
_s = (Path(__file__).with_name('kit_francais.py')).read_text(); exec(_s[:_s.index('def centre(n)')].replace("'fr_zinc']", "'fr_zinc', 'fr_alu', 'fr_store', 'fr_beton', 'fr_bois']"))


class G(F):
    def baie(self, x0, x1, z0, z1, m='fr_menuiserie', div=2, y=.12, trav=None, store=0.0, rideau=True):
        d = .055
        for a, c in ((x0, x0 + d), (x1 - d, x1)): self.b(a, c, y - .02, y + .05, z0, z1, m)
        for a, c in ((z0, z0 + d), (z1 - d, z1)): self.b(x0 + d, x1 - d, y - .02, y + .05, a, c, m)
        for k in range(1, div): x = x0 + (x1 - x0) * k / div; self.b(x - .035, x + .035, y - .012, y + .045, z0 + d, z1 - d, m)
        if trav: self.b(x0 + d, x1 - d, y - .012, y + .045, trav - .03, trav + .03, m)
        self.q([(x0 + d, y + .02, z0 + d), (x1 - d, y + .02, z0 + d), (x1 - d, y + .02, z1 - d), (x0 + d, y + .02, z1 - d)], 'fr_verre')
        if store: # volet roulant ou store descendu d'une fraction de la hauteur
            zb = z1 - (z1 - z0) * store; n = max(3, int((z1 - zb) / .11)); h = (z1 - zb) / n
            for k in range(n): self.b(x0 + .02, x1 - .02, y - .055 - .008 * (k % 2), y - .03, zb + k * h, zb + (k + 1) * h - .008, 'fr_store')
        if rideau:
            for s, xa in ((1, x0 + .03), (-1, x1 - .03)):
                L = (x1 - x0) * .20; n = 6; P = [(xa + s * L * k / n, y + .09 + (.02 if k % 2 else 0)) for k in range(n + 1)]
                for (a, ya), (c, yc) in zip(P, P[1:]): f = [(a, ya, z0 + .03), (c, yc, z0 + .03), (c, yc, z1 - .02), (a, ya, z1 - .02)]; self.q(f if s > 0 else f[::-1], 'fr_rideau')

    def dalle(self, h=.16, s=.05): self.b(0, 3, -s, .01, 0, h, 'fr_beton')

    def balcon(self, plein):
        self.b(0, 3, -1.25, .02, -.14, .06, 'fr_beton')
        if plein:
            self.b(.04, 2.96, -1.23, -1.17, .12, .90, 'fr_volet')
            for x in (.10, 1.5, 2.90): self.b(x - .02, x + .02, -1.17, -1.13, .06, 1.0, 'fr_alu')
        else:
            n = 25
            for k in range(n + 1): x = .05 + 2.9 * k / n; self.b(x - .007, x + .007, -1.207, -1.193, .06, 1.0, 'fr_alu')
            self.b(0, 3, -1.215, -1.185, .10, .13, 'fr_alu')
        self.b(0, 3, -1.23, -1.17, 1.0, 1.04, 'fr_alu')
        for x in (0, 2.94): self.b(x, x + .06, -1.20, .01, .06, 1.95, 'fr_store')          # séparatif


# années 1960-1970 : bande de fenêtres, allège colorée, volet roulant
for k, st in ((1, .12), (2, .42), (3, .86)):
    b = G(); b.mur([(.40, 2.60, .98, 2.40)]); b.dalle(); b.baie(.40, 2.60, .98, 2.40, div=3, store=st)
    b.b(.34, 2.66, -.05, .01, 2.40, 2.62, 'fr_beton'); b.b(.34, 2.66, -.09, .10, .92, .98, 'fr_beton'); b.b(.40, 2.60, -.03, .01, .24, .90, 'fr_volet')
    for x in (.40, 1.12, 1.86, 2.57): b.b(x, x + .03, -.045, -.03, .24, .90, 'fr_alu')
    b.save(f'km_mod_a{k}')
# loggia-balcon filant
for k in (1, 2): b = G(); b.mur([(.45, 2.55, .10, 2.28)]); b.baie(.45, 2.55, .10, 2.28, div=2, store=.10 if k == 1 else .34); b.balcon(k == 2); b.save(f'km_mod_b{k}')
# contemporain : bardage à claire-voie, baies hautes, volet coulissant
def bardage(b, trous):
    for i in range(20):
        x = .075 + i * .15; zs = [(0, 3.0)]
        for x0, x1, z0, z1 in trous:
            if x0 - .07 < x < x1 + .07: zs = [q for a, c in zs for q in ((a, min(c, z0 - .05)), (max(a, z1 + .05), c)) if q[1] - q[0] > .05]
        for a, c in zs: b.b(x - .055, x + .055, -.045, 0, a, c, 'fr_bois')
for k in (1, 2):
    b = G(); O = [(.97, 2.03, .14, 2.44)]; b.mur(O); bardage(b, O); b.baie(*O[0], m='fr_alu', div=1, trav=.98)
    for a, c in ((.91, .97), (2.03, 2.09)): b.b(a, c, -.10, .02, .08, 2.50, 'fr_alu')
    b.b(.91, 2.09, -.10, .02, 2.44, 2.50, 'fr_alu'); b.b(.91, 2.09, -.10, .02, .08, .14, 'fr_alu')
    xa = 2.12 if k == 1 else .12
    for i in range(17): b.b(xa, xa + .76, -.115, -.085, .16 + i * .135, .25 + i * .135, 'fr_volet')
    for x in (xa, xa + .72): b.b(x, x + .04, -.125, -.075, .12, 2.46, 'fr_alu')
    b.b(.05, 2.95, -.12, -.07, 2.50, 2.54, 'fr_alu'); b.save(f'km_mod_c{k}')
b = G(); O = [(.52, 2.48, .92, 2.40)]; b.mur(O); b.dalle(.10, .03); b.baie(*O[0], m='fr_alu', div=2, store=.08); b.b(.46, 2.54, -.12, .10, .86, .92, 'fr_alu')
for a, c in ((.46, .52), (2.48, 2.54)): b.b(a, c, -.12, .02, .92, 2.46, 'fr_alu')
b.b(.46, 2.54, -.12, .02, 2.40, 2.46, 'fr_alu'); b.save('km_mod_e1')
# bureaux : bandeau vitré, stores intérieurs, brise-soleil
for k in (1, 2):
    b = G(); O = [(.14, 2.86, .82, 2.58)]; b.mur(O); b.baie(*O[0], m='fr_alu', div=3, trav=2.06, rideau=False)
    for i, h in enumerate((.35, .8, .5) if k == 1 else (.95, .25, .6)): x0 = .22 + i * .907; b.q([(x0, .20, 2.52 - 1.64 * h), (x0 + .80, .20, 2.52 - 1.64 * h), (x0 + .80, .20, 2.52), (x0, .20, 2.52)], 'fr_store')
    b.b(0, 3, -.04, .01, .06, .74, 'fr_store'); b.b(0, 3, -.05, .01, 0, .05, 'fr_store'); b.b(0, 3, -.05, .01, .75, .80, 'fr_store')
    for i in range(4): b.b(0, 3, -.42 + i * .10, -.36 + i * .10, 2.64, 2.67, 'fr_alu')
    for x in (.04, 2.92): b.b(x, x + .04, -.42, .01, 2.60, 2.64, 'fr_alu')
    b.save(f'km_mod_d{k}')
# hall d'entrée vitré
b = G(); O = [(.50, 2.50, 0, 2.60)]; b.mur(O); b.baie(.50, 2.50, 0, 2.60, m='fr_alu', div=2, trav=2.12, rideau=False)
for x in (1.40, 1.60): b.b(x - .015, x + .015, .03, .06, .85, 1.55, 'fr_zinc'); [b.b(x - .012, x + .012, .06, .11, z, z + .02, 'fr_zinc') for z in (.88, 1.50)]
b.b(2.62, 2.80, -.03, .01, 1.25, 1.58, 'fr_zinc'); b.b(2.65, 2.77, -.034, -.03, 1.46, 1.54, 'fr_alu')
for r in range(4):
    for q in (0, 1): b.b(2.66 + q * .06, 2.70 + q * .06, -.034, -.03, 1.28 + r * .04, 1.305 + r * .04, 'fr_alu')
b.b(.40, 2.60, -.35, .12, -.02, .03, 'fr_beton'); b.save('km_mod_hall1')
b = G(); W, Hh = 1.4, 1.9; b.baie(.06, W - .06, .06, Hh - .06, div=2, y=0, store=.12); b.b(0, W, -.07, .02, 0, .06, 'fr_beton'); b.b(0, W, -.05, .02, Hh - .06, Hh, 'fr_beton')
for a, c in ((0, .06), (W - .06, W)): b.b(a, c, -.05, .02, .06, Hh - .06, 'fr_beton')
b.v = [(x / W, y, z / Hh) for x, y, z in b.v]; b.save('kf_moderne')
