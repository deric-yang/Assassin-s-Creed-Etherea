"""Quarries and wet joinery around the dye yard. Dimensions from the trial course."""
from bian_mesh import *
from bian_carpentry import board
from bian_tea import pivot,flooring,screen
from bian_paving import chiseled,slates,growth,scatter
from bian_goods import lamp
from bian_rigging import lash
from town import Layout
import dye_yard as d
from dye_yard import AX,HALL,LOFT,N,S,MID,W,E,NY,RILL
from math import ceil
import functools

# Coordinates stay in the leveller's system until pivoting for import.
@functools.lru_cache(None)
def volumes(label):return [v for v in Layout().boxes if v['name']=='Dyers_'+label]
def masonry(m,a,b,top,base,cap=True):
    """Coursed retaining wall with separate returns and a battered foot."""
    a,b=V((*a,0)),V((*b,0))
    span=(b-a).length;side=(b-a).normalized();out=side.cross(Z)
    n=ceil((top-base)/.328)
    height=(top-base)/n
    rng=m.rng;u=rng.uniform
    for j in range(n):
        run=0
        while run<span-.01:
            end=run+u(.613,1.411)
            if run==0 and j%2:end=run+.416
            if end>span-.374:end=span
            z=top-(j+.5)*height
            origin=a+Z*z+out*(u(.028,.057)+.022*j/n)
            r=.019+u(0.,.022)
            depth=u(.195,.252)
            h=height*.5-u(.003,.012)
            section=[]
            for k in (run+.005,run+.005+r,(end+run)/2,end-.007-r,end-.007):
                p=origin+side*k
                edge=0 if run+.02<k<end-.02 else r*.68
                section.append([p-out*depth-Z*h,p+out*(.011-edge)-Z*(h-.002),
                    p+out*(.043-edge)-Z*(h-r),p+out*(u(.033,.053)-edge)+Z*(h-.023),
                    p+out*(.013-edge)+Z*h,p-out*depth+Z*h])
            # Local cross section runs from land to water then up. Normal is -side.
            m.profile(rng.choice(['Stone','Stone','Grey','Stone','Brick']),[p[::-1] for p in section])
            run=end
    if cap:
        n=ceil(span/1.08)
        for p,q in each(arc(0,span,n)):
            o=a+side*(p+q)*.5-out*.082
            if abs(side.y)>.5:chiseled(m,o.x,o.y,top+.031,.425,q-p,.204)
            else:chiseled(m,o.x,o.y,top+.031,q-p,.425,.204)
            if u(0,1)<.35:growth(m,o.x,o.y,top+.032,.237,.19,2)

def banks():
    m=Kit('Leat')
    m.part='Stone courses'
    # a->b is clockwise around the inlet, water always on the right normal.
    for a,b in [((W,NY),(W,S)),((W,S),(-13,S)),((-13,N),(E,N)),((E,N),(E,NY)),((E,NY),(W,NY))]:
        masonry(m,a,b,.003,-2.688,False)
    for a,b in [((W,NY),(W,S)),((W,S),(-49.65,S)),((-45.35,S),(-35.49,S)),((-32.851,S),(-22.37,S)),
                ((-22.37,N),(-32.851,N)),((-35.49,N),(-45.35,N)),((-49.65,N),(E,N)),
                ((E,N),(E,NY)),((E,NY),(W,NY))]:
        a=V((*a,0));b=V((*b,0));u=(b-a).normalized()
        span=(b-a).length
        for i,j in each(arc(0,span,ceil(span/.946))):
            p=a+u*(i+j)/2-u.cross(Z)*.056
            chiseled(m,p.x,p.y,.047,.413 if u.y else j-i,j-i if u.y else .413,.208)
            if m.rng.random()<.612:growth(m,p.x,p.y,.049,.16,.209,2)
    m.part='Towpath culvert'
    m.box('Brick',(-17.568,MID,-.411),(9.604,S-N+.095,.691))
    for x in (-22.28,-12.897):
        m.beam('Timber',(x,N-.48,-.349),(x,S+.48,-.349),.229,.426)
    for i,j in each(arc(-22.416,-12.808,13)):
        slates(m,.5*(i+j),MID,.004,j-i,S-N+.028,True,True)
    return pivot(m,(AX,32.,0))

def floors():
    m=Kit('DyeSlabs')
    u=m.rng.uniform
    m.part='Court undercroft'
    m.box('Brick',(AX,18.830,.156),(10.116,25.32,.338))
    m.part='Perimeter drains'
    for x in (AX-2.19,AX+2.19):
        m.box('Stone',(x,18.831,.328),(.27,25.306,.063))
        for s in (1,-1):m.beam('Stone',(x+.119*s,6.176,.359),(x+.119*s,31.48,.359),.059,.102)
        for y in (6.511,10.81,14.881,19.94,22.118,25.431,29.42):
            for i in range(8):m.beam('Iron',(x-.134,y+i*.069,.408),(x+.134,y+i*.069,.408),.034,.03)
    m.part='Worn flags'
    for x0,x1,n in [(-52.56,AX-2.329,46),(AX-2.057,AX+2.057,39),(AX+2.329,-42.469,47)]:
        stops=[6.171]+[6.171+25.319*i/n+u(-.086,.086) for i in range(1,n)]+[31.49]
        for y0,y1 in each(stops):
            slates(m,(x0+x1)/2,(y0+y1)/2,HALL,x1-x0,y1-y0,land=True)
    m.part='Green seams'
    for x in (-52.33,-49.982,-45.051,-42.682):
        for y in (6.337,8.952,12.176,17.451,23.34,26.79,30.122):
            growth(m,x,y,HALL,.49,1.243,4)
    for name in ('Garden','Threshold'):
        m.part=name
        for x,y,z,w,l,h in d.steps(name):
            slates(m,x,y,z,w,l)
            for s in (-1,1):growth(m,x+s*(w*.5-.177),y,z,.29,.19,4)
    return pivot(m,(AX,18.,0.))

def walks():
    m=Kit('DyerWalks')
    for name in ['Over','Wash','Inspection','Landing']:
        m.part=name
        for row in volumes(name):
            x,y,z=row['p'];w,b,h=row['size']
            flooring(m,x-w/2,x+w/2,y-b/2,y+b/2,z+h/2,True)
            for p in arc(x-w/2+.052,x+w/2-.052,ceil(w/.557)):
                m.beam('Timber',(p,y-b/2-.158,z-.044),(p,y+b/2+.158,z-.044),.116,.149)
            for t in [y-b/2+.04,y+b/2-.04]:
                m.beam('Charred',(x-w/2-.131,t,z-.146),(x+w/2+.131,t,z-.146),.192,.173)
    for key in ['Rack','Eaves','Shuttle','Wheel','Landing']:
        m.part='Steps '+key
        x,ya,yb,z0,z1,w,n=d.FLIGHTS[key]
        for i,(q,y,z,w,run,h) in enumerate(d.steps(key)):
            for s in [-1,1]:
                board(m,'Deck' if i%4 else 'Oak',(q-w/2,y+s*.244*run,z),(q+w/2,y+s*.244*run,z),run*.5,.067)
            edge=y-run*.489*(1 if yb>ya else -1)
            m.beam('Timber',(q-w/2,edge,z-h*.59),(q+w/2,edge,z-h*.59),.039,h*.812)
        for dx in (-.461,0,.461):
            q=x+w*dx
            m.beam('Oak',(q,ya,z0-.104),(q,yb,z1-.104),.142,.256)
        for s in [-1,1]:
            if key not in ('Rack','Eaves','Landing') or (s>0 and key!='Eaves'):continue
            q=x+w*.495*s
            a=V((q,ya,z0+.069));b=V((q,yb,z1+.069))
            if key=='Landing':a.z-=.17;b.z-=.17
            for ht,wd in ((1.,.106),(.845,.048),(.259,.116)):
                m.beam('Timber',a+Z*ht,b+Z*ht,wd,wd*.918)
            for i in range(n+1):
                f=i/n
                p=mid(a,b,f)
                if i%4==0 or i==n:
                    m.post('Charred',p.x,p.y,p.z-.16,1.27,.073,8)
                    m.post('Brass',p.x,p.y,p.z+1.111,.066,.078,8,.049)
                else:m.beam('Oak',p+Z*.114,p+Z*.882,.048,.053)
    m.part='Upper guards'
    for v in volumes('Rail'):
        x,y,z=v['p'];w,b,h=v['size']
        a=(x-w/2+.061,y-b/2+.061);c=(x+w/2-.061,y+b/2-.061)
        if z<.55:continue
        screen(m,a,c,z-h/2,z+h/2,'rail')
    for q in (-54.673,-52.91):
        for y in (29.341,30.790,34.943,37.696):
            h=.45 if y<31 else -1.43
            m.post('Timber',q,y,-2.54,h+2.6,.089,10)
            lash(m,(q,y,h-.28),Z,.094,5,.009)
    return pivot(m,(AX,19.,1.))

def crossings():
    m=Kit('LeatBridges')
    u=m.rng.uniform
    for k in range(2):
        name,xx,ya,yb,w,height,num=d.PASSES[k]
        def crown(y):return d.arch(ya,yb,height,y)
        m.part=name+' bridge'
        if not k:
            # Twenty-one radial stone courses frame the barrel. Deck sits on the
            # sloping spandrel stones and rests directly on the raised key.
            def intrados(y):return .589-.289*((y-MID)**2)
            def slab(x0,x1,a,b,u,v,c,q,key):
                row=lambda x:[V((x,a,c)),V((x,b,q)),V((x,b,v)),V((x,a,u))]
                m.profile(key,[row(x0),row(x1)])
            for j,(a,b) in enumerate(each(arc(MID-2.40,MID+2.40,21))):
                z0=intrados(a);z1=intrados(b)
                ha=crown(a)-.138;hb=crown(b)-.138
                slab(xx-w*.5+.07,xx+w*.5-.07,a,b,z0+.257,z1+.257,z0,z1,'Stone')
                slab(xx-w*.5+.121,xx+w*.5-.121,a,b,ha,hb,z0+.22,z1+.22,'Brick')
                for side in (-1,1):
                    x=xx+w*.5*side
                    tint=m.rng.choice(['Stone','Stone','Grey'])
                    def key_section(t):
                        def pos(q,z,dv):return V((t,q,z))+V((0.,.578*(q-MID),1.)).normalized()*dv
                        return [pos(a+.002,z0,0.),pos(b-.002,z1,0.),pos(b-.002,z1,.339),pos(a+.002,z0,.339)]
                    m.profile(tint,[key_section(x+t) for t in (-.167,.167)])
                    if abs(a-MID)>1.021 and j%2==0:
                        growth(m,x,(a+b)*.5,ha+.16,.091,.187,2)
            for z0,z1 in ((ya,N),(S,yb)):
                for a,b in each(arc(z0,z1,8)):
                    slab(xx-w/2,xx+w/2,a,b,crown(a)-.095,crown(b)-.095,-.176,-.176,'Brick')
            for a in (N,S):
                for side in (-1,1):
                    x=xx+side*(w/2+.29)
                    m.box('Brick',(x,a,-.788),(.637,.627,2.787))
                    chiseled(m,x,a,.682,.691,.738,.245)
        for i,(x,a,c,p,q,span) in enumerate(d.crossing(k)):
            r=V((x,a,p));t=V((x,c,q))
            if k:
                for j in (1,3):
                    center=mid(r,t,j*.25)
                    board(m,'Deck',center-X*span/2,center+X*span/2,(c-a)*.493,.104)
                for dx in (-.422,0,.422):
                    delta=dx*span*X-Z*.156
                    m.beam('Timber',r+delta,t+delta,.176,.172)
            else:
                col=m.rng.choice(['Grey','Stone','Gritstone','Stone'])
                count=4+i%2
                line=[-span*.5]+[-span*.5+span*j/count+u(-.176,.19) for j in range(1,count)]+[span*.5]
                for lo,hi in each(line):
                    pos=X*(hi+lo)/2
                    board(m,'Stone' if col=='Gritstone' else col,r+pos,t+pos,hi-lo,.186,pins=False)
            for sign in (-1,1):
                delta=X*sign*(span*.5-.084)
                colour='Timber' if k else 'Stone'
                for h,v in [(1.,.106),(.179,.142),(.327,.069),(.859,.049)]:
                    m.beam(colour,r+delta+Z*h,t+delta+Z*h,v,v*.843)
                def upright(o):
                    X1,Y1,Z1=o
                    if k:
                        m.post('Timber',X1,Y1,Z1-.227,1.427,.091,9,.077)
                        lash(m,o+Z*1.072,Z,.079,6,.013)
                        if abs(Y1-MID)<2.4:m.post('Charred',X1,Y1,-2.36,Z1+2.39,.099,9)
                    else:
                        m.box('Stone',o+Z*.509,(.176,.189,1.202))
                        m.box('Grey',o+Z*1.109,(.22,.228,.078))
                        m.lathe('Stone',o+Z*1.134,[(0,.091),(.104,.077),(.138,.046),(.164,.071),(.22,.039),(.245,.003)],8)
                if i%4==0:upright(r+delta)
                if i==num-1:upright(t+delta)
                for f in [.25,.75]:
                    o=mid(r,t,f)+delta
                    m.beam(colour,o+Z*.172,o+Z*.966,.041 if k else .073)
        for sign in (-1,1):
            y=(ya+.168 if sign<0 else yb-.168)
            side=sign if k else -sign
            pos=V((xx+(w/2+.137)*side,y,.085))
            m.post('Timber',pos.x,pos.y,.015,2.673,.066,10,.048)
            m.beam('Charred',pos+X*side*.208+Z*2.49,pos-X*side*.707+Z*2.49,.074)
            m.beam('Oak',pos+Z*2.05,pos+Z*2.49-X*side*.371,.058)
            lash(m,pos+Z*2.392,Z,.065,5,.011)
            lamp(m,pos.x-side*.548,y,2.065,.826,'Amber',False,.232)
    return pivot(m,(-42.,MID,0.))

def rill():
    m=Kit('MillLeat')
    m.part='Watercourse'
    # Align vertices at both seams to the Reach's 20 cm lattice.
    for start,end,x0,x1,n,c in [(NY,38.6,W-.04,E+.05,32,132),(38.6,43.4,W-.04,-13.06,258,24)]:
        xx=arc(x0,x1,n)
        m.patch('Water',[[(x,y,0) for x in xx] for y in arc(start,end,c)],True)
    return pivot(m,(AX,32.,0.))
def author():
    yield from (banks(),floors(),walks(),crossings(),rill())
