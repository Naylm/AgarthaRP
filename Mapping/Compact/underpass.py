# Passages souterrains piétons : deux escaliers réels (marches 17 x 28 cm, rampes) reliés par un
# couloir carrelé de 3 m sous la chaussée, éclairé en permanence. Le sol est percé dans build.py (HOLES).
extra_lights=[]
def _ub(x0,x1,y0,y1,z0,z1,mat,col=True):
    if x1-x0<=0 or y1-y0<=0 or z1-z0<=0:return
    box((x0+x1)/2,(y0+y1)/2,(z0+z1)/2,x1-x0,y1-y0,z1-z0,mat,0,col)
def _rail(p0,p1,r,mat):
    # barre continue qui suit la pente (main courante), section carrée r
    b_=visual[tile(p0[0],p0[1])];a=len(b_.v)
    for (x,y,z) in (p0,p1):
        b_.v.extend([(x,y-r/2,z-r/2),(x,y+r/2,z-r/2),(x,y+r/2,z+r/2),(x,y-r/2,z+r/2)])
    L=math.dist(p0,p1)
    for f in ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        b_.face([a+i for i in f],mat,[(0,0),(0,.1),(L,.1),(L,0)]);b_.face([a+i for i in f[::-1]],mat,[(L,0),(L,.1),(0,.1),(0,0)])
for up in UNDERPASS:
    ax,ay=up['a'];bx_,by_=up['b'];cx0,cx1=up['x_corr']
    g=min(H(ax,ay),H(bx_,by_),H((cx0+cx1)/2,(ay+by_)/2))  # niveau de référence du sol
    floor=g-3.7;ceil=g-1.0;rise=.168;run=.28;n=22;w=2.2;t=.3
    # couloir nord-sud sous la rue
    y0,y1=min(ay,by_)-w/2,max(ay,by_)+w/2
    _ub(cx0-t,cx1+t,y0-t,y1+t,floor-.3,floor,'floor_tile')
    _ub(cx0-t,cx1+t,y0-t,y1+t,ceil,ceil+.3,'concrete')
    _ub(cx0-t,cx0,y0,y1,floor,ceil,'whitewash');_ub(cx1,cx1+t,y0,y1,floor,ceil,'whitewash')
    _ub(cx0,cx1,y0-t,y0,floor,ceil,'whitewash');_ub(cx0,cx1,y1,y1+t,floor,ceil,'whitewash')
    for k in range(int((y1-y0)//6)+1):
        extra_lights.append([ (cx0+cx1)/2, y0+1.5+k*6, ceil-.25 ])
        _ub((cx0+cx1)/2-.6,(cx0+cx1)/2+.6,y0+1.45+k*6,y0+1.55+k*6,ceil-.06,ceil,'canopy_white',False)
    # deux trémies : escalier qui descend vers +x jusqu'au couloir
    for (sx,sy) in ((ax,ay),(bx_,by_)):
        top=g+.06;xs=sx
        for i in range(n):
            ztop=top-(i+1)*rise
            _ub(xs+i*run,xs+(i+1)*run,sy-w/2,sy+w/2,floor-.05,max(ztop,floor),'stone')
        xe=xs+n*run
        _ub(xe,cx1,sy-w/2,sy+w/2,floor-.3,floor,'floor_tile')   # palier
        # parois de la trémie, du fond jusqu'au sol, et garde-corps autour de l'ouverture
        _ub(xs-t,cx0,sy-w/2-t,sy-w/2,floor,g-.02,'whitewash');_ub(xs-t,cx0,sy+w/2,sy+w/2+t,floor,g-.02,'whitewash')
        _ub(xs-t,xs,sy-w/2,sy+w/2,floor,g-.02,'whitewash')
        for side in (-1,1):
            yy=sy+side*(w/2+.05)
            _ub(xs,xe,yy-.03,yy+.03,g+.06,g+1.08,'metal_rail',False)
            _ub(xs,xe,yy-.04,yy+.04,g+1.0,g+1.08,'metal_dark',True)
            _ub(xs,xe,yy-.02,yy+.02,g-2.0,g+.06,'metal_rail',False)
            for k in range(int((xe-xs)//1.2)+1):_ub(xs+k*1.2,xs+k*1.2+.05,yy-.03,yy+.03,g,g+1.05,'metal_dark',True)
        _ub(xs-.05,xs+.01,sy-w/2,sy+w/2,g,g+1.08,'metal_dark',True)
        # main courante qui suit la pente dans la trémie
        for side in (-1,1):
            yy=sy+side*(w/2-.06)
            _rail((xs,yy,top+.9),(xe,yy,top-n*rise+.9),.05,'wood')
            for i in range(0,n,4):_ub(xs+i*run+.1,xs+i*run+.14,yy-.02,yy+.02,top-(i+1)*rise,top-i*rise+.9,'metal_dark',False)
        extra_lights.append([xs+n*run*.5,sy,g-1.2])
        label('PASSAGE SOUTERRAIN',xs-.2,sy,g+1.45,math.pi/2,.22,'paint_white')
        box(xs-.2,sy,g+1.45,.06,2.0,.36,'sign_blue',0,False)
        box(xs-.2,sy-1.0,g+.7,.06,.06,1.6,'metal_dark',0,False);box(xs-.2,sy+1.0,g+.7,.06,.06,1.6,'metal_dark',0,False)
(OUT/'extra_lights.json').write_text(json.dumps(extra_lights))
print('UNDERPASS',len(UNDERPASS),'lights',len(extra_lights),flush=True)
