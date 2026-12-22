"""Footfalls on overlapping fired tiles, suspended planks and hemp rope.
Synthesis only. Each voice has its own resonant modes, grain and release.
"""
from pathlib import Path
import hashlib, json
import numpy as np
from scipy import signal
import soundfile as sf

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'SourceAssets/Audio/Prepared'
SOURCE='Tools/roof_sound.py'
HZ=48000
BANKS=('PanTile','Footbridge','Hawser')

def voice(bank,index):
    rng=np.random.default_rng(72483+index*41+BANKS.index(bank)*9133)
    rand=rng.uniform
    t=np.arange(round(HZ*.49))/HZ
    y=np.zeros_like(t)
    def puff(at,life,slope=.0011):
        age=np.maximum(t-at,0.)
        return np.exp(-age/life)*(1-np.exp(-age/slope))
    def noise(lo,hi):
        f=signal.butter(3,(lo,hi),btype='bandpass',fs=HZ,output='sos')
        x=signal.sosfilt(f,rng.normal(size=len(t)))
        return x/np.std(x)
    def mode(at,hz,tail,gain,slide=0.):
        dt=t-at
        return gain*puff(at,tail,.00063)*np.sin(2*np.pi*(hz*dt+.5*slide*dt*dt))
    descent=rand(.006,.014)
    roll=descent+rand(.048,.082)
    pitch=rand(.908,1.113)
    struck=rand(.66,1.172)
    # A single heel, loading of the forefoot and the cloth sole releasing.
    y+=rand(.33,.57)*puff(descent,rand(.011,.021),.00184)*noise(73,194)
    y+=rand(.264,.449)*puff(roll,rand(.017,.027),.0021)*noise(74,259)
    y+=.126*puff(descent*.47,.027,.004)*noise(330,1240)
    y+=rand(.043,.097)*puff(roll+.008,.044,.008)*noise(1103,4180)
    y+=rand(.047,.13)*puff(.0004,.033,.004)*noise(521,2606)
    # Short reflections from the sole, not long synthetic ringing.
    if bank=='PanTile':
        # The clay plates do not ring like metal. A neighbour lifts and
        # settles against the ridge under the same foot, slightly later.
        for lag,level in [(0.,1.),(rand(.014,.031),.54),(roll-descent,.386)]:
            at=descent+lag
            tint=rand(.927,1.08)*pitch*(.96+.021*index)
            for f,d,a in ((201,.021,.191),(712,.013,.189),(1337,.018,.134),
                          (1934,.015,.113),(3319,.013,.091),(5321,.013,.073)):
                y+=mode(at,f*tint,d*rand(.89,1.119),a*level)
            y+=puff(at,.004,.00057)*level*struck*(.431*noise(932,2620)+.287*noise(3100,8970))
        y+=.081*puff(roll+.016,.021,.003)*noise(1710,6710)
        if index!=3:
            # Slight play in a wet tile, usually one small answering tick.
            tick=roll+rand(.027,.082)
            y+=mode(tick,rand(1481,1827),.023,.053)+mode(tick,rand(818,937),.025,.064)
            y+=.134*puff(tick,.006)*noise(942,3441)
    elif bank=='Footbridge':
        # Air under loose boards, gussets and a secondary load on the next plank.
        for lag,level in ((0.,1.),(roll-descent,.48)):
            at=descent+lag
            for f,d,a in ((96,.047,.61),(143,.031,.397),(321,.023,.264),
                          (566,.014,.19),(901,.013,.11),(2460,.008,.107)):
                y+=mode(at,f*pitch,d*rand(.819,1.101),a*level)
            y+=puff(at,.016)*level*.34*noise(103,546)
            y+=puff(at,.007,.00051)*level*.25*noise(783,3452)
        y+=mode(roll+rand(.013,.031),rand(272,481),.026,.097,rand(-617,574))
        y+=rand(.089,.253)*puff(roll-.016,.029,.006)*noise(779,2093)
        for j in range(3+index):
            y+=.119*puff(roll+.03+rand(.009,.016)*j,.007)*noise(375,1099)
    else:
        # The twist tensions under weight. Dry fibre friction has no sharp
        # clack. The low response dies before the next foot is planted.
        y+=mode(descent+.008,76*pitch,.067,.32,111.)
        y+=mode(descent+.013,129*pitch,.049,.24,-114.)
        y+=.126*puff(descent,.041,.008)*noise(227,1182)
        y+=.116*puff(roll,.063,.012)*noise(1443,5381)
        bent=noise(231,947)
        fibres=noise(584,3018)
        for k in range(13):
            a=roll+.016+.0088*k+rand(-.002,.002)
            y+=puff(a,.0047)*rand(.039,.123)*(bent+.476*fibres)
        y+=.061*puff(roll+.043,.073,.012)*noise(125,612)
    # A few dense, off-axis arrivals prevent the contact from sounding
    # like a close-miked drum even on bare stone under a tiled roof.
    bounce=rand(.005,.019)
    for i in range(6):
        delay=round(HZ*(bounce+rand(.0015,.039)))
        y[delay:]+=rand(.034,.109)*y[:-delay]
    y+=rand(.032,.067)*puff(roll+rand(.011,.041),.052,.014)*noise(616,2891)
    y*=np.clip((t[-1]-t)/.062,0,1)
    y=signal.sosfilt(signal.butter(2,56,btype='highpass',fs=HZ,output='sos'),y)
    return .756*np.tanh(y*(.128/np.std(y[:HZ//20])))

def render(dest):
    entries=[]
    for key in BANKS:
        for i in range(1,5):
            y=voice(key,i)
            assert np.isfinite(y).all() and .082<np.std(y[:HZ//20])<.118 and np.max(abs(y))<.76
            name=key+str(i)
            file=dest/('S_'+name+'.wav')
            sf.write(file,y,HZ,subtype='PCM_16')
            entries.append(dict(name=name,source=SOURCE,loop=False,frequency=HZ,channels=1,
                    length=len(y)/HZ,sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
    return entries

if __name__=='__main__':
    f=OUT.parent/'field_manifest.json'
    rows=[r for r in json.loads(f.read_text(encoding='utf-8')) if r.get('source')!=SOURCE]
    made=render(OUT)
    assert not set(r['name'] for r in rows).intersection(r['name'] for r in made)
    f.write_text(json.dumps(rows+made,ensure_ascii=False,indent=1),encoding='utf-8')
