"""River soundscape requests and local WAV conversion, each POST reserved separately."""
from pathlib import Path
import sys,json,hashlib,subprocess
ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/'SourceAssets/Audio/Field'
DEST=ROOT/'SourceAssets/Audio/Prepared'
SCENES={
  'Warble':(2.68,'A tiny pair of old brass bells tied to silk cord tinkle delicately a few times, like light wind chimes in a courtyard, high clear texture in dry silence. No background.',False),
  'PlayDrum1':(1.61,'Single firm deep downbeat on an enormous traditional Chinese barrel drum. The woody attack and round resonant hide ring out and decay in isolation. One thump only on silence. No score.',False),
  'PlayDrum2':(1.29,'One single powerful resonant stroke on a great hide drum. Heavy low body, wooden stick transient, followed by silence. Isolated. No other sounds.',False),
  'PlayDrum3':(1.2,'A close crisp dry low tap on the rim side of a large Chinese wooden festival drum. One strike in an empty theatre. No music.',False),
  'PlayDrum4':(1.5,'One strong booming hit on a large barrel drum by a Chinese opera percussionist. Clean low thud, short bright hide attack, one hit then silence.',False),
  'WoodClap':(1.1,'A pair of hardwood clappers struck together once by a Chinese theatre player, close dry sharp hollow clack then silence. No music.',False),
  'Gong':(4.35,'A single dramatic low Chinese opera gong struck once. A bronze swell and a long warm metallic decay. A single gong in isolation. No voice or music bed.',False),
  'Pan':(2.04,'One sharp ascending high pitched small Chinese opera brass hand gong. A single metallic strike and clear falling decay. Isolated, no background sound.',False),
  'RainBell':(2.67,'Silver chime hung from a traditional wooden eave in a gentle breeze. Soft clear notes with small irregular spaces and a natural short tail, isolated on silence.',False),
  'Fanfare':(4.45,'A short fluttering descending phrase on a single traditional Chinese bamboo dizi flute, bright clear tone, slight breath and grace notes. Solo instrument in silence. No backing.',False),
  'Bloom1':(1.81,'A vivid short burst of flame blooming upwards in open air, warm low whoom and a little fluttering crackle fading fast. Natural theatrical fire whoosh. No explosions, crowd or music.',False),
  'Bloom2':(2.09,'Isolated natural burst of a bright rushing bonfire flaring suddenly upward, soft hot roar becoming wispy crackle, fading out rapidly. No background noise.',False),
  'Bloom3':(3.06,'A large dramatic visual effects flame plume, sudden breathy rush, wide crackling hot roar for a moment and then a few sparks. No explosion, music or other sounds.',False),
  'Applause1':(3.86,'Short swell of delighted applause by about two dozen Chinese spectators after an acrobatic trick. Hands clapping, delighted gasps. Sudden onset then smooth decay. No distinct words, music or whistles.',False),
  'Applause2':(3.2,'A small audience of adults in a Chinese theatre cheering and applauding in delight, brief excited exclamation then light clapping dying away naturally. No music or speech.',False),
  'Applause3':(4.74,'A small excited courtyard crowd in China with a rising spontaneous cheer and lively hands applauding then dying down to silence. No intelligible words or music.',False),
  'Murmur':(2.07,'A dozen people gasp together in awe and anticipation then fall silent, close medium distance, restrained. No words, clapping or music. Dry isolated sound.',False),
  'Volley1':(1.05,'One dry contact of a leather shoe with a softly inflated hand sewn leather ball, thup, close isolated, no voices, no crowd.',False),
  'Volley2':(1.03,'One hollow soft leather football kicked briskly upward by a cloth slipper, dull tap with a very short tail. Foley, isolated on silence.',False),
  'Volley3':(1.03,'A compact leather ball hitting a leather boot once, quiet hollow pop and a scuff, close dry field recording on silence.',False),
  'Volley4':(1.1,'A single solid hollow tap of a hand sewn inflated leather ball off a foot, definite short thud then silence. Sports foley only.',False),
  'VolleyNet':(1.59,'Single soft hollow ball bouncing off a taut natural rope net, one springy little thump with a short rope shaking sound. Isolated with no background noise.',False),
  'DustKick':(1.4,'Single shoe sliding across damp packed earth mixed with a heavy small ball bouncing twice. Soft damp sandy foley, close-up. No other ambient noise.',False),
  'Race':(15.6,'Natural close recording of a modest old mill stream churning against horizontal wooden paddles. Fine, low, continuous wash of water, with little bubbles and a light irregular trickle. No machinery, birds, wind, talking, or music.',True),
  'SluiceUp':(2.08,'A single short clack releasing a wooden latch, rope drawing softly through wooden pulleys under strain, and a soft, deep wood stop. One smooth two second movement. Dry studio foley, only wood and hemp, no voices, no music.',False),
  'SluiceDown':(2.16,'One old wet thick oak panel sliding slowly down in wooden uprights. Brief rope friction followed by one very soft damp clunk as the panel settles. Close studio recording. No metal, no springs, no voices or music.',False),
  'Axle1':(.91,'One soft low-pitched wooden creak and a muffled hollow knock from a turning wooden waterwheel axle under load. Short close clean foley on silence. No metallic tone, no music, no voices.',False),
  'Axle2':(.89,'One very brief bassy wood-on-wood rub from a heavy wet timber turning slowly. Quiet, hollow, close perspective, studio, no other sounds.',False),
  'Axle3':(1.01,'A single muted clop of an old wooden paddle against moving water, accompanied by a faint lignous crackle. Delicate studio foley, quiet, close, without voices, music or machinery.',False),
  'Axle4':(.83,'The soft squeak of a damp heavy wooden wheel at the instant it bears down on the wooden bearing. One short, warm low-pitched sound on silence, no metal, no speech or music.',False),
  'Gangway':(1.25,'One hinged wooden ferry gangplank lowering on a small boat. Light rope creak followed by a muffled hollow wood clunk. Old damp planks. Dry isolated foley, no music, no voice, no wind.',False),
  'Oar1':(1.45,'One quiet stroke of a wooden scull cutting the water beside a small wooden boat. A tiny splash and a soft rolling eddy of river water, immediate start. Recorded close. No boat motor, no music, isolated on silence.',False),
  'Oar2':(1.31,'A wooden oar blade gently pulled through still water once. Close intimate liquid swirl, small splash and a few soft drips, just one stroke. No people, engine, wind or music.',False),
  'Oar3':(1.59,'Canoe foley, a single subtle watery pull of an oar through calm river water, with the barest soft creak of the handle. Close perspective. No voice, engine, birds or music.',False),
  'Oar4':(1.41,'One small oar swishing quietly through a tranquil canal. Gentle eddy and soft trickling bubbles. Single short isolated sound in silence, close perspective. No other sounds.',False),
  'RoofRain':(18,'Gentle unbroken spring drizzle pattering on hundreds of ceramic roof tiles, quiet natural field recording. Occasional droplets trickle from wooden eaves. Warm close perspective, no thunder, no wind gust, no music, no voices.',True),
  'Canal':(18,'Small river waves gently lapping against an old timber pier, quiet wooden hulls rubbing occasionally and small plops of water, slow spacious canal field ambience, no engine or music or voices.',True),
  'Market':(18,'Distant busy traditional Chinese outdoor street market crowd walla, softly overlapping many indistinct Mandarin voices, subdued bustle, occasional distant wooden cart wheels. No dominant words, no music or modern street sounds.',True),
  'Rigging':(13,'Soft low creaking wooden deck of a Chinese cargo boat, mild water lapping and occasional light rope movement, natural ambience, no music or voices.',True),
  'Eaves':(14,'Isolated tiny bronze wind chime outside a timber teahouse. Quiet, long rests and just a few delicate uneven hanging bell rings in a very gentle breeze. Natural, no music.',True),
  'Tinder':(1.31,'Close intimate foley, a tiny paper lantern being lifted softly from a little wooden tray. A brief dry bamboo rattle and delicate rustle of paper together starting right away then fading. One quiet sound, no music or voice, no metallic clang.',False),
  'Float':(1.67,'Foley close up, a little wooden float placed gently on a still pond, a single delicate small plop with two soft ripple sounds receding. Natural small scale. No wind, no music, no voices, isolated on silence.',False),
  'Pour':(2.23,'An intimate field recording, a thin steady stream of hot tea slowly poured into a small ceramic cup, the pitch rises as it fills, one final drip. Only the gentle liquid, no surroundings, no music or speech.',False),
  'Cup':(1.03,'Single light clink of a small porcelain tea cup being set down on a wooden tea tray, realistic intimate soft foley, clean transient and delicate ceramic overtone, recorded close up, silence after, no music.',False),
  'Survey':(6.6,'A single resonant soft bronze chime and airy bamboo flute breath blending with a whisper of wind, a restrained spacious musical discovery cue, long fading resonance, no drums or voices.',False),
  'Plunge':(1.65,'Rushing air past clothing during a long rapid jump, short gentle cloth rustle rising into a windy whoosh through the air, clean isolated realistic sound effect, no impact.',False),
  'Straw':(1.25,'A single cushioned deep thump of a heavy canvas sack falling into a pile of dry hay, close rustling straw trailing off naturally. No voices.',False)
}
for k in range(1,5):
    SCENES['Board'+str(k)]=(.72,'A single soft footstep of a cloth slipper on a damp old wooden bridge plank. A short subtle wooden thok with slight creak. Exactly one distinct hit starting immediately, quiet dry isolated foley.',False)
def prepare():
    DIR.mkdir(parents=True,exist_ok=True)
    for name,(duration,prompt,loop) in SCENES.items():
        f=DIR/(name+'.json')
        if not f.exists():f.write_text(json.dumps(dict(text=prompt,duration_seconds=duration,loop=loop,prompt_influence=.5,model_id='eleven_text_to_sound_v2'),indent=2))
def request(names):
    for name in names:
        assert name in SCENES
        if (DIR/(name+'.mp3.request.json')).exists():continue
        run=subprocess.run([sys.executable,str(ROOT/'Tools/generate_sfx.py'),'--request',str(DIR/(name+'.json')),'--output',str(DIR/(name+'.mp3'))],capture_output=True)
        print(name,run.returncode,'not written' if run.returncode else 'stored',flush=True)
def intimacy(name,x):
    # Match the small props to the existing canal rather than using the dry one-shots as-is.
    from voice_audit import mono
    from scipy import signal
    import numpy as np
    if name=='Gangway':
        x=signal.resample_poly(x,128,101)
        x=signal.sosfilt(signal.butter(2,3190,fs=32000,output='sos'),x)[:35482]
        return x*np.minimum(1.,np.arange(len(x))[::-1]/3851.)
    if name.startswith('Oar'):
        # Each source is a detail layer. Use separate stretches of wash for the
        # broad part of the pull, falling away while the blade is feathered.
        k=int(name[-1])-1
        raw,sr=mono(DIR/'Canal.mp3')
        broad=signal.resample_poly(raw,32000,sr)
        length=32943
        start=[976,108327,365967,251407][k]
        broad=broad[start:start+length]
        x=signal.resample_poly(x,100,[67,74,82,59][k])
        x=signal.sosfilt(signal.butter(2,[2706,3749,2133,1316][k],fs=32000,output='sos'),x)
        detail=np.zeros(length)
        offset=[5857,1825,717,7113][k]
        used=min(length-offset,len(x))
        detail[offset:offset+used]=x[:used]
        t=np.arange(length)/32000
        wash=broad/max(.0001,np.std(broad))
        pull=(1-np.exp(-19*t))*np.exp(-2.94*t)*(1+.392*np.sin(12.35*t+k*.47))
        tail=(1-np.exp(-5*t))*np.exp(-5.3*t)
        accent=detail/np.max(abs(detail))*[.794,.897,.82,.37][k]
        return (wash*pull+accent*(np.exp(-1.44*t)+tail))*np.minimum(1,(1.02-t)/.219)
    if name not in ('Float','Tinder','Cup'):return x
    def filtered(y,hz):
        return signal.sosfilt(signal.butter(2,hz,fs=32000,output='sos'),y)
    x=x/max(abs(x))
    if name=='Float':
        # Air escaping from the cup blends into disturbed water at the landing.
        src,sr=mono(DIR/'Canal.mp3')
        y=signal.resample_poly(src,32000,sr)[37232:37232+len(x)]
        y=y/max(abs(y))
        t=np.arange(len(x))/32000
        wash=(1-np.exp(-49*t))*np.exp(-3.77*t)
        return .31*filtered(x,3480)+1.32*wash*y
    if name=='Tinder':
        x=filtered(x,3300)
        x=x[:27902]
        return x*np.exp(-np.arange(len(x))*.000052)
    t=np.arange(len(x))/32000
    x=filtered(x,6230)*np.exp(-6.3*t)
    return x+(.081*np.sin(t*17872.)+.034*np.sin(t*25341.))*np.exp(-11.54*t)
def bake():
    from voice_audit import normalize,mono
    from scipy import signal
    import soundfile as sf, numpy as np
    meta=[]
    for name,(d,prompt,loop) in SCENES.items():
        f=DIR/(name+'.mp3')
        if not f.exists():continue
        if name=='WoodClap':
            # The isolated clapper master has very low level. Check its dynamic range
            # before normalising. The guard on voice clips remains unchanged.
            stems,sr=sf.read(f,always_2d=True)
            data=stems.mean(1)
            assert np.isfinite(data).all() and np.std(data)>.0002 and max(abs(data))>.001
        else:data,sr=mono(f)
        filt=signal.butter(2,48,btype='highpass',fs=sr,output='sos')
        data=signal.sosfilt(filt,data)
        x=signal.resample_poly(data,32000,sr)
        if loop:
            # Crossfade the end over the beginning and rotate to a continuous splice.
            N=28800
            r=np.linspace(0,np.pi/2,N)
            x=np.r_[x[N:-N],x[-N:]*np.cos(r)+x[:N]*np.sin(r)]
            g=min(.81/max(abs(x)),.071/max(.0001,np.mean(x*x)**.5))
            x*=g
        else:
            if name.startswith(('Oar','Board','PlayDrum','Volley')) or name in ('WoodClap','DustKick','Straw','Tinder','Float','Pour','Cup'):
                i=np.where(abs(x)>.1*max(abs(x)))[0][0]
                x=x[max(0,i-320):]
            x,g=normalize(intimacy(name,x),32000,-20.5)
        out=DEST/('S_'+name+'.wav')
        sf.write(out,x,32000,subtype='PCM_16')
        meta.append(dict(name=name,loop=loop,source=f.relative_to(ROOT).as_posix(),length=len(x)/32000,peak=float(max(abs(x))),gain=float(g),
                       sha256=hashlib.sha256(out.read_bytes()).hexdigest()))
        if name in ('Tinder','Float','Cup'):meta[-1]['mix']='ambience.intimacy'
        if name.startswith(('Gangway','Oar')):meta[-1]['mix']='ambience.intimacy'
        if name.startswith('Oar') or name=='Float':meta[-1]['wash']='SourceAssets/Audio/Field/Canal.mp3'
    for n in range(1,5):
        src=ROOT.parent/'SourceAssets/Audio/Stone'/f'Stone_{n:02}.wav'
        record=json.loads(src.with_suffix('.json').read_text())
        assert hashlib.sha256(src.read_bytes()).hexdigest()==record['sha256']
        (DEST/f'S_Stone{n}.wav').write_bytes(src.read_bytes())
        meta.append(dict(name='Stone'+str(n),source='../SourceAssets/Audio/Stone/'+src.name,loop=False,sha256=record['sha256']))
    import rain_sound
    import watermill_sound
    watermill_sound.design(meta,DEST)
    import stage_sound
    stage_sound.design(meta,DEST)
    rain_sound.design(meta,DEST)
    import crane_score
    crane_score.design(meta,DEST)
    import watch_sound
    watch_sound.design(meta,DEST)
    import within
    within.design(meta,DEST)
    import ash_foley
    ash_foley.design(meta,DEST)
    (ROOT/'SourceAssets/Audio/field_manifest.json').write_text(json.dumps(meta,indent=2))
    print(len(meta),'effects')
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    if sys.argv[1]=='request':request(sys.argv[2:])
    if sys.argv[1]=='bake':bake()
