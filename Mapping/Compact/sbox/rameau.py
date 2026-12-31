"""Rameau de chêne transparent pour les arbres des aperçus Blender (dans le jeu, les arbres viennent du catalogue s&box)."""
import math, random, sys
from PIL import Image, ImageDraw, ImageFilter
def rameau(path, seed):
    S = 1536; im = Image.new('RGBA', (S, S), (58, 80, 30, 0)); d = ImageDraw.Draw(im); r = random.Random(seed)
    def feuille(x, y, a, L):
        T = lambda u, v: (x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v); n = 60; f = r.uniform(.78, 1.2); c = tuple(int(q * f) for q in r.choice(((66, 94, 34), (78, 104, 38), (56, 84, 32), (92, 112, 44))))
        pr = [(L * t / n, L * .27 * math.sin(math.pi * (t / n) ** .72) ** .8 * (.80 + .22 * math.sin(t / n * math.pi * 9 - .6))) for t in range(n + 1)]
        d.polygon([T(u, v) for u, v in pr] + [T(u, -v) for u, v in pr[::-1]], fill=(*c, 255)); d.polygon([T(u, v) for u, v in pr] + [T(L, 0), T(0, 0)], fill=(*[int(q * .86) for q in c], 255))
        nv = tuple(min(255, int(q * 1.35) + 8) for q in c); d.line([T(0, 0), T(L * .96, 0)], fill=(*nv, 255), width=6)
        for k in range(1, 7):
            u = L * k / 7.5
            for s in (-1, 1): d.line([T(u, 0), T(u + L * .10, s * L * .17 * math.sin(math.pi * k / 7.5) ** .8)], fill=(*nv, 255), width=3)
    def branche(x, y, a, L, w, prof):
        n = 9; p = (x, y)
        for i in range(n):
            q = (p[0] + math.cos(a) * L / n, p[1] + math.sin(a) * L / n); d.line([p, q], fill=(74, 58, 40, 255), width=max(3, int(w * (1 - i / n)))); p = q; a += r.uniform(-.12, .12)
            if prof and i in (2, 4, 6): branche(*p, a + r.choice((-1, 1)) * r.uniform(.6, 1.0), L * .48, w * .6, 0)
            for s in (-1, 1):
                if i > 0 or not prof: feuille(*p, a + s * r.uniform(.5, 1.2), S * r.uniform(.115, .165))
        feuille(*p, a, S * .16)
    branche(S * .5, S * .97, -math.pi / 2, S * .74, 16, 1); im.resize((512, 512), Image.LANCZOS).save(path)
if __name__ == '__main__':
    for k in (0, 1): rameau(f'/tmp/phcache/rameau_{k}.png', 5 + k)
