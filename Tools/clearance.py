"""Static standing-clearance audit. Walk paths sampled every 8 cm. Moving traffic has separate tests."""
from placement import *
def reaches(x,y,Z,B):
    w,h,v=B['size'];ox,oy,oz=B['p']
    if abs(ox-x)+abs(oy-y)>w+h+2:return 10
    if oz+v*.5-Z<=.24 or oz-v*.5>Z+1.79:return 10
    c,s=axes(B['yaw'])
    dx=abs((x-ox)*c+(y-oy)*s)-w*.5
    dy=abs((y-oy)*c-(x-ox)*s)-h*.5
    return hypot(max(0,dx),max(0,dy))+min(0,max(dx,dy))
def obstacles(p):
    return list(p.solids)+[q for q in p.town.boxes if q['block'] and
        (q['name'].endswith('_Hull') or q['name'].startswith(('Loft_','Tiler_','Lamp_Pole','Hawker_','Harvest_', 'TeaRoom_', 'HouseDoor_', 'Garden_', 'Paper_', 'Lantern_')))]
def find(p):
    folk=json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text())['residents']
    avoid=obstacles(p)
    hits={}
    for r in folk:
        if r['rhythm']=='crew':continue
        path=r['places']
        for a,b in zip(path,path[1:]+path[:1]):
            n=max(1,ceil(hypot(b[0]-a[0],b[1]-a[1])/.08))
            for i in range(n):
                x=a[0]+(b[0]-a[0])*i/n;y=a[1]+(b[1]-a[1])*i/n
                z=paper_walk.grade(r['grade'],x,y) if 'grade' in r else resident_z(x,y)
                for ix,B in enumerate(avoid):
                    gap=reaches(x,y,z,B)
                    if gap>=.272:continue
                    key=(r['id'],ix)
                    obs=dict(npc=r['id'],obstacle=B['name'],object_pos=list(B['p']),path_pos=[x,y,z],centre_to_edge_m=round(gap,3))
                    if key not in hits or hits[key]['centre_to_edge_m']>gap:hits[key]=obs
    return list(hits.values())
if __name__=='__main__':
    plan=Scheme(Layout())
    hits=find(plan)
    for h in hits:print(h)
    (ROOT/'QA/clearance.json').write_text(json.dumps(hits,indent=1))
    print('Land obstacles',len(obstacles(plan)),'contacts',len(hits))
    if hits:raise SystemExit(1)
