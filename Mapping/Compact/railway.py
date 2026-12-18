# Voie ferrée au nord de la ville (zone libre mesurée : y = 505, x de -240 à 272), gare d'Estuaire
# avec quai, abri et locomotive du catalogue ; voitures garées sur les parkings.
RY=505.0;RX0,RX1=-238.0,270.0;G_=1.435
x=RX0
while x<RX1:
    x1=min(x+10,RX1);xc=(x+x1)/2;h=H(xc,RY)
    box(xc,RY,h+.075,x1-x,4.2,.35,'grey',0,True)
    for side in (-1,1):box(xc,RY+side*(G_/2+.035),h+.25+.16+.075,x1-x,.07,.15,'metal_rail',0,False)
    x=x1
x=RX0+.3
while x<RX1:
    box(x,RY,h_:=H(x,RY)+.25+.08,.24,2.6,.16,'wood',0,False);x+=.65
# quai de 120 m côté nord, 55 cm au-dessus du rail, bande d'éveil jaune
PX0,PX1=-30.0,90.0;PY0,PY1=RY+1.75,RY+5.75
x=PX0
while x<PX1:
    x1=min(x+10,PX1);xc=(x+x1)/2;h=H(xc,RY)
    box(xc,(PY0+PY1)/2,h+.2,x1-x,PY1-PY0,.9,'paving',0,True)
    box(xc,PY0+.35,h+.655,x1-x,.5,.012,'paint_yellow',0,False)
    box(xc,PY0+.03,h+.5,x1-x,.06,.6,'stone',0,False)
    x=x1
hq=H(30,RY)+.65
dress('eurorp_bus_stop',10,PY0+2.6,hq,0,1.0,True,2.6,long=True,street=True)
dress('eurorp_bus_stop',50,PY0+2.6,hq,0,1.0,True,2.6,long=True,street=True)
for bxx in (-10,25,70):dress('old_bench',bxx,PY0+3.2,hq,0,1.0,True,.9,long=True,street=True)
for lx in range(-25,90,15):dress('street_lamp_short',lx,PY1-.4,hq,-90,1.0,True,4.6,arm=True,street=True)
for bx_ in (-20,40,80):dress('eurorp_bin',bx_,PY1-.8,hq,0,1.0,True,1.05,street=True)
label("GARE D'ESTUAIRE",30,PY1-.2,hq+3.2,0,.5,'paint_white')
box(30,PY1-.15,hq+3.2,7.5,.08,.8,'sign_blue',0,False)
for sx in (26.5,33.5):box(sx,PY1-.15,hq+1.4,.1,.1,2.8,'metal_dark',0,True)
# accès au quai depuis la ville : rampe douce et allée
box(PX0-4,(PY0+PY1)/2,H(PX0-4,RY)+.1,8,PY1-PY0,.2,'paving',0,True)
dress('train_dv12',35,RY,H(35,RY)+.41,0,1.0,True,4.3,long=True,street=True)
# voitures garées sur les parkings du plan
_CARS=['vista_car','vista_car','vista_car','vista_pickup','covered_car']
from shapely.geometry import Polygon as _CP,Point as _CPt
from shapely.ops import unary_union as _CU
_park=_CU([_CP(t).buffer(.02) for ls_ in plan['surfaces'].values() for t in ls_.get('parking',[]) if _CP(t).area>1e-6])
_cr=random.Random(77);ncar=0
for g in getattr(_park,'geoms',[_park]):
    if g.area<20:continue
    m=list(g.minimum_rotated_rectangle.exterior.coords)
    e1=(m[1][0]-m[0][0],m[1][1]-m[0][1]);e2=(m[2][0]-m[1][0],m[2][1]-m[1][1])
    L1,L2=math.hypot(*e1),math.hypot(*e2)
    u=e1 if L1>=L2 else e2;Lu=max(L1,L2);Lv=min(L1,L2);ux,uy=u[0]/Lu,u[1]/Lu;vx,vy=-uy,ux
    cx,cy=g.centroid.x,g.centroid.y
    rows=[0.0] if Lv<9 else [-Lv/4,Lv/4]
    for rv in rows:
        k=-Lu/2+1.4
        while k<Lu/2-1.4:
            px,py=cx+ux*k+vx*rv,cy+uy*k+vy*rv
            if g.buffer(-1.0).contains(_CPt(px,py)) and _cr.random()<.6:
                kind=_cr.choice(_CARS)
                # rangées : voitures en épi perpendiculaires à l'allée ; une seule file : en long
                yaw=math.degrees(math.atan2(uy,ux))+(90 if len(rows)>1 else 0)+_cr.choice((0,180))
                dress(kind,px,py,H(px,py)+.05,yaw,1.0,True,1.85 if kind=='vista_pickup' else 1.5,long=True,street=True);ncar+=1
            k+=2.7 if len(rows)>1 else 5.6
print('RAILWAY',round(RX1-RX0),'m, cars',ncar,flush=True)
