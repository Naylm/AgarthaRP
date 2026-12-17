"""Generate deterministic, tileable ORIGINAL prototype PBR textures (not photoscans)."""
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(__file__).parent / "generated" / "materials"
SIZE = 1024
Y, X = np.mgrid[:SIZE, :SIZE] / SIZE
rng = np.random.default_rng(20261217)

def noise(octaves=(4, 12, 32, 96), weights=(.4,.28,.2,.12)):
    # Periodic bilinear interpolation with smoothstep; tile seams match.
    result = np.zeros_like(X)
    for k,w in zip(octaves,weights):
        grid = rng.random((k,k))
        x,y=X*k,Y*k; ix,iy=x.astype(int),y.astype(int)
        fx,fy=x-ix,y-iy; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy)
        result += w*((1-fx)*(1-fy)*grid[iy%k,ix%k]+fx*(1-fy)*grid[iy%k,(ix+1)%k]+(1-fx)*fy*grid[(iy+1)%k,ix%k]+fx*fy*grid[(iy+1)%k,(ix+1)%k])
    return result-.5

def save(name, color, height, rough, strength=1):
    OUT.mkdir(parents=True,exist_ok=True)
    def write(suffix,img):
        Image.fromarray(np.uint8(np.clip(img,0,1)*255)).save(OUT / f"{name}_{suffix}.png")
    write("color",color)
    dx=(np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*strength
    dy=(np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*strength
    normal=np.stack([-dx,-dy,np.ones_like(dx)],axis=-1)
    normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    write("normal",normal*.5+.5)
    write("rough",rough)

def color(base,n):
    return np.array(base)[None,None,:]+n[:,:,None]

for name,base,roughness,detail in [
    ("asphalt",(.21,.22,.23),.88,.75),
    ("concrete",(.52,.52,.49),.83,.40),
    ("plaster",(.73,.68,.59),.74,.22),
    ("roof",(.26,.26,.25),.91,.65),
    ("soil",(.25,.32,.19),.94,.85),
    ("wood",(.42,.29,.19),.66,.35)
]:
    n=noise(); grain=rng.normal(0,.028,(SIZE,SIZE))
    if name=="wood":
        n+=np.sin(2*np.pi*(X*36+noise()*3))*.055
    if name=="asphalt":
        n=n*.42+rng.choice([0,.16,-.09],size=(SIZE,SIZE),p=[.88,.06,.06])
    if name=="roof":
        row=(Y*12).astype(int);u=(X*8+.5*(row%2))%1;v=Y*12%1;n=n*.25+.16*v-.32*((v<.04)|(u<.025))
    if name=="plaster":n+=noise((55,150,380),(.23,.18,.16))+grain*2
    if name=="wood":n-=.22*((X*8%1)<.022)
    h=n+grain
    save(name,color(base,n*(.22 if name=='asphalt' else .39)+grain*detail),h,np.clip(roughness+n*.25,0,1),2.5*detail)

# Running bond brick, 4x8 per repeat, mortar recessed.
row=np.floor(Y*8).astype(int); bx=(X*4+(row%2)*.5)%1; by=(Y*8)%1
mortar=(np.minimum.reduce([bx,1-bx,by,1-by])<.045)
n=noise(); brick=rng.uniform(-.08,.08,(8,4))
value=brick[row%8, np.floor((X*4+(row%2)*.5)%4).astype(int)]
col=color((.53,.28,.19),n*.23+value)
col[mortar]=color((.53,.52,.47),n*.2)[mortar]
save("brick",col,np.where(mortar,-.18,.15+n*.15),np.where(mortar,.95,.79)+n*.06,3.0)

# Concrete sidewalk pavers, broad joints and per-stone variation.
px=X*4%1; py=Y*4%1; joint=np.minimum.reduce([px,1-px,py,1-py])<.025
n=noise(); tint=rng.uniform(-.045,.045,(4,4))[np.floor(Y*4).astype(int),np.floor(X*4).astype(int)]
col=color((.59,.57,.53),n*.27+tint); col[joint]=(.32,.33,.31)
save("paving",col,np.where(joint,-.13,n*.16),.83+n*.14,3)
print(f"Generated {len(list(OUT.glob('*.png')))} original PBR maps in {OUT}")
