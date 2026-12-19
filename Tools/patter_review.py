"""Check isolated impact dailies. Compares the pulsing FX to a quiet render.
These masks describe visible coverage, never elapsed frame time or photometry.
"""
import argparse
from pathlib import Path
from PIL import Image
from scipy.ndimage import label
import numpy as np,json

ROOT=Path(__file__).resolve().parents[1]
VIEWS=['WetFlags','Stone','Drumside','Pocket','Lip','Jar','Refuge','Crossing','Boards','River','Tiled','Timber','Pails','Reed']
def examine(paths,name):
    d=paths/name
    s=json.loads((d/'report.json').read_text())
    assert s['pass'] and s['completed']==len(VIEWS)
    rec={}
    for view in VIEWS:
        frame=d/(view+'.png')
        r,g,b=np.moveaxis(np.asarray(Image.open(frame).convert('RGB'),dtype=np.int16),-1,0)
        area=(g>149)&(g-r>66)&(g-b>49)
        ids,n=label(area)
        blobs=np.bincount(ids[area].ravel())
        big=int(blobs.max()) if blobs.size else 0
        rec[view]=dict(pixels=int(area.sum()),groups=n,largest=big,ppm=round(1e6*area.mean(),2))
    return rec
def run():
    ap=argparse.ArgumentParser()
    ap.add_argument('proof')
    ap.add_argument('without')
    ap.add_argument('--game',default='')
    args=ap.parse_args()
    d=ROOT/'QA/Standalone'/args.game if args.game else ROOT
    proof,control=[examine(d/'Saved/Checks',s) for s in [args.proof,args.without]]
    rows={}
    for key in VIEWS:
        shown,hidden=proof[key],control[key]
        d=shown['pixels']-hidden['pixels']
        rows[key]=dict(marked=shown,quiet=hidden,difference=d)
        print(key,shown['pixels'],hidden['pixels'],shown['groups'],shown['largest'])
    (ROOT/'QA'/('Patter_'+args.proof+'.json')).write_text(json.dumps(rows,indent=1))
    for name in ['Pocket','Refuge']:
        assert rows[name]['difference']<35,(name,rows[name])
    for name in ['Crossing','River','Tiled','Stone']:
        assert rows[name]['difference']>70,(name,rows[name])
if __name__=='__main__':run()
