"""Run the quay stair, angled crossing and street doors in both directions.
There is only one initial placement on each continuous walk. The remaining
placements are the independent ground-level probes and art stations.
"""
import sys
import camber_plan as c
import wake_runtime as p
from quarter_plan import real

def course(back=False,pictures=False,bridges=True,coast=True,only=False):
    def put(op,*args,tag='-'):
        print(' '.join([op,tag,*map(real,args)]))
    def walk(pt,name='-'):put('go',*pt,.231,.235,13.,-8.,tag=name)
    def photo(n,a,b,k=76.,t=1.716):
        if pictures:put('view',*a,*b,k,t,tag=n)
    def settle(a,name):
        put('place',*a,0.,-9.)
        put('wait',5.8 if pictures and name=='First' else 3.441 if pictures else .814)
    z=c.WHARF+c.TIER
    def route(h,out=False,title='-'):
        u=h.stair
        start=h.pt(c.STAIRX,u*(c.TOE-.737))
        high=h.pt(c.STAIRX,u*(c.LAND+.783),z)
        gates=[h.pt(.243,u*2.036,z),h.pt(.246,0.,z),h.pt(c.LINK,0.,z)]
        if not out:
            settle(start,'First')
            photo(h.kind+'Step',h.pt(c.STAIRX+.282,(c.TOE-1.856)*u,1.772),h.pt(c.STAIRX,c.LAND*u,4.332),78)
            walk(high,h.kind+'Up')
            for pt in gates:walk(pt)
        else:
            for pt in gates[::-1]:walk(pt,title if pt==gates[-1] else '-')
            walk(high)
            walk(start,h.kind+'Down')
            photo(h.kind+'Lane',h.pt(6.919,-2.17*u,2.095),h.pt(.68,.348,3.87),81.)
    if bridges:
        a,b=c.HOUSES[1:3]
        if back:a,b=b,a
        route(a)
        photo('FromPier',a.pt(c.LINK,-2.112*a.stair,z+1.732),b.pt(c.LINK,-1.166*b.stair,z+1.412),73.)
        walk(a.pt(c.LINK,2.514*a.stair,z))
        walk(b.pt(c.LINK,2.514*b.stair,z),'Crossing')
        route(b,True,'Arrive')
        h=c.HOUSES[4]
        route(h)
        walk(h.pt(c.LINK,1.661,z),'Lookout')
        route(h,True)
    if coast:
        for i,h in enumerate(c.HOUSES):
            # At grade, a narrow lane between the stair and the shops
            # opens from the side. Do not walk into a post before the door.
            y=h.stair
            if y:
                at=h.pt(5.391,3.967*y)
                settle(at,'Street')
                walk(h.pt(2.139,3.138*y))
                walk(h.pt(1.899,.072))
            else:settle(h.pt(3.071,0.),'Street')
            walk(h.pt(c.LINK,0.,c.WHARF),h.kind+'Gate')
            photo('Door'+h.kind,h.pt(-2.777,.076,c.WHARF+1.769),h.pt(1.222,-.074,1.569),88.)
            photo('Sign'+h.kind,h.pt(-9.6,4.48,1.97),h.pt(-.627,-.167,3.517),77.)
            walk(h.pt(1.927,.021,.086))
        for h in p.PEGS:
            entrance=h.pt(2.634,0.)
            settle(entrance,'Slip')
            walk(h.pt(-2.418,0.,.145),h.kind+'Landing')
            walk(entrance)
    if only:
        settle((18.978,-137.5,.0),'First')
        photo('Shore',(8.901,-163.42,2.48),(-3.319,-116.756,2.485),76.,3.)
        photo('Feast',(-8.586,-134.531,3.228),(59.399,-135.074,11.581),62.,3.)
        photo('Barge',(3.506,-141.598,-.233),(10.46,-150.177,-.439),67.,2.74)
        photo('Bird',(14.412,-139.366,1.331),(15.938,-143.303,1.168),54.)
        for i,h in enumerate(p.PEGS[:2]):
            photo('Crow'+str(i),h.pt(-4.853,-2.723,1.436),h.pt(-2.7,-1.798,1.19),59.)
        photo('Rooftops',(-10.411,-162.186,15.276),(13.187,-114.443,3.479),74.)
        photo('RiverTurn',(-22.241,-94.419,28.129),(8.806,-136.875,3.781),82.)
        settle((15.27,-109.52,.0),'Town')
        photo('Amber',(1.12,-121.776,.189),(10.399,-103.813,3.134),72.,2.9)
        photo('Planks',(16.661,-103.238,9.719),(2.246,-113.945,1.217),81.)
        photo('Street',(21.24,-97.477,2.68),(11.416,-112.531,3.449),76.)
        photo('Faces',(-.691,-105.571,1.018),(9.178,-107.516,4.69),78.)
        photo('CastOff',(-.467,-100.161,1.476),(-7.396,-134.255,3.286),79.)
        settle((-15.915,-140.864,.0),'Far')
        photo('Arc',(1.366,-130.547,3.794),(-14.132,-142.927,4.211),77.)
        photo('Mist',(-18.754,-125.628,1.273),(12.989,-137.942,4.83),83.)
        photo('Piers',(-2.652,-153.088,1.522),(-8.618,-161.167,2.916),82.)
        photo('Over',(-39.429,-169.287,41.841),(36.321,-125.072,2.237),66.)
if __name__=='__main__':
    view='--survey' in sys.argv
    course('--back' in sys.argv,'--views' in sys.argv or view,not view and '--gates' not in sys.argv,
           not view and '--stairs' not in sys.argv,view)
