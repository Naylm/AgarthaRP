"""Mesure les placements des maisons (utilisé par controle_ville.py) : orientation, alignement, fentes, maisons isolées.

Usage seul : python3 placements.py plan.json   -> compare n'importe quel plan (avant / après).
"""
import json, math, sys
from collections import defaultdict
import shapely
from shapely.geometry import LineString, Point, box
from shapely.affinity import rotate, translate
SEULES = ('Boulevard Nord', 'Allée de l’Île')      # grands immeubles posés dans la verdure, voulus isolés
HORS = {'pavillon', 'longere', 'bourgeoise', 'eco', 'mitoyenne'}
def mesurer(plan):
    R = {r['name']: (LineString(r['points']), r['width']) for r in plan['routes'] + plan['venelles']}
    n = plan['manifest']['landmark_count']; B = [b for i, b in enumerate(plan['buildings']) if i >= n]; out = defaultdict(list)
    F = [translate(rotate(box(-b['w'] / 2, -b['d'] / 2, b['w'] / 2, b['d'] / 2), math.degrees(b['angle']), origin=(0, 0)), *b['center']) for b in plan['buildings']]; T = shapely.STRtree(F)
    rang = defaultdict(list); clos = {frozenset(q[:2]) for q in plan.get('raccords', [])}          # vides déjà fermés par un mur
    for i, b in enumerate(plan['buildings']):
        if i < n or b['road'] not in R: continue
        L, larg = R[b['road']]; c, s = math.cos(b['angle']), math.sin(b['angle']); P = Point(b['center'][0] + s * b['d'] / 2, b['center'][1] - c * b['d'] / 2); q = L.interpolate(L.project(P)); dx, dy = q.x - P.x, q.y - P.y; D = math.hypot(dx, dy)
        a = math.degrees(math.acos(max(-1, min(1, (dx * s - dy * c) / max(D, .01)))))
        if a > 25 and 0 < L.project(P) < L.length: out['façade pas en face de sa rue'].append((b['name'], round(a)))
        if b.get('type') in HORS: continue
        t = L.project(P); u = L.interpolate(min(L.length, t + .5)); v = L.interpolate(max(0, t - .5)); cote = (u.x - v.x) * (P.y - v.y) - (u.y - v.y) * (P.x - v.x) > 0
        rang[b['road'], cote].append((t, D - larg / 2, i))
        w = [F[j].distance(F[i]) for j in T.query(F[i].buffer(9), predicate='intersects') if j != i]
        if not w and b['road'] not in SEULES: out['maison isolée en ville'].append(b['name'])
    ruelles = shapely.union_all([LineString(v['points']) for v in plan['venelles']])
    for (road, _), L in rang.items():
        if len(L) < 4: continue
        L.sort(); m = sorted(q[1] for q in L)[len(L) // 2]
        for q in L:
            if abs(q[1] - m) > (1.5 if road in SEULES else .7):          # immeubles isolés sur pelouse : 1,5 m de jeu
                out['façade hors de l’alignement'].append((plan['buildings'][q[2]]['name'], round(q[1] - m, 1)))
        for p, q in zip(L, L[1:]):
            g = F[p[2]].distance(F[q[2]])
            # l'entrée d'une venelle n'est pas une fente
            if 1.15 < g < 4 and frozenset((p[2], q[2])) not in clos and not shapely.shortest_line(F[p[2]], F[q[2]]).buffer(1).intersects(ruelles): out['fente entre deux maisons'].append((plan['buildings'][p[2]]['name'], plan['buildings'][q[2]]['name'], round(g, 1)))
    return out, len(B)
if __name__ == '__main__':
    o, n = mesurer(json.load(open(sys.argv[1]))); print(n, 'maisons', {k: len(v) for k, v in o.items()}); [print(' ', k, v[:8]) for k, v in o.items()]
