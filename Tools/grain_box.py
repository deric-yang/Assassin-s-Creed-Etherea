"""Check composing actions at 16:9. Coordinates are in UE axes, in metres."""
from grain_lens import *
def project(i,t,points):
    eye,aim,fov=evaluate(i,t)
    axis=aim-eye
    axis/=np.linalg.norm(axis)
    right=np.cross((0.,0.,1.),axis)
    right/=np.linalg.norm(right)
    up=np.cross(axis,right)
    rays=np.array(points)-eye
    depth=rays@axis
    assert (depth>0.).all()
    f=np.tan(fov*np.pi/360.)
    return np.stack((.5+.5*(rays@right)/(depth*f),.5-(8/9)*(rays@up)/(depth*f)),axis=1)
def bearing(t):
    b=clock.vessel(t)
    def ship(pt):return canal.where(b,pt)
    def spar(pt):return ship(on_axis(pt,radians(ANGLE)*clock.spar(t)))
    low=TOP-sum(row[2] for row in spans(clock.sail(t)))
    corners=[spar((FACE,y,z)) for y in (-1.352,1.352) for z in (low,TOP)]
    return {'cloth':corners,'finial':[spar((0.,0.,6.86))],
        'prow':[ship((5.67,0.,.21))],'poleman':[ship((3.704,-.636,2.43))],
        'pilot':[ship((-4.97,0.,2.32))],'tender':[ship((1.28,.814,2.423))],
        'pole':[DOCK],'north':[(6.79,-3.78,5.414)],'south':[(1.934,3.743,5.959)]}
def main():
    result={}
    for i,pick in enumerate(['cloth finial prow','north','pilot','cloth','tender','poleman','pole','cloth prow','poleman','prow','poleman','poleman','south','cloth','cloth finial','cloth','cloth finial']):
        row={}
        a,b=bounds(i)
        for who in pick.split():
            p=np.concatenate([project(i,t,bearing(t)[who]) for t in np.linspace(a,b,121)],axis=0)
            row[who]=np.round(np.stack([p.min(axis=0),p.max(axis=0)]),4).tolist()
        if i==10:
            gaps=[]
            for t in np.linspace(a,b,336):
                boat=clock.vessel(t)
                hands=np.array(pike(boat))
                centre=hands[0]+(hands[1]-hands[0])*.179
                points=[(4.795,.817,1.974),centre,(2.316,-1.203,2.212)]
                s=project(i,t,[canal.where(boat,k) for k in points])
                gaps.append(min(abs(s[0,0]-s[1,0]),abs(s[1,0]-s[2,0])))
            assert min(gaps)>.18
            row['lantern_to_grip_min_x']=round(float(min(gaps)),6)
        if i in (0,3,7,13,14,15,16):
            assert np.min(row['cloth'])>.025 and np.max(row['cloth'])<.975
        result[PLATES[i][1]]=row
        print(i,row)
    (ROOT/'QA/SwiftFrame.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
