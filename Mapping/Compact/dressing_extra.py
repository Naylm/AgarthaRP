# Catalogue s&box dressing that depends on buildings: door frames fitted to each real entrance,
# café terraces, bike racks, street cabinets and advertising boards on the pavement.
_xr=random.Random(4242)
def _loc(bb_x,bb_y,rot,u,v):
    return bb_x+math.cos(rot)*u-math.sin(rot)*v, bb_y+math.sin(rot)*u+math.cos(rot)*v
def _free(x,y,clear=.6):
    pt=_TPt(x,y)
    return not _roads.contains(pt) and _roads.distance(pt)>clear and not _waters.contains(pt) and _blds.distance(pt)>.15
frames=0
for i,e in enumerate(entries):
    dw,dh=e['width'],e['height'];rot=e['angle'];yaw=math.degrees(rot)
    if dw<=1.6:k=('wooden_door_frame_single_01a','wooden_door_frame_single_02a')[i%2]
    elif dw<=2.2:k=('wooden_door_frame_double_01a','wooden_door_frame_double_02a')[i%2]
    else:k='doorframe_double_metal_a'
    fx,fy=_loc(e['x'],e['y'],rot,0,-e['d']/2-.04)
    dress(k,fx,fy,e['door'][2],yaw,1.0,False,dh+.14,street=True,w=dw+.34,dp=.32);frames+=1
terr=racks=cabs=boards=0
byname={b['name']:b for b in plan['buildings']}
for idx,bb in enumerate(plan['buildings']):
    x,y=bb['center'];rot=bb['angle'];w,d=bb['w'],bb['d'];use=bb['use'];yaw=math.degrees(rot)
    if use in('cafe',) or (use=='commerce' and idx%4==0):
        for j,u in enumerate((-w*.3,-w*.1,w*.1,w*.3)):
            tx,ty=_loc(x,y,rot,u,-d/2-2.2)
            if _free(tx,ty,1.0):dress('tablerounda',tx,ty,H(tx,ty)+.17,None,1.0,True,.75,street=True);terr+=1
    if use in('school','station','civic','market','hospital','post') or idx%11==0:
        bx_,by_=_loc(x,y,rot,w/2-2.0,-d/2-1.6)
        if _free(bx_,by_,.8):
            dress('bike_rack',bx_,by_,H(bx_,by_)+.17,yaw,1.0,True,.8,long=True,street=True);racks+=1
            if _xr.random()<.6:
                mx,my=_loc(x,y,rot,w/2-2.0+_xr.uniform(-.5,.5),-d/2-1.15)
                dress('mountainbike',mx,my,H(mx,my)+.17,yaw,1.0,False,1.0,long=True,street=True)
    if idx%6==3:
        cx,cy=_loc(x,y,rot,-w/2+.6,-d/2-.55)
        if _free(cx,cy,.6):dress(('street_cabinet_small','street_cabinet_medium')[idx//6%2],cx,cy,H(cx,cy)+.17,yaw+180,1.0,True,1.25 if idx//6%2==0 else 1.45,long=True,street=True);cabs+=1
    if idx%9==4 and use not in('house','industrial','port'):
        ax,ay=_loc(x,y,rot,w/2+.0,-d/2-1.3)
        if _free(ax,ay,.9):
            dress(('advertising_board','advertising_board_bank','advertising_board_burger','advertising_board_orange')[idx%4],ax,ay,H(ax,ay)+.17,yaw+90,1.0,True,2.6,long=True,street=True);boards+=1
print('EXTRA DRESSING',{'frames':frames,'terraces':terr,'racks':racks,'cabinets':cabs,'boards':boards})
# fenêtres françaises modélisées (kit_francais.py) à la place des fenêtres anglaises du catalogue
for i_,(wx,wy,wz,wyaw,wwid,wh,*_mod) in enumerate(cat_windows):
    _a=math.radians(wyaw);kit_items.append({'m':_mod[0] if _mod else 'kf_fenetre_volets' if int(abs(wx*3+wy*5))%5<2 and wwid<1.62 else 'kf_fenetre','x':round(wx-math.cos(_a)*wwid/2,3),'y':round(wy-math.sin(_a)*wwid/2,3),'z':round(wz,3),'yaw':round(wyaw,2),
        'sx':round(wwid,4),'sz':round(wh,4),'tint':(1,1,1),'wv':_mod[2] if len(_mod)>2 else 'sandstone','fv':_mod[1] if len(_mod)>1 else ('white','green','blue','dark')[int(abs(wx+wy)//25)%4]})
for i_,(wx,wy,wz,wyaw,wwid,wh) in enumerate(shop_windows):dress(('windowframe_metal_a','windowframe_metal_b','windowframe_metal_c')[i_%3],wx,wy,wz,wyaw,1.0,False,wh,street=True,w=wwid,dp=.2)
print('CATALOGUE WINDOWS',len(cat_windows),'shop',len(shop_windows))
