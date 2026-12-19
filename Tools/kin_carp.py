"""A small common carp for the east embankment. Local axes in centimetres,
nose +X, right +Y, dorsal +Z. Cross sections, paired fins, barbels, gills,
and a separate lower lip are lofted about the same swimming spine.
"""
from pathlib import Path
from math import pi,cos,sin
from scipy.interpolate import PchipInterpolator
import numpy as np
import struct
ROOT=Path(__file__).resolve().parents[1]
X,Y,Z=np.eye(3)
def unit(v):return v/np.maximum(1e-7,np.linalg.norm(v,axis=-1,keepdims=True))
def linear(hexcode):
    val=np.array(list(bytes.fromhex(hexcode)))/255.
    return np.maximum(0.,((val+.055)/1.055)**2.4)
def profile():
    rows=np.array([
       [0.,1.42,1.03,-1.27],[.032,2.46,2.35,-.81],[.12,4.037,4.295,-.127],
       [.223,4.963,6.734,.318],[.34,5.081,7.53,.547],[.437,4.86,7.39,.672],
       [.536,4.218,6.777,.75],[.621,3.57,5.02,.689],[.763,2.677,3.782,.556],
       [.886,1.548,2.556,.71],[.983,.761,2.48,.946],[1.,.218,1.143,1.14]])
    return PchipInterpolator(rows[:,0],rows[:,1:],axis=0)
def make():
    surf=profile()
    V=[];F=[]
    def add(p,uv=(1.18,.0),color='fc9e43',fin=0.,lip=0.,shake=0.):
        i=len(V)
        V.append([*p,*uv,*(linear(color) if isinstance(color,str) else color),fin,lip,shake])
        return i
    def group(points,around=None,flip=False,inside=False):
        # Winding of the generator is right-handed. The engine consumes a
        # second index order, while stored shading normals point outwards.
        for a,b in zip(points,points[1:]):
            for j in range(len(a) if around else len(a)-1):
                k=(j+1)%len(a)
                for tri in ((a[j],b[j],b[k]),(a[j],b[k],a[k])):
                    F.append(tri[::-1] if flip else tri)
                    if inside:F.append(tri if flip else tri[::-1])
    def oval(center,radii,dye,n=12,m=7,**kw):
        grid=[]
        for t in np.linspace(-pi*.498,pi*.498,m):
            grid.append([add(center+radii*np.array([cos(t)*cos(a),cos(t)*sin(a),sin(t)]),
                color=dye,**kw) for a in np.arange(n)*(2*pi/n)])
        group(grid,True,True)
    def tube(line,thickness,dye,n=5,normal=X,**kw):
        grid=[]
        for i,p in enumerate(line):
            z=unit(line[min(i+1,len(line)-1)]-line[max(0,i-1)])
            v=unit(np.cross(z,normal)) if abs(z@normal)<.97 else unit(np.cross(z,Z))
            u=np.cross(v,z)
            h=thickness[i] if not np.isscalar(thickness) else thickness
            grid.append([add(p+h*(cos(a)*u+sin(a)*v),color=dye,**kw) for a in np.arange(n)*(2*pi/n)])
        group(grid,True,True)
    def at(t,a,out=0.):
        w,h,c=surf(t)
        return np.array([20.-t*42.,(w+out)*cos(a),c+(h+out)*sin(a)])
    skin=[]
    for t in np.linspace(0.,1.,38):
        row=[]
        for i in range(32):
            a=i*(pi/16.)
            y=sin(a)
            shade=.87+.13*y
            base=np.array([shade,shade*.92,shade*.785])
            lip=-(1.-min(1.,t*8))*(.5-.5*y)
            row.append(add(at(t,a),(t,y),base,lip=lip))
        skin.append(row)
    group(skin,True)
    # A small, dark recessed mouth with external peach-coloured lips.
    center=20.*X-1.28*Z
    oval(center,[.18,1.581,.982],'43160f',lip=-.421)
    for k in (-1,1):
        v=[center+.138*X+1.535*cos(a)*Y+k*1.04*sin(a)*Z for a in np.linspace(0,pi,15)]
        tube(v,.283 if k==-1 else .24,'eb8242',7,lip=-1. if k<0 else .172)
    for d in (-1,1):
        # A gold iris, dark pupil and catch-light on either side.
        eye=14.933*X+4.03*Y*d+1.218*Z
        oval(eye,[1.083,.347,.957],'a95124')
        oval(eye+Y*d*.186,[.865,.282,.778],'fabf59')
        oval(eye+Y*d*.337+X*.145,[.632,.311,.595],'151526')
        oval(eye+Y*d*.59+X*.331+Z*.197,[.156,.105,.125],'f4f5d9',8,5)
        # Gill cover follows the curved flank from belly to crown.
        for extra,key in ((0.,'a54b2c'),(.0038,'ffe19c')):
            curve=[]
            for a in np.linspace(-1.21,1.19,16):
                p=at(.227-.059*(a+.213)**2+extra,a,.073)
                curve.append(p*np.array([1.,d,1.]))
            tube(curve,.066,key,4,normal=Y)
        for j in (0,1):
            v=[X*(19.854-1.373*j-2.31*t*t)+d*Y*(1.33+.93*j+2.7*t)+Z*(-1.26-1.64*t-1.24*t*t-.11*j)
                for t in np.linspace(0,1,9)]
            tube(v,np.linspace(.139,.039,9),'d18347',4,normal=Z,lip=-.341,shake=.19)
    # Continuous fin membranes. Flex the paired paddles at their base.
    def fin(edge,ray,start,number,span,colour,outline,plane):
        g=[]
        for i,u in enumerate(np.linspace(0,1,number)):
            row=[]
            for j,t in enumerate(np.linspace(0,1,span)):
                p=ray(u,t)
                row.append(add(p,(1.42+u*.19,t),color=colour,
                        fin=t*start,shake=t*edge))
            g.append(row)
        # Duplicate the underside so it receives the opposite normal.
        group(g)
        back=[]
        for row in g:
            ids=[]
            for i in row:
                q=V[i].copy();q[0]-=plane[0]*.061;q[1]-=plane[1]*.061;q[2]-=plane[2]*.061
                ids.append(len(V));V.append(q)
            back.append(ids)
        group(back,flip=True)
        for u in np.linspace(.0,1,6):
            line=[ray(u,t) for t in np.linspace(0,1,7)]
            n=len(V)
            tube(line,np.linspace(.113,.046,7),outline,4,normal=plane)
            for a in range(len(line)):
                for k in range(4):
                    V[n+4*a+k][-3]=start*a/6.
                    V[n+4*a+k][-1]=edge*a/6.
    def tail(u,t):
        high=1.-2.*u
        root=np.array([-18.827,0.,.802+2.241*high])
        tip=np.array([-26.-7.315*(abs(high)**1.516),.42*sin(u*11),1.128+10.432*high+.748*high*high])
        return (1-t)*root+t*tip+.693*t*Y*sin(u*4+t)
    fin(.64,tail,0.,21,7,'f38d4a','fcc26c',Y)
    def dorsal(u,t):
        x=.318+.42*u
        p=at(x,pi/2.)-.57*Z
        target=p-X*(3.67+1.8*(1.-u))+Z*(1.472+4.399*(1.-u)**2.33+1.141*sin(pi*u))
        return (1.-t)*p+target*t+Y*.496*sin(3.25*t)*t
    fin(.45,dorsal,0.,18,5,'f4a459','ffdc95',Y)
    def aft(u,t):
        point=at(.57+.111*u,-pi/2.)+.853*Z
        return point+X*(-3.811-2.609*u)*t-Z*(1.334+2.744*(1.-u))*t
    fin(.53,aft,0.,8,5,'f39b4b','ffd283',Y)
    for d in (-1,1):
        for j in (0,1):
            def paddle(u,t):
                a=at(.261+.198*j+.086*u,-.415-.526*j)
                a*=np.array([1.,d,1.])
                b=5.328+1.466*sin(u*pi)
                return a-.49*d*Y+(X*(-4.836-4.14*u)+d*Y*(b-4.711*u)+Z*(-.3-4.83*u))*t*(1.-j*.31)
            fin(.64,paddle,float(d),9,6,'e38449','fdd6a3',Z)
    v=np.array(V)
    tri=np.array(F)
    f=v[tri,:3]
    normals=np.zeros_like(v[:,:3])
    face=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])
    for k in range(3):np.add.at(normals,tri[:,k],face)
    normals=unit(normals)
    assert np.isfinite(normals).all()
    assert normals[32*13,1]>.98 and normals[32*13+8,2]>.97
    return np.c_[v[:,:3],normals,v[:,3:]],tri
def export():
    v,f=make()
    dest=ROOT/'Content/River/Data/Carp.bin'
    assert v.shape[1]==14 and np.isfinite(v).all()
    # Keep a normal DCC winding in the study, reverse for UE's left-handed faces.
    dest.write_bytes(struct.pack('<4sii',b'FIN1',len(v),len(f))+v.astype('<f4').tobytes()+f[:,::-1].astype('<i4').tobytes())
    print(dest,v.shape,f.shape,dest.stat().st_size)
if __name__=='__main__':export()
