"""Bake the upper households separately from the older western suite.
The two sticks share one frame clock. Test the sphere tip against the actual
drum membrane at all frames, including the loop seam and both hands.
"""
from collections import defaultdict
from pathlib import Path
import sys,json
import numpy as np
from upper_score import build,BEATS,HEAD,PARTS
from silk_proof import pack,report,OUT,ROOT,mm,mag
from silk_encode import encode

def control(take):
    data=report(take)
    assert all(v[0]>-.59 for v in data['soles'].values()),data
    assert all(v[1]<5. for v in data['pads'].values()),data
    assert data['degrees'][0][0]<8.,data
    if take.clip=='SpringPulse':
        for name,side in [('SpringBaton','l'),('SpringTwin','r')]:
            p,q,_=take.props[name]
            tip=p+q@[0.,0.,.311]
            touch=tip[:-1,1]-HEAD-.027
            when=[int(round(t*60))for t in BEATS[side]]
            assert touch.min()>=-1e-6 and max(abs(touch[when]))<1e-6
            assert np.array_equal(np.where(touch<.0001)[0],when)
            radial=mag(tip[when][:,[0,2]]-[0.,.524])
            assert radial.max()<.26
            data[side]=dict(hits=when,outer_m=float(radial.max()))
    return data

def assemble(clips=None):
    keys=clips or list(PARTS)
    library=defaultdict(list)
    skeletons={}
    diagnostics=[]
    for key in keys:
        s=build(key)
        check=control(s)
        m=s.finish()
        m.metadata.update(source='Original Fengle upper gallery choreography')
        # Portraits and base rigs share a small LRU. Eviction creates a fresh
        # object for the same skeleton, never a second output filename.
        first=skeletons.setdefault(s.r.name,s.r)
        assert first.version==s.r.version and first.node==s.r.node
        library[s.r.name].append(m)
        cues=encode(key,s)
        print(key,check['pads'],check['degrees'][0],flush=True)
        diagnostics.append(dict(contact=check,cues=cues))
    if len(keys)!=len(PARTS):return
    assert set(keys)==set(PARTS)
    records={}
    for name,moves in library.items():
        r=skeletons[name]
        expected={k for k,p in PARTS.items() if p.rig==name}
        assert {m.clip for m in moves}==expected
        _,data=pack(r,moves,'UpperHouses')
        assert set(data['animations'])==expected
        records[r.name]=data
    assert sum(len(d['animations'])for d in records.values())==len(PARTS)
    (OUT/'UpperHouseTakes.json').write_text(json.dumps(dict(controls=diagnostics,rigs=records),indent=1))
if __name__=='__main__':assemble(sys.argv[1:])
