"""Check the visiting camera trace and correlate the in-world toy sounds
with the actual UE master recording. A positive lag means the sound trails
the game log. A template match is not a judgement of the mix or rendering.
"""
import argparse
import json
import re
from pathlib import Path
import numpy as np
from scipy.signal import correlate
import soundfile as sf

ROOT=Path(__file__).resolve().parents[1]


def inspect(key):
    if not re.fullmatch('[A-Za-z0-9_]+',key):
        raise ValueError(key)
    folder=ROOT/'Saved'/'Checks'/key
    log=(ROOT/'QA'/('play_'+key+'.log')).read_text(encoding='utf-8-sig')
    state=json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    result={'name':key,'passed':bool(state['pass'])}
    for short in ('move_x','move_y','pair_x','crown_y','eye_room','pair_frames','post_cm'):
        label='breeze_'+short
        if label in state:
            result[short]=state[label]
    trace=[row.split('BIAN swing ')[1].split() for row in log.splitlines() if 'BIAN swing ' in row]
    if len(trace)>1:
        a=np.array(trace,dtype=float)
        dt=np.diff(a[:,0])
        delta=np.diff(a,axis=0)
        # Screen positions use +-1 for the edges of the viewport.
        values=(np.linalg.norm(delta[:,1:4],axis=1),delta[:,4],
                (delta[:,5]+180.)%360.-180.,delta[:,6],delta[:,7],delta[:,8])
        for label,v in zip(('cm','fov_deg','yaw_deg','pitch_deg','eye_x','eye_y'),values):
            rate=np.divide(abs(v),dt,out=np.zeros(len(v)),where=dt>0.)
            j=rate.argmax()
            result[label]=dict(peak=float(rate[j]),t=float(a[j+1,0]))
    # The opening arc starts at the gameplay camera rather than at a
    # fixed pose. Report it separately so it cannot hide a fast rack focus.
    for phase in ('In','Out'):
        token='BIAN lens '+phase+' '
        records=[row.split(token)[1].split() for row in log.splitlines() if token in row]
        if len(records)<2:continue
        legs=np.array(records,dtype=float)
        mask=np.diff(legs[:,1])>0
        if not mask.any():continue
        dt=np.diff(legs[:,1])[mask]
        angular=((np.diff(legs[:,9])+180.)%360.-180.)[mask]
        result['arc_'+phase]=dict(yaw_deg_s=float(np.max(abs(angular)/dt)),
                                  cm_s=float(np.max(np.linalg.norm(np.diff(legs[:,4:7],axis=0)[mask],axis=1)/dt)),
                                  gaze_cm=float(legs[:,3].min()),hat_cm=float(legs[:,2].min()))
    wave=folder/'Output.wav'
    if wave.exists():
        sound,hz=sf.read(wave,always_2d=True)
        result['waves']=[]
        for row in log.splitlines():
            if 'BIAN toy ' not in row:continue
            name,stamp,pitch,gain=row.split('BIAN toy ')[1].split()
            if not re.fullmatch('[A-Za-z0-9_]+',name):raise ValueError(name)
            ref,s=sf.read(ROOT/'SourceAssets/Audio/Prepared'/('S_'+name+'.wav'),always_2d=True)
            ref=ref.mean(axis=1)
            at=max(0,int((float(stamp)-.24)*hz))
            excerpt=sound[at:at+int(1.45*hz)].mean(axis=1)
            best=dict(peak=0.,name=name,event=float(stamp))
            for p in float(pitch)+np.arange(-7,8)*.00006:
                x=np.arange(hz*.69)*s*p/hz
                y=np.interp(x,np.arange(len(ref)),ref,right=0.)
                if len(excerpt)<len(y):continue
                score=correlate(excerpt,y,'valid')/max(float(y@y),1.e-16)
                j=score.argmax()
                if score[j]>best['peak']:
                    rms=np.linalg.norm(score[j]*y)/max(np.linalg.norm(excerpt[j:j+len(y)]),1.e-16)
                    best.update(peak=float(score[j]),lag_ms=round(((at+j)/hz-float(stamp))*1000.,2),
                                pitch=float(p),rms_ratio=float(rms))
            result['waves'].append(best)
    output=ROOT/'QA'/('Track_'+key+'.json')
    output.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(key,' '.join('%s %.3f'%(k,result[k]) for k in ('move_x','move_y','pair_x','crown_y','post_cm') if k in result),
          ' '.join('%s %.1f/s'%(k,result[k]['peak']) for k in ('yaw_deg','fov_deg','cm') if k in result),
          ' '.join('%s %sms'%(v['name'],v.get('lag_ms','?')) for v in result.get('waves',[])))
    return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('probes',nargs='+')
    for probe in ap.parse_args().probes:
        inspect(probe)
