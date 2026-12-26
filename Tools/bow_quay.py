"""Survey of the upper bend. Coordinates in metres, port bank first.

A single section book controls the walkable shelf, the water fringe,
the swimmer test and the direction of loaded boats. Leave straight seats
of just over 12 m under each of the four existing carved landings.
"""
import math
import json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
START,END=-166.44,-92.
FIRST,LAST=-170.,-90.
CUT=23.
SEATS=[(s,-(c+1.58*s*math.cos(c*1.137))) for s in (-1,1) for c in (123.,150.)]
# The two banks have different widths and turning points.
POINTS=[
    (-170.,-13.,13.), (-166.44,-13.,13.),
    (-163.12,-12.62,14.145),(-158.25,-10.41,18.76),
    (-155.55,-9.28,18.76),(-144.95,-9.28,18.76),(-142.50,-9.28,18.03),
    (-129.52,-19.80,8.42),(-116.52,-19.80,8.42),
    (-108.40,-16.89,10.28),(-100.45,-11.16,14.71),
    (-96.30,-11.51,14.36),(-92.0,-13.,13.),(-90.,-13.,13.)]
# Preserve the east ramp at -150.977 all the way to -144.95.
# The west ramp at -149.023 extends to -143.005.
def at(y,i):
    if y<=FIRST or y>=LAST:return -13. if i==1 else 13.
    def rate(j):
        def slope(a,b):
            p,q=POINTS[a],POINTS[b]
            return (q[i]-p[i])/(q[0]-p[0])
        if not j or j==len(POINTS)-1:return 0.
        a,b=slope(j-1,j),slope(j,j+1)
        if a*b<=0.:return 0.
        return 2.*a*b/(a+b)
    for j,(a,b) in enumerate(zip(POINTS,POINTS[1:])):
        if y>b[0]:continue
        d=b[0]-a[0]
        t=(y-a[0])/d
        return a[i]+(b[i]-a[i])*t*t*(3.-2.*t)+d*t*(1.-t)*((1.-t)*rate(j)-t*rate(j+1))

def water(y):
    if not FIRST<y<LAST:return -13.,13.
    j=int((y-FIRST)*2)
    a=FIRST+j*.5
    t=(y-a)*2
    return tuple(((1.-t)*round(100.*at(a,k))+t*round(100.*at(a+.5,k)))*.01 for k in [1,2])

def x_at(s,y):
    return water(y)[1 if s>0 else 0]

def offset(s,y):
    return x_at(s,y)-13.*s

def along(s,y):
    return math.degrees(math.atan2(x_at(s,y-.42)-x_at(s,y+.42),.84))

def centre(y):
    # Follow a gentler line than the bank, allowing for long, straight
    # hulls. Recover the original lane before disappearing upriver.
    a=min(1.,max(0.,(-y-90.)/51.))
    return -.047*math.sin(math.pi*a)**2*(101.-84.*math.cos(math.pi*a))
def survey():
    rows=[]
    for j in range(161):
        y=FIRST+.5*j
        left,right=water(y)
        rows.append((left,right,centre(y)))
        assert left<-8.8 and right>8.3 and right-left>=25.6,(y,left,right)
    return rows

def soundings():
    table=survey()
    for s,y in SEATS:
        a=x_at(s,y)
        assert max(abs(x_at(s,y+j*.01)-a) for j in range(-602,603))<.008,(s,y)
    text='// Half-metre sections. Bank X and sailing line X in centimetres. Regenerate with Tools/bow_quay.py.\n'
    for row in table:text+='{'+','.join(str(round(v*100.)) for v in row)+'},\n'
    (ROOT/'Source/Bianjing/RiverBendSoundings.inl').write_bytes(text.encode())
    print('BIAN bend',SEATS,[(x_at(s,y),offset(s,y)) for s,y in SEATS],len(table))

def slabs(x0,x1,y0,y1):
    # Three retained pieces per side. The mouth of the cut is open.
    assert y0<START<END<y1
    west=x1<0
    a,b=(-CUT,x1) if west else (x0,CUT)
    left,right=(x0,a) if west else (b,x1)
    return [(left,right,y0,y1),(a,b,y0,START),(a,b,END,y1)]

def reform(t):
    t.boxes[:]=[r for r in t.boxes if not action(r['name'],*r['p'][:2])]
    for r in list(t.boxes):
        if r['name']!='Quay_Foundation' or abs(r['p'][1]-r['size'][1]*.5+250.)>.002:continue
        t.boxes.remove(r)
        x,y,z=r['p'];w,d,h=r['size']
        side='West' if x<0 else 'East'
        for n,rect in enumerate(slabs(x-w/2,x+w/2,y-d/2,y+d/2)):
            t.slab('Bow_'+side+str(n),*rect,0.,5.5,'Street')
        a,b=(-CUT,-13.) if x<0 else (13.,CUT)
        t.slab('Bow_Bed'+side,a,b,START,END,-4.8,.5,'Stone')
    assert sum(r['name'].startswith('Bow_') for r in t.boxes)==8

def action(key,x,y):
    # The lantern ascent replaces three old backdrop rows. Keep the
    # guild, streets and the returns in front of the two garden walls.
    if 130.<x<194. and abs(y)<(57. if x<147. else 61.9):
        if key in ('Courtyard','FlaxCourt','BrewCourt','FeltCourt','InkCourt','MealCourt',
                   'KilnCourt','WatchHall','Grove0','Grove1','Glow'):
            return 'take'
    if key=='Reach' and FIRST<y<LAST:return 'take'
    if key=='FenInlet' and START<y<END:return 'move'
    if key.startswith(('Postern','Limit','Quay','Lane_')):return ''
    if -167.9<y<-92. and .01<x<40.:return 'take'
    if -166.72<y<-101.62 and 40.<=x<135.5:return 'take'
    if START<y<END and -23.17<x<-.01:return 'take'
    return ''

def sweep(p):
    changes=Counter()
    for label,records,field in [('things',p.things,'mesh'),('solids',p.solids,'name'),('lights',p.lights,'')]:
        keep=[]
        for row in records:
            x,y,z=row['p']
            name=row[field] if field else 'Glow'
            act=action(name,x,y)
            if act:changes[(label,act)]+=1
            if act=='take':continue
            if act=='move':row['p']=(x_at(x,y),y,z)
            keep.append(row)
        records[:]=keep
    assert changes['things','move']==4,changes
    return changes

if __name__=='__main__':soundings()
