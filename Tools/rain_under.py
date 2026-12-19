"""Quantify free-rain cards in down-the-shaft subjects. Diagnostic colours only."""
from pathlib import Path
from PIL import Image
import numpy as np
import sys,json,collections
ROOT=Path(__file__).resolve().parents[1]
def run(name):
    folder=ROOT/'Saved/Checks'/name
    data=json.loads((folder/'report.json').read_text())
    assert data['pass'] and data['marks']==data['completed']==36 and data['umbrellas']==18
    result={}
    for sm in folder.glob('*.png'):
        r,g,b=np.moveaxis(np.asarray(Image.open(sm).convert('RGB'),dtype=np.int16),-1,0)
        green=(g>149)&(g>r+66)&(g>b+49)
        h,w=green.shape
        result[sm.stem]=int(green[15:h-15,15:w-15].sum())
    return result
a,b=sys.argv[1:3]
mask=run(a)
plain=run(b)
keys=sorted(set(mask)&set(plain))
assert len(keys)>=144,(len(mask),len(plain))
covered=sum(mask[k] for k in keys)
exposed=sum(plain[k] for k in keys)
report=dict(shots=len(keys),runs=[a,b],covered=covered,exposed=exposed,ratio=covered/max(exposed,1),
            exposed_frames=sum(plain[k]>0 for k in keys),residual_frames=sum(mask[k]>0 for k in keys))
print(report)
print('Highest residuals',sorted(mask.items(),key=lambda s:-s[1])[:5])
report.update(pixels={k:[mask[k],plain[k]] for k in keys})
(ROOT/'QA'/('Under_'+a+'.json')).write_text(json.dumps(report,indent=1))
assert exposed>1400 and report['exposed_frames']>8
assert covered<exposed*.05
