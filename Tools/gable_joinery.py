"""Raked bargeboards, timber screens and suspended carvings for a shop's short ends.
The lobby, roof collision proxy, loft height and tile lines are left untouched.
Local distances are metres, local +Y points toward the observer at either return.
"""
from bian_mesh import *

# Different trades use the same carpentry grammar, with individual shutters and paint.
TRADES={'PaperCord':1,'PaperPress':7,'PaperDyer':3,'PaperSilk':4,
        'PaperJewel':5,'PaperScroll':0,'PaperPaperShop':6,'PaperRear':2,
        'PaperKite':4,'CrossGallery':5,'WillowCrown':4,
        'DyeRoof':0,'DyeSide':7,'DyeShed':2}

def fillet(m,wood,a,b,w,h,c=.006):
    """A planed moulding with a small worn margin which catches the skylight."""
    d,y,z=frame(a,b)
    face=[(-w/2+c,-h/2),(w/2-c,-h/2),(w/2,-h/2+c),(w/2,h/2-c),
          (w/2-c,h/2),(-w/2+c,h/2),(-w/2,h/2-c),(-w/2,-h/2+c)]
    m.profile(wood,[[V(p)+y*i+z*j for i,j in face] for p in (a,b)])

def pendant(m,p,s,run,ink,base,sun,variant):
    """Carve a pendant from a folded, bevelled ribbon of timber.
    The two tails are separated at the notch. End-grain discs are real pins.
    """
    m.part='Hanging fish'
    def P(x,y,d):return p+V((x*run,s*y,-d*run))
    def emboss(key,path,r,depth=.117):
        m.pipe(key,[P(x,depth,d) for x,d in path],r*run,5,Y)
    def carve(wood,steps,depth=.11,thick=.046):
        rows=[]
        for height,lo,hi in steps:
            edge=min(.013,(hi-lo)*.28)
            profile=[(lo+edge,depth),(hi-edge,depth),(hi,depth-.009),(hi,depth-thick),
                     (lo,depth-thick),(lo,depth-.009)]
            row=[P(x,u,height) for x,u in profile]
            if s<0:row.reverse()
            rows.append(row)
        m.profile(wood,rows)
    def pin(x,d,rad,rim=None):
        m.rod(ink,P(x,.086,d),P(x,.123,d),rad*run,12)
        m.rod(rim or sun,P(x,.122,d),P(x,.145,d),.63*rad*run,10,.449*rad*run)
    # A dark ridge shoe laps the two rakes.
    carve(ink,[(-.028,-.026,.026),(.098,-.226,.226),(.218,-.282,.282),(.26,-.129,.129)],.078,.12)
    if variant==1:
        carve(base,[(.062,-.035,.035),(.155,-.105,.105),(.239,-.047,.047),
                    (.342,-.098,.098),(.459,-.152,.152),(.581,-.13,.13),(.67,-.067,.067),
                    (.764,-.084,.084),(.843,-.032,.032),(.915,-.009,.009)])
        for f in [-1,1]:
            emboss(sun,[(f*.113,.432),(f*.067,.391),(f*.057,.356)],.009)
            emboss(ink,[(f*.111,.537),(f*.077,.599),(f*.021,.625)],.012)
        pin(0,.482,.061)
        pin(0,.156,.036)
    elif variant==2:
        # Cut between the fins and between both forks of the tail.
        carve(base,[(.036,-.024,.024),(.147,-.102,.102),(.225,-.121,.121),(.31,-.079,.079),
                    (.436,-.134,.134),(.54,-.113,.113),(.649,-.048,.048),(.722,-.039,.039)])
        for f in (-1,1):
            def piece(steps,depth=.11):
                carve(base,[(d,min(f*a,f*b),max(f*a,f*b)) for d,a,b in steps],depth,.033)
            piece([(.68,-.006,.044),(.732,0,.093),(.781,.044,.16),(.887,.155,.217),(.954,.207,.223)])
            piece([(.311,.066,.088),(.366,.081,.19),(.409,.108,.226),
                   (.483,.192,.237),(.541,.221,.24)],.096)
            emboss(sun,[(f*.03,.748),(f*.127,.82),(f*.18,.887)],.009)
            for row in range(3):
                d=.398+row*.071
                emboss(ink,[(0,d+.033),(f*.042,d+.013),(f*.089,d+.036)],.008)
            pin(f*.063,.209,.031)
        emboss(sun,[(-.074,.316),(0,.339),(.074,.316)],.009)
    else:
        # A low openwork flower on a pin, with a small tassel below.
        carve(base,[(.022,-.023,.023),(.15,-.073,.073),(.36,-.041,.041),
                    (.562,-.039,.039),(.654,-.079,.079),(.814,-.018,.018)],.081,.04)
        m.ring(base,P(0,.073,.361),.212*run,.024*run,24,Y)
        for j in range(6):
            a=j*tau/6
            m.pipe(base,[P(sin(a+t)*radius,.087,.361+cos(a+t)*radius)
                     for t,radius in [(0,.045),(-.319,.128),(-.192,.171),(0,.215),
                                      (.192,.171),(.319,.128),(0,.045)]],.016*run,6,Y)
        pin(0,.361,.071)
        pin(0,.65,.023)

def finish(m,a,g,wall,s,k,z,top,hip,H,steps):
    saved=m.rng.getstate()
    named=m.name in TRADES
    kind=TRADES[m.name] if named else int(m.name[-1])
    double=named or m.name[4]=='2'
    typ=kind if named else (kind+(3 if double else 0))%8
    rng=random.Random('Rake'+m.name+str(s))
    # Separate the whitewashed workshops, tarred grain stores and fine shops.
    dense=typ in (1,2,4,7)
    beams=('Timber','Charred','Timber','Charred','Timber','Oak','Charred','Timber')[typ]
    plank=('Oak','Timber','Oak','Timber','Charred','Timber','Oak','Oak')[typ]
    paint=('Charred','Vermilion','Timber','Charred','Jade','Oak','Timber','Charred')[typ]
    slip=('Lime','Oak','Charred','Haze','Charred','Lime','Haze','Timber')[typ]
    metal='Brass' if typ in (1,4,5,6) else 'Iron'
    if named:
        if m.name in ('PaperSilk','PaperDyer','PaperPaperShop','DyeRoof'):
            beams,plank='Charred','Elm'
        if m.name in ('PaperJewel','CrossGallery','WillowCrown'):
            beams,paint='Elm','OldLacquer'
        if m.name=='PaperSilk':paint='Vermilion'
    span=a*(1-hip)
    rise=top-k
    def cap(x,y=wall):return H(1-abs(x)/a,y)
    def P(x,y,h):return V((x,s*(wall+y),h))
    def upright(x,z0,z1,width,wood,y=.052):
        if z1-z0<.028:return
        m.box(wood,P(x,y,(z0+z1)/2),(width,.042+y,z1-z0))
    m.part='Loft infill'
    # The infill meets the underside of the tiling at every pitch break.
    for e in [-1,1]:
        for t0,t1 in each(steps):
            xa=e*a*(1-t0);xb=e*a*(1-t1)
            pts=[P(xa,0,cap(xa)-.046),P(xb,0,cap(xb)-.046),P(xb,0,k-.24),P(xa,0,k-.24)]
            if e*s>0:pts.reverse()
            m.face(slip,m.ids(pts))
    m.part='Loft ties'
    def tie(x,z0,d,w,wood):
        fillet(m,wood,P(-x,d,z0),P(x,d,z0),d*1.24,w,.008)
    tie(span,k-.118,.066,.218,beams)
    if hip:
        m.box('Charred',(0,s*(wall+(g-wall)*.5),k-.116),
              (2*span,g-wall+.061,.12))
    if dense:
        # Unequal boards end below the slope. A shallow setback leaves dark seams.
        count=int(span/(.192 if double else .252))
        for j in range(-count,count):
            width=span/count
            centre=width*(j+.5)
            stop=cap(abs(centre)+width*.5)-.121
            if stop<=k+.006:continue
            key=plank if typ!=2 else 'Timber'
            if rng.random()<.22:key=beams
            upright(centre,k-.055,stop,width-rng.uniform(.004,.016),key,rng.uniform(.009,.022))
    # Centre post, two bound purlin tiers and square timber shoulders.
    m.part='Raking plates'
    tie(span*.831,k-.018,.119,.102,plank)
    mid=span*(.337 if typ in (0,4,5) else .402)
    under=cap(mid)-.24
    for e in [-1,1]:
        for x in (mid,span*.66):
            upright(e*x,k-.044,cap(x)-.135,.118,beams,.085)
        if rise>1.5:
            m.beam(beams,P(e*(mid-.47),.099,k+.099),P(e*(mid-.042),.099,k+.439),.112,.107)
        for f in (.176,.431,.672):
            x=span*f*e
            y=cap(x,g)-.193
            if y<k+.052:continue
            m.rod(beams,P(x,-.083,y),P(x,g-wall-.027,y),.085,9)
    if under>k+.115:
        tie(mid+.114,under,.081,.13,beams)
        for x in (-mid,mid):
            m.box(plank,P(x,.079,under-.095),(.235,.181,.077))
    upright(0,k-.009,top-.112,.169,beams,.094)
    # A small grilled smoke opening in the upper loft.
    if typ in (0,1,3,5,7):
        m.part='Smoke louvres'
        radius=min(.703,.222*span)
        bottom=k+.097
        sill=min(cap(radius)-.244,k+rise*.447)
        if sill>bottom+.219:
            lamp=m.name in ('PaperCord','PaperPress','PaperJewel','CrossGallery','DyeSide')
            m.box('Paper' if lamp else 'Ink',P(0,.041,(sill+bottom)/2),(2*radius,.017,sill-bottom))
            for h in (bottom,sill):tie(radius+.077,h,.096,.074,plank)
            for e in [-1,1]:
                upright(radius*e,bottom,sill,.072,beams,.087)
            if typ in (3,5):
                for h in arc(bottom+.06,sill-.06,max(1,int((sill-bottom)/.132))):
                    fillet(m,'Timber',P(-radius,.095,h),P(radius,.095,h),.071,.042,.005)
            else:
                for x in arc(-radius*.84,radius*.84,8):
                    if abs(x)>.065:upright(x,bottom,sill,.027,plank,.054)
    # Treat the verge as paired raking boards, dark lower rake and a nail rail.
    m.part='Gable verge'
    for e in [-1,1]:
        edge=[V((e*a*(1-t),s*g,H(t,g))) for t in steps]
        m.pipe('Glaze',[v+Z*.041 for v in edge],.085,8,Y)
        if named or typ==6 or (typ==1 and kind==6):
            # An exposed fillet of pale bedding squeezed out under the cap.
            m.part='Lime bedding'
            m.pipe('Lime',[v+Y*(s*.067)-Z*rng.uniform(.012,.027) for v in edge],
                   [rng.uniform(.015,.024) for v in edge],7,Y)
            m.part='Gable verge'
        if named:
            weathering(m,edge,s,e,rng)
            m.part='Gable verge'
        for j,(c,d) in enumerate(each(edge)):
            a0=c+(c-d).normalized()*.009
            b0=d+(d-c).normalized()*.009
            fillet(m,plank,a0-Z*.093,b0-Z*.093,.137,.226,.013)
            fillet(m,beams,a0-Z*.218+Y*.021*s,b0-Z*.218+Y*.021*s,.151,.071,.008)
            fillet(m,paint,a0-Z*.157+Y*.073*s,b0-Z*.157+Y*.073*s,.024,.032,.004)
            x=(c+d)*.5-Z*.104+Y*s*.069
            m.rod('Iron',x,x+Y*s*.015,.031,8)
            m.rod(metal,x+Y*s*.013,x+Y*s*.023,.018,8,.014)
        if typ in (1,4,5,6):
            # Paired open scroll ends under the rakes.
            for f in (.284,.565):
                c=span*f*e
                pt=V((c,s*g,cap(c,g)-.172))
                # Both ends rise to the bargeboard.
                curl=[(-.227,.024),(-.102,-.049),(-.084,-.184),(-.024,-.238),
                     (.066,-.224),(.077,-.169),(.046,-.148),(.036,-.174)]
                path=[pt+V((e*x,.021*s,d))+Z*(cap(c+e*x,g)-cap(c,g)) for x,d in curl]
                m.pipe(paint,path,.029,6,Y)
                m.rod(beams,path[1],pt+V((.17*e,.021*s,-.085)),.032,6)
    if typ!=2:
        style=(1,0,1,1,2,0,2,1)[typ]
        run=min((1.18 if double else .911)*(.78 if typ in (0,3) else 1),rise*.789)
        body='Timber' if typ==0 else ('Vermilion' if typ in (1,5) else 'Oak')
        if named and typ in (4,6):body='OldLacquer' if m.name!='WillowCrown' else 'Elm'
        pendant(m,V((0,g*s,top-.019)),s,run,'Charred',body,metal,style)
    m.rng.setstate(saved)

def shared(m,a,g,s,k,H,steps):
    """A flush masonry end and a short tiled verge where plots meet.
    The adjacent room has no projecting ridge pendant on this side."""
    m.part='Abutting wall'
    for e in (-1,1):
        edge=[V((e*a*(1-t),g*s,H(t))) for t in steps]
        for p,q in each(edge):
            top=(p,q)
            base=(V((q.x,q.y,k-.315)),V((p.x,p.y,k-.315)))
            pts=[v-Y*s*.017 for v in top+base]
            if s*e>0:pts.reverse()
            m.face('Brick',m.ids(pts))
            fillet(m,'Grey',p-Z*.061,q-Z*.061,.118,.197)
            fillet(m,'Lime',p-Z*.078+Y*s*.054,q-Z*.078+Y*s*.054,.023,.029,.003)
        m.pipe('Tile',[v+Z*.054 for v in edge],.077,9,Y)
        for p,q in each(edge):
            # Unglazed ceramic feet along the upper seam.
            n=max(1,round((q-p).length/.435))
            for j in range(n):
                at=p+(q-p)*((j+.5)/n)
                m.rod('Glaze',at+Z*.055,at+Z*.055+(q-p).normalized()*.041,.093,9,.083)
    m.box('Timber',(0,s*g,k-.187),(2*a-.098,.125,.112))

def weathering(m,edge,s,e,rng):
    """Uneven collars and small growths caught at the down-slope verge seams."""
    from kiln_course import patch_of_moss
    from bian_eaves import leaf
    u=rng.uniform
    m.part='Tile seams'
    for j,(left,right) in enumerate(each(edge)):
        d=(right-left).normalized()
        side=d.cross(Z).normalized()
        n=side.cross(d).normalized()
        length=(right-left).length
        count=max(1,round(length/u(.263,.412)))
        for i in range(count):
            t=(i+u(.087,.374))/count
            p=left.lerp(right,t)+Z*.042
            m.rod('FiredClay',p-d*.017,p+d*.021,u(.089,.096),11,u(.086,.092))
            if j>2 and rng.random()<.50:continue
            if rng.random()<.75:
                m.part='Verge moss'
                patch_of_moss(m,rng,p+n*.089,d,side,n,.068)
                if rng.random()<.296:
                    for k in range(rng.randint(3,8)):
                        origin=p+n*.086+d*u(-.024,.024)+side*u(-.021,.021)
                        blade=n*u(.055,.174)+side*u(-.119,.136)-d*u(.022,.103)
                        leaf(m,origin,blade,d+side*u(-.4,.83),rng.choice(('Ivy','Laurel','Verdure')),2)
                m.part='Tile seams'
        # Tar-dark runs between exposed clay bed and the hand-planed edge.
        if length>.38:
            a=left.lerp(right,.109)+Y*s*.071-Z*.121
            b=left.lerp(right,.839)+Y*s*.071-Z*.122
            m.pipe('Charred',[a,(a+b)*.5-Z*u(.001,.014),b],[.0027,.0062,.0021],5,Y)
