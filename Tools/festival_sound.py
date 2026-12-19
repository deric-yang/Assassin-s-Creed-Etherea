"""Two streams, drums, struck stone and a small silk-string band. No samples.
Every valve excites the orchestra at release and the bowl a flight later."""
from watch_sound import *
from mountain_score import DURATION, VALVES, FLIGHT, taps
from crane_score import freq
from scipy.ndimage import uniform_filter1d

def note(r,n,kind,dur=2.1):
    t=grid(dur)
    if kind=='stone':
        f=freq(n)*.888889
        y=np.zeros_like(t)
        for p,g,w in [(1.,1,.68),(1.003,.53,.547),(2.565,.237,.333),(4.01,.149,.162),(5.83,.106,.13)]:
            y+=np.sin(TAU*f*p*t+r.random())*g*np.exp(-t/w)
        y+=air(r,t,2021,5113)*.12*np.exp(-t/.019)
    elif kind=='skin':
        f=92.44*n
        ph=TAU*f*(t+.0107*(1.-np.exp(-t/.046)))
        y=np.sin(ph)*np.exp(-t/.146)+.55*np.sin(1.51*ph)*np.exp(-t/.084)
        y+=.372*np.sin(2.246*ph)*np.exp(-t/.096)
        y+=air(r,t,97,462)*.213*np.exp(-t/.061)
        y+=air(r,t,1481,7084)*.15*np.exp(-t/.017)
    elif kind=='wood':
        y=air(r,t,316,1236)*.41*np.exp(-t/.029)
        y+=air(r,t,2419,7790)*.156*np.exp(-t/.01)
        for mul,amp in [(1.,1.),(1.59,.4),(2.42,.278)]:
            y+=np.sin(TAU*327*n*mul*t)*np.exp(-t/.039*mul)*amp
    elif kind=='silk':
        f=freq(n)*.888889
        y=np.zeros_like(t)
        u=t+.00037*(1.-np.exp(-t/.056))+.000115*ramp(t,.08,.29)*np.sin(TAU*4.68*t)
        for i in range(1,14):
            p=i*(1.+.000112*i*i)
            y+=np.sin(TAU*f*p*u+r.random()*.4)*np.exp(-t*(2.+.94*i))*np.sin(np.pi*.157*i)/i**.94
        y+=air(r,t,1017,3706)*.056*np.exp(-t/.032)
    return ramp(t,0,.00175)*y*ramp(t,dur,dur*.82)

def music(r):
    t=grid(DURATION)
    mix=np.zeros_like(t)
    def hit(when,pitch,kind='silk',gain=1.):
        v=note(r,pitch,kind,dict(wood=.25,skin=.87,silk=1.83,stone=3.72)[kind])
        placed(mix,v,when,gain*r.uniform(.944,1.052))
    for k in range(46):
        # Different spokes click differently. Lift the left hand early,
        # then let the right take the load with a much lower pitched knock.
        at=.113+.7*k+r.uniform(-.017,.017)
        g=.086 if k<9 or k>=37 else .047
        hit(at,.91+.159*(k%3),'wood',g)
        hit(at+.061,.714,'wood',g*.563)
    for i,(side,a,b) in enumerate(VALVES):
        hit(a,1. if not side else 1.12,'skin',.708)
        hit(a,{-1:3,1:6,0:5}[side],'stone',.311)
        hit(a-.261,1.74,'skin',.207)
        hit(b,.94,'wood',.163)
        if b-a>2:
            for sec in np.arange(a+.341,b-.29,.682):
                hit(sec,1.785,'skin',.172)
                hit(sec+.219,1.41,'wood',.093)
    for at,n,g in [(.128,0,.184),(.764,3,.257),(1.451,5,.396),(2.338,8,.36),
                   (3.746,7,.17),(4.708,8,.29),(5.079,10,.293),(5.974,6,.286),
                   (23.158,8,.164),(24.594,10,.231),(26.285,11,.218),
                   (30.876,8,.302),(31.511,5,.284),(32.126,0,.253)]:
        hit(at,n,'stone',g)
    for at in [.121,2.341,4.97,6.108,10.389,14.917,18.47,21.348,23.037,24.445,26.216,27.168,28.666,30.204]:
        hit(at,.92,'skin',.344)
    phrases=[
        (.471,.622,[0,3,5,6,5,3,6,7,8,6]),
        (6.731,.326,[0,3,5,3,6,5,3,2,0,-2,0,3]),
        (10.673,.326,[3,5,6,8,10,8,7,6,3,5,7,8]),
        (15.206,.224,[0,5,6,3,2,3,5]),
        (16.943,.225,[8,7,6,5,3,2,3]),
        (18.729,.177,[6,5,3,5,6,8,10,8,7,6,5,3,2,3,5,6]),
        (21.689,.35,[-5,-2,0,2,3,5,6,8,10,8,7,6,5,3]),
        (21.693,.7,[3,5,8,10,11,10,8]),
        (27.434,.176,[5,8,10,11,10]),(28.939,.188,[8,6,5,3,0]),
        (30.382,.435,[8,6,5,3,0])]
    for at,dt,ns in phrases:
        for k,n in enumerate(ns):
            hit(at+dt*k+r.uniform(0,.011),n,'silk',.52 if k%4==0 else .377)
    return space(mix,r,1.276)*ramp(t,DURATION-.014,32.64)

def water(r,side):
    t=grid(DURATION)
    at_lip=np.zeros_like(t)
    at_bowl=np.zeros_like(t)
    y=np.zeros_like(t)
    for a,b in taps(side):
        at_lip+=ramp(t,a,a+.106)*ramp(t,b+.021,b-.159)
        at_bowl+=ramp(t,a+FLIGHT,a+FLIGHT+.157)*ramp(t,b+FLIGHT+.205,b+FLIGHT-.118)
        for start,g in [(a,1.),(b-.062,.684)]:
            placed(y,note(r,r.uniform(.77,.96),'wood',.31),start,g*.876)
        u=grid(.92)
        placed(y,(air(r,u,93,326)+.37*air(r,u,814,2621))*ramp(u,0,.013)*np.exp(-u/.196),a+FLIGHT,.427)
    def gust(sec):
        return np.clip(norm(uniform_filter1d(r.normal(size=len(t)),round(sec*SR))),-2.2,2.2)
    y+=at_lip*(.19*air(r,t,343,1038)+.073*air(r,t,1472,6371))*(1.+.139*gust(.09))
    y+=at_bowl*(.308*air(r,t,77,328)+.194*air(r,t,317,1192)+.093*air(r,t,1464,7847))*(1.+.104*gust(.04)+.079*gust(.16))
    for a,b in taps(side):
        for when in r.uniform(a+FLIGHT,b+FLIGHT+.44,int((b-a+.45)*51.)):
            u=grid(.077)
            freq0=r.uniform(661.,2870.)
            y0=np.sin(TAU*freq0*u*(1.+3.18*u))*np.exp(-u/.0098)
            placed(y,y0*ramp(u,0.,.0011),when,r.uniform(.032,.26))
    return space(y,r,1.05)*ramp(t,DURATION-.018,32.983)

def design(meta,dest):
    scores=[('FestivalWind',music,.119,15211),('CopperFall',lambda r:water(r,-1),.121,21344),('JadeFall',lambda r:water(r,1),.12,74422)]
    for key,fn,level,seed in scores:
        z=fn(np.random.default_rng(seed))
        z=.883*np.tanh(z*level/rms(z))
        f=dest/('S_'+key+'.wav')
        sf.write(f,z,SR,subtype='PCM_16')
        assert db(z)>-26. and np.abs(z).max()<.94 and len(z)==round(DURATION*SR)
        meta[:]=[m for m in meta if m['name']!=key]
        meta.append(dict(name=key,source='Tools/festival_sound.py',loop=False,length=len(z)/SR,
                         channels=1,frequency=SR,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
        print(key,len(z)/SR,db(z),round(float(np.abs(z).max()),4))
if __name__=='__main__':
    table=ROOT/'SourceAssets/Audio/field_manifest.json'
    meta=json.loads(table.read_text())
    design(meta,table.parent/'Prepared')
    table.write_text(json.dumps(meta,indent=2))
