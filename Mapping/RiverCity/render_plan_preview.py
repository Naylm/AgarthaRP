"""Render readable top-down image from actual generated terrain/road/footprint data."""
import json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).parent;out=root/'generated'
p=json.loads((out/'plan.json').read_text())
img=Image.new('RGB',(1800,1620),'#1e2d31');draw=ImageDraw.Draw(img)
def font(size,bold=False):
    for path in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','C:/Windows/Fonts/arial.ttf']:
        try:return ImageFont.truetype(path,size)
        except OSError:pass
    return ImageFont.load_default()
title=font(43,True);label=font(23,True);sub=font(19)
def pos(q):return (900+q[0]*.59,814-q[1]*.59)
draw.text((55,35),'AGARTHA ESTUAIRE',fill='#f3eee1',font=title)
draw.text((57,90),'Plan réel du prototype 0.3 — topographie, routes, bâtiments et espaces publics',fill='#b9ccc9',font=sub)
layers=[('water','#527f93'),('land','#78866e'),('park','#55765a'),('plaza','#bfb49c'),('yard','#999898'),('parking','#687174'),('promenade','#b8b0a0'),('walk','#adad9f'),('road','#424e55'),('bridge','#778890')]
for k,c in layers:
 for s in p['surfaces'].values():
    for tri in s.get(k,[]):draw.polygon([pos(t) for t in tri],fill=c)
for b in p['buildings']:
    x,y=b['center'];a=b['angle'];w=b['w'];h=b['d'];c,s=math.cos(a),math.sin(a);pts=[(x+u*c-v*s,y+u*s+v*c)for u,v in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]]
    color='#e3c9a5' if b['district']=='Centre historique' else '#c2b9a8' if b['district']!='Industrie' else '#acabad'
    draw.polygon([pos(t) for t in pts],fill=color)
# named areas at broad, readable position; not claims of geographic Nantes.
for txt,xy in [('CENTRE HISTORIQUE',(-430,520)),('QUARTIERS NORD',(-290,805)),('RIVE EST',(875,510)),('ÎLE D’AGARTHA',(-170,-120)),('INDUSTRIE',(-700,-560)),('RIVE SUD',(250,-675)),('CAMPAGNE',(100,-980))]:
    x,y=pos(xy);bb=draw.textbbox((0,0),txt,font=label);w=bb[2];h=bb[3]
    draw.rounded_rectangle((x-w/2-9,y-h/2-5,x+w/2+9,y+h/2+8),radius=6,fill='#273739')
    draw.text((x-w/2,y-h/2-1),txt,font=label,fill='#f4f0e2')
# Marker legend and scale. Coordinates reflect exactly 200 m in the generated plan.
draw.line((62,1530,180,1530),fill='#e9e9dc',width=4);draw.line((62,1522,62,1538),fill='#e9e9dc',width=3);draw.line((180,1522,180,1538),fill='#e9e9dc',width=3);draw.text((62,1545),'200 m',font=sub,fill='#e9e9dc')
for i,(txt,col) in enumerate([('Fleuve','#527f93'),('Voirie','#424e55'),('Ponts','#778890'),('Bâti','#e3c9a5'),('Parcs','#55765a')]):
    x=310+i*270;draw.rectangle((x,1530,x+28,1558),fill=col);draw.text((x+38,1531),txt,font=sub,fill='#e9e9dc')
img.save(out/'plan_overview.jpg',quality=90)
