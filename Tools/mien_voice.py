"""Mandarin speech curves. Only compact weights and line IDs ship.
Map script readings to rough CIF landmarks, seek the vowel peaks in each
recording jointly, then anticipate the next consonant with the lips and
let the jaw lag a little. No dependency on recognisers during play.
"""
import csv, re, argparse, json, math, struct, hashlib, difflib
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.ndimage import gaussian_filter1d
ROOT=Path(__file__).resolve().parents[1]
QA=ROOT/'QA/Mien'
SOURCE=ROOT/'SourceAssets/Audio/Prepared'
SHIPPED=ROOT/'Content/River/Data'
STEP=.01
FPS=60
def smooth(x,value):
    return gaussian_filter1d(x,value/STEP,mode='constant',truncate=3.)
def ramp(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def vowels(audio,rate):
    hop=int(round(rate*STEP))
    assert abs(hop/rate-STEP)<1e-6
    n=hop*4
    buffer=np.pad(audio,(n//2,n//2))
    spectrum=np.abs(np.fft.rfft(
        np.lib.stride_tricks.sliding_window_view(buffer,n)[::hop]*np.hanning(n),axis=1))**2
    t=np.arange(len(spectrum))*STEP
    bands=np.fft.rfftfreq(n,1./rate)
    def power(lo,hi):return spectrum[:,(bands>=lo)&(bands<hi)].sum(axis=1)
    centred=power(145,1420)+.27*power(1420,3200)
    sibilance=power(3600,10900)
    loud=np.quantile(centred,.968)+1e-9
    voice_db=10.*np.log10(1e-7+centred/loud)
    loud_db=10.*np.log10(1e-7+(centred+sibilance*.45)/loud)
    # A loud hiss should not produce a wide-open mouth.
    s=1.-.77*ramp(.05,.87,sibilance/(sibilance+centred+loud*.0002))
    voiced=ramp(-38.,-6.,voice_db)*s
    intensity=np.clip(1.+voice_db/28.,0.,1.15)*s
    return t,voiced,intensity,loud_db,s
def anchor(key,r,step):
    alpha=np.array(r['alpha'])
    marks=step*np.interp(1.5+np.arange(len(r['words'])-1),np.cumsum(alpha),np.arange(len(alpha)))
    script=r['syllables']
    heard=r['pinyin']
    # These were reviewed in the delivered takes. The character model
    # split a long final, or found a short transitional vowel. Remove no
    # text from the script. One reply starts at its second written word.
    trim={'B11':4,'B127':3,'B150':14,'B35':7}
    if key in trim and len(marks)==len(script)+1:
        i=trim[key]
        marks[i-1]=.675*marks[i-1]+.325*marks[i]
        marks=np.delete(marks,i)
    if len(marks)==len(script):return marks
    # A foreign letter can represent a homophone or a pickup. Match
    # stable runs of readings before stretching any untranscribed gap.
    if not len(marks):return np.linspace(.01,r['seconds']-.12,len(script))
    ref=np.linspace(0.,len(marks)-1,len(heard))
    left=[-1];right=[-1.]
    for i,j,n in difflib.SequenceMatcher(None,script,heard,autojunk=False).get_matching_blocks():
        for k in range(n):
            left.append(i+k);right.append(ref[j+k])
    left.append(len(script));right.append(float(len(marks)))
    idx=np.interp(np.arange(len(script)),left,right)
    return np.interp(idx,np.arange(-1,len(marks)+1),np.r_[0.,marks,r['seconds']-.024])
def peaks(x,voice,intensity,at):
    envelope=smooth(voice,.012)
    fine=smooth(intensity,.014)
    reward=.62*envelope+1.4*fine+1.7*(fine-smooth(intensity,.057))
    # Joint choice gives each syllable a peak even if two predictor
    # spikes are a single 60 ms frame apart. Long rests remain silent.
    near=np.arange(-21,29,dtype=int)
    slots=np.clip(np.rint((at+.071)/STEP).astype(int)[:,None]+near,0,len(x)-1)
    time=x[slots]
    local=reward[slots]-.68*((time-at[:,None]-.078)/.136)**2
    prev=local[0]
    walk=[]
    for i in range(1,len(at)):
        dt=time[i,:,None]-time[i-1,None,:]
        guess=np.clip(.110+.29*(at[i]-at[i-1]),.139,.211)
        penalty=12.*np.maximum(0.,.114-dt)+.29*((np.minimum(.33,dt)-guess)/.144)**2
        penalty+=np.where(dt<.076,1000.+500.*(.076-dt),0)
        score=prev[None,:]-penalty
        best=np.argmax(score,axis=1)
        walk.append(best)
        prev=score[np.arange(len(score)),best]+local[i]
    chain=[int(np.argmax(prev))]
    for back in reversed(walk):chain.append(back[chain[-1]])
    return time[np.arange(len(at)),chain[::-1]]
def vowel_class(spell):
    # Rounding of ü, including spellings without its two dots.
    text=re.sub('^(?:zh|ch|sh|[bpmfdtnlgkhjqxrzcswy])','',spell)
    apical=spell in {'zhi','chi','shi','ri','zi','ci','si'}
    rounded=(text.startswith(('v','u','o','iong')) or spell.startswith(('w','yu','yo')))
    if spell.startswith('y') and text=='i':rounded=False
    if apical:return .41,.12,.32
    if 'a' in text:return .99,.25 if rounded else .04,.26 if spell.startswith('y') or 'i' in text else .16
    if text.endswith(('ong','ou','o')):return .68,.79,.01
    if text.endswith(('e','ei','en','eng','er')):return .68,.34 if rounded else .0,.46
    if text.endswith(('i','in','ing')) or 'iu' not in text and text.startswith('i'):
        return .43,.08 if rounded else .02,.79
    return .41,.85,.01

def readings(key,r,step):
    text=re.sub('[^一-鿿]','',r['script'])
    assert len(text)==len(r['syllables'])
    # A single nucleus for -r. At the first 空儿 the take enunciates
    # two vowels. Keep the timing of 马儿 in the stable keeper's call.
    words=[i for i,c in enumerate(text) if c=='儿' and key!='B204' and not (key=='B156' and text[i-1]=='空')]
    if key=='Repaired' and len(r['words'])==len(text):words.append(0)
    compact=dict(r)
    compact['syllables']=[s for i,s in enumerate(r['syllables']) if i not in words]
    if len(r['words'])-1==len(compact['syllables']):
        at=anchor(key,compact,step)
    else:
        marks=anchor(key,r,step)
        for index in words:
            if index>0:
                marks[index-1]=.62*marks[index-1]+.38*marks[index]
        at=np.delete(marks,words)
    return compact['syllables'],at,words

def cues(key,r,step,*,source=SOURCE,pronunciation=None):
    f=source/('VO_'+key+'.wav')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==r['wav'],key
    audio,sr=sf.read(f)
    t,voiced,intensity,loud_db,s=vowels(audio,sr)
    letters,at,joined=readings(key,r,step) if pronunciation is None else pronunciation
    y=peaks(t,voiced,intensity,at)
    mask=smooth(ramp(-43.,-21.,loud_db),.024)
    power=smooth(intensity,.020)
    main=.08*mask+.35*smooth(voiced,.017)+.57*power
    weights=np.zeros((3,len(t)))
    weight=np.zeros(len(t))
    closure=np.ones(len(t))
    emphasis=np.zeros(len(t))
    for i,(centre,word) in enumerate(zip(y,letters)):
        # Coarticulate the lips ahead of each nucleus. In a diphthong
        # the glide and the stressed vowel need a change of shape.
        delta=t-centre
        a,o,e=vowel_class(word)
        dd=delta+.013
        fall= .103 if i==len(y)-1 or y[i+1]-centre>.32 else .073
        shape=np.exp(-.5*(dd/np.where(dd<0,.064,fall))**2)
        jaw=np.full_like(t,a)
        purse=np.full_like(t,o)
        smile=np.full_like(t,e)
        if word.startswith('w') or 'ua' in word or 'ui' in word or 'uo' in word:
            glide=ramp(.018,-.076,delta)
            purse+=glide*(.91-o)
            smile*=1.-glide
            jaw*=1.-.43*glide
        if word.endswith(('ao','iao','iu','ou')):
            tail=ramp(.014,.106,delta)
            purse+=tail*(.82-o)
            jaw*=1.-.36*tail
            smile*=1.-tail
        if word.endswith(('ai','ei','ui')):
            tail=ramp(.005,.075,delta)
            purse*=1.-tail
            jaw*=1.-.38*tail
            smile+=tail*(.74-e)
        if word.startswith(('b','p','m','f')):
            # Close for bilabials and narrow the lips for a labiodental.
            moment=centre-(min(.079,(centre-y[i-1])*.47) if i else .069)
            d=t-moment
            press=ramp(-.045,-.012,d)*ramp(.047,.011,d)
            closure*=1.-press*(.66 if word.startswith('f') else 1.)
        elif word.startswith(('s','sh','x','q','ch','zh','c','z','j')):
            closure*=1.-.29*np.exp(-.5*((delta+.069)/.023)**2)
        weights+=shape*np.stack([jaw,purse,smile])
        weight+=shape
        accent=np.interp(centre,t,power)
        if not i or centre-y[i-1]>.36:accent+=.28
        emphasis=np.maximum(emphasis,(.14+.6*accent)*np.exp(-.5*((delta+.055)/.118)**2))
    jaw,purse,smile=weights/np.maximum(.041,weight)
    gate=np.maximum(mask,main)
    open_amount=main*(.105+.90*jaw)
    part=smooth(open_amount,.013)*closure
    rounded=smooth(purse*gate,.015)*(.55+.45*closure)
    spread=smooth(smile*gate,.017)*(.75+.25*closure)
    brow=np.maximum(emphasis-.19,0.)*.92
    frames=np.arange(int(math.ceil(FPS*r['seconds']))+1)/FPS
    data=np.stack([np.interp(frames,t,a) for a in [part,rounded,spread,brow]],axis=-1)
    data[-1]=0.
    quantised=np.clip(np.rint(data*255.),0,255).astype('u1')
    silent=np.flatnonzero((smooth(ramp(-47.,-31.,loud_db),.042)<.018)&(t>.09)&(t<t[-1]-.09))
    error=np.max(part[silent]) if len(silent) else 0.
    info=dict(script=r['script'],sha256=r['wav'],seconds=round(r['seconds'],4),frames=len(data),
              max=data.max(axis=0).round(3).tolist(),pause_max=round(float(error),3),
              cif_count=len(r['words'])-1,joined=joined,mean_vocality=round(float(np.interp(y,t,voiced).mean()),3),
              min_step=round(float(np.diff(y).min()),3) if len(y)>1 else None,
              anchors=at.round(3).tolist(),
              syllables=[dict(sound=w,at=round(float(a),3)) for w,a in zip(letters,y)])
    return quantised,info
def encode(name):
    k=name.encode('ascii')
    assert 1<=len(k)<64 and re.fullmatch('[A-Za-z0-9_]+',name),name
    return bytes([len(k)])+k
def compile_lines(all_clips):
    pack=QA/('Syllables.json' if all_clips else 'Pilot.json')
    book=json.loads(pack.read_text(encoding='utf-8'))
    build=json.loads((ROOT/'Design/mien.json').read_text(encoding='utf-8'))
    actors=set(build['actors'])
    out={}
    data=bytearray(b'VIS1'+struct.pack('<HH',FPS,len(actors)))
    for key in sorted(actors):data.extend(encode(key))
    wanted=actors.copy()
    with (ROOT/'Design/encounters.tsv').open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f,delimiter='|'):
            if row['Owner'] in actors:wanted.add(row['Id'])
    assert wanted<=set(book['words']),wanted-set(book['words'])
    data.extend(struct.pack('<H',len(wanted)))
    for key,r in book['words'].items():
        wave,info=cues(key,r,book['model']['seconds_per_frame'])
        out[key]=info
        if key in wanted:
            data.extend(encode(key)+struct.pack('<H',len(wave))+wave.tobytes())
        if not all_clips or info['mean_vocality']<.48 or (info['min_step'] or 1.)<.07:
            print(key,info['mean_vocality'],info['pause_max'],[x['at'] for x in info['syllables']])
    meta=dict(model=book['model'],hz=FPS,channels=['Part','Round','Spread','Lift'],
              count=len(wanted),bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),cues=out)
    (QA/'Cues.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),encoding='utf-8')
    (SHIPPED/'Mien.bin').write_bytes(data)
    print(len(out),'analysed',len(wanted),'staged',len(data),'bytes')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--all',action='store_true')
    compile_lines(parser.parse_args().all)
