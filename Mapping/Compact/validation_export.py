# Données de référence pour le validateur de l'éditeur (Editor/EstuaireValidator.cs) : emprises des bâtiments,
# eau, routes et cheminements en coordonnées du plan (mètres), lues par l'éditeur pour contrôler la scène réelle.
from shapely.geometry import Polygon as _VP, mapping as _vmap
from shapely.ops import unary_union as _VU
def _vpolys(g):
    g=g.simplify(.3)
    out=[]
    for q in getattr(g,'geoms',[g]):
        if q.is_empty or q.area<1:continue
        out.append({'ext':[[round(a,2),round(b,2)] for a,b in q.exterior.coords],'holes':[[[round(a,2),round(b,2)] for a,b in r.coords] for r in q.interiors]})
    return out
def _vsurf(keys):
    return _VU([_VP(t).buffer(.02) for s_ in plan['surfaces'].values() for k in keys for t in s_.get(k,[]) if len(t)>=3 and _VP(t).area>1e-6])
_vw=_VU([_vsurf(['water']),_cwater]).buffer(0)
_vr=_VU([_vsurf(['road','bridge','parking']),_croad_u.buffer(_rw)]).buffer(0)
_va=_vsurf(['walk','plaza','promenade','venelle']).buffer(0)
for nm_,fx_,fy_,rot_,rp_ in _farms:
    val_bld.append({'name':nm_,'x':fx_,'y':fy_,'rot':rot_,'w':46,'d':34,'z1':Hc(fx_,fy_)+14,'kind':'farm','door':list(rp_)})
(OUT/'validation.json').write_text(json.dumps({'buildings':val_bld,'water':_vpolys(_vw),'roads':_vpolys(_vr),'walks':_vpolys(_va)}))
print('VALIDATION DATA',len(val_bld),flush=True)
