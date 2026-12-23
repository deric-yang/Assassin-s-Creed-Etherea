"""Compare NRT game buffers to the actual masters, independent of component state."""
import argparse
from pathlib import Path
import math
import json
import re
import numpy as np
import soundfile as sf
from scipy import signal

ROOT=Path(__file__).resolve().parents[1]
RATE=8000


def read(path):
    x,s=sf.read(path,always_2d=True,dtype='float32')
    g=math.gcd(s,RATE)
    y=signal.resample_poly(x.mean(axis=1),RATE//g,s//g)
    return signal.sosfilt(signal.butter(2,[92.,3410.],fs=RATE,btype='bandpass',output='sos'),y).astype('f')


def match(long,short,scale):
    corr=signal.correlate(long,short,mode='valid',method='fft')
    sig=np.cumsum(np.r_[0.,np.square(long)],dtype=float)
    norm=np.maximum((sig[len(short):]-sig[:-len(short)])*np.dot(short,short),1e-9)**.5
    ratio=corr/norm
    i=np.argmax(ratio)
    wave=long[i:i+len(short)]
    ref,take=(wave,short) if scale=='score' else (short,wave)
    f=float(np.dot(ref,take)/np.dot(ref,ref))
    residual=take-ref*f
    return dict(offset=round(float(i)/RATE,4),similarity=round(float(ratio[i]),4),gain=round(f,4),
                ratio_db=round(20*math.log10((np.std(ref*f)+1.e-9)/(np.std(residual)+1.e-9)),2))


def test(folder):
    wave=folder/'Output.wav'
    mix=read(wave)
    full,sr=sf.read(wave,always_2d=True,dtype='float32')
    assert full.shape[1]==2 and abs(full).max()<.9999 and sr==48000,(full.shape,sr)
    assert np.isfinite(full).all()
    stamps=np.genfromtxt(folder/'Mix.csv',names=True,dtype=None,delimiter=',',encoding='utf8')
    assert abs(stamps['time'][-1]-len(full)/sr)<.04
    report={'name':folder.name,'peak':round(float(abs(full).max()),4),'seconds':round(len(full)/sr,3)}
    score=ROOT/'SourceAssets/Audio/Score'
    if 'EastWind' in folder.name:
        checks=(
            [(0,'Peony',6.25),(0,'Peony',80.),(0,'Peony',96.4),(2,'Peony',6.98)]
            if 'Sustain' in folder.name else
            [(0,'Bazaar',5.04),(3,'Ferry',6.38),(5,'Peony',6.31),(8,'Brush',6.57),
             (10,'Censer',7.61),(12,'Kite',6.79),(16,'Ferry',5.63),(17,'Censer',6.65)])
        table=[]
        for ix,piece,at in checks:
            start=stamps['time'][stamps['marker']==ix][0]+at
            sample=mix[round(start*RATE):round((start+2.93)*RATE)]
            src=read(score/('SW_'+piece+'.wav'))
            rec=dict(start=round(float(start),4),piece=piece,**match(np.r_[src,src[:3*RATE]],sample,'score'))
            print(ix,piece,rec)
            table.append(rec)
        report['music']=table
    else:
        # Each installed build has its own -UserDir. Never pair an editor
        # session with a similarly named run of the portable game.
        home=folder.resolve().parents[2]
        log=(ROOT/'QA'/('play_'+folder.name+'.log') if home==ROOT else home/(folder.name+'.log'))
        lines=re.findall(r'BIAN reading (\w+) visit',log.read_text(encoding='utf-8-sig'))
        assert len(lines)==10,len(lines)
        table=[]
        for key in lines:
            x=read(ROOT/'SourceAssets/Audio/Visitors'/('VO_'+key+'.wav'))
            span=len(x) if 'Uncut' in folder.name else min(len(x),int(.928*RATE))
            res=match(mix,x[:span],'speech')
            table.append(dict(key=key,**res))
            print(key,res)
        report['speech']=table
    (folder/'Listening.json').write_text(json.dumps(report,indent=1),encoding='utf8')
    assert all(r['similarity']>.237 and .008<r['gain']<.7 for r in table)
    if 'music' in report:
        if 'Sustain' in folder.name:
            assert abs(table[2]['offset']-3.5)<.27
            assert 17.5<table[3]['offset']<23.1
        else:
            assert table[-2]['offset']>10. and table[-1]['offset']>17.
    print('PASS',report['peak'],report['seconds'])


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('folder',type=Path)
    test(args.parse_args().folder)
