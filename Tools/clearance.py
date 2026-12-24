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
def find(p, ledgers=('Riverfolk.json', 'Littoral.json')):
    folk=[]
    for file in ledgers:
        folk.extend(json.loads((ROOT/'Content/River/Data'/file).read_text(encoding='utf8'))['residents'])
    avoid=obstacles(p)
    # A world-space circle containing each oriented box, plus the standing radius.
    bounds=[(b['p'][0],b['p'][1],.5*hypot(*b['size'][:2])+.273) for b in avoid]
    hits={}
    for r in folk:
        if r['rhythm']=='crew':continue
        path=r['places']
        for a,b in zip(path,path[1:]+path[:1]):
            n=max(1,ceil(hypot(b[0]-a[0],b[1]-a[1])/.08))
            x0,x1=sorted((a[0],b[0]))
            y0,y1=sorted((a[1],b[1]))
            candidates=[(j,avoid[j]) for j,(u,v,d) in enumerate(bounds)
                        if x0-d<=u<=x1+d and y0-d<=v<=y1+d]
            for i in range(n):
                x=a[0]+(b[0]-a[0])*i/n;y=a[1]+(b[1]-a[1])*i/n
                z=paper_walk.grade(r['grade'],x,y) if 'grade' in r else resident_z(x,y)
                for ix,B in candidates:
                    gap=reaches(x,y,z,B)
                    if gap>=.272:continue
                    key=(r['id'],ix)
                    obs=dict(npc=r['id'],obstacle=B['name'],object_pos=list(B['p']),path_pos=[x,y,z],centre_to_edge_m=round(gap,3))
                    if key not in hits or hits[key]['centre_to_edge_m']>gap:hits[key]=obs
    return list(hits.values())
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--littoral', action='store_true',help='Second ledger only')
    args=parser.parse_args()
    plan=Scheme(Layout())
    hits=find(plan,('Littoral.json',)) if args.littoral else find(plan)
    file='clearance_littoral.json' if args.littoral else 'clearance.json'
    for h in hits:print(h)
    (ROOT/'QA'/file).write_text(json.dumps(hits,indent=1))
    print('Land obstacles',len(obstacles(plan)),'contacts',len(hits))
    if hits:raise SystemExit(1)
