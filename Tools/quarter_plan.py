"""Offline neighbourhood ledgers. Mutable objects have explicit seats.
Runtime never evaluates the layouts or samples the terrain mesh.
"""
from math import atan2, degrees, hypot, sin, cos, radians, isfinite
from collections import Counter
from pathlib import Path
import sys
from dataclasses import dataclass, field
import re
ROOT=Path(__file__).resolve().parents[1]
U=(1.,1.,1.)

def real(x):
    assert isfinite(x)
    return ('%.6f'%x).rstrip('0').rstrip('.') if abs(x)>.0000005 else '0'

def polar(x,y,a,d,v=0.):
    c=cos(radians(a));s=sin(radians(a))
    return x+c*d-s*v,y+s*d+c*v

@dataclass
class Ward:
    layer:int=0
    rows:list=field(default_factory=list)
    def enter(self,k):
        # 0 surface, 1 undercroft, 2 passage shared with both.
        self.layer=k

    def row(self,op,key,p,yaw,sz,h=0,r=0,flag=1,pitch=0,roll=0):
        assert re.fullmatch(r'[a-zA-Z0-9_\-]+',key)
        assert min(sz)>0 and len(p)==len(sz)==3
        data=(*p,yaw,pitch,roll,*sz,h,r,self.layer,int(flag))
        self.rows.append(' '.join([op,key,*map(real,data)]))

    def solid(self,p,size,yaw=0,pitch=0,view=False,name='-'):
        self.row('box',name,p,yaw,size,flag=view,pitch=pitch)

    def bay(self,key,p,yaw=0,scale=U,h=0,r=78,shadow=True,pitch=0,roll=0,ash=0,listener=False):
        # Bit zero permits shadow casting. Optional bits 1..3 choose a
        # display for pending / public / private endings to the ship story.
        # Visibility never changes the collision rows or actor indices.
        assert 0<=ash<=7 and (not ash or self.layer==1)
        # A tagged paper figure may turn only after it has left the view.
        assert not listener or (h>0 and self.layer==1 and not ash)
        flags=int(shadow)|(ash<<1)|(int(listener)<<4)
        self.row('bay',key,p,yaw,scale,h,r,flags,pitch,roll)

    def lanterns(self,p,lm,r,color=(1.,.348,.112)):
        assert self.layer==0 and 6.4<=r<=17.
        self.row('lamp','Spill',p,0,color,lm*(.856 if r>12. else .562),r)

    def lamp(self,p,color=(1.,.294,.085),lm=146.,r=4.91):
        self.row('lamp','-',p,0,color,lm,r)

    def floor(self,x0,x1,y0,y1,z,d=.38,view=True,name='-'):
        self.solid(((x0+x1)*.5,(y0+y1)*.5,z-d*.5),(x1-x0,y1-y0,d),view=view,name=name)

    def slope(self,a,b,width,d=.34,name='-',view=True):
        x,y,z=a;u,v,w=b
        dx=u-x;dy=v-y;dz=w-z
        l=hypot(dx,dy);r=hypot(l,dz)
        yaw=degrees(atan2(dy,dx));pitch=degrees(atan2(dz,l))
        k=.5*d*dz/l/r
        p=((x+u)/2+k*dx,(y+v)/2+k*dy,(z+w)/2-.5*d*l/r)
        self.solid(p,(r+.016,width,d),yaw,pitch,view,name)

    def save(self):
        print('BIAN ledger',len(self.rows),Counter(r.split()[0] for r in self.rows))
        out=ROOT/'Content/River/Data/Quarters.txt'
        header='# op model x y z yaw pitch roll sx sy sz fit draw room flag\n'
        assert all(len(row.split())==15 for row in self.rows if not row.startswith('#'))
        out.write_bytes((header+'\n'.join(self.rows)+'\n').encode())
        from pale_yards import map_rooms,lamp_letters
        for name,generate in [('TradeDoors',map_rooms),('LotusRow',lamp_letters)]:
            path=ROOT/'Source/Bianjing'/f'River{name}.inl'
            body=generate()
            if not path.exists() or path.read_bytes()!=body:path.write_bytes(body)

def compose():
    w=Ward()
    w.rows.append('# Banks')
    path=ROOT/'Content/River/Data/Quarters.txt'
    if '--carry' in sys.argv and path.exists() and '# Banks' in path.read_text('ascii'):
        w.rows.extend(path.read_text('ascii').split('# Banks\n')[1].split('# Town\n')[0].strip().splitlines())
    else:
        import mountain_lace
        mountain_lace.author(w)
    from moon_well import keep_ledge
    w.rows=[r for r in w.rows if keep_ledge(r)]
    w.rows.append('# Town')
    # The two exposed lengths of the landing rail follow SM_Rise. Keep
    # both turns onto the rampart and the entire central flight clear.
    for x,y,dir in ((51.35,35.,1),(63.65,-44.,-1)):
        w.solid((x-2.059*dir,y-21.646*dir,11.083),(.169,4.258,1.047),view=False)
        w.solid((x,y-23.763*dir,11.083),(4.195,.159,1.047),view=False)
    import shadow_lane
    shadow_lane.author(w)
    import wine_lane
    wine_lane.author(w)
    import wake_runtime
    wake_runtime.author(w)
    import blaze_plan
    blaze_plan.shoulder(w)
    import blaze_street
    blaze_street.author(w)
    import night_flower
    night_flower.save()
    return w
if __name__=='__main__':compose().save()
