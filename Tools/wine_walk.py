"""Walking QA for both staircases, the pair of courtyard bridges and all five halls."""
from wine_lane import *
from quarter_plan import real

def path(views=False,reverse=False,short=False,ridge=False):
    trace=[]
    def mark(op,*args,k='-'):
        trace.append(' '.join([op,k,*(real(v) for v in args)]))
    def move(x,t,h=HIGH,name='-',fast=False,angle=-8):
        mark('run' if fast else 'go',*site(x,t,h),.345,.25,14.,angle,k=name)
    def picture(k,x,t,h,u,v,d,w=72.,span=1.8):
        if views:mark('view',*site(x,t,h),*site(u,v,d),w,span,k=k)
    def watch(k,yaw=0,pitch=-10.):
        if views:mark('look',1.28,yaw,pitch,k=k)
    s=1 if reverse else -1
    if not short:
        mark('place',16.38,-86.71,0.,-90.,-7.5)
        mark('wait',.72)
        move(16.38,42.63,0.)
        move(22.13,38.61,0.)
        move(22.16,29.6,0.)
        move(21.42,13.77,0.)
        move(22.46,0.,0.)
        picture('Wharf',12.4,-.13,2.23,47.,0.,5.1,71.)
        watch('Ascend',0,3.7)
        line=s*22.27 if reverse else 0.
        if line:move(23.73,line,0.)
        for i,(a,b,d,h) in enumerate(TIERS):
            move(a-.74,line,PLINTH*i)
            move(b+1.12,line,PLINTH*(i+1),'Climb'+str(i))
        if line:move(57.88,0.)
        picture('Tower',40.,0.,8.77,85.,0.,18.,71.)
        move(66.62,0.)
        watch('Eaves',0,9.7)
        move(74.14,0.)
    else:
        mark('place',*site(74.14,0.,HIGH),0.,-10)
    # The stage is accessible in both directions.
    move(89.12,0.)
    picture('Tables',73.86,0.,HIGH+2.45,98.61,0.,HIGH+2.99,73.)
    move(100.25,0.,HIGH+.54)
    picture('Hosts',101.95,-2.85,HIGH+2.451,84.,2.,HIGH+2.34,83.)
    move(97.17,0.)
    def stair(a,n,up):
        begin,end=STAIRS[a]
        xs=begin+1.97*a
        xe=end-1.76*a
        if not up:xs,xe=xe,xs
        # The outer edge of the deck has a short landing with two exits.
        move(xs,a*7.02,level(n))
        move(xs,a*STAIR,level(n))
        k=n+(1 if up else -1)
        move(xe,a*STAIR,level(k),('Rise' if up else 'Drop')+str(n))
        move(xe,a*7.03,level(k))
    def crossing(a,n,u=74.14):
        # The landward and riverward annex are linked at the middle balcony.
        z=level(n)
        move(u,7.03*a,z)
        move(u,a*19.54,z)
        picture('Side'+str(n)+str(a+1),u,a*20.1,z+1.72,91.,a*20.31,z+1.65)
        if n==1:
            v=104.18 if u<90 else 74.14
            move(v,a*19.54,z,'Bridge'+str(a+1))
            move(v,a*7.03,z)
        else:move(u,a*7.03,z)
    o=74.14 if s<0 else 104.18
    if reverse:move(97.16,s*7.02)
    else:move(o,0.)
    stair(s,0,True)
    crossing(s,1,o)
    stair(s,1,True)
    if ridge:
        # No second placement. Enter from the quay and reach the ridge,
        # inspect the river and return on the same stairs.
        u=104.18 if s<0 else 74.14
        h=level(2)
        move(u,7.03*s,h)
        move(u,12.64*s,h)
        move(u,16.21*s,h+.817,'Tile')
        # Canted hip at the river wing ends 4.43 m from its centre.
        # Aim up the broad pitch before reaching the curved coping.
        if s>0:
            u=72.82
            move(u,16.21*s,h+.817)
        move(u,20.191*s,h+3.007,'Cap')
        x=110.31 if s<0 else 66.02
        move(x,20.211*s,h+3.008,'Ridge',True)
        watch('Light',-172.,-12.)
        move(u,20.211*s,h+3.009)
        move(u,15.59*s,h+.61)
        if s>0:u=74.14
        move(u,12.637*s,h,'StepIn')
        move(u,7.03*s,h)
        stair(s,2,False)
        stair(s,1,False)
        # The landward landing opens into a side aisle behind the stage.
        # Take the clear aisle round its 54 cm platform to the front steps.
        if reverse:
            move(97.114,s*7.03)
            move(97.114,0.)
        else:move(o,0.)
        move(60,0.)
        for i in [2,1,0]:
            a,b,d,h=TIERS[i]
            move(b+.81,0.,PLINTH*(i+1))
            move(a-.82,0.,PLINTH*i,'Lower'+str(i))
        return trace
    crossing(s,2,o)
    stair(s,2,True)
    move(74.15,7.03*s,level(3))
    move(74.15,0.,level(3),'Crown')
    watch('Look',180.,-15.)
    picture('Opera',75.84,-1.78,level(3)+1.99,96.41,-.69,HIGH+1.09,77.)
    picture('Court',88.68,1.94,level(3)+2.87,86.,-.16,HIGH+1.1,84.)
    move(74.15,-7.05*s,level(3))
    stair(-s,3,False)
    crossing(-s,2,104.18 if s<0 else 74.14)
    stair(-s,2,False)
    crossing(-s,1)
    stair(-s,1,False)
    move(109.16,-7.03*s)
    move(117.54,-7.03*s)
    picture('Grove',116.53,-7.12,HIGH+2.03,108.,.11,HIGH+2.)
    move(117.54,7.06*s)
    move(104.11,7.05*s)
    move(74.12,7.05*s)
    move(74.12,0.)
    move(58.3,0.)
    line=s*22.27 if not reverse else 0.
    if line:move(58.3,line)
    for i in [2,1,0]:
        a,b,d,h=TIERS[i]
        move(b+.81,line,PLINTH*(i+1))
        move(a-.82,line,PLINTH*i,'Lower'+str(i))
    if line:move(23.2,0.,0.)
    picture('Across',-20.17,-5.61,12.49,44.,-1.2,10.3,62.,2.4)
    return trace
if __name__=='__main__':
    for line in path('--views' in sys.argv,'--reverse' in sys.argv,'--short' in sys.argv,'--tiles' in sys.argv):print(line)
