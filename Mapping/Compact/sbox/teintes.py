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
_t = (Path(__file__).resolve().parent / 'kit/kitpack.py').read_text(); exec(_t[_t.index('WALLS={'):_t.index('FRAMES=')])
for w, c in WALLS.items():
    if isinstance(c, tuple): V['enduit_' + w] = ('painted_plaster_wall', c, .0)
for n, (src, rgb, keep) in V.items():
    a = np.asarray(Image.open(f'{C}/{src}_color.jpg').convert('RGB')).astype(np.float32)
    L = a @ np.array([.299, .587, .114], np.float32); L /= L.mean(); L = 1 + (L - 1) * (1.7 if n.startswith('enduit') else 1); t = np.array(rgb, np.float32)
    own_ = a / a.mean((0, 1)) * t
    Image.fromarray(np.clip(L[..., None] * t * (1 - keep) + own_ * keep, 0, 255).astype(np.uint8)).save(f'{C}/{n}_color.jpg', quality=92)
    for s in ('normal', 'rough'): shutil.copy(f'{C}/{src}_{s}.jpg', f'{C}/{n}_{s}.jpg')
print('teintes', len(V))
