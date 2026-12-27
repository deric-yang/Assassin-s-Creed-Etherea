"""Draw the four address plans directly from Fengle's runtime ledger.
North up. The two small third-floor plans deliberately overlap. Do not
move the ink to compensate for an incorrect player position or route.
"""
from quarter_plan import ROOT, polar
from pathlib import Path
from PIL import Image,ImageDraw
import hashlib, sys, math, argparse

QUARTERS=ROOT/'Content/River/Data/Quarters.txt'
S=3
W,H=357,237
VIEWS=[(60.,-26.4,11.6,9.2,16.2),(57.82,-28.56,5.73,3.866,11.88),
       (85.66,1.,11.35,8.42,16.2),(69.73,-16.68,8.48,6.57,20.52)]
RINK='#675134'
SILK='#a03828'
FLAX='#dbbd86'
WOOD='#ad8254'
MUD='#e0c496'
WET='#3d736c'
JADE='#489188'
TILE='#5a625c'
PINE='#4f6442'

def solids():
    for line in QUARTERS.read_text().splitlines():
        if not line.startswith('box '):continue
        _,name,x,y,z,angle,pitch,roll,w,d,h,*_=line.split()
        x,y,z,a,w,d,h=map(float,[x,y,z,angle,w,d,h])
        if 55<x<117 and -164<y<-105:
            yield name,x,y+134.6,z,a,w,d,h

def sheet(n,boxes):
    x0,t0,sx,sy,level=VIEWS[n]
    field=Image.new('RGB',(W*S,H*S),MUD)
    draw=ImageDraw.Draw(field)
    def pt(x,t):return int(S*(18+(x-x0)*sx)),int(S*(10+(t-t0)*sy))
    def rope(pts,col,w=1):
        draw.line([pt(*p) for p in pts],col,width=round(S*w),joint='curve')
    def box(x,t,yaw,a,b,color,ink=RINK,w=1):
        corners=[pt(*polar(x,t,yaw,k*a*.5,l*b*.5))for k,l in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        draw.polygon(corners,color,outline=ink,width=round(S*w))
    def dot(x,t,r,color):
        u,v=pt(x,t)
        r=round(S*r)
        draw.ellipse((u-r,v-r,u+r,v+r),color)
    def tile(x,t,w,d):
        box(x,t,0,w,d,TILE)
        rope([(x-w/2+.26,t),(x+w/2-.26,t)],FLAX,1.81)
        for i in [-1,1]:
            for j in [-1,1]:
                rope([(x+i*(w/2-.17),t+j*(d/2-.17)),(x+i*(w/2-d*.27),t)],WOOD,1.24)
        for i in range(1,int(w*2)):
            u=x-w/2+i/2.
            rope([(u,t-d/2+.25),(u,t+d/2-.25)],'#7a867a',.52)
    # Below the galleries is the tiled court and the dark timber foot
    # of the atrium. Keep all exposed edges legible without labels.
    box(89,0,0,26,11.32,'#705338')
    if n!=1:
        tile(107.,-20.215,16,10.43)
        tile(69.,20.215,16,10.43)
    for i,x,t,z,a,w,d,h in boxes:
        if i=='BowerDeck' and abs(z+h/2-level)<.004:
            box(x,t,a,w,d,'#f3d6a0','#b89560',1.26)
            for j in range(1,math.floor(d)):
                rope([polar(x,t,a,-w/2,j-d/2),polar(x,t,a,w/2,j-d/2)],'#dfbb82',.55)
    for x,t in [(80.52,-13.1),(97.48,13.1)]:
        box(x,t,0,8.64,3.62,WOOD,RINK,1.5)
        for i in range(17):
            rope([(x-4.+i*.5,t-1.66),(x-4.+i*.5,t+1.66)],'#eed796',.74)
    for i,x,t,z,a,w,d,h in boxes:
        if not level+.08<z<level+3.1:continue
        if i=='BowerColumn':dot(x,t,2.03,SILK)
        if i=='BowerRail':box(x,t,a,w,d,WOOD,WOOD)
        if i=='BowerDais':box(x,t,a,w,d,SILK)
        if i.startswith('Song'):
            if min(w,d)<.22 or h>2.83:
                box(x,t,a,w,d,SILK,RINK)
            elif 'Clump' in i or 'Steam' in i:dot(x,t,6,PINE)
            elif 'MistOrchid' in i or 'CedarBath' in i:
                box(x,t,a,w,d,WET)
            elif 'Alcove' in i or 'Bed' in i:
                box(x,t,a,w,d,SILK,RINK,1.4)
            else:
                box(x,t,a,w,d,WOOD,'#82582e',.67)
    if n==1:
        box(97.51,-9.475,0,8.125,2.947,SILK)
        box(64.3,-20.,0,3.77,6.91,SILK)
        for u in [.0,1.]:
            for k in [1.,2.,3.]:
                for sign in [-1.,1.]:dot(97.51+sign*(k+.38*u),-3.69-u,1.4,RINK)
    if n==3:
        box(104.211,0.,0,2.14,7.89,JADE)
        box(98.843,9.49,0,4.25,2.74,JADE)
        for x,t,a in [(104.211,0.,90),(98.843,9.49,0)]:
            for k in range(6):
                rope([polar(x,t,a,(j-3)*.462,.47*math.sin(j*.46+k*.461))for j in range(7)],'#8eb79e',.46)
    return field

def draw():
    art=Image.new('RGB',(2*S*W,2*S*H))
    boxes=list(solids())
    for n in range(4):
        art.paste(sheet(n,boxes),(W*S*(n%2),H*S*(n//2)))
    return art

def compose(path):
    draw().save(path)
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def compare(source,final):
    """Compare at survey resolution, before the reduction to the atlas inset."""
    from PIL import ImageChops
    a=Image.open(source).convert('RGB')
    b=final if isinstance(final,Image.Image) else Image.open(final).convert('RGB')
    if a.size!=b.size or a.size!=(2*S*W,2*S*H):
        raise ValueError('Unequal floor plan scales')
    d=ImageChops.difference(a,b)
    c=ImageChops.lighter(ImageChops.lighter(*d.split()[:2]),d.getchannel(2))
    cells=[]
    for i in range(4):
        x=(i%2)*W*S
        y=(i//2)*H*S
        patch=c.crop((x,y,x+S*W,y+S*H))
        cells.append(sum(patch.histogram()[1:]))
    return dict(size=list(a.size),changed_pixels=cells,bounds=list(c.getbbox() or []),
        floors=[[x,t,scale_x,scale_y,z] for x,t,scale_x,scale_y,z in VIEWS])

def verify():
    import json
    plans=json.loads((ROOT/'Design/Survey/FourHalls.json').read_bytes())
    original=ROOT/plans['input']
    latest=ROOT/plans['built']
    if compare(latest,draw())['bounds']:
        raise ValueError('An interior changed since the plan review')
    differences=compare(original,latest)
    if differences!=plans['comparison']:
        raise ValueError('Review the plan for each new room')
    return differences

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    print(compose(parser.parse_args().output))
