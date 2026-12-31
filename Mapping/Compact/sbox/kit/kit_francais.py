"""Façades françaises originales, modélisées pour AgarthaRP (remplacent les modules « Modular Urban Apartments »).

Même grille que le kit d'origine (travée de 3 m x 3 m, origine en bas à gauche, extérieur vers -Y, tableau de 24 cm) et mêmes
centres d'ouverture : les bâtiments, les pièces visitables et la scène ne bougent pas.
Usage : python3 sbox/run_bpy.py sbox/kit/kit_francais.py   -> /tmp/kit/fr/*.fbx
Matériaux : fr_mur, fr_pierre, fr_menuiserie, fr_volet, fr_fer, fr_verre, fr_rideau, fr_zinc
"""
import bpy, json, math, os, sys
from pathlib import Path
K = Path(__file__).resolve().parent; sys.path.insert(0, str(K.parents[2] / 'CityPrototype'))
from geometry import Batch
OUT = Path(os.environ.get('KIT_FR', '/tmp/kit/fr')); OUT.mkdir(parents=True, exist_ok=True)
INFO = json.loads((K / 'kit.json').read_text())
MATS = ['fr_mur', 'fr_pierre', 'fr_menuiserie', 'fr_volet', 'fr_fer', 'fr_verre', 'fr_rideau', 'fr_zinc']
bpy.ops.wm.read_factory_settings(use_empty=True)
M = {n: bpy.data.materials.new(n) for n in MATS}
T = 2.0      # mètres par répétition de texture
Y = .24      # profondeur du tableau


class F(Batch):
    def b(self, x0, x1, y0, y1, z0, z1, m): self.box((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, m, T)
    def q(self, p, m): i = len(self.v); self.v += p; self.face(range(i, i + len(p)), m, [(a[0] / T + a[1] / T, a[2] / T) for a in p])

    def mur(self, ouv, W=3.0, Hh=3.0):
        """nu de la façade percé d'ouvertures (x0, x1, z0, z1), avec leurs tableaux"""
        self.ouv = [list(o) for o in ouv]
        xs = sorted({0, W, *[o[0] for o in ouv], *[o[1] for o in ouv]})
        for a, c in zip(xs, xs[1:]):
            zs = [(0, Hh)]
            for x0, x1, z0, z1 in ouv:
                if x0 <= a + 1e-6 and x1 >= c - 1e-6: zs = [s for u, w in zs for s in ((u, min(w, z0)), (max(u, z1), w)) if s[1] - s[0] > 1e-4]
            for u, w in zs: self.q([(a, 0, u), (c, 0, u), (c, 0, w), (a, 0, w)], 'fr_mur')
        for x0, x1, z0, z1 in ouv:
            self.q([(x0, 0, z0), (x0, Y, z0), (x0, Y, z1), (x0, 0, z1)], 'fr_pierre'); self.q([(x1, 0, z0), (x1, Y, z0), (x1, Y, z1), (x1, 0, z1)][::-1], 'fr_pierre')
            self.q([(x0, 0, z1), (x1, 0, z1), (x1, Y, z1), (x0, Y, z1)][::-1], 'fr_pierre'); self.q([(x0, 0, z0), (x1, 0, z0), (x1, Y, z0), (x0, Y, z0)], 'fr_pierre')

    def encadrement(self, x0, x1, z0, z1, clef=True, appui=True, e=.15, s=.03):
        for a, c in ((x0 - e, x0), (x1, x1 + e)): self.b(a, c, -s, .01, z0, z1, 'fr_pierre')
        self.b(x0 - e, x1 + e, -s, .01, z1, z1 + e + .03, 'fr_pierre')
        if clef:
            m = (x0 + x1) / 2; i = len(self.v)
            for y in (-s - .035, 0): self.v += [(m - .075, y, z1 - .01), (m + .075, y, z1 - .01), (m + .115, y, z1 + e + .07), (m - .115, y, z1 + e + .07)]
            for f in ((0, 1, 2, 3), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0)): self.face([i + k for k in f], 'fr_pierre')
        if appui: self.b(x0 - e - .03, x1 + e + .03, -.085, .10, z0 - .075, z0, 'fr_pierre'); self.b(x0 - e, x1 + e, -.05, .01, z0 - .12, z0 - .075, 'fr_pierre')

    def fenetre(self, x0, x1, z0, z1, carreaux=3, y=.13, rideau=True, imposte=0.0):
        """fenêtre à la française : dormant, deux vantaux à petits bois, jet d'eau, crémone, voilages"""
        d = .045; m = (x0 + x1) / 2
        self.b(x0, x0 + d, y - .02, y + .05, z0, z1, 'fr_menuiserie'); self.b(x1 - d, x1, y - .02, y + .05, z0, z1, 'fr_menuiserie')
        self.b(x0 + d, x1 - d, y - .02, y + .05, z1 - d, z1, 'fr_menuiserie'); self.b(x0 + d, x1 - d, y - .03, y + .05, z0, z0 + .05, 'fr_menuiserie')
        zt = z1 - d
        if imposte:
            self.b(x0 + d, x1 - d, y - .02, y + .045, z1 - imposte - .03, z1 - imposte + .03, 'fr_menuiserie'); zt = z1 - imposte - .03; self.b(m - .012, m + .012, y, y + .03, z1 - imposte, z1 - d, 'fr_menuiserie')
        for a, c in ((x0 + d, m - .004), (m + .004, x1 - d)):
            for u, w in ((a, a + .05), (c - .05, c)): self.b(u, w, y, y + .04, z0 + .05, zt, 'fr_menuiserie')
            self.b(a + .05, c - .05, y, y + .04, zt - .055, zt, 'fr_menuiserie'); self.b(a + .05, c - .05, y - .012, y + .04, z0 + .05, z0 + .15, 'fr_menuiserie')
            h = (zt - .055 - z0 - .15) / carreaux
            for k in range(1, carreaux): self.b(a + .05, c - .05, y + .004, y + .034, z0 + .15 + k * h - .012, z0 + .15 + k * h + .012, 'fr_menuiserie')
        self.b(m - .028, m + .028, y - .014, y, z0 + .05, zt, 'fr_menuiserie')
        self.q([(x0 + d, y + .022, z0 + .05), (x1 - d, y + .022, z0 + .05), (x1 - d, y + .022, z1 - d), (x0 + d, y + .022, z1 - d)], 'fr_verre')
        if rideau:                       # voilages ouverts, plissés
            for s, xa in ((1, x0 + .02), (-1, x1 - .02)):
                L = (x1 - x0) * .27; n = 6; P = [(xa + s * L * k / n, y + .085 + (.018 if k % 2 else 0)) for k in range(n + 1)]
                for (a, ya), (c, yc) in zip(P, P[1:]):
                    f = [(a, ya, z0 + .03), (c, yc, z0 + .03), (c, yc, z1 - .02), (a, ya, z1 - .02)]; self.q(f if s > 0 else f[::-1], 'fr_rideau')

    def persiennes(self, x0, x1, z0, z1, e=.17):
        """volets persiennés rabattus contre la façade, avec arrêts"""
        w = (x1 - x0) / 2 - .01
        for a in (x0 - e - w - .012, x1 + e + .012):
            c = a + w; y0, y1 = -.075, -.040
            for u, v in ((a, a + .065), (c - .065, c)): self.b(u, v, y0, y1, z0 + .01, z1, 'fr_volet')
            for u, v in ((z0 + .01, z0 + .11), ((z0 + z1) / 2 - .05, (z0 + z1) / 2 + .05), (z1 - .08, z1)): self.b(a + .065, c - .065, y0, y1, u, v, 'fr_volet')
            for u, v in ((z0 + .11, (z0 + z1) / 2 - .05), ((z0 + z1) / 2 + .05, z1 - .08)):
                n = max(3, int((v - u) / .068)); h = (v - u) / n
                for k in range(n):
                    zz = u + k * h; self.q([(a + .065, y0 + .004, zz), (c - .065, y0 + .004, zz), (c - .065, y1 - .004, zz + h * 1.08), (a + .065, y1 - .004, zz + h * 1.08)], 'fr_volet')
            self.q([(a + .06, y1 - .002, z0 + .02), (c - .06, y1 - .002, z0 + .02), (c - .06, y1 - .002, z1 - .01), (a + .06, y1 - .002, z1 - .01)], 'fr_volet')
            for zz in (z0 + .3, z1 - .3): self.b(a, c, y0 - .006, y0, zz - .018, zz + .018, 'fr_fer')

    def garde_corps(self, x0, x1, z0, h=.92, y=-.05, volutes=True):
        g = .010
        for zz in (z0 + .06, z0 + h - .14, z0 + h): self.b(x0, x1, y - .012, y + .012, zz - .009, zz + .009, 'fr_fer')
        self.b(x0 - .01, x1 + .01, y - .025, y + .025, z0 + h + .009, z0 + h + .027, 'fr_fer')
        n = max(6, round((x1 - x0) / .115))
        for k in range(n + 1): x = x0 + (x1 - x0) * k / n; self.b(x - g / 1.4, x + g / 1.4, y - g / 1.4, y + g / 1.4, z0 + .06, z0 + h, 'fr_fer')
        for x in (x0, x1): self.b(x - .012, x + .012, y, .02, z0 + .05, z0 + .07, 'fr_fer'); self.b(x - .012, x + .012, y, .02, z0 + h - .02, z0 + h, 'fr_fer')
        if volutes:
            for k in range(n):       # anneaux dans la frise haute
                cx = x0 + (x1 - x0) * (k + .5) / n; cz = z0 + h - .07; r = .046; P = [(cx + r * math.cos(t), cz + r * math.sin(t)) for t in [2 * math.pi * j / 8 for j in range(8)]]
                R = [(cx + (r - .012) * math.cos(t), cz + (r - .012) * math.sin(t)) for t in [2 * math.pi * j / 8 for j in range(8)]]
                for j in range(8):
                    l = (j + 1) % 8; f = [(P[j][0], y, P[j][1]), (P[l][0], y, P[l][1]), (R[l][0], y, R[l][1]), (R[j][0], y, R[j][1])]; self.q(f, 'fr_fer'); self.q([(a, y + .004, z) for a, _, z in f[::-1]], 'fr_fer')

    def porte(self, x0, x1, h, vantaux=2, imposte=.42, y=.10):
        d = .07
        for a, c in ((x0, x0 + d), (x1 - d, x1)): self.b(a, c, y - .03, y + .05, 0, h, 'fr_menuiserie')
        self.b(x0, x1, y - .03, y + .05, h - d, h, 'fr_menuiserie'); zt = h - imposte
        self.b(x0, x1, y - .045, y + .05, zt - .04, zt + .04, 'fr_menuiserie')
        self.q([(x0 + d, y + .02, zt + .04), (x1 - d, y + .02, zt + .04), (x1 - d, y + .02, h - d), (x0 + d, y + .02, h - d)], 'fr_verre')
        n = max(3, round((x1 - x0) / .22))
        for k in range(1, n): x = x0 + (x1 - x0) * k / n; self.b(x - .008, x + .008, y - .01, y + .006, zt + .04, h - d, 'fr_fer')
        W = (x1 - x0 - 2 * d) / vantaux
        for v in range(vantaux):
            a = x0 + d + v * W + .003; c = a + W - .006; self.b(a, c, y, y + .045, .01, zt - .04, 'fr_volet')
            for z0, z1 in ((.12, .62), (.74, 1.02), (1.14, zt - .16)):         # panneaux à cadre et table saillante
                self.b(a + .09, c - .09, y - .022, y, z0, z1, 'fr_volet'); self.b(a + .13, c - .13, y - .036, y - .022, z0 + .04, z1 - .04, 'fr_volet')
            self.b(a, c, y - .012, y, .01, .10, 'fr_fer')
        m = (x0 + x1) / 2 if vantaux == 2 else x1 - d - .10; self.b(m - .03, m + .03, y - .03, y, .01, zt - .04, 'fr_volet') if vantaux == 2 else None
        self.cylinder(m + (.10 if vantaux == 2 else 0), y - .055, 1.05, .032, .05, 'fr_fer', 10)

    def save(self, name, chanfrein=False):
        """km_x : la maçonnerie seule ; les menuiseries, volets, vitrages et ferronneries partent dans kj_x"""
        if name.startswith('km_'):
            MEN = ('fr_menuiserie', 'fr_volet', 'fr_fer', 'fr_verre', 'fr_rideau', 'fr_store', 'fr_alu', 'fr_feuille', 'fr_fleur')
            # le nu enduit (fr_mur) part dans murs.json : build.py le pose avec une matière continue sur toute la façade
            J = Path(__file__).resolve().parent / 'murs.json' if '__file__' in globals() else Path('sbox/kit/murs.json'); D = json.loads(J.read_text()) if J.exists() else {}
            D[name] = {'faces': [[[round(c, 4) for c in self.v[k]] for k in f] for f, m in zip(self.f, self.mat) if m == 'fr_mur'], 'ouv': getattr(self, 'ouv', []), 'reste': any(m not in MEN and m != 'fr_mur' for m in self.mat)}; J.write_text(json.dumps(D))
            for nm, garde in ((name, lambda m: m not in MEN and m != 'fr_mur'), ('kj_' + name[3:], lambda m: m in MEN)):
                o = F(); I = [i for i, m in enumerate(self.mat) if garde(m)]
                if not I: continue
                vs = {}; o.v = []
                for i in I:
                    fa = []
                    for k in self.f[i]:
                        if k not in vs: vs[k] = len(o.v); o.v.append(self.v[k])
                        fa.append(vs[k])
                    o.f.append(tuple(fa)); o.mat.append(self.mat[i]); o.uv.append(self.uv[i])
                F.ecrire(o, nm)
        else: F.ecrire(self, name)

    def ecrire(self, name):
        ob = self.mesh(name, M); bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
        bpy.ops.export_scene.fbx(filepath=str(OUT / f'{name}.fbx'), use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', object_types={'MESH'}, add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
        print('FR', name, self.triangles); bpy.data.objects.remove(ob)


def centre(n): i = INFO[n]; return i['win_min_x'] + i['win_w'] / 2


for n in INFO:
    b = F()
    if n.startswith('window_centered_large'):
        w, z0, z1 = (.58, .86, 2.45) if n.endswith('3') else (.62, .62, 2.56); b.mur([(1.5 - w, 1.5 + w, z0, z1)]); b.encadrement(1.5 - w, 1.5 + w, z0, z1); b.fenetre(1.5 - w, 1.5 + w, z0, z1, 3 if n.endswith('3') else 4); b.persiennes(1.5 - w, 1.5 + w, z0, z1)
    elif n.startswith('window_centered_small'):
        z0, z1 = (.80, 2.40) if n.endswith('3') else (.16, 2.56); w = .54; b.mur([(1.5 - w, 1.5 + w, z0, z1)]); b.encadrement(1.5 - w, 1.5 + w, z0, z1); b.fenetre(1.5 - w, 1.5 + w, z0, z1, 3 if n.endswith('3') else 5)
        if not n.endswith('3'): b.garde_corps(1.5 - w - .10, 1.5 + w + .10, z0 + .02)
    elif n.startswith('window_centered_double'):
        z0, z1 = (.86, 2.40) if n.endswith('3') else (.62, 2.52); O = [(.36, 1.32, z0, z1), (1.68, 2.64, z0, z1)]; b.mur(O); b.q([(1.32, Y, z0), (1.68, Y, z0), (1.68, Y, z1), (1.32, Y, z1)][::-1], 'fr_mur')
        for o in O: b.encadrement(*o, clef=False, e=.13); b.fenetre(*o, 4)
    elif n.startswith('window_offset'):
        c = centre(n); up = n[-1] in '56'; z0, z1 = (.86, 2.36) if up else (.60, 2.50); b.mur([(c - .50, c + .50, z0, z1)]); b.encadrement(c - .50, c + .50, z0, z1, clef=not up); b.fenetre(c - .50, c + .50, z0, z1, 3 if up else 4)
        if not up: b.garde_corps(c - .50, c + .50, z0 + .01, .36, -.03, False)
    elif n.startswith('door_window'):        # porte-fenêtre sur balcon
        z0, z1 = .06, 2.52; c = 1.5; b.mur([(c - .62, c + .62, z0, z1)]); b.encadrement(c - .62, c + .62, z0, z1, appui=False); b.fenetre(c - .62, c + .62, z0, z1, 5); b.b(.35, 2.65, -.62, .02, -.10, .05, 'fr_pierre')
        for x in (.6, 2.4): b.b(x - .08, x + .08, -.45, .01, -.36, -.10, 'fr_pierre')
        b.garde_corps(.40, 2.60, .03, .98, -.57)
    elif n.startswith('door_'):
        c = centre(n); big = 'large' in n; w = 1.02 if big else .66 if INFO[n]['win_w'] > 1.3 else .50; h = 2.78 if big else 2.62
        b.mur([(c - w, c + w, 0, h)]); b.encadrement(c - w, c + w, 0, h - (0 if not big else .02), appui=False, e=.18, s=.045); b.porte(c - w, c + w, h, 1 if w < .6 else 2)
        b.b(c - w - .20, c + w + .20, -.20, .12, -.02, .03, 'fr_pierre')
    else: continue
    b.save('km_' + n)
b = F(); b.mur([]); b.save('kw_blank')
# corniche : larmier, denticules, chéneau en zinc
b = F(); prof = [(0, 0), (-.05, 0), (-.05, .10), (-.09, .14), (-.09, .24), (-.17, .33), (-.17, .40), (-.26, .47), (-.30, .54), (-.30, .60), (0, .60)]
for (y0, z0), (y1, z1) in zip(prof, prof[1:]): b.q([(0, y0, z0), (3, y0, z0), (3, y1, z1), (0, y1, z1)], 'fr_pierre')
for x in (0, 3): b.q([(x, y, z) for y, z in (prof if x == 0 else prof[::-1])], 'fr_pierre')
for k in range(15): b.b(.06 + k * .2, .16 + k * .2, -.145, -.08, .25, .325, 'fr_pierre')
g = [(-.30, .60), (-.36, .62), (-.38, .74), (-.36, .75), (-.02, .75)]
for (y0, z0), (y1, z1) in zip(g, g[1:]): b.q([(0, y0, z0), (3, y0, z0), (3, y1, z1), (0, y1, z1)], 'fr_zinc')
b.save('kc_crown'); b.save('kc_crown_end')
# bandeau d'étage
b = F(); prof = [(0, .10), (-.045, .10), (-.045, .24), (-.085, .29), (-.085, .34), (0, .36)]
for (y0, z0), (y1, z1) in zip(prof, prof[1:]): b.q([(0, y0, z0), (3, y0, z0), (3, y1, z1), (0, y1, z1)], 'fr_pierre')
b.save('kc_dado')
# chaînage d'angle à harpe
b = F(); h = 3 / 8
for k in range(8):
    lx, ly = (.42, .26) if k % 2 else (.26, .42); z0, z1 = k * h + .006, (k + 1) * h - .006; b.b(-.028, lx, -.028, .0, z0, z1, 'fr_pierre'); b.b(-.028, 0, 0, ly, z0, z1, 'fr_pierre')
b.save('kc_pier')
# fenêtre seule normalisée (1 x 1) : remplace les fenêtres anglaises du catalogue sur les bâtiments anciens
for nm, vol in (('kf_fenetre', False), ('kf_fenetre_volets', True)):
    b = F(); W, Hh = 1.36, 2.04; b.b(0, W, .10, .11, 0, Hh, 'fr_mur') if False else None
    b.fenetre(.10, W - .10, .08, Hh - .09, 4, y=.0); b.encadrement(.10, W - .10, .08, Hh - .09, e=.12, s=.06)
    if vol: b.persiennes(.10, W - .10, .08, Hh - .09, e=.13)
    b.v = [(x / W, y, z / Hh) for x, y, z in b.v]; b.save(nm)
