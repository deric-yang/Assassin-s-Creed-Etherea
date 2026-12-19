"""Direct the children's lines as pitched theatre parts. The performers
are adult stock voices. Audition WAVs stay in QA. No voice cloning.
"""
from voice_audit import *
import subprocess,imageio_ffmpeg
ROOM=ROOT/'QA/Kin'
BEND={'B224':(1.215,1.044),'B226':(1.18,1.06),'B228':(1.132,1.051),'B230':(1.118,1.007),
      'B237':(1.182,1.034),'B238':(1.164,1.016),'B239':(1.173,1.057),'B240':(1.142,1.047)}
def lift(k,tone,pace,flavour,finish=False):
    voice,rate=mono(RAW/(k+'.mp3'))
    if flavour=='rubber':
        fx=f'rubberband=pitch={tone}:tempo={pace}:pitchq=quality:window=short:channels=together'
    else:
        fx=f'asetrate={int(round(tone*rate))},aresample=32000,atempo={pace/tone}'
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-nostdin','-v','error','-f','f32le','-ar',str(rate),'-ac','1','-i','pipe:0','-af',fx,'-f','f32le','-ac','1','-ar','32000','pipe:1']
    # Minor padding keeps the hard attack intact in the long transform.
    raw=np.pad(voice,(round(rate*.19),round(rate*.27)))
    data=subprocess.run(cmd,input=raw.astype('f').tobytes(),stdout=subprocess.PIPE,check=True).stdout
    snd=np.frombuffer(data,dtype='<f4').astype(float)
    a,b=np.flatnonzero(abs(snd)>.0028)[[0,-1]]
    snd=snd[max(a-1420,0):min(b+2400,len(snd))]
    snd,gain=normalize(snd,32000,-17.5)
    return (snd,gain) if finish else snd
def audition():
    ROOM.mkdir(exist_ok=True,parents=True)
    out=[]
    for k in ('B224','B226'):
        for source,amount in [('rate',1.),('rubber',1.),('rate',.827)]:
            tone,pace=BEND[k]
            y=lift(k,1.+amount*(tone-1.),pace,source)
            out.extend([y,np.zeros(8700)])
    sf.write(ROOM/'Read.wav',np.hstack(out),32000)
def master():
    from kin_voices import cast
    render(cast(),'Kin')

def render(lines,label):
    owners={r['Id']:r.get('Owner',r['Id']) for r in lines}
    stage(lines,label)
    report=ROOT/'QA'/('Speech_'+label+'.json')
    records=json.loads(report.read_text(encoding='utf8'))
    assert len(records)==len(owners)==len(lines)
    reel=[]
    for r in records:
        k=r['id']
        dest=OUT/('VO_'+k+'.wav')
        if owners[k] in BEND:
            tone,pace=BEND[owners[k]]
            out,gain=lift(k,tone,pace,'rate',True)
            sf.write(dest,out,32000,subtype='PCM_16')
            dur=round(len(out)/32000,4)
            assert .8<dur<8 and abs(dur-r['duration'])<.75
            r.update(sourceDuration=r['duration'],duration=dur,subtitleIn=0.,subtitleOut=dur,fromAlignment=False,
                wave_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),peak=float(abs(out).max()),gain=round(gain,6),
                treatment=dict(pitch=tone,pace=pace,method='asetrate/aresample/atempo'))
        r['reelStart']=round(sum(len(x) for x in reel)/16000,4)
        snd,rate=mono(dest)
        assert rate==32000 and np.max(abs(snd))<.961
        reel.extend([signal.resample_poly(snd,1,2),np.zeros(12000)])
    report.write_text(json.dumps(records,indent=2))
    sf.write(report.with_suffix('.mp3'),np.concatenate(reel),16000,format='MP3',compression_level=.6)
    print('mastered',len(records),round(sum(r['duration'] for r in records),3))
if __name__=='__main__':
    if '--master' in sys.argv:master()
    else:audition()
