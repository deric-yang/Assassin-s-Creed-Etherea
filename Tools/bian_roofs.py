"""Timber brackets, pan and cover tiles, open gables and upturned hip corners."""
from bian_mesh import *
def brackets(m,x,y,z,side=1,scale=1,public=False):
    # The central block rests on the post. Crossing arms project successively farther out.
    arm='Vermilion' if public else 'Timber'
    cap='Jade' if public else 'Oak'
    def q(i,j,k):return V((x+scale*side*i,y+scale*j,z+scale*k))
    def block(kind,i,j,k,a,b,h):m.box(kind,q(i,j,k),V((a,b,h))*scale)
    block(cap,0,0,.08,.32,.36,.16)
    block(arm,.15,0,.18,.66,.2,.12)
    block(arm,.05,0,.235,.2,.82,.13)
    for sign in [-1,1]:
        m.beam(arm,q(.05,.24*sign,.19),q(.05,.46*sign,.30),.19*scale,.115*scale)
        block(cap,.05,.432*sign,.37,.22,.19,.14)
    block(cap,.447,0,.304,.22,.22,.15)
    block(arm,.26,0,.47,.24,1.23,.124)
    for sign in [-1,1]:
        block(arm,.295,sign*.47,.48,.7,.16,.11)
        block(cap,.62,sign*.47,.585,.19,.22,.12)
    m.beam(arm,q(-.06,0,.39),q(.72,0,.63),.17*scale,.175*scale)
def fascia(m,pts,top,style='Oak',scale=1):
    for a,b in each(pts):
        m.beam('Charred',a-Z*.13*scale,b-Z*.13*scale,.16*scale,.215*scale)
        m.beam(style,a-Z*.102*scale,b-Z*.102*scale,.189*scale,.071*scale)
        m.beam('Tile',a-Z*.007*scale,b-Z*.007*scale,.215*scale,.105*scale)
def half_rounds(m,key,pts,rad,side_pitch,temple):
    if m.name in ('WatchEaves','Shop2_0','Shop2_1','Shop2_2','Shop2_4','Shop2_6','Shop1_6'):
        from kiln_course import shape
        return shape(m,key,pts,rad,side_pitch,temple)
    # Actual overlapping clay covers, convex upwards. End caps at the verge
    # are separate so their faces stay readable from a low street camera.
    lengths=pathlength(pts);distance=lengths[-1]
    if distance<.155:
        m.pipe(key,pts,rad,6)
        return
    def at(d):
        j=1
        while j<len(pts)-1 and d>lengths[j]:j+=1
        return mid(pts[j-1],pts[j],(d-lengths[j-1])/(lengths[j]-lengths[j-1]))
    r=m.rng;u=r.uniform
    count=round(distance/(.406 if temple else .316))
    count=max(count,1)
    marks=arc(0,distance,count)
    for i in range(1,count):marks[i]+=u(-.027,.031)
    for j,(a,b) in enumerate(each(marks)):
        prev,nxt=at(a),at(b+.024 if j+1<count else b)
        d,y,z=frame(prev,nxt)
        radius=rad*u(.969,1.087)
        dx=u(-.005,.005);shift=y*u(-.006,.006)
        split=r.random()<.046
        chipped=r.randrange(1,5)
        rings=[]
        for k in range(3):
            c=(prev if k<2 else nxt)+shift
            strip=[]
            for index,angle in enumerate(arc(.062,pi-.062,5)):
                bite=.41 if split and index==chipped and k<2 else 0.
                r1=(1-bite)*radius*(1.162 if k==1 else .934)
                p=c+(y*cos(angle)+z*sin(angle))*r1
                p+=d*((.007 if k==1 else 0)+bite*.076+cos(angle)*dx)
                if k==0:p-=z*.007
                strip.append(p)
            rings.append(strip)
        m.patch(key if r.random()>.116 else ('Tile' if key=='Glaze' else 'Glaze'),rings,True,False)
        # Foot and trough between cover tiles. Short glints on the rounded
        # lips are important from a high camera and in the playable roof lane.
        if side_pitch>0:
            w=side_pitch*.5
            fall=u(.009,.021)
            lip=[]
            for k in range(3):
                c=prev if k<2 else nxt
                lip.append([c+y*(w+s*(w-.026))+z*(.032*s*s+(fall if k==1 else -.005))+
                            d*(.011 if k==1 else 0) for s in [-1.,0.,1.]])
            m.patch('Tile',lip,True,True)
def roof(m,z,width,depth,height,hip=.0,rear=True,temple=False,rich=True):
    """z describes the tile edge. Width and depth are full eave dimensions with overhang.
    hip is the fraction of the roof run occupied by the sloping gable ends."""
    m.part='Eaves'
    a=depth*.5;b=width*.5
    R=min(a,b*.87)
    g=b-hip*R
    rad=.073 if temple else .054
    trim='Vermilion' if temple else 'Oak'
    S=1.26 if temple else 1
    adjoining=getattr(m,'adjoining',())
    def H(u,y):
        fixed=(-1 if y<0 else 1) in adjoining
        f=0. if fixed else knot((abs(y)-.64*b)/(.36*b))
        return z+height*(.47*u+.53*u*u)+(1-u)**1.8*f*f*(.49 if temple else .235)
    def extent(u):return b-R*min(hip,u)
    runs=[0,.135,.30,.48,.7,.88,1.]
    if hip and hip not in runs:runs=sorted(runs+[hip])
    along=arc(-1,1,16 if temple else 12)
    def p(side,u,y):return V((side*a*(1-u),y,H(u,y)))
    def end(s,u,x):return V((x,s*(b-u*R),H(u,b-u*R)))
    for s in [-1,1]:
        mat='Tile'
        tile=[[p(s,t,extent(t)*i) for i in along] for t in runs]
        m.patch(mat,tile,True,s<0)
        m.patch('Timber',[[pt-Z*.084 for pt in row] for row in tile],False,s>0)
        fascia(m,tile[0],True,trim,S)
        m.part='Tiling'
        n=round(b*2/(.265 if temple else .206))
        for j,y in enumerate(arc(-b,b,n)):
            if j in (0,n):continue
            endT=1 if abs(y)<=g else (b-abs(y))/R
            ts=[0]+[t for t in runs if t>0 and t<endT-.032]+[endT]
            pts=[p(s,t,y)+Z*.019 for t in ts]
            pts[0]+=X*.105*s
            key='Glaze' if j%5==1 or j%11==3 else 'Tile'
            if rich:half_rounds(m,key,pts,rad,2*b/n if j>1 and j<n-1 else 0,temple)
            else:m.pipe(key,pts,rad,5,Y)
            if rich:
                m.rod('Glaze',pts[0],pts[0]+X*.033*s,rad*1.26,9)
                if j%2:
                    m.rod('Tile',pts[0]+X*.034*s,pts[0]+X*.041*s,rad*.82,7)
                    if temple:m.rod('Brass',pts[0]+X*.041*s,pts[0]+X*.048*s,.026,7)
            if j%2==0:
                a1=p(s,0,y)-Z*.221
                b1=p(s,.25,y)-Z*.248
                m.beam('Timber',a1-X*s*.02,b1,.094,.127)
                m.beam(trim,a1-X*s*.027,a1+X*s*.041,.108,.127)
        m.part='Gable'
    for s in [-1,1]:
        if hip:
            ts=[t for t in runs if t<=hip]
            if len(ts)<4:ts=arc(0,hip,4)
            lid=[[end(s,t,a*(1-t)*i) for i in along] for t in ts]
            m.patch('Tile',lid,True,s>0)
            m.patch('Timber',[[pt-Z*.09 for pt in row] for row in lid],False,s<0)
            fascia(m,lid[0],True,trim,S)
            n=round(a*2/(.265 if temple else .226))
            for j,x in enumerate(arc(-a,a,n)):
                if j in (0,n):continue
                tMAX=min(hip,1-abs(x)/a)
                pts=[end(s,t,x)+Z*.019 for t in arc(0,tMAX,max(2,round(6*tMAX)))]
                pts[0]+=Y*.101*s
                if rich:half_rounds(m,'Tile' if j%6 else 'Glaze',pts,rad,2*a/n if j>1 and j<n-1 else 0,temple)
                else:m.pipe('Tile' if j%6 else 'Glaze',pts,rad,6,X)
                if rich:m.rod('Glaze',pts[0],pts[0]+Y*.033*s,rad*1.24,8)
                if j%2==0:
                    if m.name.startswith('Precinct'):
                        # A chord spanning the curved hip can stand above
                        # the clay. Cut each rafter on the same break lines
                        # as the sloping panels, stopping inside the fascia.
                        m.part='Hip rafters'
                        cuts=[t for t in ts if t<tMAX-.0001]+[tMAX]
                        sections=[]
                        for u in cuts:
                            cy=end(s,u,x)-Z*.194
                            if not u:cy-=Y*.043*s
                            sections.append([cy+X*(sx*s*.045)+Z*(sz*.059)
                                             for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))])
                        m.profile('Timber',sections)
                        m.part='Gable'
                    else:
                        m.beam('Timber',pts[0]-Y*.082*s-Z*.21,pts[-1]-Z*.205,.09,.12)
            for e in [-1,1]:
                hipline=[p(e,t,s*extent(t))+Z*.102*S for t in arc(0,hip,6)]
                hipline.insert(0,hipline[0]+V((.12*e,.105*s,.066))*S)
                m.pipe('Glaze',hipline,.117*S,8)
                m.pipe('Tile',[p+Z*.116*S for p in hipline],.055*S,7)
                m.melon('Glaze',hipline[0]+Z*.112*S,.116*S,.116*S,.112*S,10)
        if hip<1:
            k=H(hip,s*g)
            if s in adjoining:
                from gable_joinery import shared
                shared(m,a,g,s,k,lambda t:H(t,s*g),runs)
                continue
            from gable_joinery import TRADES,finish
            if m.name in TRADES or (m.name.startswith('Shop') and m.name[4:6] in ('1_','2_')):
                backing=g-(.235 if hip else .349)
                finish(m,a,g,backing,s,k,z,z+height,hip,lambda u,y:H(u,s*abs(y)),[t for t in runs if t>=hip])
                continue
            wall=g-.145
            # Gable boards follow the roof pitch, with a finely spaced vent.
            for e in [-1,1]:
                u=[t for t in runs if t>=hip]
                edge=[p(e,t,g*s) for t in u]
                m.pipe('Glaze',[v+Z*.041 for v in edge],.085*S,8,Y)
                for c,d in each(edge):
                    m.beam(trim,c-Z*.09,d-Z*.09,.155,.235*S)
                    m.beam('Timber',c-Z*.204*S+Y*.035*s,d-Z*.204*S+Y*.035*s,.17,.062*S)
                for a0,a1 in each(u):
                    i0=p(e,a0,wall*s);i1=p(e,a1,wall*s)
                    pts=[i0,i1,V((i1.x,i1.y,k-.24)),V((i0.x,i0.y,k-.24))]
                    if e*s>0:pts.reverse()
                    m.face('Lime',m.ids(pts))
            m.box('Timber',(0,wall*s+(.03*s),k-.135),(2*a*(1-hip),.172,.18))
            m.box(trim,(0,wall*s+.057*s,(k+z+height)/2-.09),(.16,.18,z+height-k))
            for x in arc(-.19*a,.19*a,10):
                h=H(1-abs(x)/a,wall)-k-.27
                if h>.1:m.box('Timber',(x,s*(wall+.038),k+h/2),(.06,.087,h))
    m.part='Ridge'
    ridge=[]
    for i in arc(-1,1,16):
        ridge.append(V((0,g*i,z+height+S*(.105+.10*abs(i)**6))))
    for c,d in each(ridge):m.beam('Tile',c,d,.265*S,.218*S)
    m.pipe('Glaze',[i+Z*(.114*S) for i in ridge],.094*S,9)
    for s in [-1,1]:
        p0=ridge[0 if s<0 else -1]
        if s in adjoining:
            m.part='Ridge closure'
            m.rod('Tile',p0+V((0,-s*.09,.036)),p0+V((0,s*.04,.036)),.162,9,.143)
            continue
        tail=[p0+V((0,s*j,k))*S for j,k in [(-.34,.05),(-.079,.11),(.074,.20),(.113,.40),(.048,.56),(-.159,.62)]]
        if not temple:tail=[p0+(v-p0)*.72 for v in tail]
        m.pipe('Glaze',tail,[.14*S,.179*S,.16*S,.109*S,.079*S,.022*S],9,X)
        if temple:
            m.ring('Brass',tail[3]+Z*.016,.127,.025,14,X)
            for i in range(3):
                m.rod('Tile',tail[2]+Z*i*.09,tail[2]+V((0,s*(.24-i*.04),.133+i*.102)),.093,7,.02)
def porch(m,d,w,z,projection,key,plain=False):
    # Single-pitch secondary eave, with dropped feet and pegged braces.
    m.part='Gallery'
    ts=[0,.32,.62,1]
    def at(t,q):
        return V((d+projection*(1-t),q*w*.5,z+.36*t+.28*t*t+.125*q**6*(1-t)))
    panel=[[at(t,k) for k in arc(-1,1,10)] for t in ts]
    m.patch(key,panel,True,False)
    m.patch('Timber',[[p-Z*.05 for p in row] for row in panel],False,True)
    fascia(m,panel[0],True,'Oak',.84)
    n=round(w/(.214 if key=='Tile' else .71))
    for f in arc(-1,1,n):
        pts=[at(t,f) for t in ts]
        if key=='Tile':
            m.pipe('Tile',[p+Z*.014 for p in pts],.049,6,Y)
        else:
            m.pipe('Bamboo',[p+Z*.006 for p in pts],.022,6,Y)
            if f<.98:
                left=pts[0]
                right=at(0,f+2/n)
                m.patch(key,[[left,right],[left+V((.036,.018,-.22)),right+V((.036,-.018,-.22))]],False,True)
    if plain:return
    for y in (-w*.413,0,w*.413):
        m.beam('Timber',(d,y,z-.68),(d+projection*.85,y,z-.105),.095,.114)
        m.beam('Oak',(d-.14,y,z-.105),(d+projection,y,z-.105),.126,.112)
