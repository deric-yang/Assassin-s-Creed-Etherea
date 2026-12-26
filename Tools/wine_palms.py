"""Review individual finger meshes around a stem in cup space, in cm.
Use unbound surfaces and triangle depth sorting for overlapping finger sections.
Outputs belong to QA only.
"""
from wine_hold import *
from PIL import Image, ImageDraw
from math import pi
import sys

def sample(v,f,spin,base):
    u=turn(2,spin)@turn(1,.166)
    v=(v@u.T)*12.
    x0,y0=base
    x=v[:,0]+x0
    y=-v[:,2]+y0
    q=v[:,1]
    light=np.array([.494,-.618,.61])
    a=v[f[:,2]]-v[f[:,1]]
    b=v[f[:,0]]-v[f[:,1]]
    normal=unit(np.cross(a,b))
    brightness=abs(normal@light)*.7+.3
    return np.stack([x,y],axis=1)[f],q[f].mean(axis=1),brightness

def display(tag,names,version='MienStem'):
    w=220
    h=158
    img=Image.new('RGB',(4*w,len(names)*h),(27,30,34))
    d=ImageDraw.Draw(img)
    for j,k in enumerate(names):
        BASIS[k]=contact(k)
        raw=Rig(k,'Mien')
        r=Rig(k,version)
        axes=np.array([-1.,1.,1.])
        v=(r.v-r.P['hand_r'])*axes*100.-[9.8,.9,-1.2]
        p=(raw.v-raw.P['hand_r'])*axes*100.
        tip=flat(k,'r',p)[:,0]
        amt=r.weight(['hand_r'])
        f=r.tri[(amt[r.tri].min(axis=1)>.49)&(tip[r.tri].min(axis=1)>.12)]
        for i in range(4):
            x=w*i
            y=h*j
            xy,z,c=sample(v,f,(i-.35)*pi*.5,(x+119,y+72))
            for node in np.argsort(z)[::-1]:
                color=np.array([233,188,151])*c[node]
                d.polygon([tuple(point) for point in xy[node]],tuple(color.astype(int)))
            d.line([(x+119,y+22),(x+119,y+124)],fill=(61,129,133))
            d.text((x+4,y+5),k,(246,236,214))
    img.save(ROOT/'QA/Eaves'/('Fingers'+tag+'.png'))

if __name__=='__main__':display(sys.argv[1],sys.argv[2:] or CERAMIC)
