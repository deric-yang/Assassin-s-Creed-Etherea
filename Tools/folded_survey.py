"""Export the unlabelled survey drawings used to brief the pocket-map painter.

No source pictures are opened. The upper plate takes coordinates straight
from the authored room data. The lower diagram uses the level-three screen,
stair and seat positions in the west wing. Each logical drawing occupies
357 x 237 screen units. Edges are clipped by the binding.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import sys
from pale_yards import ROOMS,NOOK,POOL,LOFT,RISES
root=Path(__file__).resolve().parents[1]

S=4
P=Image.new('RGB',(357*S,237*2*S),'#d2b385')
D=ImageDraw.Draw(P)
def pt(x,y):return 3+13+(x+262.4)*4.63,7+(y-63.15)*2.95
def music(x,y):return 3+15+(x-60)*11.6,237+10+(y+161)*9.2
def at(p,f):return tuple(round(S*r) for r in f(*p))
def line(f,x,y,a,b,c,w=1):
    D.line([at((x,y),f),at((a,b),f)],fill=c,width=max(1,int(S*w)))
def block(f,x,y,a,b,c,l=None,w=1):
    D.rectangle([at((x,y),f),at((a,b),f)],fill=c,outline=l,width=max(1,int(S*w)))
def point(f,x,y,i,c):
    u,v=at((x,y),f)
    D.ellipse([u-S*i,v-S*i,u+S*i,v+S*i],fill=c)
# Upper / market, orthographic with two high-level connections.
brown='#77442a';red='#af4727';ind='#29453f';tile='#576360'
block(pt,-261.5,63.15,-237.6,139,'#b7986d')
for y in RISES:
    block(pt,-237.4,y-2,-228.32,y+2,'#907b5a',brown)
    for i in range(10):
        line(pt,-237.4+i,y-2,-237.4+i,y+2,'#ddd1ac',.75)
x,X,y,Y=POOL
block(pt,x,y,X,Y,'#386a61',ind)
for a,b in [(-231,122),(-229,129),(-231,133),(-226,131),(-225,126)]:
    point(pt,a,b,1.9,'#efd783')
for i in range(6):
    line(pt,-213,87.3+i*1.66,-210.47,87.3+i*1.66,brown,1)
for v in LOFT:line(pt,-240.47,v,-214,v,red,1.75)
for x in [-249.82,-227.5,-205.0]:
    for y in [67.4,71.4,91.7,111.5,115.2]:
        for i in (-1,1):
            point(pt,x+5.42*i,y,2.1,red)
for room in ROOMS:
    if room.loft:continue
    x,X,y,Y=room.plan
    k=ind if room.z==NOOK else tile
    block(pt,x,y,X,Y,k,brown)
    for i in range(19):
        a=x+(X-x)*(i+.48)/19
        line(pt,a,y+.2,a,Y-.2,'#879485',.5)
    line(pt,x+.85,(y+Y)/2,X-.85,(y+Y)/2,'#d5ad72',1.5)
    for a in (x,X):
        for b in (y,Y):line(pt,a,b,a+(1 if a==x else -1)*2.2,(y+Y)/2,'#b99e6c',.96)
for x,y in [(-251.5,92),(-245,92),(-231.5,92),(-201,92),(-218,118),(-237.5,129),(-217,83)]:
    point(pt,x,y,6,'#62715a')
    point(pt,x-.45,y-.6,4,'#91a771')
# Lower / west third-floor gallery. Top of the page points north.
D.rectangle([(0,237*S),(357*S,474*S)],fill='#ccb083')
block(music,60.8,-160.14,77.3,-149.77,'#e8c593',brown,2.5)
block(music,61.46,-157.6,65.44,-150.1,'#ad4330',brown,2.)
block(music,69.24,-159.95,76.78,-155.89,'#ceb18b',brown,1.7)
for x in [65.8,68.9,73.7,76.64]:
    line(music,x,-159.8,x,-155.97,'#90623d',1.3)
for x,y in [(68,-156.7),(71,-151.63),(75,-158),(69,-151.6),(66.99,-151.43)]:
    point(music,x,y,8.2,brown);point(music,x,y,6.7,'#f2d6ae')
for x in [61.44,65.49,69.28,71.72,76.84]:
    for y in [-160,-149.92]:point(music,x,y,2.46,red)
block(music,73.17,-149.82,75.3,-140.51,'#ad8759',brown)
block(music,73.17,-142.74,87.7,-140.51,'#ad8759',brown)
block(music,85.49,-148.93,87.7,-140.51,'#ad8759',brown)
block(music,74.23,-149.21,86.60,-146.29,'#9b744e',brown)
for i in range(23):
    line(music,74.23+.55*i,-149.,74.23+.55*i,-146.31,'#ecd0a0',.9)
for x in [74,78.3,82.5,86.69]:
    for y in [-142.8,-140.53]:point(music,x,y,2.4,red)
if __name__=='__main__':
    target=Path(sys.argv[1] if len(sys.argv)>1 else root/'QA'/'Eaves'/'TradeDrawing.png')
    with target.open('xb') as out:P.save(out,format='PNG')
    print(target)
