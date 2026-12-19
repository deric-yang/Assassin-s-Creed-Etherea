"""Measure sRGB value distribution and neutral areas. For shot matching only, never a quality score."""
import numpy as np
from PIL import Image
from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1]
def frame(path):
    with Image.open(path) as im:
        rgb=np.asarray(im.convert('RGB'),dtype=np.float32)[::4,::4]
    luma=np.sum(rgb*np.array([.213,.715,.072],dtype=np.float32),axis=-1)
    warm=(rgb[:,:,0]-rgb[:,:,2]>48)&(rgb[:,:,0]>157)
    def trip(a):
        return np.round(a.mean(axis=0),1).tolist() if len(a)>0 else None
    return dict(rgb=trip(rgb.reshape(-1,3)),p05_20_50_80_95_99=np.percentile(luma,[5,20,50,80,95,99]).round(1).tolist(),
        mid=trip(rgb[(luma>38)&(luma<142)&~warm]),dark=round(float((luma<13).mean())*100,2),
        warm=round(float(warm.mean())*100,2),clip=round(float((luma>245).mean())*100,2))
def analyse(folder):
    path=Path(folder)
    if not path.exists():path=root/'Saved/Checks'/folder
    shots=[p for p in sorted(path.iterdir()) if p.suffix.lower() in ('.png','.jpg')]
    out={p.stem:frame(p) for p in shots}
    for key,v in out.items():
        print(key,*(' '.join(str(round(i)) for i in v[k]) if v[k] else '-' for k in ['p05_20_50_80_95_99','mid']),
              'dark',v['dark'],'warm',v['warm'],'clip',v['clip'])
    if out:(path/'sRGB.json').write_text(json.dumps(out,indent=1))
if __name__=='__main__':
    for folder in (sys.argv[1:] or [root/'Research/VisualTargets']):analyse(folder)
