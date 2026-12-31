import os
"""Variantes de couleur des textures Poly Haven (CC0) pour coller aux matériaux de l'estuaire de la Loire.

À lancer après fetch_polyhaven.sh : écrit /tmp/phcache/<nouveau>_{color,normal,rough}.jpg.
Le relief et la rugosité ne changent pas ; la couleur moyenne est ramenée à la cible, en gardant une part des nuances d'origine.
"""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
C = sys.argv[1] if len(sys.argv) > 1 and '/' in sys.argv[1] else '/tmp/phcache'
#   nouveau            source                 couleur moyenne     part d'origine
V = {'ardoise':       ('roof_slates_02',      (74, 81, 92),       .15),   # ardoise d'Angers, bleu-gris
     'trottoir_gris': ('concrete_tiles',      (139, 137, 132),    .10),   # dalles béton grises
     'enrobe':        ('asphalt_04',          (92, 92, 93),       .20),
     'pelouse':       ('leafy_grass',         (82, 100, 46),      .30),
     'prairie':       ('sparse_grass',        (84, 98, 44),       .30),
     'granit_gris':   ('concrete_floor_02',   (138, 138, 137),    .15),
     'sous_bois':     ('forest_ground_04',    (74, 80, 44),       .30),
     'labour':        ('farm_soil',           (118, 96, 70),      .50),
     'enduit':        ('painted_plaster_wall', (212, 209, 202),  .0),
     'pierre_lisse':  ('white_stucco',        (212, 202, 180),    .10),
     'rustine':       ('asphalt_02',          (66, 66, 68),       .20),
     'pave_place':    ('cobblestone_large_01', (146, 138, 124),   .45)}
# enduits de façade : mêmes couleurs que kit/kitpack.py
_t = (Path(__file__).resolve().parent / 'kit/kitpack.py').read_text(); exec(_t[_t.index('WALLS={'):_t.index('FRAMES=')])   # (24 teintes)
for w, c in WALLS.items():
    if isinstance(c, tuple): V['enduit_' + w] = ('painted_plaster_wall', c, .0)
V['tuile_canal'] = ('clay_roof_tiles_02', (168, 112, 82), .45); V['bardage'] = ('brown_planks_08', (150, 116, 82), .4)
V['beton'] = ('painted_plaster_wall', (172, 171, 166), .0); V['moellon'] = ('old_stone_wall', (176, 162, 138), .45); V['tuile_vieille'] = ('clay_roof_tiles_02', (142, 100, 78), .45); V['tuile_rose'] = ('clay_roof_tiles_02', (186, 134, 106), .40); V['brique_unie'] = ('white_stucco', (166, 98, 74), .1); V['terre_cuite'] = ('white_stucco', (176, 112, 82), .1)
# (atténuation des grandes taches, contraste restant, force du relief) : sans cela le motif se répète à vue d'oeil sur les façades
LISSE = {'enduit': (1.0, .45, .30), 'beton': (1.0, .6, .5), 'ardoise': (.9, .8, .8), 'tuile_canal': (.8, .60, .8), 'tuile_vieille': (.8, .65, .8), 'tuile_rose': (.8, .60, .8), 'pierre_lisse': (1.0, .6, .5), 'trottoir_gris': (.9, 1, 1), 'enrobe': (.8, 1, 1), 'pelouse': (.85, .8, 1), 'prairie': (.85, .8, 1), 'bardage': (.6, .8, .8)}
def flou(a, r):
    f = np.fft.fft2(a); y, x = np.meshgrid(np.fft.fftfreq(a.shape[0]), np.fft.fftfreq(a.shape[1]), indexing='ij'); return np.real(np.fft.ifft2(f * np.exp(-2 * (np.pi * r) ** 2 * (x * x + y * y)))).astype(np.float32)
for n, (src, rgb, keep) in V.items():
    a = np.asarray(Image.open(f'{C}/{src}_color.jpg').convert('RGB')).astype(np.float32)
    L = a @ np.array([.299, .587, .114], np.float32); L /= L.mean(); L = 1 + (L - 1) * (1.7 if n.startswith('enduit') else 1); t = np.array(rgb, np.float32)
    own_ = a / a.mean((0, 1)) * t
    bas, con, rel = LISSE.get('enduit' if n.startswith('enduit') else n, (0, 1, 1)); o_ = L[..., None] * t * (1 - keep) + own_ * keep; g_ = o_.mean(2) / o_.mean()
    b_ = flou(g_, a.shape[0] / 22); o_ = o_ / (1 + (b_ - 1) * bas)[..., None]; o_ = t + (o_ - t) * con
    Image.fromarray(np.clip(o_, 0, 255).astype(np.uint8)).save(f'{C}/{n}_color.jpg', quality=92); shutil.copy(f'{C}/{src}_rough.jpg', f'{C}/{n}_rough.jpg'); os.path.exists(f'{C}/{src}_ao.jpg') and shutil.copy(f'{C}/{src}_ao.jpg', f'{C}/{n}_ao.jpg')
    nm = np.asarray(Image.open(f'{C}/{src}_normal.jpg').convert('RGB')).astype(np.float32); Image.fromarray(np.clip(np.array([128, 128, 255], np.float32) + (nm - np.array([128, 128, 255], np.float32)) * rel, 0, 255).astype(np.uint8)).save(f'{C}/{n}_normal.jpg', quality=92)
# Textures originales, dessinées à l'échelle : pierre de taille (tuffeau, assises de 33 cm) et ardoise (pureau de 11 cm), 2 m par répétition
def bruit(N, r, g, amp): q = flou(g.normal(size=(N, N)).astype(np.float32), r); return q / q.std() * amp
def ecrire(n, col, haut, rug, force):
    occ = np.clip(1 - .55 * np.clip(flou(haut, 5) - haut, 0, 1), 0, 1); Image.fromarray((occ * 255).astype(np.uint8)).convert('RGB').save(f'{C}/{n}_ao.jpg', quality=90)   # creux des joints
    dx = (np.roll(haut, -1, 1) - np.roll(haut, 1, 1)) * force; dy = (np.roll(haut, -1, 0) - np.roll(haut, 1, 0)) * force; z = 1 / np.sqrt(1 + dx * dx + dy * dy)
    Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save(f'{C}/{n}_color.jpg', quality=93); Image.fromarray(np.stack([(-dx * z + 1) * 127.5, (dy * z + 1) * 127.5, z * 255], -1).clip(0, 255).astype(np.uint8)).save(f'{C}/{n}_normal.jpg', quality=93)
    Image.fromarray(np.clip(rug * 255, 0, 255).astype(np.uint8)).convert('RGB').save(f'{C}/{n}_rough.jpg', quality=90)
def appareil(n, rangs, larg, joint, base, var, seed, ardoise=False):
    N = 1024; g = np.random.default_rng(seed); ton = np.ones((N, N, 3), np.float32); h = np.ones((N, N), np.float32); e = [round(N * i / rangs) for i in range(rangs + 1)]
    for r in range(rangs):
        y0, y1 = e[r], e[r + 1]; k = max(2, round(2 / larg)); w = np.full(k, N / k) if ardoise else g.uniform(.75, 1.25, k); w = w / w.sum() * N; x = (N / k / 2 if r % 2 else 0) + g.uniform(-.06, .06) * N / k
        for i in range(k):
            x0 = int(round(x)); x += w[i]; x1 = int(round(x)); idx = np.arange(x0, x1) % N; v = 1 + g.normal(0, var); c = np.array([v * (1 + g.normal(0, .006)), v, v * (1 + g.normal(0, .010))]); ton[np.ix_(range(y0, y1), idx)] = c
            if ardoise: h[np.ix_(range(y0, y1), idx)] = np.linspace(0, 1, y1 - y0)[:, None] + g.normal(0, .10); h[np.ix_(range(y0, y1), idx[:joint])] = -.6; ton[np.ix_(range(y0, y1), idx[:joint])] *= .55; ton[np.ix_(range(max(y0, y1 - 3), y1), idx)] *= .62
            else: h[np.ix_(range(y0, y1), idx[:joint])] = 0; h[y0:y0 + joint][:, idx] = 0; ton[np.ix_(range(y0, y1), idx[:joint])] *= .86; ton[np.ix_(range(y0, y0 + joint), idx)] *= .86
    fin = bruit(N, 1.2, g, .018) + bruit(N, 9, g, .014); h2 = flou(h, 1.1) + fin * (1.2 if ardoise else 2.2); ecrire(n, ton * np.array(base) * (1 + fin)[..., None], h2, .62 + fin * 2 if ardoise else .86 + fin, 1.6 if ardoise else 1.1)
appareil('tuffeau', 6, .56, 4, (221, 211, 187), .022, 5); appareil('ardoise', 18, .20, 2, (80, 87, 97), .075, 9, True); appareil('ardoise_mousse', 18, .20, 2, (84, 91, 84), .085, 10, True); appareil('ardoise_brune', 16, .22, 2, (92, 88, 90), .095, 11, True)
print('teintes', len(V) + 2)
