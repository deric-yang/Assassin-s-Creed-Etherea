"""Choose open pockets for the courtyard plantings. Requires only numpy.
House hulls, secondary courtyards, stalls, actor routes and cut paving stay reserved.
Run in ordinary Python after editing placement.py, then rebuild loam and the map.
"""
import numpy as np,json
from math import radians,sin,cos,hypot
import planting
from placement import Layout,Scheme,ROOT
def build():
    planting.LAYOUT_ONLY=True
    plan=Scheme(Layout())
    trees=[o for o in plan.things if o['folder']=='Courtyard trees']
    index=json.loads((ROOT/'SourceAssets/Architecture/kit.json').read_text())
    lanes=json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text(encoding='utf8'))['residents']
    pads=[]
    def block(x,y,dx,dy,turn):
        a=radians(turn)
        pads.append((x,y,dx,dy,cos(a),sin(a),hypot(dx,dy)))
    for b in plan.town.boxes+plan.solids:
        x,y,z=b['p'];w,d,h=b['size']
        if z+h*.5<.55 or z-h*.5>8 or b['name']=='Tree':continue
        block(x,y,w*.5,d*.5,b['yaw'])
    for o in plan.things:
        info=index[o['mesh']]
        x,y,z=o['p'];a=radians(o['yaw'])
        if o['mesh'].startswith('Stoneway'):
            block(x,y,3.6*o['scale'][0],4.32*o['scale'][1],o['yaw'])
        elif info['category'] in ('neighbours','shops','ballcourt','watch','goods','lanterns','partitions','ware','jewelstall'):
            p,q,h=[(i+j)*.5*s for i,j,s in zip(info['min'],info['max'],o['scale'])]
            w,d,_=[(j-i)*.5*s for i,j,s in zip(info['min'],info['max'],o['scale'])]
            block(x+p*cos(a)-q*sin(a),y+p*sin(a)+q*cos(a),w,d,o['yaw'])
    # Reserve the dyer's channel even where it has no solid collision,
    # the mounted street, and the player-facing areas of the ball court.
    for a in [(-35.56,41.,22.57,2.41),(-55.36,27.,2.83,12.51),
              (37.4,-52,12.51,6.62),(17.,0.,4.,88.),(-17.,0.,4.,88.),(0.,-62.,23.,2.85)]:
        block(*a,0)
    routes=[]
    for n in lanes:
        p=n['places']
        for a,b in zip(p,p[1:]+p[:1]):
            if min(a[2],b[2])>3.:continue
            routes.append((a[0],a[1],b[0]-a[0],b[1]-a[1]))
    seen=[]
    result=[]
    for j,tree in enumerate(trees):
        x,y,_=tree['p']
        spread=tree['scale'][2]
        best=None
        for r in (4.7,8.2,13.7,18.9,25.4,38.):
            u=np.arange(-r,r+.001,.193)
            A=x+u[None,:];B=y+u[:,None]
            D=(A-x)**2+(B-y)**2
            close=np.full(D.shape,6.671)
            walk=np.full(D.shape,8.26)
            for i,k,w,d,c,s,radius in pads:
                if hypot(i-x,k-y)>radius+1.42*r+5.1:continue
                dx=A-i;dy=B-k
                z=np.maximum(0.,np.abs(dx*c+dy*s)-w)**2+np.maximum(0.,np.abs(dy*c-dx*s)-d)**2
                np.minimum(close,np.sqrt(z),out=close)
            for i,k,v,h in routes:
                if hypot(i-x,k-y)>hypot(v,h)+1.42*r+4.:continue
                dx=A-i;dy=B-k
                t=np.clip((v*dx+h*dy)/max(.0001,v*v+h*h),0.,1.)
                np.minimum(walk,np.hypot(dx-t*v,dy-t*h),out=walk)
            for i,k in seen:
                close=np.minimum(close,np.hypot(A-i,B-k)-2.516)
            need=3.245*spread
            score=np.minimum(close,need+.3)*1.091+np.minimum(walk,3.)*.263-.151*np.sqrt(D)
            valid=(close>1.675)&(walk>2.19)&(A>-69.)&(A<131.)&(B>-83.)&(B<77.)&(np.abs(A)>20.1)
            score[~valid]=-1000
            jj,ii=np.unravel_index(np.argmax(score),D.shape)
            if not valid[jj,ii]:continue
            gap=close[jj,ii]
            loc=round(A[0,ii],3),round(B[jj,0],3)
            planrow=(loc,round(float(gap),3),round(walk[jj,ii],3),round(min(spread,(gap-.084)/3.43),3))
            if best is None or best[0]<score[jj,ii]:best=score[jj,ii],planrow
            if gap>=min(need,2.682):break
        assert best is not None,(j,x,y)
        loc,gap,walk,scale=best[1]
        print(j,tree['mesh'],loc,'gap',gap,'path',walk,'scale',scale)
        result.append(dict(mesh=tree['mesh'],origin=[x,y],at=loc,radius=gap,walk=walk,scale=scale))
        seen.append(loc)
    (ROOT/'Design/arbours.json').write_text(json.dumps(result,indent=1)+'\n')
if __name__=='__main__':build()
