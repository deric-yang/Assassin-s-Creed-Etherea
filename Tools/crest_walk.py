"""Foot contact at each installed pitch, including smaller returns.

The player is placed above one eave on each building. Only count a step
with grounded movement over the matching section from the ledger. This
is a collision check. It does not imply a continuous ascent from the road.
"""
import sys
from math import sin,cos,radians
from pathlib import Path
from wine_crowns import CYMAS
from garden_plan import EAVES
from camber_plan import CAPS as PIER
from sunset_plan import CAPS as UPPER
from quarter_plan import real
source=Path(__file__).resolve().parents[1]/'Content/River/Data/Quarters.txt'
caps={**CYMAS,**EAVES,**PIER,**UPPER}

def path(only='',other=False,pictures=False):
    n=0
    for line in source.read_text('ascii').splitlines():
        if not line.startswith('lid '):continue
        _,key,*fields=line.split()
        if only and not key.startswith(tuple(only.split(','))):continue
        x,y,z,yaw,tilt,roll,sx,sy,sz,*_=map(float,fields)
        assert tilt==0 and roll==0 and sx==sy==sz==1.
        name=key.removesuffix('Walk')
        width,depth,h,hip,*_=caps[name]
        g=radians(yaw)
        side=1. if other else -1.
        def spot(t):
            X=.5*depth*t*side
            u=1.-t
            return x+cos(g)*X,y+sin(g)*X,z+.076+h*(.47*u+.53*u*u)
        def mark(op,label,*values,name=''):
            data=[op,label,*map(real,values)]
            if name:data.append(name)
            print(' '.join(data))
        n+=1
        s,e=(.924,.784) if 'Skirt' in name else (.809,.511)
        a,b,c=spot(s)
        mark('place','-',a,b,c+.225,yaw+(180 if other else 0.),-17)
        mark('wait','-',.472 if not pictures else 2.73)
        label=name+str(n) if pictures else '-'
        mark('go',label,*spot(e),.162,.241,3.01,-17.,0.,0.,name='SM_'+key)
    assert n
    print('crossings -',n)

if __name__=='__main__':
    path(next((i[7:] for i in sys.argv if i.startswith('--only=')),''),'--other' in sys.argv,'--views' in sys.argv)
