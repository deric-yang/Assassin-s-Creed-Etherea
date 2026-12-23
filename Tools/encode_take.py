"""Validate a native UE viewport readback against the offline game mix.
Only the viewport and the Unreal audio bus are present. No desktop inputs.
"""
import argparse, csv, json, re, subprocess, wave, os
from pathlib import Path
import imageio_ffmpeg
import numpy as np

root=Path(__file__).resolve().parents[1]

def frames(folder, report):
    if report.get('tempFrames'):
        base = Path(os.environ['TEMP'])
        if not base.is_absolute():
            raise ValueError('Expected an absolute temporary directory')
        return base/'BianjingFrames'/folder.name/'Picture.bgra'
    return folder/'Picture.bgra'


def validate(name):
    if not re.fullmatch('[A-Za-z0-9_-]+',name): raise ValueError(name)
    folder=root/'Saved/Checks'/name
    meta=json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    assert meta['pass'] and meta['mixWritten'] and meta['pictureWritten']
    w,h=int(meta['pictureWidth']),int(meta['pictureHeight'])
    count=int(meta['pictureFrames'])
    fps=round(1./meta['pictureStep'])
    assert w%2==0 and h%2==0 and 24<=fps<=60 and abs(fps*meta['pictureStep']-1.)<1e-5
    start=meta['pictureStart']
    length=count/fps
    pic=frames(folder,meta)
    track=folder/'Output.wav'
    assert pic.stat().st_size==w*h*count*4
    rows=list(csv.DictReader((folder/'Picture.csv').open(encoding='utf-8-sig')))
    assert len(rows)==count and all(int(r['frame'])==i for i,r in enumerate(rows))
    sync=np.max(np.abs(np.array([float(r['clock']) for r in rows])-start-np.arange(count)/fps))
    assert sync<.002,('Drift',sync)
    with wave.open(str(track),'rb') as wav:
        rate=wav.getframerate()
        span=wav.getnframes()/rate
        assert wav.getnchannels()==2 and span+.031>=start+length,(span,start+length)
        wav.setpos(int(start*rate))
        signal=np.frombuffer(wav.readframes(min(5000000,int(length*rate))),np.int16).astype(np.float32)/32768.
    film=np.memmap(str(pic),mode='r',dtype='uint8',shape=(count,h,w,4))
    sample=film[np.linspace(0,count-1,min(67,count)).astype(int),::9,::9,:3].astype(float)
    assert np.max(np.std(sample,axis=(1,2,3)))>7.,'No picture'
    report=dict(probe=name,size=[w,h],frames=count,offset=start,seconds=length,fps=fps,
            maxDriftSeconds=float(sync),trackSeconds=span,trackRate=rate,
            peak=float(np.max(np.abs(signal))),rms=float(np.sqrt(np.mean(signal**2))),
            fieldOnly=bool(meta.get('fieldOnly',False)),tempFrames=bool(meta.get('tempFrames',False)),
            sampledMedian=float(np.median(sample)))
    (folder/'Take.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report),flush=True)
    return folder,report

def transcode(name,crf=15,cut=None,nvenc=False):
    folder,r=validate(name)
    extra=[]
    trim=[]
    label='Take'
    if cut:
        label='Cut'
        first,last=cut
        assert 0<=first<last<=r['frames'] and last-first>=r['fps']*3
        r.update(firstFrame=first,endFrameExclusive=last,frames=last-first,
                 offset=r['offset']+first/r['fps'],seconds=(last-first)/r['fps'])
        (folder/'Cut.json').write_text(json.dumps(r,indent=2))
        extra=['-ss','%.9f'%(first/r['fps'])]
        trim=['-af','afade=t=in:st=0:d=0.12,afade=t=out:st=%.9f:d=0.46'%(r['seconds']-.46)]
    target=folder/(label+'.mp4')
    temp=folder/(label+'.partial.mp4')
    w,h=r['size']
    exe=os.getenv('BIAN_FFMPEG') or imageio_ffmpeg.get_ffmpeg_exe()
    encoding=['-c:v','libx264','-preset','fast','-crf',str(crf),'-threads','5']
    if nvenc:
        encoding=['-c:v','h264_nvenc','-preset','p6','-tune','hq','-rc','vbr','-cq',str(crf),
                  '-b:v','0','-spatial-aq','1','-aq-strength','6']
    subprocess.run([exe,'-loglevel','error','-hide_banner','-nostdin','-y',
            '-f','rawvideo','-pixel_format','bgra','-video_size',f'{w}x{h}',
            '-framerate',str(r['fps']),*extra,'-i',str(frames(folder,r)),
            '-ss','%.8f'%r['offset'],'-i',str(folder/'Output.wav'),
            '-map','0:v:0','-map','1:a:0','-t','%.7f'%r['seconds'],
            '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
            *encoding,
            '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
            *trim,'-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',str(temp)],check=True)
    subprocess.run([exe,'-loglevel','error','-xerror','-i',str(temp),'-f','null','-'],check=True)
    temp.replace(target)
    print('Verified',target,target.stat().st_size,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('--crf',type=int,default=15)
    ap.add_argument('--cut',type=int,nargs=2,metavar=('FIRST','END_EXCLUSIVE'))
    ap.add_argument('--nvenc',action='store_true')
    ap.add_argument('--check-only',action='store_true')
    a=ap.parse_args()
    if a.check_only:validate(a.name)
    else:transcode(a.name,a.crf,a.cut,a.nvenc)
