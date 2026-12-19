"""Compare every decoded picture with the UE frame ledger. Check the
encoded stereo track against the timed output bus at multiple points."""
from pathlib import Path
import csv,json,sys,subprocess,hashlib,re
from PIL import Image
import numpy as np
import soundfile as sf
from scipy.signal import correlate
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parents[1]
EXE=imageio_ffmpeg.get_ffmpeg_exe()

def listen(folder,take,output):
    rate=48000
    stereo=np.frombuffer(subprocess.check_output([EXE,'-v','error','-xerror','-i',
        str(output),'-vn','-ac','2','-ar',str(rate),'-f','f32le','-']),'<f4').reshape(-1,2)
    assert abs(len(stereo)/rate-take['seconds'])<.026
    peak=np.max(abs(stereo))
    assert .008 < peak < .991
    checks=[]
    with sf.SoundFile(folder/'Output.wav') as source:
        assert source.samplerate==rate
        for k in np.linspace(.12,take['seconds']-.57,17):
            stop=round(k*rate)
            source.seek(round(take['offset']*rate)+stop)
            raw=source.read(19200,dtype='float64').mean(axis=1)
            mix=stereo[stop-2400:stop+19200+2400].astype(float).mean(axis=1)
            c=correlate(mix,raw,mode='valid',method='fft')
            at=int(c.argmax())
            fit=float(c[at]/(np.linalg.norm(raw)*np.linalg.norm(mix[at:at+len(raw)])+1e-12))
            delay=round((at-2400)*1e3/rate,4)
            assert fit>.67 and abs(delay)<4,(k,fit,delay)
            checks.append([round(float(k),4),round(fit,5),delay])
    return dict(seconds=len(stereo)/rate,peak=float(peak),correlationAtSeconds=checks)

def inspect(name,label='Take'):
    assert label in ('Take','Cut')
    assert re.fullmatch('[A-Za-z0-9_-]+',name)
    folder=ROOT/'Saved/Checks'/name
    take=json.loads((folder/(label+'.json')).read_text())
    rows=list(csv.DictReader((folder/'Picture.csv').open()))
    if label=='Cut':
        rows=rows[take['firstFrame']:take['endFrameExclusive']]
        name+='_Cut'
    num=take['frames']
    fps=take['fps']
    assert num==len(rows)
    clock=np.array([float(r['clock']) for r in rows])
    assert np.max(abs(np.diff(clock)-1/fps))<.0005
    assert all(int(a['world'])+1==int(b['world']) for a,b in zip(rows,rows[1:]))
    v=np.array([[float(r[k]) for k in ['x','y','z','pitch','yaw','fov']] for r in rows])
    d=np.diff(v,axis=0)
    d[:,4]=(d[:,4]+180.)%360.-180.
    cuts=np.flatnonzero((np.linalg.norm(d[:,:3],axis=1)>1.4)|(abs(d[:,3:]).max(axis=1)>18.))+1
    indices=np.unique(np.r_[np.linspace(0,num-1,24,dtype=int),cuts,cuts-1])
    marks=[dict(frame=int(i),time=round(i/fps,4),place=rows[i]['mark']) for i in cuts]
    w,h=320,180
    assert take['size'][0]*h==w*take['size'][1]
    output=folder/(label+'.mp4')
    result=dict(sha256=hashlib.sha256(output.read_bytes()).hexdigest(),
        bytes=output.stat().st_size,cuts=marks,track=listen(folder,take,output))
    flags=[EXE,'-loglevel','error','-xerror','-threads','4','-i',str(output),
        '-map','0:v:0','-vf','scale=320:180:in_color_matrix=bt709:flags=area',
        '-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
    cols=4
    sheet=Image.new('RGB',(cols*w,h*((len(indices)+cols-1)//cols)))
    repeats=[]
    last=None
    best=[]
    with subprocess.Popen(flags,stdout=subprocess.PIPE) as run:
        for i in range(num):
            data=run.stdout.read(w*h*3)
            assert len(data)==w*h*3,i
            frame=np.frombuffer(data,dtype=np.uint8).reshape(h,w,3)
            if i in indices:
                slot=int(np.searchsorted(indices,i))
                sheet.paste(Image.fromarray(frame),(slot%cols*w,slot//cols*h))
            if last==data: repeats.append(i)
            best.append([round(float(frame.mean()),3),round(float(frame.std()),3)])
            last=data
        assert not run.stdout.read(3*w*h)
        assert run.wait()==0
    flat=[i for i,(_,std) in enumerate(best) if std<2]
    sheet.save(ROOT/'QA'/(name+'_screening.jpg'),quality=94)
    result.update(flat=flat,duplicates=repeats,pictures=num,indices=indices.tolist(),
                  meanRange=[min(best),max(best)])
    (ROOT/'QA'/(name+'_screening.json')).write_text(json.dumps(result,indent=1))
    print(name,num,'cuts',len(cuts),'flat',len(flat),'dups',len(repeats),
          'peak',round(result['track']['peak'],3),'worst delay ms',
          max(abs(s[2]) for s in result['track']['correlationAtSeconds']))
    assert len(flat)==0 and len(repeats)==0

if __name__=='__main__':
    inspect(*sys.argv[1:])
