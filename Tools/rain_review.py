"""Compare untouched FX renders with the RainInspection 1/2 switches on identical cameras.
The bright green isolates only the free rain cards. Eave streams have their own material.
"""
from pathlib import Path
from PIL import Image
import numpy as np
import json,argparse
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('masked')
p.add_argument('open')
p.add_argument('--game',default='')
args=p.parse_args()
base=root/'QA/Standalone'/args.game if args.game else root
shots=['Shelter','StairCabinet','Porch','StallCover','EaveDrip','BridgeShadow',
       'MarketRain','BridgeMist','RidgeMist','PaperWell','Spray','Awning']
def run(name):
    folder=base/'Saved/Checks'/name
    report=json.loads((folder/'report.json').read_text())
    assert report['pass'] and report['completed']==len(shots)
    counts={}
    for c in shots:
        rgb=np.asarray(Image.open(folder/(c+'.png')).convert('RGB'),dtype=np.int16)
        r,g,b=np.moveaxis(rgb,-1,0)
        yes=(g>149)&(g>r+66)&(g>b+49)
        counts[c]=int(yes.sum())
    return counts
ma=run(args.masked)
op=run(args.open)
out={}
for s in shots:
    ratio=ma[s]/max(1,op[s])
    print(f'{s:18} {ma[s]:6} / {op[s]:6}   {ratio:7.3f}')
    out[s]=dict(masked=ma[s],open=op[s],ratio=round(ratio,4))
data=dict(pair=[args.masked,args.open],pixels=out)
(root/'QA'/('Rain_'+args.masked+'.json')).write_text(json.dumps(data,indent=2))
for s in ('Shelter','StairCabinet','BridgeShadow'):
    assert op[s]>350 and ma[s]<op[s]*.09,(s,out[s])
for s in ('MarketRain','RidgeMist','BridgeMist'):
    assert ma[s]>350 and ma[s]>op[s]*.38,(s,out[s])
print('Closed and open view checks passed.')
