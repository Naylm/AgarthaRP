"""Grandes matières sans motif visible (à lancer après teintes.py).

Chaque texture couvre K fois plus de surface que l'originale (6 à 12 m) et ne se répète donc plus à vue d'oeil :
- matières irrégulières (gazon, enrobé, pavés, moellons...) : morceaux de la photo CC0 tirés au hasard, raccordés sans couture ;
- matières appareillées (briques, pierre de taille, ardoises, dalles) et enduits : dessinées à l'échelle, chaque élément est unique.
K est écrit dans /tmp/phcache/echelle.json, lu par pack_sbox.py, kitpack.py et apercu_ville.py (coordonnées divisées par K).
Écrit aussi l'atlas des salissures posées sur les murs (patine).
Usage : python matieres.py [nom ...]
"""
import json, sys, os
from pathlib import Path
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
C = '/tmp/phcache'; F = np.float32
_t = (Path(__file__).resolve().parent / 'teintes.py').read_text().replace('__file__', repr(str(Path(__file__).resolve().parent / 'teintes.py')))
exec(_t[_t.index('#   nouveau'):_t.index('# (atténuation')], {**globals()}, G := {**globals()}); V, WALLS = G['V'], G['WALLS']
SEUL = set(sys.argv[1:]); ECH = json.loads(Path(f'{C}/echelle.json').read_text()) if SEUL else {}
def voulu(n): return not SEUL or n in SEUL
def spectre(N, seed): return np.fft.rfft2(np.random.default_rng(seed).normal(size=(N, N)).astype(F))
def bruit(N, r, seed, ry=None):
    """bruit périodique lissé au rayon r (px), étiré verticalement si ry"""
    y = np.fft.fftfreq(N)[:, None]; x = np.fft.rfftfreq(N)[None]
    q = np.fft.irfft2(spectre(N, seed) * np.exp(-2 * np.pi ** 2 * ((r * x) ** 2 + ((ry or r) * y) ** 2)), s=(N, N)).astype(F); return (q - q.mean()) / q.std()
def flou(a, r):
    y = np.fft.fftfreq(a.shape[0])[:, None]; x = np.fft.rfftfreq(a.shape[1])[None]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * np.pi ** 2 * r * r * (x * x + y * y)), s=a.shape).astype(F)
seuil = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))
def grand(a, N):   # petit bruit agrandi (économie de calcul pour les grandes taches)
    return np.asarray(Image.fromarray(np.pad(a, 1, mode='wrap')).resize((N + 2 * N // a.shape[0],) * 2, 3))[N // a.shape[0]:N // a.shape[0] + N, N // a.shape[0]:N // a.shape[0] + N].astype(F)
def tache(N, r, seed): return grand(bruit(512, r * 512 / N, seed), N)
def img(a, n, suf, q=91, N=None):
    a = np.clip(a, 0, 255).astype(np.uint8); i = Image.fromarray(a).convert('RGB')
    if N and i.size[0] != N: i = i.resize((N, N), 4)
    i.save(f'{C}/{n}_{suf}.jpg', quality=q)
def normale(h, force):
    """h en pixels de hauteur"""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * force; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * force; z = 1 / np.sqrt(1 + dx * dx + dy * dy)
    return np.stack([(-dx * z + 1) * 127.5, (dy * z + 1) * 127.5, z * 255], -1)
def creux(h, r): return np.clip(1 - .5 * np.clip((flou(h, r) - h) / (h.std() + 1e-6), 0, 1.6), 0, 1)

# --- photo CC0 recomposée au hasard ---------------------------------------------------------------
def recompose(n, src, K, N, cell, rel=1.0, teinte=None, garde=.4, macro=.07, pas=None, net=9, seed=1, plus=None, contraste=1.0):
    """cell : nombre de cases par côté ; pas : (x, y) décalages multiples d'un élément pour garder l'alignement"""
    if not voulu(n): ECH[n] = K; return
    R = N // K; g = np.random.default_rng(seed); off = g.integers(0, R, (cell, cell, 2))
    if pas: off = np.stack([(g.integers(0, pas[0], (cell, cell)) * R / pas[0]).round(), (g.integers(0, pas[1], (cell, cell)) * R / pas[1]).round()], -1).astype(int)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.int32); s = N / cell
    wx = xx / s + .16 * tache(N, s / 9, seed + 1); wy = yy / s + .16 * tache(N, s / 9, seed + 2)
    ix = np.floor(wx).astype(np.int32); iy = np.floor(wy).astype(np.int32); fx = (wx - ix).astype(F); fy = (wy - iy).astype(F)
    L = {s_: np.asarray(Image.open(f'{C}/{src}_{s_}.jpg').convert('RGB').resize((R, R), 1)).astype(F) for s_ in ('color', 'normal', 'rough', 'ao') if os.path.exists(f'{C}/{src}_{s_}.jpg')}
    P = []; tot = 0
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
        w = ((fx if a else 1 - fx) * (fy if b else 1 - fy)) ** net; o = off[(iy + b) % cell, (ix + a) % cell]; P.append((w, (yy + o[..., 1]) % R, (xx + o[..., 0]) % R)); tot = tot + w
    def mel(t): return sum((w / tot)[..., None] * t[j, i] for w, j, i in P)
    c = L['color']; b_ = np.stack([flou(c[..., k], R / 7) for k in range(3)], -1); c = c / b_ * c.mean((0, 1))      # grandes taches de la photo : ce sont elles qui trahissent la répétition
    if teinte is not None:
        lum = c @ np.array([.299, .587, .114], F); lum /= lum.mean(); c = (lum[..., None] * (1 - garde) + c / c.mean((0, 1)) * garde) * np.array(teinte, F)
    m = c.mean((0, 1)); o = m + (mel(c) - m) * contraste
    v = 1 + macro * (.7 * tache(N, N / 14, seed + 3) + .5 * tache(N, N / 40, seed + 4)); o *= v[..., None]; o *= 1 + macro * .10 * tache(N, N / 11, seed + 5)[..., None] * np.array([1, .15, -.9], F)
    nm = (mel(L['normal']) - np.array([128, 128, 255], F)) * np.array([rel, rel, 1], F) + np.array([128, 128, 255], F); r = mel(L['rough']) * (1 + .5 * macro * tache(N, N / 20, seed + 6))[..., None]; ao = mel(L['ao']) if 'ao' in L else None
    if plus: o, nm, r = plus(o, nm, r, N)
    img(o, n, 'color'); img(nm, n, 'normal'); img(r, n, 'rough', 88, N // 2); ao is not None and img(ao, n, 'ao', 88, N // 2); ECH[n] = K; print(n, K, N, flush=True)

def fissures(N, seed, r, larg, part):
    """lignes fines : passages à zéro d'un bruit, gardées par endroits"""
    a = tache(N, r, seed) + .025 * bruit(N, 7, seed + 1); gx = np.hypot(np.roll(a, -1, 1) - a, np.roll(a, -1, 0) - a) + 1e-5
    return (1 - seuil(abs(a) / gx, larg, larg + 1.6)) * seuil(tache(N, r * 1.6, seed + 2), part, part + .4)
def route(o, nm, r, N):
    f = fissures(N, 71, N / 11, 1.4, .55)
    usure = seuil(tache(N, N / 24, 91), .4, 1.8); o = o * (1 - .55 * f + .13 * usure)[..., None]
    h = seuil(tache(N, N / 90, 95), 2.4, 3.2); o = o * (1 - .22 * h)[..., None]; r = r * (1 - .35 * h)[..., None]; return o, nm, r
def herbe(o, nm, r, N):
    sec = seuil(tache(N, N / 26, 61), .5, 2.0)[..., None]; tre = seuil(tache(N, N / 40, 62), .8, 1.7)[..., None]
    return o * (1 - sec * .7 + sec * .7 * np.array([1.18, 1.05, .92], F)) * (1 - tre * .5 + tre * .5 * np.array([.72, .95, .70], F)), nm, r

def T(n): return V[n][1]
recompose('enrobe', 'asphalt_04', 3, 4096, 7, 1.6, T('enrobe'), .2, .05, seed=3, plus=route)
recompose('rustine', 'asphalt_02', 2, 2048, 5, 1.6, T('rustine'), .2, .06, seed=5)
recompose('pelouse', 'leafy_grass', 4, 4096, 11, 1.5, T('pelouse'), .3, .11, seed=7, plus=herbe)
recompose('prairie', 'sparse_grass', 4, 4096, 11, 1.5, T('prairie'), .3, .12, seed=9, plus=herbe)
recompose('pave_place', 'cobblestone_large_01', 2, 4096, 5, 1.5, T('pave_place'), .45, .06, seed=11, net=16)
recompose('cobblestone_floor_05', 'cobblestone_floor_05_brut', 3, 4096, 7, 1.4, None, 1, .07, seed=13, net=16) if os.path.exists(f'{C}/cobblestone_floor_05_brut_color.jpg') or not [os.system(f'cp {C}/cobblestone_floor_05_{s}.jpg {C}/cobblestone_floor_05_brut_{s}.jpg 2>/dev/null') for s in ('color', 'normal', 'rough', 'ao')] else recompose('cobblestone_floor_05', 'cobblestone_floor_05_brut', 3, 4096, 7, 1.4, None, 1, .07, seed=13, net=16)
recompose('moellon', 'old_stone_wall', 4, 4096, 9, 1.5, T('moellon'), .45, .06, seed=15, net=18, contraste=1.1)
recompose('granit_gris', 'concrete_floor_02', 4, 2048, 9, 1.6, T('granit_gris'), .15, .06, seed=17)

# --- enduits : relief taloché commun, couleur propre à chaque teinte -------------------------------
def enduits():
    N = 4096; h = .50 * bruit(N, 2.2, 101) + .95 * bruit(N, 6, 102) + 1.5 * tache(N, 26, 103) + 2.2 * tache(N, 80, 104)       # grain, talochage, planéité (8 m = 4096 px)
    fi = fissures(N, 111, N / 8, .8, 1.0); ec = np.zeros((1, 1), F) + np.zeros((N, 1), F) + np.zeros((1, N), F)                                      # microfissures
    h2 = h - 5 * fi - 6 * flou(ec, 1.5); img(normale(h2, .42), 'enduit', 'normal', 93); img(255 * creux(h2, 14), 'enduit', 'ao', 90, 2048); img(255 * (.86 + .035 * h / h.std()), 'enduit', 'rough', 88, 2048)
    M = 2048; d = lambda a: np.asarray(Image.fromarray(a).resize((M, M), 4)).astype(F); hs = d(h / h.std()); fi, ec = d(fi), d(ec)
    cou = grand(bruit(512, 1.6, 121, 34), M) * .6 + grand(bruit(512, 4, 122, 60), M) * .6; nua = .7 * tache(M, M / 13, 123) + .6 * tache(M, M / 34, 124); rep = seuil(tache(M, M / 22, 125), 1.55, 1.62); hum = seuil(tache(M, M / 16, 126), .9, 2.2)
    grain = bruit(M, .8, 127)
    for n, k in [('enduit', (212, 209, 202))] + [('enduit_' + w, c) for w, c in WALLS.items() if isinstance(c, tuple)]:
        ECH[n] = 4
        if not voulu(n) and SEUL and 'enduit' not in SEUL: continue
        g = np.random.default_rng(abs(hash(n)) % 9999 if 0 else sum(map(ord, n))); sx, sy = g.integers(0, M, 2); R = lambda a: np.roll(a, (sy, sx), (0, 1))
        v = 1 + .022 * hs + .020 * grain + R(.030 * nua + .010 * cou - .050 * hum + .035 * rep) - .28 * fi - .13 * ec
        t = np.array(k, F) * v[..., None]; t *= 1 + R(.006 * nua)[..., None] * np.array([1, .1, -1.1], F); t *= 1 - R(hum)[..., None] * np.array([.01, .005, .02], F); img(t, n, 'color', 90)
    print('enduits', flush=True)
def beton():
    ECH['beton'] = 4
    if not voulu('beton'): return
    N = 2048; h = .5 * bruit(N, 1.2, 201) + .7 * bruit(N, 5, 202) + 1.6 * tache(N, 60, 203); bul = seuil(bruit(N, 2.6, 204), 2.7, 3.0); banche = np.zeros((N, N), F)
    for i in range(16): banche[:, i * 128:i * 128 + 2] = 1
    h2 = h - 3.5 * bul - 2.2 * banche; img(normale(h2, .40), 'beton', 'normal', 93); img(255 * creux(h2, 8), 'beton', 'ao'); img(255 * (.82 + .04 * h / h.std()), 'beton', 'rough', 88, 1024)
    lam = np.repeat(np.random.default_rng(5).normal(0, .018, 16), 128)[None].astype(F); v = 1 + lam + .02 * h / h.std() + .045 * tache(N, N / 15, 205) + .040 * grand(bruit(512, 2, 206, 40), N) - .25 * bul - .16 * banche
    img(np.array(V['beton'][1], F) * v[..., None], 'beton', 'color'); print('beton', flush=True)

# --- matières appareillées : chaque pierre, brique, ardoise ou dalle est unique ---------------------
def appareil(n, K, N, rangs, par, joint, base, palette, var, relief, bombe, joint_c, seed, irreg=0.0, ardoise=False, demi=True, rug=.85, mousse=0.0, usure=1.0, grain=1.0):
    ECH[n] = K
    if not voulu(n): return
    g = np.random.default_rng(seed); A = np.ones((N, N, 3), F); D = np.full((N, N), 99, F); Z = np.zeros((N, N), F); e = np.round(np.linspace(0, N, rangs + 1)).astype(int); base = np.array(base, F)
    for r in range(rangs):
        y0, y1 = e[r], e[r + 1]; w = g.uniform(1 - irreg, 1 + irreg, par); w = np.round(np.cumsum(w / w.sum() * N)).astype(int); w[-1] = N; x = int(((r % 2) * .5 if demi else g.random()) * N / par + (g.uniform(-.08, .08) * N / par if ardoise else 0)); a = 0; H = y1 - y0; yy = np.arange(H, dtype=F)
        for b in w:
            L = b - a; idx = (x + np.arange(a, b)) % N; xx = np.arange(L, dtype=F); c = base * np.array(palette[g.integers(len(palette))], F) * (1 + g.normal(0, var)); s = np.ix_(range(y0, y1), idx)
            A[s] = c; dx = np.minimum(xx, L - 1 - xx)[None]; dy = np.minimum(yy, H - 1 - yy)[:, None]
            if ardoise: D[s] = np.minimum(dx, (H - 1 - yy)[:, None] + 1); Z[s] = (yy / H)[:, None] * 1.0 + g.normal(0, .10) + (xx / L - .5)[None] * g.normal(0, .25)
            else: D[s] = np.minimum(dx, dy); Z[s] = g.normal(0, .18) + (xx / L - .5)[None] * g.normal(0, .15) + (yy / H - .5)[:, None] * g.normal(0, .15)
            a = b
    D = D + usure * (.9 * bruit(N, 3, seed + 1) + .7 * tache(N, 14, seed + 2)); m = seuil(D, joint * .5, joint * .5 + 1.6)[..., None]; bord = seuil(D, joint * .5, joint * .5 + bombe)
    fin = bruit(N, 1.3, seed + 3); moy = tache(N, 9, seed + 4); h = relief * (bord + .55 * Z) * m[..., 0] + grain * ((.35 * fin + .5 * moy) * m[..., 0] + .25 * fin)
    jc = np.array(joint_c, F) * (1 + .05 * fin)[..., None]; c = A * (1 + .030 * fin + .035 * moy)[..., None] * (.86 + .14 * bord)[..., None]; c = c * m + jc * (1 - m)
    c *= (1 + .045 * tache(N, N / 13, seed + 5) + .035 * tache(N, N / 36, seed + 6))[..., None]; c *= 1 + .006 * tache(N, N / 10, seed + 7)[..., None] * np.array([1, .1, -1], F)
    if mousse: q = (seuil(tache(N, N / 30, seed + 8) + .5 * tache(N, N / 160, seed + 9), 1.7 - mousse, 2.6 - mousse) * (.55 + .45 * (1 - bord)))[..., None]; c = c * (1 - q * .7) + np.array((96, 100, 62), F) * q * .7
    img(c, n, 'color', 92); img(normale(h, .55), n, 'normal', 93); img(255 * creux(h, max(4, joint * 2)), n, 'ao', 90, N // 2); img(255 * (rug + .03 * fin + .06 * (1 - m[..., 0])), n, 'rough', 88, N // 2); print(n, K, N, flush=True)
appareil('tuffeau', 4, 2048, 24, 14, 3, (221, 211, 187), [(1, 1, 1), (1.02, 1.01, .97), (.97, .97, .98), (.95, .94, .90)], .028, 2.0, 7, (196, 186, 162), 305, .28, rug=.88, grain=.45, usure=.7)
B_ = [(1, 1, 1), (1.08, 1.0, .92), (.84, .78, .78), (1.12, 1.12, 1.05), (.92, .86, .84), (.70, .66, .70)]
appareil('brick_wall_02', 4, 4096, 106, 36, 7, (166, 98, 72), B_, .07, 2.6, 6, (176, 168, 150), 311, .03, rug=.88)
A_ = [(1, 1, 1), (1.06, 1.05, 1.03), (.90, .91, .94), (1.0, .97, .93), (.82, .84, .88)]
for n, b, s, mo in (('ardoise', (80, 87, 97), 321, .0), ('ardoise_mousse', (84, 91, 84), 323, .55), ('ardoise_brune', (92, 88, 90), 325, .15)): appareil(n, 4, 2048, 72, 40, 1.3, b, A_, .075, 3.2, 2.5, (34, 36, 40), s, .05, True, rug=.58, mousse=mo, usure=.25, grain=.35)
appareil('trottoir_gris', 4, 4096, 18, 12, 6, T('trottoir_gris'), [(1, 1, 1), (1.03, 1.02, 1.0), (.96, .96, .97), (.92, .91, .89)], .035, 2.6, 5, (92, 90, 84), 331, .0, rug=.86)
def canal(n, N, base, seed, vieux):
    '''tuiles canal : couvrants bombés, recouvrement d'un rang sur l'autre, courants creux dans l'ombre'''
    ECH[n] = 4
    if not voulu(n): return
    g = np.random.default_rng(seed); nc, nr = 44, 26; ton = 1 + g.normal(0, .10 + .05 * vieux, (nr, nc)); chaud = g.normal(0, .045, (nr, nc)); dec = g.uniform(-.10, .10, nc); jeu = g.normal(0, .035, (nr, nc)); gris = g.random((nr, nc)) < .05 + .10 * vieux
    y, x = np.mgrid[0:N, 0:N].astype(F); X = x / N * nc + .03 * tache(N, N / 60, seed + 1); ic = np.floor(X).astype(int) % nc; Y = y / N * nr + dec[ic].astype(F); ir = np.floor(Y).astype(int) % nr; fy = (Y - np.floor(Y)).astype(F)
    fx = (X - np.floor(X) - .5).astype(F) + jeu[ir, ic].astype(F); L = .385 + .045 * fy; t = fx / L; dome = np.sqrt(np.clip(1 - t * t, 0, 1)); couv = seuil(dome, 0, .28); px = N / nc
    h = couv * (dome * .36 * px + fy * .10 * px) + (1 - couv) * (-.05 * px); fin = bruit(N, 1.6, seed + 2); moy = tache(N, 10, seed + 3); h = h + .5 * fin + .6 * moy
    c = np.array(base, F) * ton[ir, ic].astype(F)[..., None]; c = c * (1 + chaud[ir, ic].astype(F)[..., None] * np.array([.4, 0, -1.4], F)); q = gris[ir, ic][..., None] * .45; c = c * (1 - q) + np.array((128, 118, 106), F) * q
    c *= ((.42 + .58 * couv * (.70 + .30 * dome)) * (1 - .42 * seuil(.06 - fy, 0, .05) * couv) * (1 + .035 * fin + .05 * moy + .06 * tache(N, N / 14, seed + 4)))[..., None]
    li = (seuil(tache(N, N / 45, seed + 5) + .6 * tache(N, N / 220, seed + 6), 1.9 - .7 * vieux, 2.7 - .7 * vieux) * .5)[..., None]; c = c * (1 - li) + np.array((150, 148, 116), F) * li
    img(c, n, 'color', 92); img(normale(h, .42 * 2048 / N * 2), n, 'normal', 93); img(255 * creux(h, 12), n, 'ao', 90, N // 2); img(255 * (.86 + .03 * fin), n, 'rough', 88, N // 2); print(n, flush=True)
for n, N_, s_, vi in (('tuile_canal', 4096, 341, .2), ('tuile_vieille', 2048, 343, 1.0), ('tuile_rose', 2048, 345, .4)): canal(n, N_, T(n), s_, vi)
enduits() if voulu('enduit') else [ECH.__setitem__('enduit' + ('_' + w if w else ''), 4) for w in ['', *[w for w, c in WALLS.items() if isinstance(c, tuple)]]]; beton()

# --- salissures : atlas transparent 4 x 4 cases ------------------------------------------------------
def patine():
    """rangées de l'atlas : 0-1 coulures sous appui (8 variantes), 2 bas de mur (4), 3 hauts de mur (2) et reprises d'enduit (2)"""
    S = 512; at = np.zeros((4 * S, 4 * S, 4), F); y = np.linspace(0, 1, S, dtype=F)[:, None]; x = np.linspace(0, 1, S, dtype=F)[None]; bx_ = seuil(x, 0, .08) * seuil(1 - x, 0, .08)
    for k in range(16):
        g = np.random.default_rng(900 + k); n1 = bruit(S, 5, 910 + k, 90); n2 = bruit(S, 1.6, 930 + k, 60); n3 = bruit(S, 14, 950 + k); fin = bruit(S, 1.5, 970 + k)
        if k < 8:
            cote = np.exp(-((x - .07) / .05) ** 2) + np.exp(-((x - .93) / .05) ** 2); long = np.clip(.45 + .22 * n1 + .35 * cote, .1, .98); a = seuil(long - y, 0, .5) * (.30 + .22 * np.clip(n2, -1, 2) + .55 * cote) * bx_ ** .5; col = (62, 58, 50)
        elif k < 12: haut = .42 + .13 * bruit(S, 30, 990 + k)[S // 2][None] + .05 * n3; a = seuil(y - (1 - haut), 0, .55) * (.62 + .16 * n3 + .10 * fin); col = (70, 68, 50) if k % 2 else (66, 60, 50)
        elif k < 14: long = np.clip(.40 + .26 * n1 + .10 * n2, .04, .98); a = seuil(long - y, 0, .45) * (.46 + .16 * n2); col = (56, 56, 52)
        else: r = np.hypot((x - .5) * 2, (y - .5) * 2) + .16 * n3 + .03 * fin; a = (1 - seuil(r, .70, .76)) * (.30 + .06 * fin); col = (232, 226, 212) if k == 14 else (150, 142, 128)
        j, i = divmod(k, 4); at[j * S:j * S + S, i * S:i * S + S, :3] = np.array(col, F) * (1 + .06 * n3 + .05 * fin)[..., None]; at[j * S:j * S + S, i * S:i * S + S, 3] = np.clip(a * (.55 if k < 8 else .38 if k in (12, 13) else .7), 0, .8) * 255
    b = np.clip(at, 0, 255).astype(np.uint8); Image.fromarray(b[..., :3]).save(f'{C}/patine_color.png'); Image.fromarray(b[..., 3]).convert('RGB').save(f'{C}/patine_trans.png'); print('patine', flush=True)
if voulu('patine'): patine()

# --- pierre des encadrements, terre cuite et brique unie : grain fin, piqûres, usure (4 m) ---------------
def grain_fin(n, K, N, base, seed, piq, force, nua=.035):
    ECH[n] = K
    if not voulu(n): return
    fin = bruit(N, 1.1, seed); moy = tache(N, 7, seed + 1); gr = tache(N, 30, seed + 2); p = seuil(bruit(N, 2.4, seed + 3) + .5 * tache(N, 40, seed + 4), 2.0, 2.6) * piq; h = .55 * fin + .8 * moy + 1.3 * gr - 3.2 * p
    v = 1 + .020 * fin + .020 * moy + nua * tache(N, N / 12, seed + 5) + .5 * nua * grand(bruit(512, 3, seed + 6, 30), N) - .20 * p
    img(np.array(base, F) * v[..., None] * (1 + .008 * gr[..., None] * np.array([1, .2, -1], F)), n, 'color'); img(normale(h, force), n, 'normal', 93); img(255 * creux(h, 9), n, 'ao', 90, N // 2); img(255 * (.86 + .03 * fin), n, 'rough', 88, N // 2); print(n, flush=True)
grain_fin('pierre_lisse', 2, 2048, T('pierre_lisse'), 401, 1.0, .40); grain_fin('brique_unie', 2, 1024, T('brique_unie'), 411, .8, .45, .06); grain_fin('terre_cuite', 2, 1024, V['terre_cuite'][1] if 'terre_cuite' in V else (176, 104, 76), 421, .6, .45, .07)

# --- finitions peintes : bois, métal, tissu. Une luminance et un relief par genre, la couleur est appliquée par peint() ---
def finitions():
    N = 1024; veine = bruit(N, 1.6, 501, 70) * .7 + bruit(N, 5, 502, 160) * .5; fin = bruit(N, 1.2, 503); lame = np.zeros((N, N), F)
    ec = seuil(tache(N, 9, 505) + .9 * tache(N, 60, 506) + .35 * veine, 2.75, 2.95); h = 1.1 * veine + .25 * fin - 2.2 * ec
    sale = tache(N, 90, 507); np.savez(f'{C}/finitions.npz', bois_l=1 + .035 * veine + .012 * fin + .045 * sale, bois_e=ec,
        metal_l=1 + .020 * bruit(N, 2, 511) + .045 * tache(N, 70, 512) + .025 * grand(bruit(512, 2, 513, 40), N), metal_e=seuil(tache(N, 7, 515) + 1.0 * tache(N, 80, 516), 3.0, 3.4),
        tissu_l=1 + .05 * bruit(N, 1.0, 521) + .06 * tache(N, 80, 522), tissu_e=np.zeros((N, N), F))
    yy, xx = np.mgrid[0:N, 0:N]; tr = np.sin(xx * np.pi / 2) * .5 + np.sin(yy * np.pi / 2) * .5
    for g, hh, f in (('bois', h, .40), ('metal', .5 * bruit(N, 3, 531) + .9 * tache(N, 24, 532), .22), ('tissu', tr + .4 * bruit(N, 2, 533), .5)): img(normale(hh, f), 'peint_' + g, 'normal', 92)
    print('finitions', flush=True)
finitions() if voulu('finitions') else None

# --- détails des chaussées et trottoirs : atlas transparent 4 x 4, avec relief ------------------------------
def rues():
    """0 regard rond, 1 grille d'avaloir, 2 regard carré, 3 bouche à clé, 4-5 taches d'huile, 6-7 traces de pneus, 8-10 feuilles mortes, 11 caniveau sali, 12 fissure pontée, 13 chewing-gums, 14 mousse, 15 enrobé repris"""
    S = 512; rgb = np.zeros((4 * S, 4 * S, 3), F); al = np.zeros((4 * S, 4 * S), F); ht = np.zeros((4 * S, 4 * S), F); y, x = np.mgrid[0:S, 0:S].astype(F) / S - .5; r = np.hypot(x, y)
    for k in range(16):
        g = np.random.default_rng(700 + k); n1 = bruit(S, 2, 720 + k); n2 = tache(S, 16, 740 + k) if S % 512 == 0 else 0; n3 = tache(S, 60, 760 + k); c = np.array((70, 68, 66), F); h = np.zeros((S, S), F); v = 1 + .06 * n1 + .10 * n2
        if k in (0, 2, 3):
            carre = k == 2; d = np.maximum(abs(x), abs(y)) if carre else r; a = 1 - seuil(d, .470, .478); pav = ((np.floor(x * 16) + np.floor(y * 16)) % 2); m = (d < .395); h = 7 * pav * m * ((abs((x * 16) % 1 - .5) < .36) & (abs((y * 16) % 1 - .5) < .36)) + 5 * (d > .425); fente = (d > .398) & (d < .415); h = h - 10 * fente
            c = np.array((84, 80, 76), F) * (1 + .22 * (h > 4))[..., None] * (1 - .6 * fente)[..., None] * (1 - .10 * np.clip(n3, 0, 2))[..., None] * (1 + np.clip(n2, 0, 2)[..., None] * np.array([.10, .0, -.08], F))
            if k == 3: c = c * .8
        elif k == 1:
            a = ((abs(x) < .48) & (abs(y) < .48)).astype(F); barre = (abs(x) < .43) & (abs(y) < .42) & ((y * 11) % 1 < .55); h = np.where(barre, -14, 4).astype(F); c = np.where(barre[..., None], np.array((14, 14, 14), F), np.array((88, 84, 80), F))
        elif k in (4, 5): a = seuil(.40 + .07 * n3 - r, 0, .22) * (.42 + .12 * n2) * (1 + .5 * (k == 5) * np.sin(r * 40)); c = np.array((24, 23, 24), F)
        elif k in (6, 7): b = sum(np.exp(-((x - q - (.05 * np.sin(y * 3) if k == 7 else 0)) / .055) ** 4) for q in (-.32, .32)); a = b * np.clip(.34 + .16 * bruit(S, 3, 790 + k, 40), 0, .7) * seuil(.5 - abs(y), 0, .28); c = np.array((22, 22, 23), F)
        elif k in (8, 9, 10):
            a = np.zeros((S, S), F); c = np.zeros((S, S, 3), F) + 90
            for _ in range(150 if k == 8 else 80 if k == 9 else 40):
                px, py = g.normal(0, .19, 2) if k != 10 else g.uniform(-.44, .44, 2)
                if abs(px) > .45 or abs(py) > .45: continue
                t = g.uniform(0, 6.3); u = (x - px) * np.cos(t) + (y - py) * np.sin(t); w = -(x - px) * np.sin(t) + (y - py) * np.cos(t); L = g.uniform(.018, .030); f = (abs(w) < L * .55 * np.clip(1 - (u / L) ** 2, 0, 1)); a[f] = 1; q = [(142, 96, 44), (118, 72, 34), (164, 126, 54), (96, 64, 36), (124, 112, 50)][g.integers(5)]
                c[f] = np.array(q) * g.uniform(.8, 1.15); c[f & (abs(w) < .0016)] *= .7; h[f] += 3
        elif k == 11: a = seuil(y + .5, .12, .75) * np.clip(.50 + .20 * n2 + .16 * n3, 0, .9) * seuil(.5 - abs(x), 0, .10); c = np.array((52, 47, 40), F)
        elif k == 12: ax = .10 * np.sin(y * 7 + 1) + .035 * tache(S, 30, 797)[:, S // 2][:, None]; a = seuil(.013 + .006 * tache(S, 24, 798) - abs(x - ax), 0, .008) * seuil(.5 - abs(y), 0, .06) * .7; c = np.array((34, 34, 36), F); h = 2 * a
        elif k == 13: a = np.zeros((S, S), F); c = np.array((58, 56, 54), F); [a.__setitem__(np.hypot(x - g.uniform(-.45, .45), (y - g.uniform(-.45, .45)) * g.uniform(.8, 1.2)) < g.uniform(.006, .013), g.uniform(.35, .65)) for _ in range(34)]
        elif k == 14: a = seuil(n2 + .8 * n3 + 1.2 * seuil(y + .5, .35, 1.0) - .6 + .4 * n1, .5, 1.6) * .62 * seuil(.5 - abs(x), 0, .12); c = np.array((70, 82, 40), F)
        else: a = ((abs(x) < .46 + .004 * n2) & (abs(y) < .46 + .004 * n3)).astype(F) * .72; c = np.array((44, 44, 46), F); h = 2 * a
        j, i = divmod(k, 4); s = np.s_[j * S:j * S + S, i * S:i * S + S]; rgb[s] = np.broadcast_to(c, (S, S, 3)) * v[..., None]; al[s] = np.clip(a, 0, 1); ht[s] = h
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(f'{C}/sol_color.png'); Image.fromarray((al * 255).astype(np.uint8)).convert('RGB').save(f'{C}/sol_trans.png'); Image.fromarray(np.clip(normale(flou(ht, .8), .35), 0, 255).astype(np.uint8)).save(f'{C}/sol_normal.png')
    N = 1024; y, x = np.mgrid[0:N, 0:N].astype(F) / N - .5; f = seuil(.36 + .075 * tache(N, N / 9, 801) + .03 * tache(N, N / 28, 802) - np.hypot(x, y), 0, .035)
    Image.fromarray(np.full((4, 4, 3), (16, 17, 18), np.uint8)).save(f'{C}/flaque_color.png'); Image.fromarray(np.clip(f * 190, 0, 255).astype(np.uint8)).convert('RGB').save(f'{C}/flaque_trans.png')
    # fenêtres allumées la nuit : 4 intérieurs (voilages, lampe, pièce, stores)
    n = 256; W = np.zeros((n, 4 * n, 3), F); y, x = np.mgrid[0:n, 0:n].astype(F) / n
    for k, t in enumerate(((255, 196, 118), (255, 176, 92), (250, 214, 160), (255, 204, 134))):
        l = .55 + .45 * np.exp(-((x - (.5, .3, .7, .5)[k]) ** 2 * 6 + (y - (.25, .55, .2, .4)[k]) ** 2 * 5)); pl = (x < .22) | (x > .78)
        if k != 3: l = np.where(pl, l * (.62 + .14 * np.sin(x * 190)), l)
        else: l = l * (.72 + .28 * ((y * 26) % 1 > .3))
        if k in (1, 2): l = np.where((y > .72) & (abs(x - (.62 if k == 1 else .38)) < .13), l * .35, l)
        W[:, k * n:k * n + n] = np.array(t, F) * l[..., None]
    Image.fromarray(np.clip(W, 0, 255).astype(np.uint8)).save(f'{C}/fenetre_nuit.png'); print('rues', flush=True)
if voulu('rues'): rues()

Path(f'{C}/echelle.json').write_text(json.dumps(ECH)); print('matieres', len(ECH))
