"""Compare studyRainCheckReach and its Uncut bypass in the game renderer.

From the project root after both takes, run rain_sight.py TAG. A tag is the
suffix following Reach or ReachUncut. The optional --checks points at a folder
of packaged-game reports. A pixel count is a comparison, not a drop count.
"""
import argparse,json,re
from pathlib import Path
from PIL import Image
import numpy as np, math
root=Path(__file__).resolve().parents[1]
def load_grid(name):
 return np.frombuffer((root/"Content/River/Data"/name).read_bytes(),'u1').reshape((1024,1024))
near=load_grid("RainHeight.bin")
far=load_grid("HighRain.bin")
def tap(x,y,z):
 u,v=x+z*.045,y-z*.019
 if u<-69. or u>156. or abs(v)>94.:h=float(far[int((v+256)*2),int((u+256)*2)])*72./256.-4.
 else:h=float(near[int((v+128)*4),int((u+96)*4)])*.125-4.
 t=max(0.,min(1.,(h-z-.055)/.355))
 return t*t*(3.-2.*t)
def shelter(x,y,z):
 def ring(r):
  return sum(tap(x+r*math.cos(i*math.pi/4),y+r*math.sin(i*math.pi/4),z) for i in range(8))
 near,far=ring(.594),ring(2.34)
 return tap(x,y,z)*.294+near*.068+far*.02025
ears={'LampChamber':(-180.48,-97.004,16.94),'Moon':(-180.21,-93.69,16.511),
      'Gilt':(-116.,-86.24,10.98),'Library':(-77.821,-94.72,1.47),'Cupline':(-57.616,-107.087,2.241),
      'Chime':(-161.903,-129.252,57.631),'Tiers':(-103.,-164.,50.213),'SpirePath':(-148.244,-110.84,38.426),
      'Glen':(-132.54,-66.78,24.611),'Piers':(-34.03,-.98,2.12),
      'Lectern':(-71.5,-126.,2.78),'Shore':(-174.,-98.,16.94)}

def measure(folder,key):
    frame=np.array(Image.open(folder/(key+'.png')).convert('RGB')).astype('i')
    r,g,b=frame.transpose(2,0,1)
    green=(g>=139)&(g>r+35)&(g>b+22)
    h,w=green.shape
    return int(green.sum()),int(green[h//5:h*4//5,w*3//8:w*5//8].sum())

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('tag')
    cli.add_argument('--checks',type=Path,default=root/'Saved/Checks')
    opt=cli.parse_args()
    if not re.fullmatch('[a-zA-Z0-9]+',opt.tag):
        raise ValueError('Expected the take suffix')
    folders=[opt.checks/('studyRainCheckReach'+bypass+opt.tag) for bypass in ('','Uncut')]
    for p in folders:
        proof=json.loads((p/'report.json').read_text(encoding='utf-8-sig'))
        assert proof['pass'] and proof['case']==p.name and not proof['null_rhi'],p
    inside={'LampChamber','Moon','Gilt'}
    outside={'Cupline','Tiers','SpirePath','Glen'}
    for key in ears:
        left=shelter(*ears[key])
        if key in inside|{'Chime','Library','Lectern'}:assert left>.76,(key,left)
        if key in outside:assert left<.12,(key,left)
        if key in ('Lectern','Shore'):
            print(key,round(left,3))
            continue
        (on,centre),(off,raw)=[measure(f,key) for f in folders]
        print(key,round(left,3),on,off,centre,raw)
        assert raw>25 and off>200,(key,'missing positive control')
        if key in inside:
            assert on<.015*off,(key,'rain inside closed room')
        if key in ('Chime','Library'):
            assert on>20 and centre<.06*raw,(key,'open side, closed centre')
        if key in outside:
            assert on>.6*off,(key,'lost rain in the open')

if __name__=='__main__':main()
