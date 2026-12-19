"""Match the actual in-engine cues, skipped music and complete repeat."""
from score_match import *

def verify(base):
    folder=Path(base)
    if not folder.is_dir():folder=ROOT/'Saved/Checks'/base
    report=json.loads((folder/'report.json').read_text())
    rows=list(csv.DictReader((folder/'Mix.csv').open()))
    blocks=[list(v) for k,v in itertools.groupby(rows,key=lambda s:s['mode']) if k=='6']
    picture={int(r['frame']):float(p['time']) for p,r in zip(rows,rows[1:])}
    if (folder/'Picture.csv').is_file():
        for r in csv.DictReader((folder/'Picture.csv').open()):
            assert abs(picture[int(r['world'])]-float(r['clock']))<.000002
    wave=mono(folder/'Output.wav')
    mix,sr=sf.read(folder/'Output.wav',always_2d=True)
    assert sr>=32000 and mix.shape[1]==2
    gap=len(mix)/sr-float(rows[-1]['time'])
    assert abs(gap)<.046
    peak=float(np.max(np.abs(mix)))
    assert .01<peak<.994
    data=[]
    for block in blocks:
        # CaptureMix logs the *end* of a tick after RenderAudio(Dt).
        # OnViewportRendered timestamps the same GFrameCounter at its start.
        # Key against that picture onset, including events on frame boundaries.
        first=int(block[0]['frame'])
        zero=picture[first]
        span=float(block[-1]['time'])-zero
        # Distinguish an encore from an offering by actual new effects.
        bursts=int(block[-1]['events'])-int(block[0]['events'])
        repeat=bursts==0
        if not repeat:
            events=[int(r['frame']) for p,r in zip(block,block[1:]) if int(r['events'])>int(p['events'])]
            assert len(events)==2,events
            for frame,(t,k) in zip(events,[(1.63,'Tinder'),(2.716,'Float')]):
                a,b=ref(k)
                onset=picture[frame]
                corr,rate,dt,gain=match(wave,onset,a,b,.059)
                planned=dt+1000*(onset-zero-t)
                control=match(wave,2.89+t,a,b,.059)[0]
                print(k,'%.4f %.5f %.3fms control %.3f'%(corr,rate,dt,control))
                ok=(corr>.20 and corr>control+.125 and .9407<=rate<=1.0362 and abs(dt)<42. and abs(planned)<42.)
                data.append(dict(cue=k,frame=frame,at=onset,plannedDeltaMs=round(planned,3),fit=corr,pitch=rate,offsetMs=dt,gain=gain,control=control,ok=bool(ok)))
        if span<6 and not repeat:continue
        start=zero+(.47 if repeat else 4.58)
        dry=mono(ROOT/'SourceAssets/Audio/Prepared/S_RiverWings.wav')
        left=span-(.47 if repeat else 4.58)
        short=left<37.
        assert left>=5.
        samples=[(.0,.91),(2.78,1.),(4.214,.892)]
        samples+=[(5.46,.286),(6.52,.573)] if short else [(8.779,.905),(21.92,.846),(26.291,1.09),(29.243,.941),(34.918,1.369)]
        checks=[]
        for begin,width in samples:
            a=dry[round(HZ*begin):round(HZ*(begin+width))]
            corr,rate,dt,gain=match(wave,start+begin,a,0.,0.)
            control=match(wave,8.271+begin*.035,a,0.,0.)[0]
            checks.append(dict(beat=begin,fit=corr,offsetMs=dt,gain=gain,control=control))
        normal=checks[:-2] if short else checks
        ok=all(v['fit']>.35 and v['fit']>v['control']+.12 and abs(v['offsetMs'])<43. for v in normal)
        if short:
            before,during,after=checks[-3:]
            ok&=(during['gain']<.95*before['gain'] and during['gain']>.03*before['gain']
                 and after['gain']<.19*before['gain'])
        print('score',round(start,3),short,'gain',[round(v['gain'],3) for v in checks],
            'fit',[round(v['fit'],2) for v in checks],'delay',[v['offsetMs'] for v in checks])
        data.append(dict(cue='RiverWings',at=start,skip=short,samples=checks,ok=bool(ok)))
    played=sum(int(v['cue']=='RiverWings') for v in data)
    ok=all(v['ok'] for v in data) and report['pass'] and played==report['craneScore']==report['cranePlays'] and played>0
    summary=dict(peak=peak,drift=gap,played=played,checks=data,passAll=bool(ok))
    (ROOT/'QA'/(folder.name+'_crane_sound.json')).write_text(json.dumps(summary,indent=1))
    return ok
if __name__=='__main__':
    if not verify(sys.argv[1]):raise SystemExit('Verify the cue offsets and levels')
