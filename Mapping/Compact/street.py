"""Signalisation française et mobilier urbain d'Estuaire.

Exécuté par build.py (exec) après les bâtiments : utilise ses globales (plan, Batch, visual,
collision, tile, H, materials, material, bpy, OUT, math, random).
Tout est original : panneaux dessinés ici selon la forme réglementaire française, affiches fictives.
"""
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Polygon as SP, Point as SPt, LineString as SL
from shapely.ops import unary_union as SU

srng = random.Random(4242)
FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
MATDIR = OUT / 'materials'


def font(size, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def tex_material(name, img, rough=.45, metal=0.0):
    import unicodedata as _ud; name=''.join(ch for ch in _ud.normalize('NFKD', name) if ch.isascii() and (ch.isalnum() or ch=='_'))
    """Save a PIL image as <name>_color.png (+ flat normal/rough) and create a textured material."""
    if name in materials:
        return name
    img.convert('RGB').save(MATDIR / f'{name}_color.png')
    Image.new('RGB', (8, 8), (128, 128, 255)).save(MATDIR / f'{name}_normal.png')
    Image.new('RGB', (8, 8), (int(rough * 255),) * 3).save(MATDIR / f'{name}_rough.png')
    a = bpy.data.materials.new(name)
    a.use_nodes = True
    p = a.node_tree.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    t = a.node_tree.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(str(MATDIR / f'{name}_color.png'), check_existing=False)
    t.image.name = f'{name}_color.png'
    a.node_tree.links.new(t.outputs['Color'], p.inputs['Base Color'])
    materials[name] = a
    return name


# ---------------------------------------------------------------- sign faces (512 px)
S = 512
RED, BLUE, WHITE, BLACK, YEL = (200, 16, 30), (0, 72, 160), (250, 250, 248), (20, 20, 22), (255, 204, 0)


def centered(d, text, f, cx, cy, fill):
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    d.text((cx - (r - l) / 2 - l, cy - (b - t) / 2 - t), text, font=f, fill=fill)


def octagon(cx, cy, r):
    return [(cx + r * math.cos(math.radians(22.5 + 45 * k)), cy + r * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]


def img_stop():
    im = Image.new('RGB', (S, S), WHITE); d = ImageDraw.Draw(im)
    d.polygon(octagon(S / 2, S / 2, S / 2), fill=WHITE); d.polygon(octagon(S / 2, S / 2, S / 2 - 18), fill=RED)
    centered(d, 'STOP', font(150), S / 2, S / 2, WHITE); return im


def img_cede():
    im = Image.new('RGB', (S, S), WHITE); d = ImageDraw.Draw(im)
    d.polygon([(0, 40), (S, 40), (S / 2, S - 20)], fill=RED); d.polygon([(80, 86), (S - 80, 86), (S / 2, S - 140)], fill=WHITE); return im


def img_round(kind):
    im = Image.new('RGB', (S, S), WHITE); d = ImageDraw.Draw(im)
    if kind == 'interdit':
        d.ellipse((0, 0, S, S), fill=RED); d.rectangle((70, S / 2 - 45, S - 70, S / 2 + 45), fill=WHITE)
    else:
        d.ellipse((0, 0, S, S), fill=RED); d.ellipse((58, 58, S - 58, S - 58), fill=WHITE)
        centered(d, kind, font(210), S / 2, S / 2 + 6, BLACK)
    return im


def img_square(kind):
    im = Image.new('RGB', (S, S), BLUE); d = ImageDraw.Draw(im)
    d.rectangle((14, 14, S - 14, S - 14), outline=WHITE, width=10)
    if kind == 'P':
        centered(d, 'P', font(380), S / 2, S / 2, WHITE)
    elif kind == 'pieton':
        d.polygon([(S / 2, 60), (S - 60, S - 70), (60, S - 70)], fill=WHITE)
        for k in range(4):
            d.rectangle((150 + k * 55, 360, 180 + k * 55, 420), fill=BLACK)
        d.ellipse((235, 170, 280, 215), fill=BLACK); d.line((258, 215, 250, 300), fill=BLACK, width=22)
        d.line((250, 300, 215, 355), fill=BLACK, width=20); d.line((250, 300, 290, 355), fill=BLACK, width=20)
        d.line((255, 240, 300, 280), fill=BLACK, width=16); d.line((255, 240, 215, 275), fill=BLACK, width=16)
    elif kind == 'tram':
        d.rounded_rectangle((110, 120, S - 110, S - 130), 40, fill=WHITE)
        d.rectangle((150, 170, S - 150, 270), fill=BLUE); d.line((S / 2, 120, S / 2, 60), fill=WHITE, width=12)
        d.line((S / 2 - 70, 60, S / 2 + 70, 60), fill=WHITE, width=10)
        d.ellipse((160, 320, 220, 380), fill=BLUE); d.ellipse((S - 220, 320, S - 160, 380), fill=BLUE)
        centered(d, 'TRAM', font(60), S / 2, S - 70, WHITE)
    return im


def img_plate(text, w=1024, h=256, number=None):
    """Plaque de rue bleue émaillée, liseré blanc."""
    im = Image.new('RGB', (w, h), BLUE); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w - 10, h - 10), 26, outline=WHITE, width=10)
    words = text.split(' ')
    if len(text) > 18 and len(words) > 1:
        top, rest = words[0], ' '.join(words[1:])
        centered(d, top.upper(), font(48, False), w / 2, 70, WHITE)
        f = 96
        while f > 40 and d.textlength(rest.upper(), font=font(f)) > w - 70:
            f -= 4
        centered(d, rest.upper(), font(f), w / 2, 160, WHITE)
    else:
        f = 110
        while f > 40 and d.textlength(text.upper(), font=font(f)) > w - 70:
            f -= 4
        centered(d, text.upper(), font(f), w / 2, h / 2, WHITE)
    return im


def img_direction(text, arrow):
    """Panneau directionnel blanc (pôle d'intérêt local), flèche à gauche ou à droite."""
    w, h = 1024, 220
    im = Image.new('RGB', (w, h), WHITE); d = ImageDraw.Draw(im)
    d.rectangle((6, 6, w - 6, h - 6), outline=BLACK, width=8)
    if arrow == 'right':
        d.polygon([(w - 60, h / 2), (w - 170, 30), (w - 170, h - 30)], fill=BLACK); d.rectangle((w - 300, h / 2 - 24, w - 170, h / 2 + 24), fill=BLACK); cx = (w - 300) / 2 + 10
    elif arrow == 'left':
        d.polygon([(60, h / 2), (170, 30), (170, h - 30)], fill=BLACK); d.rectangle((170, h / 2 - 24, 300, h / 2 + 24), fill=BLACK); cx = 300 + (w - 300) / 2 - 10
    else:
        d.polygon([(w - 110, 25), (w - 190, 120), (w - 30, 120)], fill=BLACK); d.rectangle((w - 134, 120, w - 86, h - 25), fill=BLACK); cx = (w - 200) / 2
    f = 100
    while f > 40 and d.textlength(text, font=font(f)) > w - 340:
        f -= 4
    centered(d, text, font(f), cx, h / 2, BLACK)
    return im


def img_entry(text):
    w, h = 1024, 480
    im = Image.new('RGB', (w, h), WHITE); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, h), outline=RED, width=36)
    f = 170
    while d.textlength(text.upper(), font=font(f)) > w - 120:
        f -= 6
    centered(d, text.upper(), font(f), w / 2, h / 2 - 30, BLACK)
    centered(d, 'Bord de Loire', font(56, False), w / 2, h - 90, BLACK)
    return im


POSTERS = [('FÊTE DE L’ESTUAIRE', 'SAMEDI 21H · QUAIS', (225, 90, 40)), ('THÉÂTRE DU BEFFROI', 'LA SAISON COMMENCE', (40, 60, 120)),
           ('MARCHÉ DES VERRIERS', 'TOUS LES DIMANCHES', (30, 130, 90)), ('CONCERT', 'LES AULNES · 19 JUIN', (150, 30, 90)),
           ('BOULANGERIE DES HALLES', 'PAIN CHAUD 7H', (210, 160, 40)), ('CINÉMA LE PHARE', 'NOUVEAUX FILMS', (20, 20, 30)),
           ('TRAM LIGNE 1', 'CENTRE ⇄ TILLEULS', (0, 90, 170)), ('VIDE-GRENIER', 'PLACE DE LA BOURSE', (120, 80, 160))]


def img_poster(k, w=512, h=720):
    title, sub, col = POSTERS[k % len(POSTERS)]
    im = Image.new('RGB', (w, h), col); d = ImageDraw.Draw(im)
    r = random.Random(k)
    for _ in range(6):
        c = tuple(min(255, max(0, x + r.randint(-60, 60))) for x in col)
        x0, y0 = r.randint(0, w), r.randint(0, h // 2); rr = r.randint(60, 200); d.ellipse((x0 - rr, y0 - rr, x0 + rr, y0 + rr), fill=c)
    d.rectangle((0, h - 260, w, h), fill=(245, 240, 228))
    words = title.split(' '); lines = [' '.join(words[:max(1, len(words) // 2)]), ' '.join(words[max(1, len(words) // 2):])] if len(title) > 14 else [title]
    for i, ln in enumerate(lines):
        f = 64
        while d.textlength(ln, font=font(f)) > w - 40:
            f -= 3
        centered(d, ln, font(f), w / 2, h - 210 + i * 70, (25, 25, 25))
    centered(d, sub, font(30, False), w / 2, h - 50, (60, 60, 60))
    return im


def img_column():
    """Bande d'affiches d'une colonne Morris (8 affiches côte à côte)."""
    im = Image.new('RGB', (2048, 720), (20, 60, 40))
    for k in range(8):
        im.paste(img_poster(k + 3, 256, 720), (k * 256, 0))
    return im


# ---------------------------------------------------------------- materials
for n, c, r, m in [('sign_back', (.55, .57, .58), .45, .6), ('pole_grey', (.32, .34, .35), .5, .7), ('hydrant_red', (.62, .06, .04), .45, .1),
                   ('poste_yellow', (.95, .72, .05), .4, .1), ('morris_green', (.07, .20, .13), .5, .2), ('light_red', (.95, .1, .05), .2, 0),
                   ('light_amber', (.95, .55, .02), .2, 0), ('light_green', (.05, .85, .3), .2, 0), ('light_box', (.06, .07, .07), .5, .2),
                   ('bollard_dark', (.18, .19, .2), .5, .5), ('tram_rail', (.55, .56, .57), .25, .95), ('tram_sleeper', (.35, .33, .30), .9, 0),
                   ('quai_edge', (.92, .90, .84), .7, 0), ('tactile', (.85, .80, .55), .8, 0)]:
    material(n, c, r, m)
tex_material('sg_stop', img_stop()); tex_material('sg_cede', img_cede()); tex_material('sg_interdit', img_round('interdit'))
tex_material('sg_30', img_round('30')); tex_material('sg_50', img_round('50')); tex_material('sg_p', img_square('P'))
tex_material('sg_pieton', img_square('pieton')); tex_material('sg_tram', img_square('tram'))
tex_material('sg_entree', img_entry('Estuaire')); tex_material('sg_morris', img_column(), .7)
for k in range(len(POSTERS)):
    tex_material(f'sg_poster{k}', img_poster(k), .35)


# ---------------------------------------------------------------- geometry helpers
def place(batch, x, y, z, rot, col=None):
    s = tile(x, y); visual[s].add(batch, x, y, z, rot)
    if col is not None:
        collision[s].add(col, x, y, z, rot)


def face_rot(fx, fy):
    """Rotation so that local -Y (sign front) faces direction (fx, fy)."""
    return math.atan2(fx, -fy)


def panel(b, pts, zc, mat, back='sign_back', y0=-.03):
    """Flat panel in local XZ plane (front toward -Y), pts = [(u,v)] counter-clockwise, centred on height zc."""
    us = [p[0] for p in pts]; vs = [p[1] for p in pts]
    u0, v0, size = min(us), min(vs), max(max(us) - min(us), max(vs) - min(vs))
    uw, vh = max(us) - u0, max(vs) - v0
    i = len(b.v); b.v.extend([(u, y0, zc + v) for u, v in pts])
    b.face(list(range(i, i + len(pts))), mat, [((u - u0) / uw, (v - v0) / vh) for u, v in pts])
    j = len(b.v); b.v.extend([(u, y0 + .015, zc + v) for u, v in pts])
    b.face(list(range(j + len(pts) - 1, j - 1, -1)), back, [(0, 0)] * len(pts))


def shape(kind, r):
    if kind == 'oct':
        return [(r * math.cos(math.radians(22.5 + 45 * k)), r * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    if kind == 'tri_down':
        return [(-r, r * .62), (0, -r * .95), (r, r * .62)][::-1][::-1] if False else [(0, -r * .95), (r, r * .62), (-r, r * .62)]
    if kind == 'disc':
        return [(r * math.cos(2 * math.pi * k / 24), r * math.sin(2 * math.pi * k / 24)) for k in range(24)]
    if kind == 'square':
        return [(-r, -r), (r, -r), (r, r), (-r, r)]


def rect(w, h):
    return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]


def pole(b, c, h, r=.035):
    b.cylinder(0, 0, h / 2, r, h, 'pole_grey', 8)
    if c is not None:
        c.box(0, 0, h / 2, .12, .12, h, 'concrete')


occupied = []


def free(x, y, r=1.0):
    return all((x - a) ** 2 + (y - b_) ** 2 > (r + rb) ** 2 for a, b_, rb in occupied)


def sign_post(x, y, fx, fy, faces, top=2.55):
    """faces: list of (shape_pts, material) stacked downward from `top`."""
    b, c = Batch(), Batch(); z = top; h = top
    for pts, mat in faces:
        hgt = max(p[1] for p in pts) - min(p[1] for p in pts)
        panel(b, pts, z - hgt / 2 - min(p[1] for p in pts) - hgt / 2 + (max(p[1] for p in pts) + min(p[1] for p in pts)) / -2 + hgt / 2, mat)
        z -= hgt + .06
    pole(b, c, h + .05)
    occupied.append((x, y, .5)); place(b, x, y, H(x, y) + .17, face_rot(fx, fy), c)


# ---------------------------------------------------------------- spatial lookups
def U_(kind_list):
    return SU([SP(t).buffer(.02) for s_ in plan['surfaces'].values() for k_ in kind_list for t in s_.get(k_, []) if SP(t).area > 1e-6])


WALK = U_(('walk', 'plaza', 'promenade')); ROAD = U_(('road', 'bridge', 'parking')); PARK = U_(('parking',))


def fpoly(bb):
    cx, cy = bb['center']; a = bb['angle']; hw, hd = bb['w'] / 2, bb['d'] / 2
    return SP([(cx + math.cos(a) * u - math.sin(a) * v, cy + math.sin(a) * u + math.cos(a) * v) for u, v in [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]])


BLD = SU([fpoly(bb) for bb in plan['buildings']])
for q in plan['placements']:
    occupied.append((q['x'], q['y'], .6))
for d_ in dressing:
    if d_['solid']:
        occupied.append((d_['x'], d_['y'], 1.2))


def on_walk(x, y, nx, ny, spread=4.0):
    """Nearest sidewalk spot from (x,y) moving along ±(nx,ny): on pavement, off the road, clear of facades and props."""
    for k in [i * .4 for i in range(int(spread / .4) + 1)]:
        for sgn in (1, -1):
            px, py = x + nx * k * sgn, y + ny * k * sgn; pt = SPt(px, py)
            if WALK.contains(pt) and not ROAD.contains(pt) and pt.distance(ROAD) > .35 and pt.distance(BLD) > .9 and free(px, py):
                return px, py
    return None


# ---------------------------------------------------------------- road graph
RANK = {'périphérique': 5, 'boulevard': 4, 'pont': 4, 'principale': 3, 'tram': 3, 'locale': 1}
routes = [r for r in plan['routes'] if len(r['points']) > 2]
lines = {r['name']: SL([tuple(p[:2]) for p in r['points']]) for r in routes}
CENTER_DISTRICTS = {'Centre-ville', 'Faubourgs', 'Quartier de la Gare', 'Île d’Agartha'}


def back_point(pts, from_end, dist):
    seq = pts[::-1] if from_end else pts
    acc = 0
    for a, b_ in zip(seq, seq[1:]):
        acc += math.dist(a[:2], b_[:2])
        if acc >= dist:
            return b_
    return seq[-1]


junctions = []
for r in routes:
    pts = r['points']
    for from_end in (False, True):
        P = pts[-1] if from_end else pts[0]
        Q = back_point(pts, from_end, 10)
        dx, dy = P[0] - Q[0], P[1] - Q[1]; L = math.hypot(dx, dy) or 1; dx, dy = dx / L, dy / L
        best = None
        for o in routes:
            if o['name'] == r['name']:
                continue
            dd = lines[o['name']].distance(SPt(P[0], P[1]))
            if dd < 6 and (best is None or dd < best[0]):
                best = (dd, o)
        junctions.append({'route': r, 'P': P, 'dir': (dx, dy), 'other': best[1] if best else None})

DEST = {'Mairie': 'Mairie', 'Gare routière': 'Gare routière', 'Commissariat de police': 'Commissariat', 'Hôpital du Levant': 'Hôpital'}
dest_pts = {lab: tuple(next(bb['center'] for bb in plan['buildings'] if bb['name'] == n)) for n, lab in DEST.items()}

stats = Counter()
for j in junctions:
    r, o = j['route'], j['other']; P = j['P']; dx, dy = j['dir']; rx, ry = dy, -dx  # right of travel
    w = r['width']
    if o is None:
        # Bout de route vers l'extérieur : panneau d'entrée d'agglomération face au trafic entrant.
        if math.hypot(P[0], P[1]) > 420:
            bx, by = P[0] - dx * 25, P[1] - dy * 25
            spot = on_walk(bx - rx * (w / 2 + 1.5), by - ry * (w / 2 + 1.5), -rx, -ry, 6)
            if spot:
                sign_post(*spot, dx, dy, [(rect(1.3, .6), 'sg_entree')], 2.6); stats['entree'] += 1
        continue
    ow = o['width']; rk, ok = RANK[r['kind']], RANK[o['kind']]
    # point d'arrêt : avant le bord de la voie croisée, sur le trottoir à droite
    sx, sy = P[0] - dx * (ow / 2 + 2.2), P[1] - dy * (ow / 2 + 2.2)
    spot = on_walk(sx + rx * (w / 2 + .9), sy + ry * (w / 2 + .9), rx, ry, 3.5)
    if rk >= 3 and ok >= 3:
        if spot:  # feux tricolores du catalogue s&box (face au trafic qui arrive)
            occupied.append((spot[0], spot[1], .6))
            # le modèle du catalogue n'est que la tête du feu (0,92 m, pivot au centre) : mât de 3,45 m et tête en haut
            pb, pc = Batch(), Batch(); pole(pb, pc, 3.45); place(pb, spot[0], spot[1], H(*spot) + .17, face_rot(-dx, -dy), pc)
            dress('azka_traffic_light', spot[0], spot[1], H(*spot) + .17 + 2.45 + .46, math.degrees(math.atan2(-dy, -dx)), 1, True, 3.6, street=True); stats['feux'] += 1
    elif rk < ok or (rk == ok and rk == 1 and r['name'] < o['name']):
        if spot:
            stop = ok >= 4 or (rk == 1 and ok >= 3 and srng.random() < .5)
            faces = [(shape('oct', .4), 'sg_stop')] if stop else [(shape('tri_down', .5), 'sg_cede')]
            sign_post(*spot, -dx, -dy, faces, 2.3); stats['stop' if stop else 'cede'] += 1
    # plaque de rue au coin gauche, face à l'arrivée
    lx, ly = P[0] - dx * (ow / 2 + 1.2) - rx * (w / 2 + .9), P[1] - dy * (ow / 2 + 1.2) - ry * (w / 2 + .9)
    sp = on_walk(lx, ly, -rx, -ry, 3)
    if sp:
        name_mat = tex_material('pl_' + ''.join(ch for ch in r['name'].lower() if ch.isalnum())[:28], img_plate(r['name']), .35)
        b, c = Batch(), Batch(); pole(b, c, 2.65, .03)
        panel(b, rect(.9, .25), 2.5, name_mat, y0=-.035)
        b2 = Batch(); panel(b2, rect(.9, .25), 2.5, name_mat, y0=-.035)
        occupied.append((sp[0], sp[1], .5)); place(b, sp[0], sp[1], H(*sp) + .17, face_rot(dx, dy) + math.pi / 2, c); stats['plaques'] += 1
    # passage piéton sur la voie qui arrive (pas sur les ponts)
    if r['kind'] != 'pont':
        cx, cy = P[0] - dx * (ow / 2 + 3.6), P[1] - dy * (ow / 2 + 3.6)
        if ROAD.contains(SPt(cx, cy)):
            ang = math.atan2(dy, dx); half = w / 2 - .6; k = -half
            while k <= half:
                bx_, by_ = cx + rx * k, cy + ry * k
                if ROAD.contains(SPt(bx_, by_)):
                    t = Batch(); t.box(0, 0, 0, 2.6, .5, .028, 'paint_white'); visual[tile(bx_, by_)].add(t, bx_, by_, H(bx_, by_) + .082, ang)
                k += 1.0
            stats['passages'] += 1
            ps = on_walk(cx + rx * (w / 2 + .9), cy + ry * (w / 2 + .9), rx, ry, 2.5)
            if ps and rk >= 3:
                sign_post(*ps, -dx, -dy, [(shape('square', .3), 'sg_pieton')], 2.4); stats['pieton'] += 1
            # potelets aux angles du passage
            for sgn in (1, -1):
                for k2 in (-1.2, 0, 1.2):
                    bx_, by_ = cx + rx * sgn * (w / 2 + .45) + dx * k2, cy + ry * sgn * (w / 2 + .45) + dy * k2; pt = SPt(bx_, by_)
                    if WALK.contains(pt) and not ROAD.contains(pt) and free(bx_, by_, .3):
                        occupied.append((bx_, by_, .2)); dress('eurorp_bollard', bx_, by_, H(bx_, by_) + .17, 0, 1, True, .9, street=True); stats['potelets'] += 1
    # limitation de vitesse en sortie de carrefour (dans le sens qui s'éloigne)
    if r['kind'] != 'pont':
        lim = '30' if (r['district'] in CENTER_DISTRICTS and rk <= 3) else '50'
        bx_, by_ = P[0] - dx * (ow / 2 + 22), P[1] - dy * (ow / 2 + 22)
        sp = on_walk(bx_ - rx * (w / 2 + .9), by_ - ry * (w / 2 + .9), -rx, -ry, 3)
        if sp:
            sign_post(*sp, dx, dy, [(shape('disc', .33), f'sg_{lim}')], 2.3); stats['limite' + lim] += 1
    # jalonnement : sur les grands axes, panneaux vers la mairie, la gare, le commissariat, l'hôpital
    if ok >= 4 and rk >= 3:
        bx_, by_ = P[0] - dx * (ow / 2 + 12), P[1] - dy * (ow / 2 + 12)
        sp = on_walk(bx_ + rx * (w / 2 + 1), by_ + ry * (w / 2 + 1), rx, ry, 3)
        if sp:
            faces = []
            for lab, (tx, ty) in sorted(dest_pts.items(), key=lambda kv: math.dist(kv[1], P))[:3]:
                vx, vy = tx - P[0], ty - P[1]; cross = dx * vy - dy * vx; dot = dx * vx + dy * vy
                arrow = 'up' if dot > abs(cross) else ('left' if cross > 0 else 'right')
                m = tex_material(f'dir_{lab[:4].lower()}_{arrow}', img_direction(lab, arrow), .4)
                faces.append((rect(1.15, .25), m))
            sign_post(*sp, -dx, -dy, faces, 2.9); stats['directions'] += 1

# sens interdit : trois petites rues en sens unique (entrée côté fin de rue)
for nm in ['Rue de la Verrerie', 'Rue des Oliviers', 'Allée du Canal']:
    r = next((x for x in routes if x['name'] == nm), None)
    if not r:
        continue
    pts = r['points']; P = pts[-1]; Q = back_point(pts, True, 8)
    dx, dy = Q[0] - P[0], Q[1] - P[1]; L = math.hypot(dx, dy) or 1; dx, dy = dx / L, dy / L; rx, ry = dy, -dx
    bx_, by_ = P[0] + dx * 9, P[1] + dy * 9
    for sgn in (1, -1):
        sp = on_walk(bx_ + rx * sgn * (r['width'] / 2 + .9), by_ + ry * sgn * (r['width'] / 2 + .9), rx * sgn, ry * sgn, 3)
        if sp:
            sign_post(*sp, -dx, -dy, [(shape('disc', .33), 'sg_interdit')], 2.3); stats['sens_interdit'] += 1

# ---------------------------------------------------------------- mobilier le long des rues
for r in routes:
    if r['kind'] == 'pont':
        continue
    ln = lines[r['name']]; L = ln.length; w = r['width']
    d0 = 30
    while d0 < L - 30:
        p1 = ln.interpolate(d0); p2 = ln.interpolate(min(L, d0 + 1))
        dx, dy = p2.x - p1.x, p2.y - p1.y; n_ = math.hypot(dx, dy) or 1; dx, dy = dx / n_, dy / n_; rx, ry = dy, -dx
        side = 1 if int(d0 / 90) % 2 == 0 else -1
        sp = on_walk(p1.x + rx * side * (w / 2 + .7), p1.y + ry * side * (w / 2 + .7), rx * side, ry * side, 2.5)
        if sp:  # bouche à incendie (catalogue s&box)
            occupied.append((sp[0], sp[1], .3)); dress('eurorp_hydrant', sp[0], sp[1], H(*sp) + .17, math.degrees(math.atan2(dy, dx)), 1, True, .8, street=True); stats['incendie'] += 1
        if RANK[r['kind']] >= 2 and int(d0 / 45) % 2 == 0:  # plaque d'égout sur la chaussée
            mx, my = p1.x + rx * (w / 4), p1.y + ry * (w / 4)
            if ROAD.contains(SPt(mx, my)):
                dress('eurorp_manhole', mx, my, H(mx, my) + .066, math.degrees(math.atan2(dy, dx)), 1, False, street=True); stats['egouts'] += 1
        if RANK[r['kind']] >= 3 and int(d0 / 90) % 3 == 1:
            sp = on_walk(p1.x - rx * side * (w / 2 + .7) + dx * 6, p1.y - ry * side * (w / 2 + .7) + dy * 6, -rx * side, -ry * side, 2.5)
            if sp:  # horodateur
                b, c = Batch(), Batch(); b.box(0, 0, .55, .14, .14, 1.1, 'pole_grey'); b.box(0, 0, 1.3, .36, .26, .5, 'pole_grey'); b.box(0, -.135, 1.36, .24, .01, .2, 'sign_blue')
                c.box(0, 0, .75, .36, .26, 1.5, 'concrete')
                occupied.append((sp[0], sp[1], .4)); place(b, sp[0], sp[1], H(*sp) + .17, face_rot(-rx * side, -ry * side), c); stats['horodateurs'] += 1
        if int(d0 / 90) % 4 == 2:
            sp = on_walk(p1.x + rx * side * (w / 2 + .8) + dx * 3, p1.y + ry * side * (w / 2 + .8) + dy * 3, rx * side, ry * side, 2.5)
            if sp:  # boîte aux lettres jaune
                b, c = Batch(), Batch(); b.box(0, 0, .45, .08, .08, .9, 'pole_grey'); b.box(0, 0, 1.12, .42, .3, .5, 'poste_yellow'); b.box(0, -.155, 1.22, .26, .01, .03, 'metal_dark')
                c.box(0, 0, .7, .42, .3, 1.4, 'concrete')
                occupied.append((sp[0], sp[1], .4)); place(b, sp[0], sp[1], H(*sp) + .17, face_rot(-rx * side, -ry * side), c); stats['boites_lettres'] += 1
        d0 += 45

# colonnes Morris et panneaux d'affichage
morris = 0
for j in junctions:
    if morris >= 10 or j['other'] is None or j['route']['district'] != 'Centre-ville':
        continue
    P = j['P']; dx, dy = j['dir']; rx, ry = dy, -dx; ow = j['other']['width']; w = j['route']['width']
    sp = on_walk(P[0] - dx * (ow / 2 + 6) - rx * (w / 2 + 2), P[1] - dy * (ow / 2 + 6) - ry * (w / 2 + 2), -rx, -ry, 4)
    if sp and free(*sp, 1.4):
        b, c = Batch(), Batch(); b.cylinder(0, 0, .25, .66, .5, 'morris_green', 20); b.cylinder(0, 0, 1.6, .58, 2.2, 'sg_morris', 20)
        b.cylinder(0, 0, 2.78, .7, .16, 'morris_green', 20); b.cylinder(0, 0, 3.05, .45, .4, 'morris_green', 16, .08)
        c.box(0, 0, 1.5, 1.2, 1.2, 3, 'concrete'); occupied.append((sp[0], sp[1], 1.0)); place(b, sp[0], sp[1], H(*sp) + .17, srng.uniform(0, 6.28), c)
        morris += 1
stats['morris'] = morris
boards = 0
for j in junctions:
    if boards >= 12 or j['other'] is None or RANK[j['route']['kind']] < 3:
        continue
    P = j['P']; dx, dy = j['dir']; rx, ry = dy, -dx; w = j['route']['width']; ow = j['other']['width']
    sp = on_walk(P[0] - dx * (ow / 2 + 34) + rx * (w / 2 + 1.6), P[1] - dy * (ow / 2 + 34) + ry * (w / 2 + 1.6), rx, ry, 4)
    if sp and free(*sp, 2.2):
        b, c = Batch(), Batch(); m = f'sg_poster{boards % len(POSTERS)}'
        for u in (-1.0, 1.0):
            b.box(u, 0, 1.0, .12, .12, 2.0, 'pole_grey')
        b.box(0, .03, 2.9, 2.6, .12, 1.9, 'metal_dark'); panel(b, rect(2.4, 1.7), 2.9, m, y0=-.04)
        b2 = Batch(); panel(b2, rect(2.4, 1.7), 0, m, y0=-.04); b.add(b2, 0, .06, 2.9, math.pi)
        c.box(0, 0, 1.9, 2.7, .3, 3.8, 'concrete'); occupied.append((sp[0], sp[1], 1.6)); place(b, sp[0], sp[1], H(*sp) + .17, face_rot(-dx, -dy) + math.pi / 2, c)
        boards += 1
stats['affichage'] = boards

# panneaux P aux parkings
parkings = list(PARK.geoms) if hasattr(PARK, 'geoms') else [PARK]
for pk in parkings:
    if pk.area < 60:
        continue
    for xy in list(pk.exterior.coords)[::3]:
        sp = on_walk(xy[0], xy[1], 1, 0, 3) or on_walk(xy[0], xy[1], 0, 1, 3)
        if sp:
            c_ = pk.centroid; sign_post(*sp, sp[0] - c_.x, sp[1] - c_.y, [(shape('square', .3), 'sg_p')], 2.4); stats['parking'] += 1
            break
print('STREET', dict(stats), flush=True)

# ---------------------------------------------------------------- tramway (ligne 1, Cours des Tilleuls)
# Double voie à écartement normal (1,435 m) noyée dans la chaussée, axe des voies à ±2,6 m du centre,
# quai central de 2,9 m aux stations avec abribus, totem TRAM et bandes podotactiles.
GAUGE = 1.435
tram_stats = Counter()
for r in [x for x in routes if x['kind'] == 'tram']:
    ln = lines[r['name']]; L = ln.length
    stations = [18.0, L / 2, L - 18.0]

    def frame(d):
        p1 = ln.interpolate(max(0, min(L, d))); p2 = ln.interpolate(max(0, min(L, d + .5)))
        if d + .5 > L:
            p2, p1 = p1, ln.interpolate(L - .5)
        dx, dy = p2.x - p1.x, p2.y - p1.y; n_ = math.hypot(dx, dy) or 1
        return p1.x, p1.y, dx / n_, dy / n_

    step = 3.0; d = 0.0
    while d < L:
        x, y, dx, dy = frame(d); nx, ny = -dy, dx; ang = math.atan2(dy, dx); seg = min(step, L - d)
        cx, cy = x + dx * seg / 2, y + dy * seg / 2
        near_station = any(abs(d + seg / 2 - st) < 17 for st in stations)
        for track in (-2.6, 2.6):
            tx, ty = cx + nx * track, cy + ny * track
            bed = Batch(); bed.box(0, 0, 0, seg + .02, 2.3, .02, 'grey'); visual[tile(tx, ty)].add(bed, tx, ty, H(tx, ty) + .075, ang)
            for rail in (-GAUGE / 2, GAUGE / 2):
                rx_, ry_ = tx + nx * rail, ty + ny * rail
                t = Batch(); t.box(0, 0, 0, seg + .02, .075, .03, 'tram_rail'); t.box(0, -.06, -.005, seg + .02, .035, .02, 'metal_dark')
                visual[tile(rx_, ry_)].add(t, rx_, ry_, H(rx_, ry_) + .09, ang)
        if near_station:
            # quai central surélevé de 30 cm avec bordure blanche et bande podotactile
            q = Batch(); qc = Batch()
            q.box(0, 0, .15, seg + .02, 2.9, .3, 'paving'); qc.box(0, 0, .15, seg + .02, 2.9, .3, 'concrete')
            for sgn in (-1, 1):
                q.box(0, sgn * 1.38, .305, seg + .02, .14, .012, 'quai_edge'); q.box(0, sgn * 1.05, .305, seg + .02, .4, .01, 'tactile')
            place(q, cx, cy, H(cx, cy) + .065, ang, qc); tram_stats['quai_m'] += seg
        d += step
    names = ['Tilleuls', 'Beffroi', 'Halles'] if True else []
    for k, st in enumerate(stations):
        x, y, dx, dy = frame(st); ang = math.atan2(dy, dx); z0 = H(x, y) + .065 + .3
        # abribus du catalogue s&box sur le quai, dans l'axe des voies
        dress('eurorp_bus_stop', x, y, z0, math.degrees(ang), 1, True, 2.6, long=True, street=True)
        # totem TRAM + nom de station
        t, tc = Batch(), Batch(); pole(t, tc, 2.9, .05); panel(t, shape('square', .3), 2.6, 'sg_tram')
        nm = tex_material(f'st_{names[k].lower()}', img_plate(f'Station {names[k]}'), .35); panel(t, rect(.9, .25), 2.1, nm)
        sx, sy = x + dx * 9, y + dy * 9; place(t, sx, sy, H(sx, sy) + .065 + .3, face_rot(-dx, -dy), tc)
        tram_stats['stations'] += 1
    # rame de tram stationnée au terminus nord (décor, avec collision)
    x, y, dx, dy = frame(L - 24); ang = math.atan2(dy, dx); nx, ny = -dy, dx; tx, ty = x + nx * 2.6, y + ny * 2.6
    b, c = Batch(), Batch()
    b.box(0, 0, 1.95, 30, 2.25, 2.9, 'whitewash'); b.box(0, 0, 3.5, 28, 2.1, .25, 'metal_skin')
    for u in range(-13, 14, 2):
        for sgn in (-1, 1):
            b.box(u, sgn * 1.13, 2.25, 1.6, .02, 1.15, 'glass_tint')
    for sgn in (-1, 1):
        b.box(sgn * 15.02, 0, 2.3, .05, 2.0, 1.4, 'glass_tint'); b.box(0, sgn * 1.135, .95, 30, .02, .28, 'flag_blue')
        b.box(sgn * 6, sgn * 1.14, 1.6, 1.3, .02, 2.1, 'metal_dark')
    b.box(0, 0, 3.9, 3, .1, .6, 'metal_dark'); b.box(0, 0, 4.35, .06, .06, .7, 'metal_dark')
    for u in (-10, 0, 10):
        b.box(u, 0, .35, 2.2, 2.0, .5, 'metal_dark')
    c.box(0, 0, 1.95, 30, 2.25, 3.6, 'concrete')
    place(b, tx, ty, H(tx, ty) + .1, ang, c); tram_stats['rames'] += 1
    # ligne aérienne de contact : poteaux entre les voies tous les 30 m
    d = 10
    while d < L - 5:
        x, y, dx, dy = frame(d); nx, ny = -dy, dx; ang = math.atan2(dy, dx)
        if not any(abs(d - st) < 17 for st in stations):
            b, c = Batch(), Batch(); b.cylinder(0, 0, 3.3, .09, 6.6, 'pole_grey', 10); b.box(0, 0, 6.2, .08, 6.2, .08, 'pole_grey')
            for sgn in (-1, 1):
                b.box(0, sgn * 2.6, 6.0, .05, .05, .3, 'metal_dark')
            c.box(0, 0, 3.3, .3, .3, 6.6, 'concrete'); place(b, x, y, H(x, y) + .065, ang, c); tram_stats['poteaux'] += 1
        d += 30
    # fil de contact continu au-dessus de chaque voie
    d = 0
    while d < L:
        x, y, dx, dy = frame(d); nx, ny = -dy, dx; ang = math.atan2(dy, dx); seg = min(6, L - d)
        for track in (-2.6, 2.6):
            wx, wy = x + dx * seg / 2 + nx * track, y + dy * seg / 2 + ny * track
            t = Batch(); t.box(0, 0, 0, seg + .02, .02, .02, 'metal_dark'); visual[tile(wx, wy)].add(t, wx, wy, H(wx, wy) + 5.85, ang)
        d += 6
print('TRAM', dict(tram_stats), flush=True)

# radars fixes sur les deux boulevards périphériques
for r in [x for x in routes if x['kind'] == 'périphérique']:
    ln = lines[r['name']]; p1 = ln.interpolate(ln.length * .35); p2 = ln.interpolate(ln.length * .35 + 1)
    dx, dy = p2.x - p1.x, p2.y - p1.y; n_ = math.hypot(dx, dy) or 1; dx, dy = dx / n_, dy / n_; rx, ry = dy, -dx
    sp = on_walk(p1.x + rx * (r['width'] / 2 + 1), p1.y + ry * (r['width'] / 2 + 1), rx, ry, 4)
    if sp:
        dress('eurorp_speedcamera', sp[0], sp[1], H(*sp) + .17, math.degrees(math.atan2(-dy, -dx)), 1, True, 0, street=True); stats['radars'] += 1
print('STREET2', {k: v for k, v in stats.items() if k in ('radars', 'egouts')}, flush=True)
