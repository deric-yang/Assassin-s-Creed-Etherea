"""Playbill of the Peony Shed, 30 samples per second.

Positive X points out of the proscenium. Gains and timetables here describe
the original game performance. Every prop is sampled on the performer's clock.
"""
from revel_motion import *
from audience import PLAYERS

def xf(point,axis=X,up=Z):
    axis=unit(axis)
    up=unit(up-axis*float(up@axis))
    return [*(point*100),*axis,*up]
def rot(point,a):
    return xf(point,a[:,0],a[:,2])

class Act(Performer):
    def __init__(self,i,key,n,items):
        super().__init__(PLAYERS[i])
        self.folk='B'+str(i)
        self.key=key
        self.items=items
        self.count=n
        self.frames=[]
        self.meta={}
    def time(self):
        for j in range(self.count+1):yield j,j/30.,j/self.count
    def take(self,t,*props):
        assert len(props)==len(self.items)
        self.frames.append([f for group in props for f in group])
        self.mark(t)
    def check(self):
        samples=np.array(self.frames)
        assert np.isfinite(samples).all()
        diff=np.max(abs(samples[0]-samples[-1]))
        print(self.folk,self.key,metrics(self),'wrap',round(diff,5),'bone',round(max(min(norm(np.array(v[0])-v[-1]),norm(np.array(v[0])+v[-1])) for v in self.moves.values()),4))
        assert diff<.001
        return dict(body=self.name,clip=self.key,items=self.items,frames=np.round(samples,6).tolist(),**self.meta)
def plant(p,t,dx=.051,spread=.187):
    for side in SIDES:
        s=sign(side)
        settle(p,t,side,None,front=.014+s*dx,spread=spread)
DRUM_CENTRE=.824
DRUM_TOP=1.172
def drummer():
    # Progressive eighth-note roll across two alternating sticks. The drum
    # body is centred 82.4 cm ahead. Full contact = bottom of beater on hide.
    n=120
    p=Act(141,'Barrel',n,['RedBeater','RedBeater'])
    strokes=[0,15,30,39,45,60,68,75,82,90,95,100,105,110,115,118]
    p.meta['beats']=strokes
    p.meta['barrel']=DRUM_CENTRE*100.
    contacts=[]
    for j,t,u in p.time():
        a=u*TAU
        prep=.023*sin(a*4-.244)+.012*cos(7.*a)
        p.plan([.021+prep,.018*sin(a*2.),p.hip-.062+.012*cos(a*4.)],
               lean=11.41+4.17*cos(a*4.),turn=8.17*sin(a*2.),roll=4.71*sin(3*a),
               nod=3.48+5.19*cos(a*4.-.73),gaze=6.2*cos(2*a))
        plant(p,t)
        props=[]
        for i,side in enumerate(SIDES):
            s=sign(side)
            pos=j%n
            own=strokes[i::2]
            last=max(x for x in (own+[v-n for v in own]) if x<=pos)
            nxt=min(x for x in (own+[v+n for v in own]) if x>pos)
            q=(pos-last)/(nxt-last)
            blow=np.clip((nxt-last)*.0397,.18,1.)
            rise=(sin(math.pi*(q+.092*sin(TAU*q))))**.78*blow
            target_x=.263+.032*cos(a*4.)-.125*rise
            palm=V3(target_x,s*(.203+.079*rise+.015*sin(4*a)),1.158+.287*rise)
            incline=.134+1.18*rise
            advance=unit(V3(1.,-.233*s+.019*sin(a),0.))
            direction=cos(incline)*advance+sin(incline)*Z
            # The resting hand height is measured from the head radius.
            palm[2]=DRUM_TOP+.041-.431*sin(.134)+.287*rise
            real=p.arm(t,side,palm,unit(direction+.219*X+.315*Z),Y*s+Z*.317,-.63)
            tip=real+direction*.431
            if j in own:contacts.append([j,round(100*(tip[2]-DRUM_TOP-.042),4),round(norm((tip-DRUM_CENTRE*X)[:2]),4)])
            props.append(xf(real,direction,Y))
        p.take(t,*props)
    p.meta['contacts']=contacts
    print('drum',max(abs(q[1]) for q in contacts),max(q[2] for q in contacts))
    return p

def V3(*args):return np.array(args,dtype=float)

def juggling():
    # Three objects, alternate ten frames between throws, twenty-three in the air
    # and seven in a palm. The hands follow a shallow scoop through the dwell.
    p=Act(140,'Cascade',60,['PaintedBall']*3)
    p.meta['throws']=list(range(0,60,10))
    r=.068
    p.meta['radius']=r*100.
    origin=V3(.294,.154,1.177)
    catch=V3(.299,.342,1.192)
    flight=23
    dwell=7
    def cup(k,s):
        u=k/dwell
        return (lerp(catch,origin,ease(u,0.,1.))+V3(.044*sin(TAU*u),.015*sin(TAU*u),-.137*sin(math.pi*u)))*V3(1,s,1)
    # Sample the *real* contact with each palm once. The flight starts
    # exactly where the previous scoop ended.
    def toss(k,s):
        u=k/flight
        start=origin*V3(1,s,1)
        end=catch*V3(1,-s,1)
        return lerp(start,end,u)+Z*(4.905*(flight/30.)**2*u*(1.-u))
    contacts=[]
    for j,t,u in p.time():
        a=u*TAU
        p.plan([.024*cos(3*a),.034*sin(3*a-.625),p.hip-.063+.014*cos(6*a)],
            lean=6.342+2.57*cos(6.*a),turn=7.1*sin(3.*a+.1),roll=-3.84*cos(3.*a),
            gaze=13.17*cos(3.*a-.563),nod=-21.57-5.475*sin(6.*a))
        plant(p,t,.018)
        grips={}
        for side in SIDES:
            s=sign(side)
            k=(j-(0 if side=='r' else 10))%20
            if 0<k<13:
                f=k/13.
                centre=lerp(origin,catch,ease(f,0.,1.))*V3(1,s,1)+V3(-.073*sin(f*math.pi),s*.037*sin(f*math.pi),.136*sin(f*math.pi))
            else:centre=cup((k+7)%20 if k!=0 else 7,s)
            palm=centre-Z*(r+.018)
            real=p.arm(t,side,palm,unit(X-Y*s*.262+Z*.136),-Z,-.43)
            grips[s]=real+Z*(r+.018)
            if k in (0,13):contacts.append([j,s,k,round(norm(real-palm)*100.,5)])
        props=[]
        for index in range(3):
            k=(j-index*10)%60
            s=1 if k<30 else -1
            k=k%30
            pos=toss(k,s) if k<flight else grips[-s]
            spin=lx(degrees(a)*(3+index))@lz(degrees(a)*2)
            props.append(rot(pos,spin))
        p.take(t,*props)
    p.meta['contacts']=contacts
    print('cascade error cm',max(v[-1] for v in contacts))
    return p

def dance():
    # The silk ribbons follow the gold tips on a second, free trail. A slow
    # change of weight between the feet and two opposing arm circles.
    p=Act(143,'Streamers',240,['SilkBaton']*2)
    for j,t,u in p.time():
        a=TAU*u
        sway=sin(2.*a+.41)
        p.plan([.042*cos(2*a),.126*sway,p.hip-.109+.046*cos(a*4.)],
               twist=16.1*sin(2.*a),turn=27.1*sin(a*2.+.446),roll=-8.15*sway,
               lean=3.711+8.33*cos(4.*a),nod=-7.-12.*sin(4.*a+.86),gaze=18.*cos(3.*a))
        props=[]
        for i,side in enumerate(SIDES):
            s=sign(side)
            phase=4*a+.332*sin(2*a)+s*.927+.375*sin(6*a)
            step=(.5+.5*cos(2*a+s*.445))**2
            settle(p,t,side,None,spread=.243,front=.082*s,high=.041*step)
            v=unit(V3(.385+.662*cos(phase)*sin(2*a+.381),s*(.413+.701*cos(phase)),.86*sin(phase)-.088))
            palm=p.p('upperarm_'+side)+(norm(p.local['lowerarm_'+side])+norm(p.local['hand_'+side])+.036)*v
            baton=unit(v+V3(.557*cos(phase+.716),s*.25,.387*sin(phase+.27)))
            res=p.arm(t,side,palm,v,unit(Y*s+Z*.36-X*.624),-.23)
            props.append(xf(res,baton,unit(Y*s+Z*.3)))
        p.take(t,*props)
    return p

def save_all(keys,save):
    path=ROOT/'Content/River/Data/Revels.json'
    table=json.loads(path.read_text()) if path.exists() else {}
    for fn in keys:
        p=fn()
        record=p.check()
        if save:
            p.save(p.key,'festival_motion')
            table[p.folk]=record
    if save:
        path.write_text(json.dumps(table,separators=(',',':')))
        moves('performance',{r['body']:r['clip']+'01' for r in table.values()})

def highwalk():
    # One length in twenty seconds, then repeat facing back along the line.
    p=Act(139,'Balance',600,['BalanceStaff'])
    p.meta['travel']=[]
    step=.525
    for j,t,u in p.time():
        a=TAU*u
        if j<=242:
            q=np.clip((j-18)/14.,0.,16.)
        elif j<338:
            q=16.
        else:
            q=16.+np.clip((j-338)/14.,0.,16.)
        k=math.floor(q)
        f=q-k
        going=span(j,18,32,228,242)+span(j,338,352,548,562)
        dx=step*(k+f-.086*sin(f*TAU)-16)
        pul=.307+.077*cos(4*a)+.016*sin(17*a)
        # A jump at centre and a smaller half-turn at the far post. Horizontal
        # support on the cord stays fixed until the ankles unload.
        upA=ease(j,266,270)*(1-ease(j,297,301))
        upB=ease(j,570,573)*(1-ease(j,591,594))
        arcA=26/30.
        arcB=18/30.
        airborne4=max(0.,4.905*(j/30.-9.)*(arcA-(j/30.-9.)))
        airborneB=max(0.,4.905*(j/30.-19.1)*(arcB-(j/30.-19.1)))
        lift=airborne4+airborneB
        spin=360.*ease(j,270,296)+180.*ease(j,573,591)
        tuck=span(j,269,279,287,296)+.357*span(j,573,580,584,591)
        bend=.16*(span(j,251,263,266,270)+span(j,296,301,304,315))
        bend+=.087*(span(j,562,568,570,573)+span(j,591,594,595,600))
        can=math.sin(a*16)
        toe=(1.-upA)*(1.-upB)
        sag=(1.-(dx/9.37)**2)*(.089+(.149+.025*cos(TAU*q))*toe+.32*bend)
        p.meta['travel'].append([round(dx*100,5),round(spin,6),round(sag*100.,6)])
        sway=sin(5*a+.731)+.41*sin(11*a)
        base=V3(.033*sin(4*a),.024*sway+.018*going*cos(math.pi*q),
                p.hip-.107+.041*going*sin(math.pi*f)-bend+lift+.038*(upA+upB))
        p.plan(base,twist=3.2*sway+5.4*going*cos(math.pi*q),bank=2.63*sway,
               lean=6.61+4.15*sin(3.*a)+10.83*tuck+18*bend,turn=-8.*sway+7.*sin(a*6.),
               nod=11.*sin(a*4.)+4.6+13.*going-29.3*span(j,302,311,336,359),
               gaze=15.21*sin(3*a)-22.64*span(j,250,262,271,279))
        for side in SIDES:
            s=sign(side)
            # At every whole step the leading foot becomes the fixed support.
            fixed=(side=='l')==(k%2==0)
            rel=(k+.5 if fixed else k-.5+2.*ease(f,0.,1.))-16.
            ankle=V3(rel*step-dx,.016*s,p.ankle(side)+(.0 if fixed else .112*sin(math.pi*f)**2))
            ankle[0]=lerp(ankle[0],-.138*s,tuck)
            ankle[1]+=s*.191*tuck
            ankle[2]+=lift+tuck*(.296+.134*s)-.004
            angle=lz(s*4.1)@ly(23.5*tuck+(0 if fixed else 12.1*sin(f*TAU)))
            p.leg(t,side,ankle,X+Y*s*(.085+.336*tuck),angle)
        # Use +Y on this object for the long axis and +Z for its upright.
        pole=lx(6.61*sin(4*a+.233)+3.8*going*sin(q*math.pi)+2.71*sin(7*a))@lz(6.391*sin(3.*a+.211))
        centre=base+V3(.262+.032*sin(a*7.),-.021*sway,.278+.034*cos(4.*a)+.126*tuck)
        for side in SIDES:
            s=sign(side)
            target=centre+pole[:,1]*(.283*s)
            p.arm(t,side,target,unit(pole[:,0]*.81-Z*.487),Z,-.538)
        p.take(t,rot(centre,pole))
    return p

def fire():
    # A stylised flare is driven by the actor's moving face and an animation
    # marker. The renderer creates the light, colour and particles.
    p=Act(138,'Blossom',240,['Breath'])
    p.meta['flash']=[160,201]
    for j,t,u in p.time():
        a=u*TAU
        low=span(j,91,122,138,156)
        open=span(j,132,162,194,225)
        look=span(j,145,160,201,225)
        arc=span(j,151,175,192,215)
        turn=-16.*sin(1.*a)+17.*cos(2.*a)+13.*sin(a*3.)
        nod=3.1+5.114*cos(2.*a)+15.*low-18.5*look
        pos=V3(-.033+.044*sin(2*a)+.125*low-.035*open,.049*cos(2.*a),p.hip-.147-.164*low+.064*open+.018*sin(3.*a))
        p.plan(pos,twist=7.*cos(2*a),lean=11.*sin(2*a)+4.2+20.*low-22.*open,
               turn=turn*(1.-open)+(-17.+29.*arc)*open,roll=7.*sin(2.*a)+3.6*open,
               nod=nod,gaze=3.7*cos(3*a)-8.741*sin(2*a))
        for side in SIDES:
            s=sign(side)
            settle(p,t,side,None,front=.133*s+.021,spread=.237,yaw=14.)
            shoulder=p.p('upperarm_'+side)
            lead=ease(s*math.sin(2*a),-.73,.73)
            pulse=.07*cos(a*3.+s*.8)
            # From a festival bow to a broad fan, then back to rest.
            near=unit(V3(.364+.241*lead,
                    s*(.137+.543*lead),-.515+.946*lead+pulse))
            spread=unit(V3(.128+.06*s,.976*s,.106+.407*s-.411*sin(a*4.)))
            aim=unit(lerp(near,spread,open))
            target=shoulder+aim*(.342+.063*lead+.114*open)
            p.arm(t,side,target,aim,unit(Y*s*.276-X*.633+Z*.61),-.361)
        mouth=p.p('Head')+p.R('Head')@V3(.123,-.02,.063)
        pitch=math.radians(51.33+8.471*cos(4.*a))
        heading=math.radians(-23.+47.*span(j,156,199,212,232))
        aim=V3(cos(pitch)*cos(heading),cos(pitch)*sin(heading),sin(pitch))
        p.take(t,xf(mouth,aim,Z))
    return p

def main():
    names={'wire':highwalk,'flame':fire,'juggle':juggling,'drum':drummer,'silk':dance}
    keys=[v for k,v in names.items() if k in sys.argv]
    save_all(keys or names.values(),'--save' in sys.argv)
if __name__=='__main__':main()
