"""v62 : abords des grands immeubles modernes (exécuté par ville2026.py, après recoins.py).

Chaque résidence a son jardin : haies le long de la rue et des pignons, arbres d'ombrage, bancs, arceaux à vélos, conteneurs enterrés, jeux ou tables.
Tout passe par les mêmes contrôles que le reste du mobilier : rien sur une voie, devant une porte ni contre un mur.
"""
_ab = Counter(); _ar = random.Random(620); _HAIES = ('beech_shrub_wide_medium', 'beech_bush_medium', 'pine_bush_regular_a'); _atr = [_VPt(d['x'], d['y']) for d in dressing if _is_tree(d['kind'])]
def _planter(kind, x, y, r, dbat, esc):
    """Plante posée sur l'herbe, à r mètres de tout objet et à dbat mètres de toute façade."""
    p = _VPt(x, y); g = p.buffer(r); z = sol(x, y)
    if z is None or not _VERT.contains(g) or g.intersects(V_WALK) or g.intersects(V_BAD) or g.intersects(V_DOOR) or p.distance(V_BLD) < dbat: return False
    if any(g.intersects(o) for o in _near_own(g)) or len(_ot.query(g, predicate='intersects')) or len(_jt.query(g, predicate='intersects')): return False
    arbre = kind.startswith(('tree', 'oak'))
    if arbre and any(p.distance(q) < 7 for q in _atr): return False
    dressing.append({'kind': kind, 'x': round(x, 3), 'y': round(y, 3), 'z': round(z, 3), 'yaw': round(_ar.uniform(0, 360), 1), 'scale': round(esc * _ar.uniform(.9, 1.1), 3), 'solid': arbre, 'h': 0, 'arm': False, 'long': False, 'w': 0, 'dp': 0})
    _grid2.setdefault((int(x // 10), int(y // 10)), []).append(p.buffer(.5)); _ab['arbre' if arbre else 'haie'] += 1
    if arbre: _atr.append(p)
    return True
for i, rec in enumerate(plan['buildings']):
    if i < plan['manifest']['landmark_count'] or rec['road'] != 'Boulevard Nord' or '_rang' in rec: continue
    b = val_bld[i]; c, s_ = math.cos(b['rot']), math.sin(b['rot']); w, d = b['w'], b['d']; T = lambda u, v: (b['x'] + c * u - s_ * v, b['y'] + s_ * u + c * v); grand = rec['floors'] >= 4; h = _HAIES[i % 3]
    for s in (-1, 1):                                        # haies : pignons, puis fond de parcelle
        for k in range(int(d / 1.3)): _planter(h, *T(s * (w / 2 + 4.6), -d / 2 + k * 1.3), .55, 1.6, .62)
    for k in range(int((w + 9) / 1.3)):
        _planter(h, *T(-w / 2 - 4.5 + k * 1.3, d / 2 + 13.5), .55, 1.6, .62)
        if abs(-w / 2 - 4.5 + k * 1.3) > 2.6: _planter(h, *T(-w / 2 - 4.5 + k * 1.3, -d / 2 - 2.4), .55, 1.6, .5)
    if not grand: continue
    items = [('banc_lattes', -w * .22, d / 2 + 5.5, math.pi), ('banc_lattes', w * .22, d / 2 + 5.5, math.pi), ('corbeille_sac', -w * .22 + 1.8, d / 2 + 5.5, 0), ('arceaux_velo', w / 2 + 2.6, d * .1, math.pi / 2), ('arceaux_velo', -w / 2 - 2.6, -d * .1, math.pi / 2)]
    items += [('petanque', 0, d / 2 + 8, 0), ('table_pique_nique', w * .4, d / 2 + 9, .2)] if i % 4 == 1 else [('table_pique_nique', -3, d / 2 + 9, .3), ('table_pique_nique', 3.5, d / 2 + 9.5, -.4)] if i % 4 != 3 else [('potager', -4, d / 2 + 8.5, 0), ('potager', 0, d / 2 + 8.5, 0), ('potager', 4, d / 2 + 8.5, 0), ('cabanon', 8.5, d / 2 + 8.5, 0)]
    if i % 2 == 0: items = [('aire_jeux', 0, d / 2 + 9.0, 0)] + items
    for m, u, v, r in items:
        for du in (0, 1.2, -1.2, 2.4, -2.4) + ((4, -4, 6, -6, 8, -8) if m == 'aire_jeux' else ()):
            x, y = T(u + du, v)
            if len(_jt.query(_fp_own(m, x, y, b['rot'] + r).buffer(.2), predicate='intersects')): continue      # mur de jardin voisin
            if pose(m, x, y, b['rot'] + r, on='green', gap=.3, passage=False): _ab[m] += 1; break
        else: _ab['non posé ' + m] += 1
    for u, v, k in ((-w / 2 - 6.8, d / 2 + 4, 'tree_oak_small_a'), (w / 2 + 6.8, d / 2 + 4, 'tree_oak_medium_a'), (0, d / 2 + 16.5, 'oak_tree_3'), (-w * .4, d / 2 + 11, 'tree_oak_small_a'), (w * .42, d / 2 + 11.5, 'tree_oak_small_a')): _planter(k, *T(u, v), .9, 5.4 if 'medium' in k else 4.2, .85)
print('ABORDS', dict(_ab), flush=True)
