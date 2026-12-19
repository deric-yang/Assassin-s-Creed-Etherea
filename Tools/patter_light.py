"""Brightness check for the unlit splash artistic pass, not the green coverage pass.
Uses a static river view at a fixed timestep taken twice with the contact slot on and off.
The diffuse water strip excludes the boat lantern. Counts are in display space.
"""
from pathlib import Path
from PIL import Image
import numpy as np,json,argparse
ROOT=Path(__file__).resolve().parents[1]

def render(path):
    meta=json.loads((path/'report.json').read_text())
    assert meta['pass'] and meta['completed']==14
    im=np.asarray(Image.open(path/'River.png').convert('RGB'),dtype=float)
    return im[len(im)//6:]
def compare(label,normal,quiet):
    d=(normal-quiet).mean(axis=2)
    return {'view':label,'area':int(d.size),'faint':int((d>6.).sum()),'light':int((d>21.).sum()),
            'white':int((d>39.).sum()),'spread':np.round(np.percentile(d,[2,50,98,99.5,99.95]),2).tolist()}
def main():
    p=argparse.ArgumentParser()
    p.add_argument('present')
    p.add_argument('control')
    p.add_argument('--old')
    p.add_argument('--game',default='')
    args=p.parse_args()
    folder=ROOT/'QA/Standalone'/args.game if args.game else ROOT
    frames=folder/'Saved/Checks'
    quiet=render(frames/args.control)
    now=compare(args.present,render(frames/args.present),quiet)
    out={'control':args.control,'active':now}
    if args.old:out['before']=compare(args.old,render(frames/args.old),quiet)
    print(out)
    (ROOT/'QA'/('Beads_'+args.present+'.json')).write_text(json.dumps(out,indent=2))
    area=now['area']
    assert abs(now['spread'][1])<2. and now['spread'][0]>-3.,'Camera or lighting moved between samples'
    assert now['faint']>area*.001 and now['light']>area*.00013,'Missing or very faint glints'
    assert now['light']<area*.0045 and now['white']<area*.0008,'Filled hits or large glints'
if __name__=='__main__':main()
