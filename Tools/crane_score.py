"""Wings over the Bian, original miniature for the lamps.

Renders a score from notes, string modes, breath spectra, cloth noise and two
synthetic early-reflection fields. This does not need any recordings.
"""
from pathlib import Path
import json,hashlib
import numpy as np
from scipy import signal as sg
from scipy.ndimage import gaussian_filter1d
import soundfile as sf
ROOT=Path(__file__).resolve().parents[1]
SR=48000
DURATION=38.
TAU=np.pi*2

def grid(duration):
    return np.arange(round(SR*duration))/SR
def smooth(t):
    return np.sin(np.clip(t,0.,1.)*np.pi*.5)**2
def ramp(t,t1,t2):
    return smooth((t-t1)/(t2-t1))
def freq(note):
    # Scale degrees starting on A3, voiced with open fifths.
    octave,step=divmod(note,5)
    return 220.*(2.**octave)*[1.,6/5,4/3,3/2,9/5][step]
def poles(x,lo=35,hi=14900):
    return sg.sosfilt(sg.butter(2,[lo,hi],fs=SR,btype='bandpass',output='sos'),x)
def rms(x):
    return max(1.e-9,np.mean(x**2)**.5)
def norm(x):
    return x/rms(x)
def db(x):
    return round(20.*np.log10(rms(x)),3)

class CraneSuite:
    def __init__(self):
        self.rng=np.random.default_rng(11200217)
        self.beds={k:np.zeros((round(SR*DURATION),2)) for k in ('bridge','reed','bronze','drum','air')}
        self.events=[]
    def hiss(self,t,lo,hi):return norm(poles(self.rng.normal(size=len(t)),lo,hi))
    def noise(self,t,hz):
        w=grid(len(t)/SR)
        s=np.arange(0.,t[-1]+1/hz,1/hz)
        return np.interp(w,s,self.rng.normal(size=len(s)))
    def place(self,bed,start,x,gain,pan,dyn=.91,note=None):
        g=gain*self.rng.uniform(dyn,2-dyn)
        k=round(start*SR)
        ns=min(len(x),len(self.beds[bed])-k)
        attack=np.arange(len(x))/SR
        p=np.asarray(pan+attack*0).clip(-1.,1.)
        sides=np.column_stack([np.cos(.125*TAU*(1+p)),np.sin(.125*TAU*(1+p))])
        x=x*g*smooth(attack/.0009)*smooth((attack[-1]-attack)/.019)
        self.beds[bed][k:k+ns]+=sides[:ns]*x[:ns,None]
        self.events.append(dict(instrument=bed,at=round(float(start),4),n=note))
    def pluck(self,start,n,gain=1.,pan=-.3,pick=.21,bend=0.,short=1.,silk=.37):
        f=freq(n)
        length=min(5.13,3.63*(221./f)**.36)*short
        t=grid(length)
        bendshape=ramp(t,.14,.31)*ramp(t,.69,.415)
        speed=f*(1.+.009*np.exp(-t/.028)+bend*bendshape+.0021*np.sin(TAU*t*4.31)*ramp(t,.18,.46))
        osc=TAU*np.cumsum(speed)/SR
        y=np.zeros(len(t))
        # Two courses excite an instrument body in different directions.
        for j in range(1,min(21,int(12360/f))):
            p=j*osc*(1.+.000039*j*j)
            tap=np.sin(np.pi*j*pick)/j**1.22
            gain0= .81+.53*np.exp(-((f*j-517.)/153.)**2)+.36*np.exp(-((f*j-1100)/271.)**2)
            drive=tap*gain0*np.exp(-t*(2.817+.698*j**1.36)/length)
            y+=drive*(np.sin(p+.064*j)+.292*np.sin(p*(1.+.00112)+.34*j))
        y*=1.-np.exp(-t/.002)
        y+=self.hiss(t,1255,7983)*np.exp(-t/.009)*silk*.23
        y+=self.hiss(t,290.,1991)*np.exp(-t/.036)*.069
        self.place('bridge',start,y,gain*.871,pan,note=n)
    def flute(self,start,n,duration,gain=1.,grace=None,scoop=.0,pan=.14,breath=1.):
        t=grid(duration+.227)
        f=freq(n); speed=np.full_like(t,f)
        if grace is not None:speed+=(freq(grace)-f)*ramp(t,.129,.056)
        sag=.018*np.exp(-t/.035)
        flutter=(.0029+.0024*ramp(t,.21,.64))*np.sin(TAU*(4.92*t+.092*np.sin(t*3.4)))
        speed*=1.-sag+.0015*self.noise(t,11.)+flutter+scoop*ramp(t,.071,.268)*ramp(t,duration*.567,.33)-.008*ramp(t,duration,duration+.12)
        osc=TAU*np.cumsum(speed)/SR
        flow=ramp(t,0,.060+.04*breath)*ramp(t,duration+.172,duration-.026)
        flow*=.861+.139*np.exp(-t/.37)+.023*self.noise(t,21.)+.017*np.sin(32*t+1.2)
        # A reed membrane contributes the thin upper register, just above
        # the noise of the jet. The air continues on either side of the tone.
        y=flow*(np.sin(osc)+.212*flow*np.sin(2*osc+.69)+.092*flow*np.sin(3.*osc+.32)+
                .068*flow**2*np.sin(4*osc+.34)+.027*np.sin(5.*osc-.26))
        wind=.014*self.hiss(t,437,3080)+.015*self.hiss(t,1508,8657)+.008*self.hiss(t,2.99*f,5.4*f)
        y+=wind*(1.+2.78*np.exp(-t/.126)+1.1*ramp(t,duration-.12,duration))*breath*(.57+.441*flow)
        self.place('reed',start,y,.422*gain,pan,note=n)
    def chime(self,start,n,gain=.7,pan=.46):
        t=grid(4.711)
        y=self.hiss(t,1521,8103)*.09*np.exp(-t/.008)
        for ratio,g,time in [(1.,.47,1.158),(1.004,.28,1.004),(2.648,.22,.73),(3.316,.123,.49),(4.06,.046,.29),(6.214,.078,.157),(8.07,.038,.192)]:
            y+=g*np.exp(-t/time)*np.sin(TAU*freq(n)*t*ratio+.71*ratio)
        self.place('bronze',start,y,gain,pan,note=n)
    def wind(self,start,span,gain,side):
        t=grid(span)
        wave=np.exp(-((t/span-.386)/.242)**2)*smooth(t/.052)
        y=wave*(self.hiss(t,93,724)*.21+self.hiss(t,518,2591)*.079+self.hiss(t,2639,11201)*.023)
        y*=(.95+.08*self.noise(t,100.))
        y+=self.hiss(t,945,11701)*.033*np.exp(-((t/span-.318)/.083)**2)
        pan=side*(.81-1.427*smooth(t/span))
        self.place('air',start,y,gain,pan)
    def strike(self,start,n=0,gain=.7):
        t=grid(1.39)
        p=TAU*(freq(-9+n)*t+1.67*(1.-np.exp(-t/.019)))
        y=np.sin(p)*np.exp(-t/.33)+.54*np.sin(p*1.608)*np.exp(-t/.113)
        y+=.63*self.hiss(t,97,677)*np.exp(-t/.033)+.18*self.hiss(t,1343,3847)*np.exp(-t/.01)
        self.place('drum',start,y,gain*.789,.069)

    def arrange(self):
        # A call and a slightly late answer trace the crossings of the birds.
        for a,n,gain,p in [(.066,5,.693,-.36),(2.992,8,.511,.3),(8.806,6,.529,-.31),
                (13.46,5,.353,.494),(18.543,7,.407,.28),(22.593,3,.44,-.28),
                (26.336,8,.46,-.579),(29.269,10,.48,.538),(30.461,5,.53,.293),(34.932,3,.39,-.472)]:
            self.chime(a,n,gain,p)
        # Eight measures at variable pulse. The end of each phrase belongs
        # to the reflections on the water, leaving a space for the next attack.
        for a,n,g in [(.052,-5,.74),(.137,0,.712),(.784,3,.659),(1.552,5,.976),(2.229,6,.822),(2.573,5,.42),
                (2.989,-2,.77),(3.776,3,.74),(4.521,4,.64),(4.694,5,.996),(5.468,1,.54),(6.185,-5,.789),
                (6.882,0,.65),(7.602,3,.59),(7.967,2,.541),(8.369,1,.65),(8.828,-4,.937),(8.918,1,.648),
                (9.561,3,.52),(10.31,4,.58),(11.082,6,.721),(11.849,-3,.81),(12.647,2,.661),
                (13.424,-5,.931),(13.493,0,.714),(14.134,3,.625),(14.876,5,.821),(15.31,6,.47),
                (15.632,5,.72),(16.41,-1,.75),(16.479,2,.595),(17.127,4,.539),(17.796,6,.594),
                (18.181,7,.511),(18.538,-3,.931),(18.633,2,.783),(19.305,4,.545),(19.989,5,.617),
                (20.707,-4,.769),(20.78,1,.681),(21.419,3,.747),(21.824,4,.474),(22.212,6,.581),
                (22.61,-2,.915),(22.687,3,.735),(23.31,5,.546),(24.01,7,.713),(24.863,6,.789),
                (25.539,5,.72),(26.365,-1,.773),(26.452,2,.677),(27.027,4,.512),(27.711,5,.63),
                (28.475,4,.542),(29.264,3,.782),(29.963,1,.536),(30.394,-5,.988),(30.471,0,.854),
                (31.144,3,.574),(31.907,5,.61),(32.647,-4,.72),(33.381,1,.619),(34.143,3,.781),
                (34.891,-5,.864),(35.042,0,.741),(35.289,3,.56),(35.629,5,.489)]:
            bend=.044 if a in (1.552,4.694,11.082,14.876,24.863,27.711) else .0
            self.pluck(a,n,g,pan=-.26 if n<3 else -.403,pick=self.rng.uniform(.193,.327),bend=bend)
        for a,notes in [(4.371,[0,1,3,5]),(8.422,[1,3,4,6,8]),(18.121,[2,4,7,9,10]),
                        (22.205,[7,6,5,3]),(30.041,[0,3,5,6,8])]:
            for j,n in enumerate(notes):
                self.pluck(a+.081*j,n,.272+.046*j,.46,.279,short=.47)
        # Separate breaths for the answer, a three-note turn, and the last call.
        for t,n,d,g,v in [
            (4.686,5,1.109,.876,4),(5.902,6,.274,.79,None),(6.199,8,1.61,1.,None),
            (8.081,7,.582,.801,8),(8.837,6,1.298,.933,None),(10.312,5,.6,.893,None),
            (11.031,4,1.456,.814,5),(13.407,3,.698,.833,2),(14.139,5,1.321,.93,4),
            (15.637,6,.368,.871,None),(16.019,7,.319,.861,None),(16.419,8,1.467,.959,7),
            (18.436,10,1.577,.792,9),(20.09,9,.48,.74,None),(20.717,8,1.103,.821,9),
            (22.612,7,1.181,.814,8),(23.967,6,.591,.902,None),(24.931,5,.87,.73,None),
            (26.762,4,1.038,.81,3),(27.978,5,.471,.709,None),(28.52,6,.548,.719,None),
            (30.38,8,1.31,.927,6),(31.858,7,.631,.871,8),(32.621,6,1.065,.838,None),
            (33.793,5,.466,.741,None),(34.301,3,.583,.701,None),(34.912,5,1.287,.74,4)]:
            self.flute(t,n,d,g,v,.014 if n in (3,6) else .0)
        for a,n,g in [(4.688,0,.456),(8.822,1,.493),(11.814,2,.394),(13.409,0,.658),(16.398,2,.389),
                (18.508,2,.491),(20.714,1,.393),(22.615,3,.438),(29.923,3,.329),(30.392,0,.781),(34.899,0,.439)]:
            self.strike(a,n,g)
        # Centres are the fastest downbeats of the animated paper wrists.
        for j,beat in enumerate([.53,1.93,3.10,4.47,5.63,7.03,8.23,9.23,10.80,12.10,13.37,14.90,15.97,
              17.17,18.20,22.27,23.70,24.83,26.23,27.50,29.03,30.13,33.715]):
            span=.645 if j%4 else .891
            self.wind(beat-.372*span,span,.49 if j in (1,4,8,17,20) else .274,(-1.)**j)
        return self

    def render(self):
        # Reflection times differ on the two banks. Further images roll off quicker.
        mix=np.zeros_like(self.beds['air'])
        t=grid(DURATION)
        for channel in range(2):
            irtime=grid(3.79)
            impulse=poles(self.rng.normal(size=len(irtime)),140,5700)*np.exp(-irtime*2.386)*ramp(irtime,.023,.087)
            impulse+=poles(self.rng.normal(size=len(irtime)),173,1457)*.843*np.exp(-irtime*1.97)*ramp(irtime,.053,.116)
            impulse*=.432/np.linalg.norm(impulse)
            for time,level in [(.039,.14),(.073,.112),(.097,-.092),(.171,.057),(.317,-.041)]:
                impulse[int((time+self.rng.uniform(-.009,.009))*SR)]+=level
            sends=np.zeros(len(t))
            for name,dry in self.beds.items():
                wet=dict(air=.377,bronze=1.133,bridge=.89,reed=1.061,drum=.687)[name]
                sends+=wet*(dry[:,channel]*.66+dry[:,1-channel]*.34)
                mix[:,channel]+=dry[:,channel]
            mix[:,channel]+=sg.fftconvolve(sends,impulse)[:len(t)]
            mix[:,channel]=poles(mix[:,channel],43,13982)
        mix*=ramp(t,.0,.036)[:,None]*ramp(t,37.997,36.14)[:,None]
        out=.597*np.tanh(mix*.133/rms(mix))
        print('L/R',db(out),db(out[:,0]-out[:,1]),'max',round(abs(out).max(),4))
        return out
def design(meta,dest):
    piece=CraneSuite().arrange()
    out=piece.render()
    f=dest/'S_RiverWings.wav'
    sf.write(f,out,SR,subtype='PCM_16')
    entry=dict(name='RiverWings',source='Tools/crane_score.py',loop=False,length=DURATION,channels=2,
               frequency=SR,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
    meta[:]=[r for r in meta if r['name']!='RiverWings']
    meta.append(entry)
    (dest.parent/'WingsCueSheet.json').write_text(json.dumps(dict(**entry,levels={k:db(s) for k,s in piece.beds.items()},
                    notes=sorted(piece.events,key=lambda item:item['at'])),indent=1))
if __name__=='__main__':
    table=ROOT/'SourceAssets/Audio/field_manifest.json'
    meta=json.loads(table.read_text())
    design(meta,table.parent/'Prepared')
    table.write_text(json.dumps(meta,indent=2))
