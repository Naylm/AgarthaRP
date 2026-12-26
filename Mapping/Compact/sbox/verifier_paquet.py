"""Vérifie que chaque fichier cité par le paquet s&box existe : modèles, FBX, matériaux, textures, références de scène."""
import json, re, sys
from pathlib import Path
P = Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/pkg/my_project'); A = P / 'Assets'; bad = set(); n = 0
NATIF = ('materials/skybox/', 'models/citizen', 'models/dev', 'materials/default', 'materials/dev')
def need(rel, par):
    global n; n += 1
    if not rel.startswith(NATIF) and not (A / rel).exists(): bad.add((rel, par))
for f in A.rglob('*.vmat'):
    for r in re.findall(r'"(materials/[^"]+\.(?:png|jpg))"', f.read_text()): need(r, f.name)
cited = set()
for f in A.rglob('*.vmdl'):
    t = f.read_text()
    for r in re.findall(r'filename = "([^"]+)"', t): need(r, f.name)
    m = dict(re.findall(r'from = "([^"]+)\.vmat"\s+to = "([^"]+)"', t))
    for r in m.values(): need(r, f.name)
    if '/mobilier/' in f.as_posix() or '/kit/' in f.as_posix():
        for r in re.findall(r'filename = "([^"]+)"', t):
            if r.endswith('_col.fbx'): continue
            raw = (A / r).read_bytes(); names = {x.decode() for x in re.findall(rb'([\w]+)\x00\x01Material', raw)}
            for x in names - set(m): bad.add((x, 'matériau absent des remaps de ' + f.name))
sc = json.loads((A / 'scenes/estuaire.scene').read_text()); ids = []
def walk(o):
    ids.append(o['__guid'])
    for c in o.get('Components', []) or []:
        ids.append(c['__guid'])
        for k in ('Model', 'ReferenceModel'):
            if isinstance(c.get(k), str) and c[k].startswith('models/'): need(c[k], o['Name'])
    for c in o.get('Children', []) or []: walk(c)
for o in sc['GameObjects']: walk(o)
if len(ids) != len(set(ids)): bad.add(('identifiants en double', len(ids) - len(set(ids))))
print(n, 'références vérifiées,', len(ids), 'identifiants,', len(bad), 'erreurs'); [print(' -', b) for b in sorted(map(str, bad))[:20]]; sys.exit(bool(bad))
