# Règles de placement appliquées à tout le décor, en dernier (exécuté par build.py après tidy.py).
# Règles de Melvin (19/12) :
# - aucun objet de sol à l'intérieur d'un bâtiment ;
# - tronc à 3 m au moins d'une façade, et couronne qui ne passe jamais au-dessus d'un toit ;
# - aucune végétation sur une route ou dans l'eau ;
# - en campagne, chaque objet posé exactement sur le maillage du terrain (et non sur la fonction de relief,
#   que le maillage n'approche qu'entre ses sommets).
import math
from collections import Counter as _PCount
from shapely.geometry import Point as _PPt, Polygon as _PPoly
from shapely.ops import unary_union as _PU, nearest_points as _Pnp
from shapely.strtree import STRtree as _PTree
from shapely.prepared import prep as _Pprep

# Rayon de couronne (m, échelle 1) : 75 % de la demi-largeur des bornes du modèle (mesurées dans l'éditeur) ;
# le contrôle utilise 85 % (facteur 1,15) plus 30 cm de marge.
_CROWN = {'tree_oak_small_a': 3.0, 'tree_oak_medium_a': 5.8, 'tree_oak_big_a': 11.1, 'tree_oak_big_b': 7.5,
          'oak_tree_3': 3.2, 'pine_shrub_tall_a': .8, 'pine_shrub_tall_b': .9}
_BUSH = {'beech_bush_medium': 1.8, 'beech_bush_large': 2.4, 'beech_shrub_wide_medium': 1.8, 'beech_bush_small': 1.4,
         'beech_shrub_tall_medium': 1.6, 'pine_bush_regular_a': .7, 'pine_bush_regular_b': .9}
_GROUND_VEG = ('grass_clump', 'tallgrass', 'summer_flowers', 'fern', 'leaves', 'weed', 'plantpot', 'flower')
_WALL_KINDS = ('wall_letter_box_body', 'gdfrsign', 'old_window', 'azka_traffic_light')
def _wall(k): return k in _WALL_KINDS or k.startswith(('windowframe', 'doorframe', 'ivy')) or 'door_frame' in k
def _is_tree(k): return k in _CROWN
def _is_veg(k): return _is_tree(k) or k in _BUSH or k.startswith(_GROUND_VEG)

def _foot(b):
    c, s = math.cos(b['rot']), math.sin(b['rot']); hw, hd = b['w'] / 2, b['d'] / 2
    return _PPoly([(b['x'] + c * u - s * v, b['y'] + s * u + c * v) for u, v in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))])
_pfeet = [_foot(b) for b in val_bld] + [_foot({'x': fx, 'y': fy, 'rot': rot, 'w': 46, 'd': 34}) for _, fx, fy, rot, _ in _farms]
_ptree = _PTree(_pfeet)
_proad = _PU([_roads, _croad_u.buffer(_rw), _rail_l.buffer(4.5)]).buffer(0)
_proad_p = _Pprep(_proad.buffer(.4))
_pwater = _cwater
_pwater_town = _PU([_PPoly(t).buffer(.02) for s_ in plan['surfaces'].values() for t in s_.get('water', []) if len(t) >= 3 and _PPoly(t).area > 1e-6])
_pwater_p = _Pprep(_PU([_pwater, _pwater_town]).buffer(.3))

def _near_foot(x, y, r):
    """Distance à l'emprise la plus proche (0 si dedans) et point le plus proche."""
    p = _PPt(x, y); best = (1e9, None)
    for i in _ptree.query(p.buffer(r + 1)):
        f = _pfeet[i]; d = f.distance(p)
        if d < best[0]: best = (d, _Pnp(f, p)[0])
    return best

def _ground_z(x, y, z_old, x_old, y_old):
    if _lp.contains(_PPt(x, y)): return round(z_old + H(x, y) - H(x_old, y_old), 3)
    return round(Hmesh(x, y), 3)

def _ok_spot(x, y, need):
    if _proad_p.contains(_PPt(x, y)) or _pwater_p.contains(_PPt(x, y)): return False
    return _near_foot(x, y, need)[0] >= need

_pstat = _PCount(); _pkeep = []
for d in dressing:
    k = d['kind']; x, y = d['x'], d['y']
    if _wall(k) or d.get('w', 0): _pkeep.append(d); continue
    # campagne : sur le maillage réel
    if not _lp.contains(_PPt(x, y)):
        z = round(Hmesh(x, y), 3)
        if abs(z - d['z']) > .02: _pstat['recale sur le maillage'] += 1
        d['z'] = z
    dist, q = _near_foot(x, y, 12)
    if dist == 0 and k not in ('nvbistro',):
        _pstat['retire : dans un batiment'] += 1; continue
    if _is_veg(k) and (_proad_p.contains(_PPt(x, y)) or _pwater_p.contains(_PPt(x, y))):
        _pstat['retire : vegetation sur route ou eau'] += 1; continue
    if k in _BUSH and dist < _BUSH[k] * d.get('scale', 1) * .8:
        _pstat['retire : buisson contre une facade'] += 1; continue
    if _is_tree(k):
        R = _CROWN[k] * d.get('scale', 1) * 1.15 + .3; need = max(3.0, R)
        if dist >= need: _pkeep.append(d); continue
        moved = False
        if q is not None and dist > 0:
            ux, uy = (x - q.x) / dist, (y - q.y) / dist; sh = need - dist + .3
            nx, ny = x + ux * sh, y + uy * sh
            if sh <= 4.0 and _ok_spot(nx, ny, need):
                d['z'] = _ground_z(nx, ny, d['z'], x, y); d['x'], d['y'] = round(nx, 3), round(ny, 3)
                _pstat['arbre eloigne de la facade'] += 1; moved = True
        if not moved:
            # essence plus petite (même modèle de chêne, couronne de 3 m) si elle tient sur place
            sc = .8; Rs = _CROWN['tree_oak_small_a'] * sc * 1.15 + .3
            if dist >= max(3.0, Rs) and _ok_spot(x, y, max(3.0, Rs)):
                d['kind'] = 'tree_oak_small_a'; d['scale'] = sc; _pstat['arbre remplace par un plus petit'] += 1; moved = True
        if not moved:
            _pstat['retire : arbre trop pres d une facade'] += 1; continue
    _pkeep.append(d)
dressing[:] = _pkeep
print('PLACEMENT', dict(_pstat), flush=True)
