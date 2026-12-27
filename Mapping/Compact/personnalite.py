"""v60 : une personnalité par bâtiment, pour que deux maisons ne se ressemblent (presque) jamais. Exécuté par build.py.

1. chaque bâtiment ordinaire tire 28 personnalités possibles (mur, menuiseries, fenêtres, rythme, porte, corniche, angles, toit, lucarnes, détails) ;
2. il garde celle qui ressemble le moins à ses voisins à moins de 60 m, et jamais une combinaison déjà prise ailleurs ;
3. controle_ville.py relit generated/personnalites.json et compte les ressemblances qui restent.
Les choix suivent le lieu : tuffeau et enduits clairs au centre, façades colorées et moellon au bourg, brique dans les faubourgs, ardoise au nord, tuile au sud.
"""
exec((lambda t: t[t.index('WALLS={'):t.index('MACONNERIE=')])((ROOT / 'sbox/kit/kitpack.py').read_text()))
for _n in WALLS:
    if 'mur_' + _n not in bpy.data.materials: material('mur_' + _n, (.8, .78, .72), .85, 0)
for _n, _c in (('slate_b', (.33, .37, .33)), ('slate_c', (.36, .34, .35)), ('terracotta_b', (.52, .33, .24)), ('terracotta_c', (.70, .44, .33))): material(_n, _c, .85, 0)
#            (centre, largeur, bas, haut) de l'ouverture réelle, module de 3 m
FS_TROUS = {'cin_n': (1.16, .62, 2.46), 'cin_h': (1.04, .88, 2.32), 'bri_n': (1.12, .62, 2.46), 'bri_h': (1.04, .88, 2.32), 'nu_n': (1.12, .62, 2.46), 'nu_h': (1.0, .88, 2.32), 'lis_n': (1.20, .62, 2.46), 'lis_h': (1.08, .88, 2.32),
            'nob_n': (1.20, .62, 2.46), 'nob_h': (1.08, .88, 2.32), 'pdb_n': (.96, .62, 2.46), 'pdb_h': (.96, .88, 2.32), 'pde_n': (.96, .62, 2.46), 'pde_h': (.96, .88, 2.32), 'pdc_n': (.96, .62, 2.46), 'pdc_h': (.96, .88, 2.32),
            'tri_n': (1.96, .52, 2.48), 'tri_h': (1.96, .88, 2.32), 'jar_n': (1.16, .62, 2.46), 'jar_h': (1.04, .88, 2.32), 'bal_n': (1.20, .06, 2.50), 'gal_n': (1.20, .06, 2.50), 'ori_n': (1.50, .30, 2.55), 'orp_n': (1.50, .30, 2.55), 'ocu_h': (.88, 1.16, 2.04)}
VIF = ('miel', 'abricot', 'saumon', 'vert_eau', 'bleu_pale', 'jaune', 'vieux_rose', 'rose', 'terra', 'sage', 'ochre', 'bluegrey')
MURS = {'centre': dict(sandstone=6, cream=3, white=3, lin=3, stucco=3, sable=2.5, perle=2, mastic=1.5, grey=1.5, miel=1, ochre=1.2, rose=1, bleu_pale=.6, vert_eau=.5, brick=.7, brique_rose=.5, saumon=.5, abricot=.7, jaune=.6, sage=.6, vieux_rose=.6, moellon=1, terra=.5, bluegrey=.7, ardoise_claire=.4),
        'bourg': dict(white=3, cream=2.5, moellon=3.5, stucco=2, lin=1.5, ochre=1.5, miel=1.5, abricot=1.5, sable=1.5, saumon=1.4, rose=1.2, jaune=1.4, vert_eau=1.3, bleu_pale=1.5, vieux_rose=1.2, terra=1, sage=1, bluegrey=.8, perle=.8, brique_rose=.5),
        'faubourg': dict(brick=3, brique_rose=2.5, cream=2, white=2, lin=1.5, grey=1.5, ochre=1.3, sable=1.5, mastic=1.2, moellon=1.5, perle=1.2, bluegrey=1, terra=1, rose=1, sage=1, saumon=.8, stucco=1.5, miel=1, ardoise_claire=1)}
FENETRES = {'centre': dict(cin=3, nob=3, lis=2, cl=2, bri=1.3, cs=1.2, cd=1, of=.7, tri=.6, nu=.5), 'bourg': dict(nu=4, lis=3, cs=2, bri=2, cl=1.5, cin=1.3, of=1, tri=.4), 'faubourg': dict(bri=3, lis=2.5, tri=2, cl=1.5, cin=1.3, cd=1, nu=1, cs=1)}
VOLETS = dict(dark=1.5, white=2, green=2, wood=2, blue=2, marine=1.6, bordeaux=1.5, olive=1.4, lavande=1.2, sapin=1.5, taupe=1.6, turquoise=1.2, rouge=1.2, ocre=1, anthracite=1.2)
RYTHMES = {1: ('plein',), 2: ('plein', 'plein', 'gauche', 'droite', 'quinconce')}
def _tir(r, t): return r.choices(list(t), list(t.values()))[0]
def _zone(rec): return 'bourg' if rec['district'] == 'Vieux-Bourg' else 'centre' if rec['district'] in ('Centre-ville', 'Île d’Agartha') else 'faubourg'
def _tag(rec):
    """Ce que la maison est, avant tout tirage."""
    use = rec['use']; w, d, n = rec['w'], rec['d'], rec['floors']
    return {'zone': _zone(rec), 'house': use == 'house', 'boutique': use not in ('house', 'housing', 'office'), 'venelle': bool(rec.get('venelle')), 'type': rec.get('type'), 'n': n, 'count': max(1, round(w / 3)),
            'sud': rec['district'] == 'Vieux-Bourg' or rec['center'][1] < (_nm_(rec['center'][0]) + _sm_(rec['center'][0])) / 2}
def _libre(rec, side):
    """Pignon dégagé sur 2,4 m."""
    p = transform(*rec['center'], rec['angle'], side * (rec['w'] / 2 + 1.3), 0); q = _SAF.translate(_SAF.rotate(_shp_.box(-1.1, -rec['d'] / 2 + .4, 1.1, rec['d'] / 2 - .4), math.degrees(rec['angle']), origin=(0, 0)), *p)
    return not len(_BTREE.query(q, predicate='intersects'))
def _tirage(rec, T, r):
    z, n, k = T['zone'], T['n'], T['count']; P = {}
    pdb = T['venelle'] and z == 'centre' and n >= 3 and r.random() < .16
    P['wv'] = r.choice(('cream', 'white', 'lin', 'ochre', 'rose', 'sable')) if pdb else _tir(r, MURS[z]); P['fv'] = _tir(r, VOLETS)
    P['fen'] = r.choice(('pdb', 'pde', 'pdc')) if pdb else _tir(r, FENETRES[z])
    if P['fen'] == 'nob' and T['type'] == 'bourg' and T['venelle']: P['fen'] = 'lis'
    if T['type'] == 'bourgeoise' and r.random() < .6: P['fen'] = r.choice(('nob', 'cin', 'bri'))
    if k == 1: P['ryt'] = 'plein'
    elif k == 2: P['ryt'] = r.choice(('plein', 'plein', 'plein', 'gauche', 'droite', 'quinconce'))
    else: P['ryt'] = r.choice(('plein', 'plein', 'milieu', 'bords', 'gauche', 'droite', 'quinconce', 'alterne'))
    P['haut'] = r.choice(('petit', 'petit', 'meme', 'oculus') if n >= 3 else ('meme', 'meme', 'petit'))
    P['noble'] = 'rien' if pdb or n < 3 else r.choice(('rien', 'rien', 'rien', 'nob', 'bal', 'gal', 'bal') + (() if T['venelle'] else ('ori', 'orp')) if z != 'bourg' else ('rien', 'rien', 'rien', 'rien', 'gal', 'bal'))
    P['fleurs'] = r.random() < (.35 if z == 'bourg' else .2) and not pdb
    P['porte'] = r.choice(('fp_rustique', 'fp_rustique', 'fp_classique', 'fp_vitree', 'door_centered_small_01', 'door_centered_small_02') if z == 'bourg' and T['type'] != 'bourgeoise' else ('fp_cochere', 'fp_classique', 'fp_classique', 'fp_vitree', 'door_centered_large_01', 'door_centered_small_01', 'door_centered_small_02'))
    if P['porte'] == 'fp_cochere' and rec['w'] / k < 2.8: P['porte'] = 'fp_classique'
    P['corn'] = 'kc_c_chevrons' if pdb else r.choice(('kc_c_genoise', 'kc_c_genoise', 'kc_c_simple', 'kc_c_chevrons', 'kc_c_brique') if T['sud'] else ('kc_crown', 'kc_c_simple', 'kc_c_consoles', 'kc_c_brique', 'kc_c_chevrons', 'kc_crown'))
    P['angle'] = 'kc_a_bois' if pdb else r.choice((None, None, None, 'kc_pier', 'kc_a_brique', 'kc_a_pilastre') if P['wv'] not in ('brick', 'brique_rose') else (None, None, 'kc_pier', 'kc_a_pilastre'))
    P['bandeau'] = 'rien' if pdb else r.choice(('un', 'un', 'tous', 'rien') if n > 2 else ('un', 'rien'))
    P['pied'] = r.choice(('stone', 'mur', 'mur', 'moellon')); P['socle'] = r.choice((None, 'stone', 'stone', 'beton_clair', 'mur_moellon'))
    # toit
    L = ['deux'] * 6 + ['pignon'] * (3 if rec['w'] <= 8.2 else 0)
    if not T['sud'] and n >= 3: L += ['brisis'] * 3
    if rec['_libres'] == (True, True): L += ['croupe'] * 5
    if T['type'] in ('longere',): L = ['deux', 'croupe']
    P['toit'] = r.choice(L); P['pente'] = round(r.uniform(.44, .58) if T['sud'] else r.uniform(.70, 1.02), 3)
    P['tuile'] = r.choice(('terracotta', 'terracotta', 'terracotta_b', 'terracotta_c') if T['sud'] else ('slate', 'slate', 'slate_b', 'slate_c'))
    P['luc'] = r.choice(('velux', 'velux', None, None, None) if T['sud'] or P['toit'] == 'pignon' else ('fronton', 'capucine', 'rampante', 'cintree', 'oeil', 'velux', None)); P['nluc'] = r.choice((1, 2, 3))
    if P['toit'] == 'brisis' and P['luc'] in (None, 'velux', 'rampante'): P['luc'] = r.choice(('fronton', 'cintree', 'oeil', 'capucine'))
    P['chem'] = r.choice(('souche', 'souche', 'brick', 'mur_moellon')); P['nchem'] = r.choice((1, 1, 2)); P['cote'] = r.choice((-1, 1)); P['solaire'] = r.random() < .06; P['girouette'] = r.random() < .08; P['antenne'] = r.random() < .3
    P['detail'] = r.choice((None, None, None, 'marquise', 'tirants', 'tirants', 'cadran', 'date', 'lanterne')); P['etage'] = round(r.choice((2.96, 2.96, 3.02, 3.08, 3.15)), 2); P['rdc'] = round(r.choice((0, .08, .16, .25, .34)), 2)
    return P
_TON = {k: (v if isinstance(v, tuple) else {'brick': (160, 105, 85), 'sandstone': (221, 211, 187), 'moellon': (176, 162, 138)}[k]) for k, v in WALLS.items()}
def _ecart(a, b): return math.dist(_TON[a], _TON[b])
def _ressemble(A, B, na, nb):
    """0 : rien en commun ; 10 : jumelles."""
    e = _ecart(A['wv'], B['wv']); s = 3.0 if A['wv'] == B['wv'] else max(0, 1.8 - e / 22)
    s += 2.4 * (A['fen'] == B['fen']) + 1.3 * (A['fv'] == B['fv']) + .7 * (A['ryt'] == B['ryt']) + .5 * (A['porte'] == B['porte']) + .4 * (A['corn'] == B['corn']) + .3 * (A['angle'] == B['angle']) + .4 * (na == nb)
    return s + 1.0 * (A['toit'] == B['toit']) + .5 * (A['luc'] == B['luc']) + .3 * (A['tuile'] == B['tuile']) + .3 * (A['noble'] == B['noble'])
def signature(P, n): return '|'.join(str(P[k]) for k in ('wv', 'fv', 'fen', 'ryt', 'haut', 'noble', 'porte', 'corn', 'angle', 'bandeau', 'toit', 'tuile', 'luc')) + f'|{n}'
PERSO = {}
def _ordinaires():
    m = plan['manifest']['landmark_count']
    for i, rec in enumerate(plan['buildings']):
        if i >= m and rec['use'] not in ('industrial', 'garage', 'showroom', 'fire', 'port', 'supermarket', 'station', 'mechanic', 'fuel', 'church', 'theatre', 'courtyard'): yield i, rec
def distribuer():
    O = list(_ordinaires()); C = {i: r['center'] for i, r in O}; pris = set(); bilan = []
    vois = {i: sorted((math.dist(C[i], C[j]), j) for j in C if j != i and abs(C[i][0] - C[j][0]) < 60 and abs(C[i][1] - C[j][1]) < 60) for i in C}
    for i, rec in O:                                                # hauteurs : pas de rangée toute au même niveau
        r = random.Random(i * 31 + 5); n = rec['floors']; near = [plan['buildings'][j]['floors'] for q, j in vois[i][:2] if q < 16]
        if '_rang' in rec: continue                                  # rangées : hauteurs déjà réglées par rangees.py
        if near and all(q == n for q in near) and not (rec['district'] in ('Faubourgs', 'Quartier de la Gare') and n >= 3 and not rec.get('venelle')) and rec.get('type') not in ('pavillon', 'longere', 'eco') and r.random() < .45:
            top = 3 if rec['district'] == 'Vieux-Bourg' else 5; rec['floors'] = n + 1 if n < top and (n <= 2 or r.random() < .5) else max(2, n - 1) if n > 1 else 2
        if rec['floors'] * 3 > 1.75 * rec['w'] and _libre(rec, -1) and _libre(rec, 1): rec['floors'] = max(2, int(1.75 * rec['w'] / 3))      # pas de tour étroite isolée
    for i, rec in O:
        rec['_libres'] = (_libre(rec, -1), _libre(rec, 1)); T = _tag(rec); r = random.Random(i * 104729 + 11); best = None
        V = [(max(.25, 1.15 - q / 60), j) for q, j in vois[i] if q < 60 and j in PERSO]
        for _ in range(28):
            P = _tirage(rec, T, r); g = signature(P, T['n'])
            if g in pris: continue
            s = [p * _ressemble(P, PERSO[j], T['n'], plan['buildings'][j]['floors']) for p, j in V]; q = (max(s) if s else 0) + .25 * (sum(s) / len(s) if s else 0)
            if best is None or q < best[0]: best = (q, P, g)
        PERSO[i] = best[1]; pris.add(best[2]); best[1]['T'] = T
    print('PERSONNALITES', len(PERSO), 'pires voisines', [round(x, 1) for x in sorted((max([_ressemble(PERSO[i], PERSO[j], 0, 1) for q, j in vois[i] if q < 25] or [0]) for i in PERSO), reverse=True)[:6]], flush=True)
distribuer()


# ---------------------------------------------------------------- façade
def _module(f, i, petit, P):
    if f in ('cl', 'cs', 'cd', 'of'):
        lv = 3 if petit else 2; b_ = {'cl': 'window_centered_large_0', 'cs': 'window_centered_small_0', 'cd': 'window_centered_double_0', 'of': 'window_offset_small_0'}[f]
        return b_ + str(KIT_LEVEL['window_offset_small_0%d'][i % 2][lv - 1] if f == 'of' else lv)
    return f'fs_{f}_' + ('h' if petit else 'n')
def plan_perso(P, w, n, fh):
    """Même contrat que kit_plan : une grille de modules par étage et par travée."""
    k = max(1, round(w / 3)); mw = w / k; g = {}; plein = '_p' if P['fen'].startswith('pd') else None
    for lv in range(1, n):
        der = lv == n - 1; petit = der and P['haut'] == 'petit' or P['fen'] == 'pd'
        for i in range(k):
            j = min(i, k - 1 - i); q = P['ryt']
            vide = {'plein': False, 'milieu': k >= 3 and i == k // 2 and lv > 0 and k % 2 == 1, 'bords': k >= 3 and j == 0, 'gauche': i == 0, 'droite': i == k - 1, 'quinconce': (i + lv) % 2 == 1, 'alterne': i % 2 == 1}[q]
            if k == 2 and q == 'quinconce': vide = (i + lv) % 2 == 1 and lv % 2 == 0
            m = None if vide else _module(P['fen'], i, petit, P)
            if vide and plein: m = f"fs_{P['fen']}_p"
            if m and der and P['haut'] == 'oculus' and i == k // 2 and not plein: m = 'fs_ocu_h'
            if m and not plein and P['fleurs'] and lv <= 2 and (i + lv) % 2 == 0 and P['fen'] in ('lis', 'cl', 'nu', 'cs'): m = 'fs_jar_h' if petit else 'fs_jar_n'
            g[lv, i] = m
    c = k // 2; N = P['noble']
    if N in ('bal', 'gal'): g[1, c] = f'fs_{N}_n'
    elif N in ('ori', 'orp'):
        for lv in range(1, max(2, n - 1)): g[lv, c] = f'fs_{N}_n'
    elif N == 'nob':
        for i in range(k):
            if g[1, i]: g[1, i] = 'fs_nob_n'
    if not any(g[1, i] for i in range(k)): g[1, c] = _module(P['fen'], c, False, P)
    sol = {'pdb': 'fs_nu_n', 'pde': 'fs_nu_n', 'pdc': 'fs_nu_n'}.get(P['fen']) or _module(P['fen'], 0, False, P)
    return {'kind': 'perso', 'tint': (1, 1, 1), 'wv': P['wv'], 'fv': P['fv'], 'door': P['porte'], 'count': k, 'mw': mw, 'sx': mw / 3, 'sz': fh / 3, 'grid': g, 'P': P, 'sol': sol}
def trous_perso(kp, w, face, level, z0):
    out = []; petit = {'1': 0}
    for i in range(kp['count']):
        m = kp['grid'][level, i]
        if not m or m.endswith('_p'): continue
        if m.startswith('fs_'): wd, a, h = FS_TROUS[m[3:]]; c = 1.5 * kp['sx']; wd *= kp['sx']
        else:
            sub = dict(kp, grid={(level, j): (m if j == i else None) for j in range(kp['count'])}); (u, wd), = kit_holes(sub, w, face, level); a, h = (.88, 2.32) if m[-1] in ('3', '5', '6') else (.64, 2.46)
            out.append((u, wd, z0 + a * kp['sz'], z0 + h * kp['sz'])); continue
        out.append(((-w / 2 + i * kp['mw'] + c) if face == -1 else (w / 2 - i * kp['mw'] - c), wd, z0 + a * kp['sz'], z0 + h * kp['sz']))
    return out
KF = {'cin': 'kf_cin', 'bri': 'kf_bri', 'nu': 'kf_nu', 'lis': 'kf_lis', 'nob': 'kf_nob'}
def signer_fenetres(P, k0):
    """Les fenêtres isolées (rez-de-chaussée, pignons, maisons basses) prennent le style et la couleur de la maison."""
    f = KF.get(P['fen'], 'kf_fenetre')
    for q in range(k0, len(cat_windows)):
        t = cat_windows[q]
        if len(t) == 6: cat_windows[q] = (*t, 'kf_fenetre' if f in ('kf_nu', 'kf_lis') and t[4] > 1.7 else 'kf_fenetre_volets' if f == 'kf_fenetre' and t[4] < 1.5 and P['fen'] in ('cl', 'cs') else f, P['fv'], P['wv'])


# ---------------------------------------------------------------- toits
def _q(b, pts, mat, vers, e=2.0):
    """Face orientée vers l'extérieur donné, texture à l'échelle."""
    import numpy as np
    p = [np.array(t, float) for t in pts]; nn = np.cross(p[1] - p[0], p[2] - p[0])
    if nn @ np.array(vers, float) < 0: p = p[::-1]; nn = -nn
    ux = p[1] - p[0] if abs((p[1] - p[0])[2]) < 1e-6 else np.cross((0, 0, 1), nn); ux = ux / (np.linalg.norm(ux) or 1); nn = nn / np.linalg.norm(nn); vy = np.cross(nn, ux)
    if vy[2] < 0: ux, vy = -ux, -vy
    a = len(b.v); b.v.extend([tuple(map(float, t)) for t in p]); b.face(list(range(a, a + len(p))), mat, [(float((t - p[0]) @ ux) / e, float((t - p[0]) @ vy) / e) for t in p])
def lucarne_perso(b, u, v, z, f, mat, kind, mur, w=1.15, h=1.45, dp=1.9):
    y = v + f * .02
    if kind == 'fronton': lucarne(b, u, v, z, f, mat); return
    if kind == 'oeil':
        r = .52; zc = z + .85; N = 14; A = [2 * math.pi * i / N for i in range(N)]; O = [(u + math.cos(t) * (r + .17), y, zc + math.sin(t) * (r + .17)) for t in A]; I = [(u + math.cos(t) * r, y, zc + math.sin(t) * r) for t in A]
        for i in range(N):
            j = (i + 1) % N; _q(b, [O[i], O[j], I[j], I[i]], 'stone', (0, f, 0)); q = [O[i], O[j], (O[j][0], v - f * dp, O[j][2]), (O[i][0], v - f * dp, O[i][2])]; m = (A[i] + A[j]) / 2 if j else (A[i] + 2 * math.pi) / 2
            _q(b, q, 'metal_skin', (math.cos(m), 0, math.sin(m)), 1)
        _q(b, [(x, y - f * .04, q) for x, _, q in I], 'win_dark', (0, f, 0)); b.box(u, y, zc, .05, .05, 2 * r, 'paint_white'); b.box(u, y, zc, 2 * r, .05, .05, 'paint_white'); return
    b.box(u, v - f * dp / 2, z + h / 2, w, dp, h, mur)
    for s_ in (-1, 1): b.box(u + s_ * (w / 2 - .09), y, z + h / 2, .18, .10, h, 'stone'); b.box(u + s_ * .03 * 0 + s_ * (w / 2 - .21), y + f * .035, z + h / 2, .05, .05, h - .32, 'paint_white')
    b.box(u, y, z + h - .08, w + .10, .14, .18, 'stone'); b.box(u, y, z + .08, w + .12, .16, .12, 'stone'); b.box(u, y, z + h / 2, w - .34, .05, h - .32, 'win_dark'); b.box(u, y + f * .035, z + h / 2, .05, .05, h - .32, 'paint_white')
    for k in (.36, .62): b.box(u, y + f * .035, z + h * k + .05, w - .34, .045, .035, 'paint_white')
    x0, x1 = u - w / 2 - .13, u + w / 2 + .13; y0, y1 = v + f * .18, v - f * dp; t = z + h
    if kind == 'capucine':
        R = (u, y0 - f * .62, t + .58); B = (u, y1, t + .58)
        _q(b, [(x0, y0, t), (x1, y0, t), R], mat, (0, f, .5)); _q(b, [(x0, y0, t), R, B, (x0, y1, t)], mat, (-1, 0, 1)); _q(b, [(x1, y0, t), R, B, (x1, y1, t)], mat, (1, 0, 1)); _q(b, [(x0, y0, t), (x1, y0, t), (x1, y1, t), (x0, y1, t)], 'stone', (0, 0, -1))
    elif kind == 'rampante':
        k = t + .55; _q(b, [(x0, y0, t + .02), (x1, y0, t + .02), (x1, y1, k), (x0, y1, k)], mat, (0, f * .3, 1))
        for x, s_ in ((x0 + .13, -1), (x1 - .13, 1)): _q(b, [(x, y0 - f * .18, t), (x, y1, t), (x, y1, k)], mur, (s_, 0, 0))
        _q(b, [(x0, y0, t), (x1, y0, t), (x1, y1, k - .05), (x0, y1, k - .05)], 'stone', (0, 0, -1))
    else:                                               # cintrée : couverture en zinc
        N = 8; R = [(u - (x1 - x0) / 2 * math.cos(math.pi * i / N), t + .42 * math.sin(math.pi * i / N)) for i in range(N + 1)]
        for (a, p), (c, q) in zip(R, R[1:]): _q(b, [(a, y0, p), (c, y0, q), (c, y1, q), (a, y1, p)], 'metal_skin', ((a + c) / 2 - u, 0, .4), 1)
        _q(b, [(a, y0 - f * .03, p) for a, p in R], 'stone', (0, f, 0))
def _surtoit(b, u0, u1, v0, v1, h, mat, cadre='metal_dark'):
    """Rectangle posé dans le plan du toit (h : hauteur du toit à une profondeur donnée)."""
    n = (0, h(v0) - h(v1), v1 - v0) if v1 > v0 else (0, h(v0) - h(v1), v0 - v1)
    for m, k, e in ((cadre, .05, 0), (mat, .075, .07)): _q(b, [(u0 + e, v0 + math.copysign(e, v1 - v0), h(v0 + math.copysign(e, v1 - v0)) + k), (u1 - e, v0 + math.copysign(e, v1 - v0), h(v0 + math.copysign(e, v1 - v0)) + k), (u1 - e, v1 - math.copysign(e, v1 - v0), h(v1 - math.copysign(e, v1 - v0)) + k), (u0 + e, v1 - math.copysign(e, v1 - v0), h(v1 - math.copysign(e, v1 - v0)) + k)], m, (0, 0, 1))
def toit_perso(b, bx, rec, P, w, d, z, base, rot):
    mat, mur, p, k = P['tuile'], 'mur_' + P['wv'], P['pente'], P['toit']; x, y = rec['center']; lib = rec['_libres']; mc = P['chem']; s0 = P['cote']
    def ch(u, v, zz, h, l):
        n0 = len(b.v); _SOUCHES.append((id(b), u, v, zz + h / 2 + .35)); b.box(u, v, zz, .50, l, h, mc); b.box(u, v, zz + h / 2 + .05, .62, l + .12, .10, 'stone'); m = max(2, int(l / .36))
        for i in range(m): b.cylinder(u, v - l / 2 + (i + .5) * l / m, zz + h / 2 + .27, .105, .34, 'terracotta', 8, .085)
    if k == 'pignon':
        r = min(4.4, w / 2 * (p * 1.12 if P['T']['sud'] else max(.85, p))); f0, f1 = -d / 2 - .28, d / 2 + .28
        for s in (-1, 1): _q(b, [(s * (w / 2 + (.25 if lib[(s + 1) // 2] else 0)), f0, z - (.25 * r / (w / 2) if lib[(s + 1) // 2] else 0)), (s * (w / 2 + (.25 if lib[(s + 1) // 2] else 0)), f1, z - (.25 * r / (w / 2) if lib[(s + 1) // 2] else 0)), (0, f1, z + r), (0, f0, z + r)], mat, (s * r, 0, w / 2))
        for f, yy in ((-1, -d / 2), (1, d / 2)): _q(b, [(-w / 2, yy, z), (w / 2, yy, z), (0, yy, z + r)], mur, (0, f, 0))
        for s in (-1, 1):                               # rives : planche peinte ou pierre sous le débord
            _q(b, [(s * w / 2, f0, z - .16), (s * w / 2, f0, z), (0, f0, z + r), (0, f0, z + r - .22)], 'stone' if P['corn'] != 'kc_c_chevrons' else 'wood', (0, -1, 0)); _q(b, [(s * w / 2, f0, z - .02), (0, f0, z + r - .04), (0, -d / 2, z + r - .04), (s * w / 2, -d / 2, z - .02)], 'stone', (0, 0, -1))
        b.box(0, 0, z + r + .02, .26, d + .56, .10, 'metal_skin' if not P['T']['sud'] else mat)
        if r > 2.3:
            zz = z + min(1.05, r * .34); bx(0, -d / 2 - .02, zz, .72, .02, .95, 'win_dark'); wx, wy = transform(x, y, rot, 0, -d / 2 - .14); cat_windows.append((wx, wy, base + zz - .55, math.degrees(rot), .86, 1.1))
        for i in range(P['nchem']): ch((s0 if i == 0 else -s0) * (w / 2 - .32), d * (.18 if i == 0 else -.05), z + (r + .5) / 2, r + .9, 1.1 if i == 0 else .75)
        top = z + r
        if P['luc'] == 'velux':
            for s in (-1, 1): _q(b, [(s * w * .30, q, z + r * .40 + .06) for q in (-d * .1 - .4, -d * .1 + .4)] + [(s * w * .16, q, z + r * .68 + .06) for q in (-d * .1 + .4, -d * .1 - .4)], 'win_dark', (s, 0, 1))
    else:
        e = d / 2 + .32
        if k == 'croupe':
            r = min(5.0, (min(w, d) / 2 + .3) * p); hb = Batch(); hip(hb, w + .6, d + .6, z, r, mat); b.add(hb); top = z + r; pe = r / (min(w, d) / 2 + .3); H_ = lambda v: z + pe * (d / 2 + .3 - abs(v)); prof = None; larg = max(0, w - 4.4)
            for i in range(P['nchem']): ch((s0 if i == 0 else -s0) * max(.9, (w - d) / 2 * .8), .1, top + .15, 1.7, 1.0)
        else:
            bris = k == 'brisis'; rf = min(5.4, e * p); prof = [(-e, z), (-e + 1.15, z + 2.35), (0, z + 2.35 + max(.8, (e - 1.15) * .38)), (e - 1.15, z + 2.35), (e, z)] if bris else [(-e, z), (0, z + rf), (e, z)]
            xl, xr = -w / 2 - (.22 if lib[0] else 0), w / 2 + (.22 if lib[1] else 0)
            for (y0, z0), (y1, z1) in zip(prof, prof[1:]): _q(b, [(xl, y0, z0), (xr, y0, z0), (xr, y1, z1), (xl, y1, z1)], mat, (0, z0 - z1, y1 - y0))
            for s in (-1, 1): _q(b, [(s * w / 2, q, zz) for q, zz in prof], mur, (s, 0, 0))
            for s, l in ((-1, lib[0]), (1, lib[1])):
                if l:                                   # débord et planche de rive
                    for (y0, z0), (y1, z1) in zip(prof, prof[1:]): _q(b, [(s * (w / 2 + .22), y0, z0), (s * (w / 2 + .22), y1, z1), (s * (w / 2 + .22), y1, z1 - .20), (s * (w / 2 + .22), y0, z0 - .20)], 'wood' if P['corn'] == 'kc_c_chevrons' else 'stone', (s, 0, 0)); _q(b, [(s * (w / 2 + .22), y0, z0 - .03), (s * (w / 2 + .22), y1, z1 - .03), (s * w / 2, y1, z1 - .03), (s * w / 2, y0, z0 - .03)], 'stone', (0, 0, -1))
            top = max(q for _, q in prof); b.box((xl + xr) / 2, 0, top + .02, xr - xl, .26, .10, 'metal_skin' if not P['T']['sud'] else mat); pe = rf / e; H_ = lambda v: z + pe * (e - abs(v)); larg = w
            for i in range(P['nchem']): ch((s0 if i == 0 else -s0) * (w / 2 - .30), -d * .12 if i == 0 else d * .16, top + (.15 if i == 0 else -.1), 1.7, 1.3 if i == 0 else .85)
            if bris: H_ = None
        L = P['luc']; nb = min(P['nluc'], int(larg / 2.1)) if L else 0
        for i in range(nb):
            u = -larg / 2 + (i + .5) * larg / nb
            for f in (-1, 1):
                if f == 1 and (i + P['cote']) % 2: continue
                if L == 'velux':
                    if H_ and not (P['solaire'] and f == 1): _surtoit(b, u - .4, u + .4, f * (d / 2 - 1.3), f * (d / 2 - 2.3), H_, 'win_dark')
                elif H_ is None: lucarne_perso(b, u, f * (e - .55), z + .35, f, mat, L, mur)
                elif pe > .62: lucarne_perso(b, u, f * (e - 1.0), H_(e - 1.0) - .35, f, mat, L, mur, dp=1.9 if pe > .8 else 2.4)
        if P['solaire'] and H_ and d > 8 and larg > 4: 
            for i in range(int((larg - 2) / 1.08)): _surtoit(b, -larg / 2 + 1 + i * 1.08, -larg / 2 + 2.05 + i * 1.08, d / 2 - .9, d / 2 - 2.5, H_, 'panneau_solaire', 'metal_skin')
    if P['antenne']: rateau(b, s0 * (w / 2 - .30) if k != 'croupe' else 0, -d * .12 if k == 'deux' or k == 'brisis' else 0, top + (.9 if k in ('deux', 'brisis') else 0))
    if P['girouette']: b.cylinder(0, 0, top + .7, .018, 1.4, 'metal_dark', 6); b.box(0, 0, top + 1.15, .5, .02, .02, 'metal_dark'); b.box(0, 0, top + 1.15, .02, .5, .02, 'metal_dark'); b.box(.10, 0, top + 1.45, .55, .015, .16, 'metal_dark')
    return top


# ---------------------------------------------------------------- détails de façade
kv_n = [0]
def details_perso(b, bx, rec, P, kp, w, d, n, gh, fh, ht, base, rot, accessible, doorw, shopfront, stair):
    f = -d / 2; x, y = rec['center']; r = random.Random(int(abs(x * 97 + y * 13)) + 3); k = kp['count'] if kp else 2; mw = w / k; D = P['detail']
    ud = 0 if accessible or not kp else -w / 2 + (k // 2 + .5) * mw; porte = accessible or (kp and not shopfront)
    if P['socle'] and kp and not accessible and not shopfront and not kp.get('mod'):
        for i in range(k):
            if i != k // 2: bx(-w / 2 + (i + .5) * mw, f - .02, .24, mw, .05, .48, P['socle'])
    if D == 'marquise' and porte and not shopfront and gh > 2.9 and (accessible or P['porte'] in ('fp_rustique', 'fp_vitree')):
        zz = min(gh - .12, 2.78); a = 1.0
        for s in (-1, 1): bx(ud + s * a, f - .42, zz, .035, .84, .035, 'metal_dark'); bx(ud + s * a, f - .05, zz - .22, .03, .06, .42, 'metal_dark')
        bx(ud, f - .84, zz, 2 * a, .035, .06, 'metal_dark'); _q(b, [(ud - a, f - .02, zz + .16), (ud + a, f - .02, zz + .16), (ud + a, f - .84, zz + .03), (ud - a, f - .84, zz + .03)], 'glass_tint', (0, 0, 1)); _q(b, [(ud - a, f - .02, zz + .15), (ud + a, f - .02, zz + .15), (ud + a, f - .84, zz + .02), (ud - a, f - .84, zz + .02)], 'glass_tint', (0, 0, -1))
    if D == 'tirants' and n >= 2 and not (P['fen'].startswith('pd')):
        for lv in range(1, n):
            for i in range(k + 1):
                u = max(-w / 2 + .42, min(w / 2 - .42, -w / 2 + i * mw))
                if (i + lv) % 2: continue
                z = gh + (lv - 1) * fh + (.62 if lv > 1 else .55); bx(u, f - .05, z, .05, .04, .62, 'metal_dark'); bx(u, f - .055, z, .30, .04, .05, 'metal_dark')
    vides = [(lv, i) for lv in range(1, n) for i in range(k) if kp and not kp.get('mod') and kp['grid'].get((lv, i)) is None]
    if D in ('cadran', 'date') and vides:
        lv, i = vides[0]; u = -w / 2 + (i + .5) * mw; z = gh + (lv - 1) * fh + 1.6
        if D == 'cadran':
            bx(u, f - .03, z, 1.05, .06, 1.05, 'stone'); bx(u, f - .065, z, .90, .012, .90, 'mur_white')
            for q in range(7): t = math.radians(200 + q * 23.3); a_ = [(u + math.cos(t) * .10, f - .073, z + .22 + math.sin(t) * .10), (u + math.cos(t) * .42 - math.sin(t) * .008, f - .073, z + .22 + math.sin(t) * .42 + math.cos(t) * .008), (u + math.cos(t) * .42 + math.sin(t) * .008, f - .073, z + .22 + math.sin(t) * .42 - math.cos(t) * .008)]; _q(b, a_, 'metal_dark', (0, -1, 0))
            bx(u, f - .16, z + .16, .015, .20, .015, 'metal_dark')
        else: bx(u, f - .03, z, .80, .06, .50, 'stone'); bx(u, f - .055, z, .66, .03, .36, 'mur_sandstone'); bx(u, f - .04, z + .30, .92, .10, .08, 'stone')
    if D == 'lanterne' and porte and not shopfront:
        u = ud + (1.15 if ud + 1.35 < w / 2 else -1.15); bx(u, f - .16, 2.62, .03, .32, .03, 'metal_dark'); bx(u, f - .30, 2.42, .20, .20, .30, 'glass_light'); bx(u, f - .30, 2.59, .26, .26, .04, 'metal_dark'); bx(u, f - .30, 2.25, .22, .22, .04, 'metal_dark')
    if P['T']['boutique'] and n >= 2 and r.random() < .6 and not kp.get('mod'):   # enseigne en potence, sans texte
        s = P['cote']; u = s * (w / 2 - .22); z = gh + .62; m = r.choice(('dev_vert', 'dev_bleu', 'dev_bordeaux', 'dev_noir', 'dev_creme', 'dev_bois')); bx(u, f - .50, z + .42, .035, 1.0, .035, 'metal_dark'); bx(u, f - .04, z + .15, .035, .05, .60, 'metal_dark')
        if r.random() < .5: bx(u, f - .58, z, .05, .62, .62, m); bx(u, f - .58, z, .06, .46, .06, 'enseigne_claire'); bx(u, f - .58, z + .14, .06, .30, .05, 'enseigne_claire')
        else:
            for sg in (-1, 1): _q(b, [(u + sg * .03, f - .58 + math.cos(t) * .33, z + math.sin(t) * .33) for t in [2 * math.pi * q / 14 for q in range(14)]], m, (sg, 0, 0)); _q(b, [(u + sg * .034, f - .58 + math.cos(t) * .22, z + math.sin(t) * .22) for t in [2 * math.pi * q / 14 for q in range(14)]], 'enseigne_claire', (sg, 0, 0))
        for q in (-.2, .2): bx(u, f - .58 + q, z + .36, .012, .012, .12, 'metal_dark')
    # plantes grimpantes : seulement sur un pignon dégagé, au milieu, entre les fenêtres
    lib = rec['_libres']
    for s in (-1, 1):
        if kv_n[0] < 60 and lib[(s + 1) // 2] and d >= 9 and not rec.get('_lm') and r.random() < .30 and not (kp and kp.get('mod')) and ht > 5.6:
            m, l = r.choice((('kv_lierre', 3.0), ('kv_vigne', 2.9), ('kv_glycine', 3.0), ('kv_rosier', 2.7))); wx, wy = transform(x, y, rot, s * (w / 2 + .06), s * -l / 2); gx, gy = transform(x, y, rot, s * (w / 2 + .3), 0)
            kit_items.append({'m': m, 'x': round(wx, 3), 'y': round(wy, 3), 'z': round(H(gx, gy) - .02, 3), 'yaw': round(math.degrees(rot) + 90 * s, 2), 'sx': 1.0, 'sz': 1.0, 'tint': (1, 1, 1), 'wv': 'cream', 'fv': 'white'}); kv_n[0] += 1
