"""A Handspan to Spare. Silk strings, eight wooden pegs, water, underbridge tails.
All excitation and resonances originate in code. Use boat time throughout.
"""
from festival_sound import note
from watch_sound import *
from crane_score import freq
import grain_clock as tide
import grain_rig as gear
from scipy.ndimage import gaussian_filter1d
LENGTH=tide.END-tide.START
CUES=[(4.11,'B215'),(7.946,'B109'),(11.229,'B214'),(15.186,'B213'),(18.988,'B01'),(31.416,'B216')]
SPECIAL={'B215':'SwiftWarning','B109':'BelowTheArch','B01':'JustOneFoot'}
def play(y,x,t,v=1.):
    assert t>=tide.START
    placed(y,x,t-tide.START,v)
def strum(r,d,slide,tone,secs,stops=.21):
    t=grid(secs)
    f=freq(d)*.888889
    u=t+.0012*(1.-np.exp(-t/.094))+.000278*ramp(t,.132,.467)*np.sin(4.71*TAU*t)
    if slide:
        u+=np.cumsum((2**(slide/12.)-1.)*ramp(t,.102,.442))/SR
    y=np.zeros_like(t)
    for k in range(1,21):
        ff=k*f*(1.+.000089*k*k)
        amp=np.sin(np.pi*.193*k)*np.sin(np.pi*stops*k)/(k**1.04)
        y+=np.cos(TAU*ff*u+.19*r.random())*amp*np.exp(-t*(k*.827+1.63)*tone)
    nail=.034*air(r,t,1262,4766)*np.exp(-t/.019)
    return (y+nail)*ramp(t,0,.00182)*ramp(t,secs,secs*.814)
def music(r):
    t=grid(LENGTH)+tide.START
    y=np.zeros_like(t)
    # A five-tone motif in half-time under the call. Broken off when the spar
    # touches the stays. Its inversion is heard at full speed beyond the bridge.
    line=[(3.762,-5,0,.9),(3.802,0,0,.59),(5.522,-2,2,.66),(6.722,-5,0,.42),
          (7.512,0,0,.78),(8.692,-2,0,.56),(9.376,-3,-1,.34),(10.112,-5,0,.693),
          (10.821,-3,0,.29),(11.664,-8,0,.75),(12.808,-5,0,.61),(13.313,-2,0,.37),
          (14.101,-4,1,.32),(14.981,-10,0,1.23),(15.06,-5,0,.537),
          (18.741,-8,0,.36),(19.572,-5,2,.54),(21.225,-5,0,.85),
          (22.065,-3,0,.77),(22.93,-1,0,.689),(23.383,0,0,.332),(23.711,2,0,.351),
          (24.192,0,-2,.692),(25.46,-5,0,.57),(26.097,-10,0,.431),
          (27.135,-2,0,.343),(27.24,0,0,.502),(28.17,-3,0,.54),(28.739,0,2,.618),
          (29.192,-2,0,.554),(30.186,3,0,.312),(30.713,2,0,.457),(31.416,-5,0,.752),
          (33.593,-3,0,.628),(33.952,0,0,.472),(34.447,3,0,.506),(35.078,5,2,.716),
          (36.226,3,0,.521),(36.609,2,0,.37),(36.944,0,-2,.43),(37.514,-2,0,.392),
          (38.25,-5,0,.833),(38.319,0,0,.474),(38.641,3,0,.519),
          (39.376,6,0,.312),(40.111,5,0,.373),(40.809,3,0,.478),(41.066,2,0,.49),
          (41.79,0,2,.751),(42.067,-5,0,.677),(42.651,-2,0,.493),(43.136,0,0,.592),
          (43.181,3,0,.368),(44.027,5,0,.21)]
    for when,d,s,g in line:play(y,strum(r,d,s,r.uniform(.579,.848),2.768,r.uniform(.172,.261)),when,g)
    for at,d in [(3.84,-5),(11.656,-8),(14.997,-10),(19.615,-8),(24.136,-7),(27.771,-5),(38.255,-5),(41.968,-5)]:
        p=grid(4.166)
        f=freq(d)*.888889
        h=np.sin(TAU*f*p)+.283*np.sin(TAU*f*1.503*p)+.17*np.sin(TAU*f*2.007*p)
        play(y,h*ramp(p,0.,.392)*ramp(p,3.91,.93),at,.039)
    for at,g in [(3.774,.281),(7.641,.174),(11.71,.137),(13.189,.177),(14.232,.171),(15.008,.438),
        (17.121,.165),(19.532,.241),(21.21,.318),(21.63,.128),(22.078,.261),(22.503,.141),(22.934,.255),
        (23.407,.135),(23.858,.257),(24.198,.241),(25.47,.214),(27.068,.267),(28.159,.184),(29.221,.233),
        (33.492,.268),(36.598,.161),(38.243,.361),(41.963,.327)]:
        play(y,note(r,r.uniform(.72,.86),'skin',.91),at,g)
    for at,g,d in [(3.72,.061,5),(15.04,.074,0),(27.11,.071,3),(35.23,.046,5),(38.29,.04,3),(42.047,.072,5)]:
        play(y,note(r,d,'stone'),at,g)
    return space(y,r,1.341)
def creak(r,seconds,k):
    t=grid(seconds)
    drag=(.71+.224*np.sin(TAU*t*13.775+k))*(.74+.137*np.cos(TAU*t*31.6-k))
    flecks=gaussian_filter1d(r.normal(size=len(t)),SR*.023)
    f=(171.8+43*k)*(.818+.216*t/seconds+11.*flecks)*(.87+drag*.22)
    phase=TAU*np.cumsum(f)/SR
    y=(.31*air(r,t,248,641)+.091*air(r,t,817,2683)+.46*np.sin(phase)+.17*np.sin(2.001*phase)+.11*np.sin(3.91*phase))
    return y*drag**1.62*ramp(t,0.,seconds*.17)*ramp(t,seconds,.72*seconds)
def rig(r):
    t=grid(LENGTH)+tide.START
    y=np.zeros_like(t)
    q=np.arange(tide.START,tide.END,.002)
    spin=np.array([gear.crab(tide.sail(a),tide.spar(a)) for a in q])
    pawls=np.floor(spin*8.+.167).astype(int)
    marks=q[1:][np.diff(pawls)!=0]
    assert 70<=len(marks)<=74
    for a in marks:
        play(y,note(r,r.uniform(.744,1.03),'wood',.181),a,r.uniform(.051,.127))
        play(y,note(r,r.uniform(.437,.531),'wood',.244),a+.031,r.uniform(.034,.093))
    for a,b in [(5.41,12.82),(14.401,19.788),(33.449,38.265),(38.277,44.986)]:
        u=grid(b-a)
        outer=ramp(u,0.,.412)*ramp(u,b-a,b-a-.582)
        rubbing=air(r,u,511,1632)*.022+air(r,u,2419,4897)*.006
        play(y,rubbing*outer*(1.+.345*np.sin(u*13.)),a)
        start=a
        while start<b-.149:
            dur=min(b-start,r.uniform(.137,.681))
            play(y,creak(r,dur,r.uniform(-.713,2.21)),start,r.uniform(.104,.216))
            start+=dur+r.uniform(.036,.281)
    # Ferrule touches iron. A wooden double knock feeds a few fast metal modes.
    for a,v in [(14.98,.447),(15.091,.11),(17.323,.064),(20.147,.137),(23.44,.129),(38.233,.26)]:
        u=grid(1.194)
        bell=sum(np.sin(TAU*f*u)*g*np.exp(-u/k) for f,k,g in [(291,.143,1.),(434,.089,.63),(1036,.204,.433),
                                                          (1659,.178,.279),(3390,.039,.161)])
        play(y,bell*ramp(u,0.,.00042)+.306*air(r,u,368,1421)*np.exp(-u/.024),a,v)
        play(y,note(r,.669,'wood',.29),a+.017,v*.84)
    for a,v in [(15.17,.188),(16.109,.224),(18.62,.163),(19.691,.172),(20.22,.189)]:
        play(y,creak(r,r.uniform(.356,.587),-.789),a,v)
    for a in [19.637,19.761,38.179,44.981]:
        play(y,note(r,.838,'skin',.74),a,.249)
    return space(y,r,.533)

def wash(r):
    t=grid(LENGTH)+tide.START
    u=np.arange(tide.START,tide.END+.02,.02)
    flow=np.interp(t,u,[tide.speed(a)/tide.FAST for a in u])
    roof=ramp(t,22.79,25.362)*ramp(t,30.74,28.78)
    flap=air(r,t,173,452)*.15+air(r,t,602,1714)*.124+air(r,t,2026,6587)*.048
    y=(air(r,t,81,262)*.198+flap)*(.34+flow*.66)*(.664+.124*np.cos(t*8.)+.227*np.cos(t*3.131))
    for at in np.arange(tide.START+.16,tide.END-.08,.256):
        a=at+r.uniform(-.126,.112)
        g=.244+tide.speed(a)*.425
        dur=r.uniform(.121,.463)
        p=grid(dur)
        air0=.37*air(r,p,183,554)+.249*air(r,p,897,2614)+.129*air(r,p,3252,8849)
        play(y,air0*ramp(p,0.,.027)*ramp(p,dur,dur*.32),a,g*r.uniform(.057,.336))
        for i in range(r.integers(4,13)):
            v=grid(.063)
            k=r.uniform(723.,2520.)
            chirp=TAU*k*(v+r.uniform(1.14,7.248)*v*v)
            play(y,np.sin(chirp)*np.exp(-v/.011)*ramp(v,0.,.000612),a+r.uniform(.01,.184),g*r.uniform(.023,.107))
    for at,vol in [(5.497,.772),(9.68,.659),(11.81,.719),(13.98,.491),(17.14,.718),(19.57,.911),
                   (21.386,.881),(22.884,.942),(33.831,.682),(37.941,.772),(41.87,.913),(44.813,.822)]:
        p=grid(.941)
        swell=ramp(p,0.,.474)*ramp(p,.931,.548)
        v=flap[:len(p)]*1.45+air(r,p,61,161)*.126
        play(y,swell*v,at,vol)
    dark=space(poles(y,59,1404),r,.465)
    return y*(1.-.733*roof)+dark*roof*1.62
def design():
    table=ROOT/'SourceAssets/Audio/field_manifest.json'
    meta=json.loads(table.read_text())
    folder=table.parent/'Prepared'
    t=grid(LENGTH)+tide.START
    duck=np.ones_like(t)
    for a,role in CUES:
        b=a+sf.info(folder/('VO_'+SPECIAL.get(role,role)+'.wav')).duration
        duck*=1.-.466*ramp(t,a-.258,a+.04)*ramp(t,b+.327,b-.072)
    tracks=[]
    for key,func,seed,level,gain in [('RiverSwift',music,15711,.133,.421),('Belay',rig,37564,.138,.459),('ArchWake',wash,69861,.104,.419)]:
        z=func(np.random.default_rng(seed))
        z=.861*np.tanh(z*level/rms(z))*ramp(t,tide.START,tide.START+.031)*ramp(t,tide.END-.013,tide.END-.74)*duck
        f=folder/('S_'+key+'.wav')
        sf.write(f,z,SR,subtype='PCM_16')
        assert np.abs(z).max()<.95 and db(z)>-29. and len(z)==round(LENGTH*SR)
        tracks.append(gain*z)
        meta[:]=[m for m in meta if m['name']!=key]
        meta.append(dict(name=key,source='Tools/grain_sound.py',loop=False,length=len(z)/SR,
                         channels=1,frequency=SR,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
        print(key,len(z)/SR,db(z),round(float(np.abs(z).max()),4),flush=True)
    table.write_text(json.dumps(meta,indent=2))
    mix=sum(tracks)
    for a,role in CUES:
        x,rate=sf.read(folder/('VO_'+SPECIAL.get(role,role)+'.wav'))
        play(mix,sg.resample_poly(x,SR,rate),a,.913)
    sf.write(ROOT/'QA/SwiftRead.wav',np.tanh(mix),SR,subtype='PCM_16')
    rows=['// Generated by Tools/grain_sound.py','#pragma once','namespace SwiftCalls','{']
    rows.append('    constexpr double When[]={'+','.join(str(s) for s,_ in CUES)+'};')
    rows.append('    constexpr int32 Who[]={'+','.join(str(int(role[1:])) for _,role in CUES)+'};')
    rows.append('    constexpr const TCHAR* Reads[]={'+','.join('TEXT("'+SPECIAL.get(role,'GrainHail')+'")' for _,role in CUES)+'};')
    rows.append('}')
    (ROOT/'Source/Bianjing/GrainBells.inl').write_text('\n'.join(rows)+'\n',encoding='utf8')
if __name__=='__main__':design()
