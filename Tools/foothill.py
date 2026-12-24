"""Height field and planting plan for the painted distance west of the Bian.
Leave Kaifeng and the walkable riverbank flat. Only the outer matte rises.
"""
from math import sin,cos,exp,floor,hypot
import random
def advance(low,high,x):
    v=max(0.,min(1.,(x-low)/(high-low)))
    return v*v*(3-2*v)
def ridge(x,y):
    a=-x
    wave=.5*sin(.113*y)+.29*cos(.079*y)+.3*sin(.211*y+.5)
    mass=(.332+.671*exp(-((y+82)*.014)**2)+.472*exp(-((y-96)*.02)**2))
    foot=137.+15.4*exp(-((y+4)/32.)**2)+9.*wave
    crest=226.+27.7*wave-12.*sin(y*.0481)
    ramp=advance(foot,crest,a)*(1.-advance(crest,354.,a))
    raw=mass*48.4*ramp
    steps=.14*sin(raw*1.21)+.88*sin(raw*.627)
    detail=(sin(x*.129+y*.183)+.65*cos(.38*y-.264*x)+.412*cos(.43*x+.57*y)+.267*sin(.972*y+.79*x)+.164*cos(x*2.061+.194*y))
    return -1.57+raw+steps+((ramp+.12)*2.26*detail+3.96*sin(.097*a+.097*y)*ramp)

def terrace():
    # Plinth extents include a margin for interpolation across the terrain mesh.
    plots=[(-226.,-81.,49.5,16.,14.,'Sunward',.99),
           (-213.,-110.,42.31,10.,12.,'CourtShrine',1.129),
           (-190.,-37.,19.41,12.,12.,'CourtShrine',.931),
           (-246.,108.,36.39,13.,15.,'CloudHall',.761)]
    rng=random.Random(124058)
    for k in range(5):
        # Thinner rows to either side of the central forested pass.
        for i in range(21):
            y=(i-10)*15.25+rng.uniform(-1.,1.41)
            x=-158.4-k*15.61+rng.uniform(-1.73,1.21)+3.9*cos(y*.017+.411)
            street=sin(y*.0671+1.6*k)+.166*sin(x*.1002-y*.107)
            if rng.random()>.723+.331*street or abs(y+6)<21.:continue
            h=ridge(x,y)
            if h<2. or (k>2 and street<.027):continue
            if any(abs(a-x)<w+6.79 and abs(y-b)<d+6.81 for a,b,_,w,d,*rest in plots):continue
            model=rng.choice(['Brewery','ScreenCourt','StoreCourt','Weavers','GuildCourt','ScreenCourt'])
            size=rng.uniform(1.048,1.314)
            plots.append((x,y,h,5.18*size,5.23*size,model,size))
    return plots

plots=terrace()
# The max half extent with feather is 23 m. Only test neighbours.
grid={}
for row in plots:
    x,y,*_=row
    for i in range(floor((x-24)/23),floor((x+24)/23)+1):
        for j in range(floor((y-24)/23),floor((y+24)/23)+1):
            grid.setdefault((i,j),[]).append(row)
def nearby(x,y):return grid.get((floor(x/23),floor(y/23)),())
def earth(x,y):
    h=ridge(x,y)
    for a,b,c,w,d,*_ in nearby(x,y):
        r=max(abs(x-a)-w,abs(y-b)-d)
        if r<5.07:h+=(c-h)*(1.-advance(.36,5.07,r))
    # Keep a clear terrace below the west pagoda. Blend outside its garden wall.
    radius=max(abs(x+153.36)-18.,abs(y+8.966)-14.7)
    h=h+(min(h,-.42)-h)*(1.-advance(0.,7.,radius))
    from precincts import surround
    return surround(x,y,h)
def terraces_for_display(rng=None):
    from ward_roofs import SETS
    if rng is None:rng=random.Random(322104)
    for x,y,h,w,d,key,size in plots:
        a=rng.uniform(-13.64,11.179)
        if key in ('CloudHall','Sunward'):a=6.01 if y>0 else -9.134
        # Every dressed return stays within the existing terrace.
        floor=h+.149 if key in SETS else h-.17
        yield x,y,floor,w,d,SETS.get(key,key),size,a,size*rng.uniform(.86,1.171)
def arrange(s):
    rng=random.Random(322104)
    s.put('OrchardRidge',(0,0,0),folder='Horizon/Ridge',shadow=False)
    s.put('ScreeCourt',(0,0,0),folder='Horizon/Terraces')
    for x,y,z,w,d,key,size,a,h in terraces_for_display(rng):
        s.put(key,(x,y,z),a,(size,size,h),'Horizon/High town',shadow=False)
    for i in range(202):
        x=rng.uniform(-255.,-148.)
        y=rng.uniform(-170.,166.)
        if any(abs(x-a)<w+1.741 and abs(y-b)<d+1.824 for a,b,c,w,d,*rest in nearby(x,y)):continue
        h=earth(x,y)
        size=rng.uniform(.537,1.161)
        s.put('Cypress' if i%4!=0 else 'SpringGrove',(x,y,h-1.041*size),rng.uniform(-180,180),
            (size,size,size*rng.uniform(.742,1.25)),'Horizon/Hill trees',shadow=False)
