# Phase 3 : berges, quais et eau de l'estuaire (exécuté par build.py après la définition de dress()).
# Côté ville (rive nord, canal, port de l'île, front du bourg) : quai vertical en granite, margelle en
# pierre claire, bittes d'amarrage, anneaux, échelles et cales de mise à l'eau.
# Ailleurs : berge naturelle en pente douce (perré de blocs ou vasière), roselière dans l'eau peu profonde,
# pontons flottants et carrelets (cabanes de pêche sur pilotis typiques de l'estuaire de la Loire).
import math, random
from shapely.geometry import Polygon as _SP, Point as _SPt, LineString as _SL
from shapely.ops import unary_union as _SU
from shapely.prepared import prep as _Sprep

material('quay_granite', (.60, .59, .56), .82, 0, 'concrete')
material('riprap', (.47, .45, .41), .9, 0, 'concrete')
material('mudflat', (.30, .26, .20), .55, 0, 'soil')
material('deck', (.45, .36, .27), .8, 0, 'wood')
material('quai_edge', (.86, .82, .74), .85, 0, 'paving')
WATER_Z = -1.0; BED_Z = -3.15

def _nm(x): return (65+77*math.sin((x/.48+140)/470)+17*math.sin(x/.48/190))*.48
def _sm(x): return (-305+49*math.sin((x/.48-90)/430)+18*math.sin(x/.48/250))*.48
def _icm(x):
    u = x/.48; n = 65+77*math.sin((u+140)/470)+17*math.sin(u/190); s = -305+49*math.sin((u-90)/430)+18*math.sin(u/250)
    return ((n+s)/2+8*math.sin(u/125))*.48

def shore_kind(x, y):
    """quai (maçonné) ou naturel, selon l'endroit."""
    if y > _nm(x)+6: return 'quay'                       # canal et bassin
    if abs(y-_nm(x)) < 8: return 'quay'                  # rive nord : ville
    if abs(y-_sm(x)) < 8: return 'quay' if -360 < x < 60 else 'natural'   # front du bourg entre les ponts
    if y > _icm(x) and 60 < x < 340: return 'quay'       # port de l'île (Maison du Port)
    return 'natural'

_wat = _SU([_SP(t).buffer(.03) for s_ in plan['surfaces'].values() for t in s_.get('water', []) if len(t) >= 3 and _SP(t).area > 1e-6])
_watp = _Sprep(_wat)

# 1) chaîner les segments de berge en polylignes ordonnées
_nxt = {}
for a, b in plan['banks']:
    _nxt[(round(a[0], 3), round(a[1], 3))] = (round(b[0], 3), round(b[1], 3))
_used = set(); chains = []
_starts = set(_nxt) - set(_nxt.values())
for s0 in list(_starts)+list(_nxt):
    if s0 in _used or s0 not in _nxt: continue
    c = [s0]; _used.add(s0); p = s0
    while p in _nxt and _nxt[p] not in _used:
        p = _nxt[p]; c.append(p); _used.add(p)
    if p in _nxt and _nxt[p] == s0: c.append(s0)
    if len(c) >= 2: chains.append(c)

def _water_dir(p, q):
    """normale unitaire (vers l'eau) du segment p-q"""
    dx, dy = q[0]-p[0], q[1]-p[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy/L, dx/L
    mx, my = (p[0]+q[0])/2, (p[1]+q[1])/2
    if _watp.contains(_SPt(mx+nx*1.5, my+ny*1.5)): return nx, ny
    return -nx, -ny

def _reach(x, y, nx, ny, lim=14):
    """largeur d'eau disponible devant la berge (pour ne pas croiser la rive opposée)"""
    d = 1.0
    while d < lim and _watp.contains(_SPt(x+nx*d, y+ny*d)): d += .5
    return d

def quad(b, p, mat, uv_scale=3, both=False):
    i = len(b.v); b.v.extend(p)
    uv = [(q[0]/uv_scale + q[2]/uv_scale*.0, q[1]/uv_scale) for q in p]
    b.face([i, i+1, i+2, i+3], mat, uv, uv_scale)
    if both: b.face([i+3, i+2, i+1, i], mat, uv[::-1], uv_scale)

srng = random.Random(4417)
stats = {'quay_m': 0.0, 'natural_m': 0.0, 'bollards': 0, 'rings': 0, 'ladders': 0, 'reeds': 0}
quay_runs = []   # (p, q, normal) segments maçonnés pour les échelles/cales
for c in chains:
    # normales par sommet (moyenne des segments voisins) : pas de fente entre deux segments
    segn = [_water_dir(c[i], c[i+1]) for i in range(len(c)-1)]
    vn = []
    for i in range(len(c)):
        a = segn[max(0, i-1)]; b = segn[min(len(segn)-1, i)]
        nx, ny = a[0]+b[0], a[1]+b[1]; L = math.hypot(nx, ny) or 1; vn.append((nx/L, ny/L))
    kinds = [shore_kind((c[i][0]+c[i+1][0])/2, (c[i][1]+c[i+1][1])/2) for i in range(len(c)-1)]
    for i in range(len(c)-1):
        p, q = c[i], c[i+1]; k = kinds[i]; mx, my = (p[0]+q[0])/2, (p[1]+q[1])/2; s = tile(mx, my)
        zp, zq = H(*p)-.045, H(*q)-.045; L = math.dist(p, q)
        if L < .05: continue
        if k == 'quay':
            stats['quay_m'] += L
            polygon_strip(visual[s], p, q, zp, zq, BED_Z, 'quay_granite'); polygon_strip(collision[s], p, q, zp, zq, BED_Z, 'concrete')
            # margelle : bande de pierre claire de 60 cm, légèrement en saillie au-dessus de l'eau
            nx, ny = segn[i]; ang = math.atan2(q[1]-p[1], q[0]-p[0])
            box(mx-nx*.22, my-ny*.22, (zp+zq)/2-.02, L+.02, .62, .16, 'quai_edge', ang, True)
            quay_runs.append((p, q, segn[i]))
            # extrémité de quai : mur en retour vers la berge naturelle voisine
            for j, end in ((i-1, p), (i+1, q)):
                if 0 <= j < len(kinds) and kinds[j] == 'natural':
                    nx2, ny2 = vn[c.index(end) if end in c else i]
                    reach = min(9, _reach(end[0], end[1], nx2, ny2)*.45)
                    e2 = (end[0]+nx2*reach, end[1]+ny2*reach); ze = H(*end)-.045
                    polygon_strip(visual[s], end, e2, ze, ze, BED_Z, 'quay_granite'); polygon_strip(collision[s], end, e2, ze, ze, BED_Z, 'concrete')
        else:
            stats['natural_m'] += L
            # berge naturelle : pente douce 1/3 jusque sous l'eau, puis talus jusqu'au lit
            (pnx, pny), (qnx, qny) = vn[i], vn[i+1]
            rp = min(12, _reach(p[0], p[1], pnx, pny)*.45); rq = min(12, _reach(q[0], q[1], qnx, qny)*.45)
            f1 = .38
            p1 = (p[0]+pnx*rp*f1, p[1]+pny*rp*f1); q1 = (q[0]+qnx*rq*f1, q[1]+qny*rq*f1)
            p2 = (p[0]+pnx*rp, p[1]+pny*rp); q2 = (q[0]+qnx*rq, q[1]+qny*rq)
            z1 = WATER_Z-.32
            # matériau : perré (blocs) ou vasière, par tronçons de 25 à 60 m
            band = math.sin(mx/37.0)+.6*math.sin(my/23.0+mx/91.0)
            m1 = 'riprap' if band > .15 else 'mudflat'
            for bb in (visual[s], collision[s]):
                quad(bb, [(p[0], p[1], zp), (q[0], q[1], zq), (q1[0], q1[1], z1), (p1[0], p1[1], z1)], m1 if bb is visual[s] else 'concrete', 3, True)
                quad(bb, [(p1[0], p1[1], z1), (q1[0], q1[1], z1), (q2[0], q2[1], BED_Z), (p2[0], p2[1], BED_Z)], 'mudflat' if bb is visual[s] else 'concrete', 4, True)
            # roselière : touffes dans l'eau peu profonde, surtout sur la vasière
            if m1 == 'mudflat' or srng.random() < .25:
                n = int(L/1.6)
                for _ in range(n):
                    if srng.random() < .45: continue
                    t = srng.random(); f = srng.uniform(.45, .95)
                    bx_ = p[0]+(q[0]-p[0])*t; by_ = p[1]+(q[1]-p[1])*t
                    nx_ = pnx+(qnx-pnx)*t; ny_ = pny+(qny-pny)*t; r_ = rp+(rq-rp)*t
                    rx, ry = bx_+nx_*r_*f1*f, by_+ny_*r_*f1*f
                    zr = (zp+(zq-zp)*t)+(z1-(zp+(zq-zp)*t))*min(1, f/1.0)
                    dressing.append({'kind': srng.choice(['reed_a', 'reed_b', 'reed_c']), 'x': round(rx, 3), 'y': round(ry, 3), 'z': round(zr, 3),
                                     'yaw': round(srng.uniform(0, 360), 1), 'scale': round(srng.uniform(.9, 1.35), 3), 'solid': False, 'h': 0, 'arm': False, 'long': False, 'w': 0, 'dp': 0})
                    stats['reeds'] += 1

# 2) équipement des quais : bittes tous les 18 m, anneaux tous les 9 m, échelles tous les 55 m
acc_b = acc_r = acc_l = 0.0
for p, q, (nx, ny) in quay_runs:
    L = math.dist(p, q); ang = math.atan2(q[1]-p[1], q[0]-p[0]); t = 0.0
    while t < L:
        step = min(L-t, 1.0); t += step; acc_b += step; acc_r += step; acc_l += step
        x = p[0]+(q[0]-p[0])*t/L; y = p[1]+(q[1]-p[1])*t/L; z = H(x, y)-.045+.06
        if acc_b >= 18:
            acc_b = 0; prop('bitte_amarrage', x-nx*.55, y-ny*.55, z, ang, 1, 'Quai'); stats['bollards'] += 1
        elif acc_r >= 9:
            acc_r = 0; s = tile(x, y); rb = Batch()
            rb.cylinder(0, 0, .0, .14, .03, 'metal_rail', 14); rb.cylinder(0, 0, .012, .10, .03, 'quai_edge', 14)
            visual[s].add(rb, x-nx*.3, y-ny*.3, z-.01, ang); stats['rings'] += 1
        if acc_l >= 55:
            acc_l = 0; s = tile(x, y); zt = H(x, y)-.045
            # échelle scellée dans le mur : deux montants et barreaux jusque sous l'eau (sortie des nageurs)
            for side in (-.24, .24):
                box(x+nx*.12+math.cos(ang)*side, y+ny*.12+math.sin(ang)*side, (zt+BED_Z+.6)/2+.45, .05, .05, zt-BED_Z+.3, 'metal_rail', ang, True)
            zz = zt-.25
            while zz > BED_Z+.7:
                box(x+nx*.12, y+ny*.12, zz, .5, .04, .04, 'metal_rail', ang, True); zz -= .3
            stats['ladders'] += 1

# 3) cales de mise à l'eau : rampe le long du quai, de la margelle jusqu'à 60 cm sous l'eau
def slipway(px, py, length=18, width=4.2):
    best = min(quay_runs, key=lambda r: math.dist(((r[0][0]+r[1][0])/2, (r[0][1]+r[1][1])/2), (px, py)))
    (p, q, (nx, ny)) = best; dx, dy = q[0]-p[0], q[1]-p[1]; L = math.hypot(dx, dy); ux, uy = dx/L, dy/L
    x0, y0 = (p[0]+q[0])/2, (p[1]+q[1])/2; zt = H(x0, y0)-.045; zb = WATER_Z-.6; s = tile(x0, y0)
    o1 = (x0+nx*.05, y0+ny*.05); o2 = (x0+nx*(width+.05), y0+ny*(width+.05))
    e1 = (o1[0]+ux*length, o1[1]+uy*length); e2 = (o2[0]+ux*length, o2[1]+uy*length)
    if not (_watp.contains(_SPt(*o2)) and _watp.contains(_SPt(*e2))): return False
    for bb, m in ((visual[s], 'promenade_stone'), (collision[s], 'concrete')):
        quad(bb, [(o1[0], o1[1], zt), (o2[0], o2[1], zt), (e2[0], e2[1], zb), (e1[0], e1[1], zb)], m, 2)
    polygon_strip(visual[s], o2, e2, zt, zb, BED_Z, 'quay_granite'); polygon_strip(collision[s], o2, e2, zt, zb, BED_Z, 'concrete')
    polygon_strip(visual[s], o1, o2, zt, zt, BED_Z, 'quay_granite'); polygon_strip(collision[s], o1, o2, zt, zt, BED_Z, 'concrete')
    return True

def pontoon(px, py, length=24, width=3.0):
    best = min(quay_runs, key=lambda r: math.dist(((r[0][0]+r[1][0])/2, (r[0][1]+r[1][1])/2), (px, py)))
    (p, q, (nx, ny)) = best; dx, dy = q[0]-p[0], q[1]-p[1]; L = math.hypot(dx, dy); ux, uy = dx/L, dy/L
    x0, y0 = (p[0]+q[0])/2, (p[1]+q[1])/2; zt = H(x0, y0)-.045; ang = math.degrees(math.atan2(uy, ux))
    off = 7.5; cx, cy = x0+nx*(off+width/2), y0+ny*(off+width/2)
    if not _watp.contains(_SPt(cx+ux*length/2, cy+uy*length/2)) or not _watp.contains(_SPt(cx-ux*length/2, cy-uy*length/2)): return False
    zd = WATER_Z+.35
    box(cx, cy, zd-.25, length, width, .5, 'grey', math.radians(ang), True)          # flotteurs
    box(cx, cy, zd+.04, length, width, .08, 'deck', math.radians(ang), True)          # platelage
    for k in range(-int(length/2)+2, int(length/2)-1, 6):
        prop('bitte_amarrage', cx+ux*k+nx*(width/2-.3), cy+uy*k+ny*(width/2-.3), zd+.08, math.radians(ang), .6, 'Ponton')
    # pieux de guidage
    for k in (-length/2+1, length/2-1):
        for sd in (-1, 1):
            box(cx+ux*k+nx*sd*(width/2+.35), cy+uy*k+ny*sd*(width/2+.35), (BED_Z+zt+2)/2, .4, .4, zt+2-BED_Z, 'metal_dark', 0, True)
    # passerelle inclinée du quai au ponton, avec garde-corps
    g0 = (x0+nx*.1, y0+ny*.1); g1 = (x0+nx*off, y0+ny*off); s = tile(x0, y0); gw = 1.3
    for bb, m in ((visual[s], 'deck'), (collision[s], 'concrete')):
        quad(bb, [(g0[0]-ux*gw/2, g0[1]-uy*gw/2, zt+.05), (g0[0]+ux*gw/2, g0[1]+uy*gw/2, zt+.05),
                  (g1[0]+ux*gw/2, g1[1]+uy*gw/2, zd+.1), (g1[0]-ux*gw/2, g1[1]-uy*gw/2, zd+.1)], m, 2, True)
    for sd in (-1, 1):
        a_ = (g0[0]+ux*sd*gw/2, g0[1]+uy*sd*gw/2); b_ = (g1[0]+ux*sd*gw/2, g1[1]+uy*sd*gw/2)
        mx_, my_ = (a_[0]+b_[0])/2, (a_[1]+b_[1])/2
        Lr = math.dist(a_, b_)
        box(mx_, my_, (zt+zd)/2+1.0, .05, Lr, .05, 'metal_rail', math.radians(ang), False)
    return True

def carrelet(px, py):
    """cabane de pêche sur pilotis, reliée à la berge par une passerelle, avec son grand filet carré"""
    # point de berge naturelle le plus proche et direction vers l'eau
    best = None
    for c in chains:
        for i in range(len(c)-1):
            m = ((c[i][0]+c[i+1][0])/2, (c[i][1]+c[i+1][1])/2)
            if shore_kind(*m) != 'natural': continue
            d = math.dist(m, (px, py))
            if best is None or d < best[0]: best = (d, m, _water_dir(c[i], c[i+1]))
    if best is None or best[0] > 40: return False
    _, (bx_, by_), (nx, ny) = best
    reach = _reach(bx_, by_, nx, ny, 30)
    if reach < 16: return False
    dist = 11.0; cx, cy = bx_+nx*dist, by_+ny*dist; ang = math.atan2(ny, nx); zf = 1.3
    # pilotis
    for u in (-1.4, 1.4):
        for v in (-1.4, 1.4):
            x_ = cx+math.cos(ang)*u-math.sin(ang)*v; y_ = cy+math.sin(ang)*u+math.cos(ang)*v
            box(x_, y_, (BED_Z+zf)/2, .22, .22, zf-BED_Z, 'deck', ang, True)
    box(cx, cy, zf, 3.6, 3.6, .14, 'deck', ang, True)
    # cabane : murs en planches, toit en tuiles (rive sud), porte côté passerelle
    hb = Batch(); hb.box(0, 0, 1.05, 2.6, 2.4, 2.1, 'deck'); hb.wedge_roof(0, 0, 2.1, 3.0, 2.8, .7, 'terracotta')
    hb.box(-1.31, 0, .95, .04, .8, 1.8, 'wood'); hb.box(1.31, .3, 1.3, .04, .7, .55, 'glass_tint')
    visual[tile(cx, cy)].add(hb, cx, cy, zf+.07, ang); collision[tile(cx, cy)].add(hb, cx, cy, zf+.07, ang)
    # passerelle sur pieux vers la berge
    z0 = H(bx_, by_)-.045
    steps = int((dist-1.8)/1.6)
    for k in range(steps+1):
        d_ = 1.0+k*1.6; x_ = bx_+nx*d_; y_ = by_+ny*d_; zk = z0+(zf-z0)*(d_/(dist-1.8))
        box(x_, y_, zk, 1.65, .9, .08, 'deck', ang, True)
        if k % 2 == 0:
            for sd in (-.5, .5):
                box(x_-ny*sd, y_+nx*sd, (BED_Z+zk)/2, .14, .14, zk-BED_Z, 'deck', 0, True)
    # carrelet : deux bras croisés au bout d'un balancier, filet carré tendu au-dessus de l'eau
    fx, fy = cx+nx*5.0, cy+ny*5.0; zn = WATER_Z+.6
    box((cx+fx)/2, (cy+fy)/2, zf+1.6, 6.0, .14, .14, 'deck', ang, False)
    for a2 in (ang+math.pi/4, ang-math.pi/4):
        box(fx, fy, zn, 7.6, .07, .07, 'deck', a2, False)
    for u, v in ((3.7, 0), (-3.7, 0), (0, 3.7), (0, -3.7)):
        x_ = fx+math.cos(ang)*u-math.sin(ang)*v; y_ = fy+math.sin(ang)*u+math.cos(ang)*v
        box(x_, y_, zn+.6, .03, .03, 1.2, 'metal_rail', 0, False)
    for a2 in (0, math.pi/2):
        for o in (-2.6, 0, 2.6):
            box(fx+math.cos(ang+a2+math.pi/2)*o, fy+math.sin(ang+a2+math.pi/2)*o, zn+.05, 5.2, .02, .02, 'metal_rail', ang+a2, False)
    return True

n_slip = sum(slipway(x, y) for x, y in [(-150, 162), (-20, -150), (210, -40)])
n_pont = sum(pontoon(x, y) for x, y in [(170, -50), (-230, 140)])
n_carr = 0
for x in (-440, -400, 90, 160, 250, 330, 400):
    if carrelet(x, _sm(x)): n_carr += 1
# navettes et barques au mouillage, seulement en pleine eau
n_boat = 0
for x, y, a in [(-200, None, .1), (130, None, -.05), (330, None, .08)]:
    yy = (_nm(x)+_icm(x))/2
    if _wat.buffer(-9).contains(_SPt(x, yy)):
        prop('navette_fluviale_decor', x, yy, WATER_Z+.09, a, .6, 'Fleuve'); n_boat += 1
print('SHORES', {k: round(v) for k, v in stats.items()}, 'cales', n_slip, 'pontons', n_pont, 'carrelets', n_carr, 'bateaux', n_boat, flush=True)
