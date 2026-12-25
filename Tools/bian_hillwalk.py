"""Distant timber landings below the western terraces.

Decoration outside the walkable bank. Use the exported surface to avoid
floating stairs, long stretches of boards through the hill or bridge piers
stopping in mid-air. Coordinates remain in world metres until Kit.ids.
"""
from math import radians, ceil, atan2, degrees
from collections import Counter
from bian_mesh import V, Z, each
from bian_woodland import ray


def lanes(m, db, rows, cast, bush):
    starts={}
    counts=Counter()
    reservations=[]
    u=m.rng.uniform
    def soil(pt):
        p,_=cast(db, pt.x, pt.y)
        return -2. if p is None else p.z
    def level(p,z):
        return V((p.x,p.y,z))

    passages=[]
    def keep(a,b,width):
        flat = level(b-a,0.)
        passages.append(((a+b)*.5,flat.normalized(),flat.length*.5+.06,
                         width,min(a.z,b.z)-.225,max(a.z,b.z)+2.1))

    def brace(p,q,wide):
        """A pair of supports with stone shoes, a sill and two knee braces."""
        side=q.cross(Z).normalized()
        ends=[]
        for hand in (-1,1):
            top=p+hand*side*(wide*.38)-Z*.151
            lo=soil(top)
            if top.z-lo<.184:continue
            seat=level(top,lo-.57)
            m.post('Gritstone',top.x,top.y,seat.z,.74,.16,8,.115)
            m.beam('Charred',seat+Z*.626,top,.15,.15)
            ends.append(top)
            if top.z-lo>1.23:
                for sign in (-1.,1.):
                    m.beam('Timber',top-Z*.82,top+q*(sign*.92)-Z*.064,.11,.104)
        if len(ends)==2:
            m.beam('Oak',*ends,.17,.184)
            bottom=max(soil(ends[0]),soil(ends[1]))
            if p.z-bottom>1.86:
                m.beam('Elm',level(ends[0],bottom+.34),ends[1]-Z*.25,.112,.108)

    def rail(a,b):
        m.beam('Oak',a+Z*.85,b+Z*.85,.086,.088)
        m.beam('Timber',a+Z*.436,b+Z*.436,.065,.064)

    def hard(p):
        for x,y,z,w,d,key,scale,yaw,_ in rows:
            if abs(p.x-x)>w+1.36 or abs(p.y-y)>d+1.36:continue
            F=ray(radians(yaw))
            off=V((p.x-x,p.y-y,0.))
            if abs(off.dot(F))<4.174*scale+.77 and abs(off.dot(Z.cross(F)))<4.12*scale+.77:return True
        return False

    # A small stone court at the foot of each flight. Steps follow
    # differences in foundation depth, including a few uphill thresholds.
    m.part='Threshold, ashlar and lintel'
    for i,(x,y,z,w,d,k,scale,yaw,h) in enumerate(rows):
        if not k.endswith('Court') or y<=10.:continue
        F=ray(radians(yaw)); L=Z.cross(F)
        base=V((x,y,z))
        p=base+F*(7.24*scale)
        crest=max(soil(p+L*(s*scale)+F*t) for s in (-1.,0.,1.)for t in (-.563,.583))
        ht=max(z-.89*scale,min(z+.90*scale,crest+.171))
        p.z=ht
        starts[i]=(p,F,scale)
        counts['landing']+=1
        # Replace the five fixed steps at the front. Half treads enter the
        # landing; plank edges continue under the step nosings.
        climb=(z-ht)/6.
        for j in range(5):
            c=base+F*((5.385+.275*j)*scale)
            c.z=z-climb*(j+1)
            m.box('Gritstone',c-Z*.142,(.327*scale,(2.386-.076*j)*scale,.286),yaw)
            if j%2==0:brace(c,F,2.09*scale)
        for j in range(5):
            # At an uphill landing the full-width end board used to sit
            # across most of the last stone. Keep the joint on the far side.
            width=.1695 if not j and climb<0. else .339
            centre=p+F*scale*((j-2)*.345+(.339-width)*.5)
            m.box('Elm' if j==1 else 'Oak',centre-Z*.083,(width*scale,2.558*scale,.16),yaw)
        for s in (-1,1):
            brace(p+L*s*.896*scale,L,(1.374 if climb<0. else 1.68)*scale)
            m.beam('Charred',p-F*(.645 if climb<0. else .762)*scale+L*s*.866*scale-Z*.199,
                   p+F*.776*scale+L*s*.866*scale-Z*.199,.183,.179)
        if i%4!=2 or ht-soil(p+F*1.076*scale)>.57:
            posts=[]
            for t in (-1.131,0.,1.131):
                pt=p+(F*.829+L*t)*scale
                m.post('Charred',pt.x,pt.y,pt.z-.082,1.08,.083,6,.068)
                posts.append(pt)
            for a,b in each(posts):rail(a,b)
        keep(base+F*(5.19*scale),p+F*(.86*scale),1.24*scale)
        reservations.append((p,p,1.6))

    # Join the landings that follow the same contour. Do not attempt a
    # crossing if the floor, a neighbour or a long cantilever intervenes.
    links=set()
    for i,(p,f,scale) in starts.items():
        opts=[]
        for j,(q,g,wide) in starts.items():
            if not 8.<q.y-p.y<22. or abs(q.x-p.x)>5.46:continue
            if abs(q.z-p.z)>.64*(q.y-p.y):continue
            opts.append(((q-p).length,j))
        for _,j in sorted(opts):
            if (i,1) in links or (j,-1) in links:continue
            q,g,wide=starts[j]
            a=p+Z.cross(f)*(1.027*scale)
            b=q-Z.cross(g)*(1.027*wide)
            flat=level(b-a,0.)
            length=flat.length
            front=flat.normalized()
            side=front.cross(Z)
            yaw=degrees(atan2(front.y,front.x))
            count=max(8,ceil(length/.351))
            width=1.322
            step=length/count
            path=[a.lerp(b,t/count) for t in range(count+1)]
            if any(hard(pt) for pt in path[1:-1]):continue
            top=[max(pt.z,soil(pt)+.16,soil(pt+side*.548)+.121,soil(pt-side*.548)+.121) for pt in path]
            for sign in (-1,1):
                for t in (range(count-1,-1,-1) if sign>0 else range(1,count+1)):
                    top[t]=max(top[t],top[t+sign]-.204)
            if top[0]-a.z>.237 or top[-1]-b.z>.237:continue
            if max(z-soil(pt) for pt,z in zip(path,top))>9.36:continue
            points=[level(pt,h) for pt,h in zip(path,top)]
            m.part='Shaded walks'
            for t,(x,y) in enumerate(each(points)):
                tone='Elm' if t%5==0 else 'Timber'
                m.box(tone,(x+y)*.5-Z*.067,(step+.012,width,.141),yaw)
            cuts=list(range(0,count,6))+[count]
            if cuts[-1]-cuts[-2]<3:cuts.pop(-2)
            for t in cuts:
                pt=points[t]
                brace(pt,front,width)
                for sign in (-1,1):
                    at=pt+side*sign*.605
                    m.post('Charred',at.x,at.y,at.z-.145,1.128,.075,6,.057)
            for d,e in each(cuts):
                for sign in (-1,1):
                    a1=points[d]+side*sign*.605
                    b1=points[e]+side*sign*.605
                    m.beam('Charred',a1-Z*.192,b1-Z*.192,.162,.2)
                    rail(a1,b1)
            links.update(((i,1),(j,-1)))
            for start in range(0,count,5):
                keep(points[start],points[min(start+5,count)],.711)
            reservations.append((a,b,.8))
            counts['walks']+=1
            counts['treads']+=count
            break

    # Give each open end a return into the bank, not a sheer cliff.
    for i,(p,f,s) in starts.items():
        for sign in (-1,1):
            if (i,sign) in links:continue
            along=Z.cross(f)*sign
            a=p+along*(1.132*s)
            view=a+along*2.71
            diff=soil(view)-a.z
            yaw=degrees(atan2(along.y,along.x))
            if abs(diff)>1.81 or hard(view):
                end=a+along*.083*s
                for pair in (-1,1):
                    pt=end+f*pair*.763*s
                    m.post('Oak',pt.x,pt.y,pt.z-.042,1.,.071,6)
                rail(end-f*.763*s,end+f*.763*s)
                if sign==-1 and i%3:
                    # A shelf outside the closed rail leaves room to turn
                    # at the return. Two short braces tie it into the beams.
                    box = end+along*.407
                    state=m.rng.getstate()
                    m.box('Elm',box-Z*.121,(.867,.814,.186),yaw)
                    for side in (-1.,1.):
                        anchor=box+f*(side*.286)-Z*.187
                        m.beam('Charred',anchor-along*.961,anchor+along*.294,.122,.14)
                        m.beam('Oak',anchor+along*.251,anchor-along*.861-Z*.528,.08,.078)
                    m.rng.setstate(state)
                    m.post('BeddedStone',box.x,box.y,box.z-.04,.481,.238,8,.347)
                    bush(m,box+Z*.414,.585,'ElmSpray')
                continue
            steps=max(4,ceil(abs(diff)/.176))
            for j in range(steps):
                pt=a.lerp(view,(j+.5)/steps)
                pt.z+=diff*(j+1)/steps+.05
                below=min(pt.z-.224,soil(pt)-.433)
                m.box('Gritstone' if j%3 else 'BeddedStone',level(pt,(pt.z+below)/2.),
                      (2.71/steps+.016,1.284,pt.z-below),yaw)
            counts['flights']+=1
            keep(a,view+Z*diff,.695)
            reservations.append((a,view,.743))

    assert counts['walks']>=6 and counts['landing']>=25,counts
    print('Western terraces',dict(counts),flush=True)
    def crosses(p,r):
        for a,b,width in reservations:
            # Plan-view distance, regardless of the height of the stair.
            d=level(b-a,0.); offset=level(p-a,0.)
            t=max(0.,min(1.,offset.dot(d)/max(.001,d.length_squared)))
            if (d*t-offset).length_squared<(r+width)**2:return True
        return False
    return crosses,passages
