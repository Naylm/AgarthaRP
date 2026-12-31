# Ciels HDRI Poly Haven (CC0) : écrête le disque solaire (le soleil du moteur fait les ombres et les reflets) et écrit /tmp/hdri/ciel_*.exr
import bpy,numpy as np
sc=bpy.context.scene;st=sc.render.image_settings;st.file_format='OPEN_EXR';st.color_depth='16';st.exr_codec='ZIP';sc.view_settings.view_transform='Standard'
for f,n in (('kloofendal_48d_partly_cloudy_puresky_4k','ciel_jour'),('qwantani_sunset_puresky_2k','ciel_couchant'),('qwantani_night_puresky_2k','ciel_nuit')):
    im=bpy.data.images.load(f'/tmp/hdri/{f}.exr');w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(-1,4);a[:,:3]=np.minimum(a[:,:3],40)
    o=bpy.data.images.new(n,w,h,float_buffer=True);o.colorspace_settings.name='Linear Rec.709';o.pixels.foreach_set(a.ravel());o.filepath_raw=f'/tmp/hdri/{n}.exr';o.save_render(f'/tmp/hdri/{n}.exr',scene=sc)
    b=bpy.data.images.load(f'/tmp/hdri/{n}.exr');c=np.empty(w*h*4,np.float32);b.pixels.foreach_get(c);print('HD',n,abs(c.reshape(-1,4)[:,:3]-a[:,:3]).mean(),a[:,:3].mean())

# Nuit d'Estuaire : dégradé bleu nuit, voile de nuages du HDRI, Voie lactée, 7 000 étoiles et une lune placée à l'azimut du soleil de jour
# (EstuaireDayNight fait venir la lumière de la nuit du même endroit). Valeurs directement en lumière finale : gain 1 la nuit.
def lire(p):
    i=bpy.data.images.load(p);w,h=i.size;a=np.empty(w*h*4,np.float32);i.pixels.foreach_get(a);return a.reshape(h,w,4)
W,Hh=4096,2048;r=np.random.default_rng(12)
j=lire('/tmp/hdri/kloofendal_48d_partly_cloudy_puresky_4k.exr')[...,:3].mean(-1);jy,jx=np.unravel_index(j.argmax(),j.shape);az=jx/j.shape[1];print('SOLEIL azimut',round(az,4),'hauteur',round(jy/j.shape[0]*180-90,1))
v=(np.arange(Hh)+.5)/Hh;el=(v-.5)*np.pi;u=(np.arange(W)+.5)/W*2*np.pi;U_,E_=np.meshgrid(u,el);D=np.stack([np.cos(E_)*np.cos(U_),np.cos(E_)*np.sin(U_),np.sin(E_)],-1)
s=np.clip(np.sin(E_),0,1)[...,None];ciel=np.array((.0075,.0125,.030),np.float32)*(1-s)**1.0*1.6+np.array((.0022,.0045,.0135),np.float32);ciel=ciel+np.array((.020,.012,.006),np.float32)*np.exp(-np.clip(E_,0,9)*11)[...,None]
n=lire('/tmp/hdri/qwantani_night_puresky_2k.exr')[...,:3].mean(-1);n=np.kron(n,np.ones((2,2),np.float32));n=n/np.median(n[Hh//2:]);nu=np.clip((n-1.15)/1.6,0,1);nu=(nu+np.roll(nu,1,0)+np.roll(nu,1,1)+np.roll(nu,-1,0)+np.roll(nu,-1,1))/5*(E_>0)*.35
g=np.array((.35,-.55,.76));g/=np.linalg.norm(g);b=np.exp(-(D@g/.17)**2);q=np.fft.irfft2(np.fft.rfft2(r.normal(size=(Hh,W)))/(1e-4+np.hypot(np.fft.fftfreq(Hh)[:,None],np.fft.rfftfreq(W)[None,:]*2))**1.5,s=(Hh,W));q/=q.std()
ciel=ciel+(b*np.clip(.55+.38*q,0,2))[...,None]*np.array((.0075,.0080,.0105),np.float32)
N=7000;d=r.normal(size=(N,3));d[4000:]-=(d[4000:]@g)[:,None]*g*.80;d/=np.linalg.norm(d,axis=1)[:,None];d=d[d[:,2]>.03];I=np.minimum(.035*(1-r.random(len(d)))**-.85,3.2)*np.clip(d[:,2]*5,.2,1);T=np.array([(1,.82,.62),(1,.95,.88),(.82,.90,1),(.70,.82,1)])[r.integers(4,size=len(d))]
xs=(np.arctan2(d[:,1],d[:,0])%(2*np.pi))/(2*np.pi)*W;ys=(np.arcsin(d[:,2])/np.pi+.5)*Hh;ET=np.zeros((Hh,W,3),np.float32)
for x,y,i,t in zip(xs,ys,I,T):
    R=1 if i<.6 else 2
    for dy in range(-R,R+1):
        for dx in range(-R,R+1):
            Y,X=int(y)+dy,int(x)+dx;w_=np.exp(-((X+.5-x)**2+(Y+.5-y)**2)/(.42 if R==1 else .9))
            if 0<=Y<Hh:ET[Y,X%W]+=i*w_*t
ME=np.radians(36);A=az*2*np.pi;m=np.array((np.cos(ME)*np.cos(A),np.cos(ME)*np.sin(A),np.sin(ME)));an=np.arccos(np.clip(D@m,-1,1));Rl=np.radians(.62);dq=np.clip((Rl-an)/np.radians(.06),0,1)
e1=np.cross(m,(0,0,1));e1/=np.linalg.norm(e1);e2=np.cross(e1,m);lx,ly=D@e1/Rl,D@e2/Rl;mer=1-.32*sum(np.exp(-((lx-a)**2+(ly-c)**2)/s_) for a,c,s_ in ((-.35,.35,.09),(.2,.4,.05),(-.1,-.05,.10),(.45,0,.04),(-.5,-.2,.05)))
lune=(dq*mer)[...,None]*np.array((2.6,2.5,2.25))+(.055*np.exp(-an/np.radians(2.2))+.012*np.exp(-an/np.radians(11)))[...,None]*np.array((.8,.9,1.1))
nuage=nu[...,None]*(np.array((.010,.013,.021))+.05*np.exp(-an/np.radians(9))[...,None])
c=(ciel+ET)*(1-.85*nu[...,None])*(1-dq[...,None])+nuage+lune*(1-.6*nu[...,None]);c=np.where((E_<0)[...,None],np.array((.006,.008,.013)),c).astype(np.float32)
o=bpy.data.images.new('nuit',W,Hh,float_buffer=True);o.colorspace_settings.name='Linear Rec.709';o.pixels.foreach_set(np.concatenate([c,np.ones((Hh,W,1),np.float32)],-1).ravel());o.save_render('/tmp/hdri/ciel_nuit.exr',scene=sc);print('NUIT',c.mean(),c.max())
from PIL import Image
Image.fromarray((np.clip(c[::-1]*3,0,1)**(1/2.2)*255).astype(np.uint8)[:1100]).resize((2048,550)).save('/tmp/tx.jpg',quality=92);k=c[::-1];yy=int((.5-ME/np.pi)*Hh);xx=int(az*W);xx=min(max(xx,350),W-350);Image.fromarray((np.clip(k[yy-220:yy+220,xx-350:xx+350]*3,0,1)**(1/2.2)*255).astype(np.uint8)).save('/tmp/lune.png')
