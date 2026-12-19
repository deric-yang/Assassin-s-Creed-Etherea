"""Independent in-engine clearance checks against saved game collision.
Not a substitute for a running CharacterMovement traversal or player feedback.
"""
import json, math
from pathlib import Path
import unreal as u
ROOT=Path(__file__).resolve().parents[1]
MAP='/Game/River/Maps/L_Bian'
world=u.EditorLoadingAndSavingUtils.load_map(MAP)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
K=u.SystemLibrary
def vec(p):return u.Vector(*p)
def sweep(a,b,r=33,h=90):
    trace=K.capsule_trace_single(world,vec(a),vec(b),r,h,u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[],u.DrawDebugTrace.NONE,True)
    if not trace:return None
    point=trace.to_tuple()
    if not point[0]:return None
    return [float(point[4].z),point[9].get_actor_label() if hasattr(point[9],'get_actor_label') else 'hit']
def walk(route):
    n=0; worst=0; count=0; distance=0;rise=0; samples=[]
    for j,(p,q) in enumerate(zip(route,route[1:])):
        d=math.hypot(q[0]-p[0],q[1]-p[1])*100
        length=math.ceil(d/10)
        for i in range(length+int(j==len(route)-2)):
            x=100*(p[0]+(q[0]-p[0])*i/length);y=100*(p[1]+(q[1]-p[1])*i/length)
            if n==0:z=92.15
            hit=sweep((x,y,z+39),(x,y,z-54))
            if not hit or hit[0]>z+38.99 or hit[0]<z-51.5:
                return dict(passable=False,step=n,targetIndex=j+1,position=[x,y,z],hit=hit,metres=distance)
            worst=max(worst,abs(hit[0]+2.15-z))
            rise=max(rise,hit[0]-90)
            z=hit[0]+2.15
            if n%35==0:samples.append([round(x,2),round(y,2),round(z,2)])
            n+=1
            distance+=d/length/100
    return dict(passable=True,steps=n,highest_cm=rise,maxStep_cm=worst,metres=distance,samples=samples)
main=[(-31,-1.5),(-18,0),(-1,0),(17.4,0)]
routes={
 'loop':main+[(33,-2.85),(47,-2.85),(55,0),(95.5,0),(95.5,-18.15),(67,-18.15),(67,-36),(45.98,-36),(19.9,-36),(16.7,-36),(16.7,-62),(0,-62),(-16.25,-62),(-16.25,0),(-31,-1.5)],
 'rampart':main+[(33,2.95),(47,2.95),(47.65,36.6),(51.35,36.6),(51.35,13.3),(57.45,13.3),(57.45,0),(49,0)],
 'approach':main+[(18.7,-6.7),(19.04,-6.7)],
 'wicket':main+[(33,2.95),(47,2.95),(53,0),(66,0),(66,-46.5),(63.65,-46.5),(63.65,-22),(57,-22),(57,0)]
}
report={'scope':'vertical capsule floor sweeps at 10cm spacing, no dynamic agents','actors':len(A.get_all_level_actors()),'paths':{}}
for name,s in routes.items():
    result=walk(s)
    report['paths'][name]=result
    u.log('BIAN sweep '+name+' '+str({k:v for k,v in result.items() if k!='samples'}))
(ROOT/'QA/survey.json').write_text(json.dumps(report,indent=1))
