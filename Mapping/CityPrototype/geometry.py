"""Small deterministic mesh builder. All geometry is in metres, Z-up."""
import math
from mathutils import Vector
class Batch:
    def __init__(self):self.v=[];self.f=[];self.mat=[];self.uv=[]
    # Materials that carry a picture (road signs, clock, flags, poster columns) keep a 0..1 mapping;
    # every other face without explicit UVs gets a world-scale planar projection (2 m per tile), so
    # columns, roofs, ramps and caps are no longer stretched.
    IMAGE_PREFIXES=('sg_','clock','flag','poster','logo')
    def face(self,inds,mat,uv=None,tile=2):
        self.f.append(tuple(inds)); self.mat.append(mat)
        if uv is None and not str(mat).startswith(self.IMAGE_PREFIXES) and len(inds)>=3:
            uv=self._planar(inds,tile)
        self.uv.append(uv or [(0,0),(1,0),(1,1),(0,1)][:len(inds)])
    def _planar(self,inds,tile):
        p=[self.v[i] for i in inds];a,b,c=p[0],p[1],p[2]
        ux,uy,uz=b[0]-a[0],b[1]-a[1],b[2]-a[2];vx,vy,vz=c[0]-a[0],c[1]-a[1],c[2]-a[2]
        n=(abs(uy*vz-uz*vy),abs(uz*vx-ux*vz),abs(ux*vy-uy*vx))
        nx,ny,nz=uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx;ln=math.sqrt(nx*nx+ny*ny+nz*nz) or 1;hl=math.hypot(nx,ny)
        if .17<abs(nz)/ln<.985 and hl>1e-9:
            # pan incliné : rangs horizontaux, pente réelle ; tuiles et ardoises suivent chaque versant (croupes comprises)
            hx,hy=-ny/hl,nx/hl;sx,sy,sz=-nx*nz/(ln*hl),-ny*nz/(ln*hl),hl/ln
            if sz*nz<0:sx,sy,sz=-sx,-sy,-sz
            return [((q[0]*hx+q[1]*hy)/tile,(q[0]*sx+q[1]*sy+q[2]*sz)/tile) for q in p]
        if n[2]>=n[0] and n[2]>=n[1]:return [(q[0]/tile,q[1]/tile) for q in p]
        # vertical face: horizontal axis follows the face direction, vertical axis is world Z
        hx,hy=(1,0) if n[1]>=n[0] else (0,1)
        return [((q[0]*hx+q[1]*hy)/tile,q[2]/tile) for q in p]
    def box(self,x,y,z,w,d,h,mat,tile=2):
        if min(w,d,h)<=0:return
        a=len(self.v);self.v.extend([(x+sx*w/2,y+sy*d/2,z+sz*h/2) for sx,sy,sz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]])
        for f,(u,v) in [((0,3,2,1),(d,w)),((4,5,6,7),(w,d)),((0,1,5,4),(w,h)),((1,2,6,5),(d,h)),((2,3,7,6),(w,h)),((3,0,4,7),(d,h))]:
            self.face([a+i for i in f],mat,[(0,0),(u/tile,0),(u/tile,v/tile),(0,v/tile)])
    def cylinder(self,x,y,z,r,h,mat,n=12,r2=None):
        r2=r if r2 is None else r2; a=len(self.v)
        for zz,rr in [(z-h/2,r),(z+h/2,r2)]:
            self.v += [(x+rr*math.cos(2*math.pi*i/n),y+rr*math.sin(2*math.pi*i/n),zz) for i in range(n)]
        img=str(mat).startswith(self.IMAGE_PREFIXES);arc=2*math.pi*max(r,r2)/n/2;H=h/2
        for i in range(n):
            j=(i+1)%n
            # sides unrolled at real scale (2 m per tile); picture materials wrap once around
            uv=[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)] if img else [(i*arc,(z-h/2)/2),((i+1)*arc,(z-h/2)/2),((i+1)*arc,(z+h/2)/2),(i*arc,(z+h/2)/2)]
            self.face([a+i,a+j,a+n+j,a+n+i],mat,uv)
        # triangles for cap UV lengths and deterministic tessellation
        self.v.extend([(x,y,z-h/2),(x,y,z+h/2)])
        for i in range(n):
            j=(i+1)%n;self.face([a+2*n,a+j,a+i],mat);self.face([a+2*n+1,a+n+i,a+n+j],mat)
    def crown(self,x,y,z,rx,ry,rz,mat,n=9):
        # Ellipsoidal low-poly canopy, unlike box foliage; flat shading gives visible variation.
        a=len(self.v); self.v.append((x,y,z-rz))
        for ring in range(1,5):
            phi=math.pi*ring/5
            for i in range(n):
                t=2*math.pi*i/n
                self.v.append((x+rx*math.sin(phi)*math.cos(t),y+ry*math.sin(phi)*math.sin(t),z-rz*math.cos(phi)))
        self.v.append((x,y,z+rz))
        for i in range(n):
            j=(i+1)%n;self.face([a,a+1+j,a+1+i],mat)
            for k in range(3):self.face([a+1+k*n+i,a+1+k*n+j,a+1+(k+1)*n+j,a+1+(k+1)*n+i],mat)
            self.face([a+1+3*n+i,a+1+3*n+j,a+1+4*n],mat)
    def wedge_roof(self,x,y,z,w,d,rise,mat):
        a=len(self.v);self.v.extend([(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z),(x-w/2,y,z+rise),(x+w/2,y,z+rise)])
        for f in [(0,1,5,4),(4,5,2,3),(0,4,3),(1,2,5),(0,3,2,1)]:self.face([a+i for i in f],mat)
    def ramp(self,x,y,zlo,zhi,w,d,mat,along_y=True):
        a=len(self.v); pts=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
        self.v.extend([(x+px,y+py,-.12) for px,py in pts]);self.v.extend([(x+px,y+py,zlo if (py<0 if along_y else px<0) else zhi) for px,py in pts])
        for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:self.face([a+i for i in f],mat)
    def add(self,other,x=0,y=0,z=0,rot=0,scale=1):
        a=len(self.v);c=math.cos(rot)*scale;s=math.sin(rot)*scale
        self.v.extend([(x+c*vx-s*vy,y+s*vx+c*vy,z+scale*vz) for vx,vy,vz in other.v])
        self.f.extend(tuple(i+a for i in f) for f in other.f);self.mat.extend(other.mat);self.uv.extend(other.uv)
    def mesh(self,name,materials=None,collection=None):
        import bpy
        m=bpy.data.meshes.new(name);m.from_pydata(self.v,[],self.f);m.update()
        o=bpy.data.objects.new(name,m);(collection or bpy.context.scene.collection).objects.link(o)
        if materials:
            names=sorted(set(self.mat)); slots={n:i for i,n in enumerate(names)}
            for n in names:m.materials.append(materials[n])
            uv=m.uv_layers.new(name='UVMap')
            # foreach_set avoids per-loop UV writes on the city mesh
            for i,p in enumerate(m.polygons):p.material_index=slots[self.mat[i]]
            uv.data.foreach_set('uv',[c for face in self.uv for point in face for c in point])
        return o
    @property
    def triangles(self):return sum(len(f)-2 for f in self.f)
