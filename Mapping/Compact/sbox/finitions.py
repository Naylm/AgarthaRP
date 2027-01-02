"""Finitions peintes : chaque couleur unie reçoit un grain (bois, métal, tissu, marquage routier) calculé par matieres.py.
Partagé par pack_sbox.py, kitpack.py et apercu_ville.py."""
import numpy as np
from PIL import Image
BOIS = ('dev_', 'ag_blanc', 'ag_noir', 'shutter_', 'red_boat', 'fr_volet_', 'fr_menuiserie_', 'enseigne_claire')
METAL = ('m_grue', 'm_balise_', 'm_tole', 'm_phare_vert', 'alu_sombre', 'm_alu', 'm_anthracite', 'm_bleu_nuit', 'm_bronze', 'm_inox', 'm_jaune_postal', 'm_rouge_incendie', 'm_turquoise', 'm_vert_fonte', 'm_vert_ve', 'metal_rail', 'metal_skin', 'morris_green', 'pole_grey', 'sign_back', 'fr_fer', 'fr_zinc', 'fr_alu')
TISSU = ('m_filet', 'm_bache_', 'awning_', 'toile_', 'm_toile_', 'flag_', 'canopy_white', 'fr_store')
MARQUE = ('paint_white', 'paint_yellow')
_F = {}
def genre(n):
    for g, l in (('marque', MARQUE), ('tissu', TISSU), ('bois', BOIS), ('metal', METAL)):
        if n.startswith(l): return g
def relief(g): return '/tmp/phcache/peint_%s_normal.jpg' % ('metal' if g == 'marque' else g)
def colorer(rgb, g, path):
    if not _F: _F.update(np.load('/tmp/phcache/finitions.npz'))
    k = 'metal' if g == 'marque' else g; c = np.array(rgb, np.float32); l = _F[k + '_l'][..., None]; e = np.clip(_F[k + '_e'], 0, 1)[..., None]; y = c.mean()
    if g == 'marque':    # peinture usée par les pneus : l'enrobé réapparaît par plaques
        t = _F['metal_l']; e = np.clip((t - t.mean()) / t.std() * .55 - .55, 0, .75)[..., None]; use = np.array((92, 91, 89), np.float32)
    elif g == 'bois': use = np.array((168, 146, 116), np.float32) if y < 150 else c * .72; e = e * .75
    else: use = c * .55 + np.array((44, 26, 16), np.float32); e = e * .55
    Image.fromarray(np.clip((c * (1 - e) + use * e) * l, 0, 255).astype(np.uint8)).save(path, quality=88)
