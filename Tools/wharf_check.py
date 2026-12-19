"""Test shared paths against real GLB dimensions. All distances are in metres."""
import json, numpy as np
from math import hypot, sin, exp
from traffic_check import geometry
from town import ROOT, slipways, WHARVES, SLIP_Z, SLIP_R
from canal import vessel, lamps, float_light, where, clearance_margin, basis
def course(x,y,time):
    t=max(time-1.73,0.)
    u=min(1,t/.82)
    push=u*u*(3-2*u)
    v=min(1.,max(0.,(t-.52)/.587))
    water=v*v*(3.-2.*v)
    d=max(t-.81,0.)
    R=.46+.57*push+2.52*(1-exp(-.155*d))+.0611*sin(.94*d)*water
    return x-np.sign(x)*R, y+(1-exp(-.095*d))*2.59+water*.11*sin(.391*d)
def run():
    lamps_list=lamps(104)
    local=[]
    # Compute swept bounds for 8 moving boats traversing 2 lanes and the 6 moorings.
    # Full hull overhang is included, even above the waterline.
    bounds=[]
    for j in range(14):
        b=vessel(j,0.)
        g=geometry(b['hull'])
        allp=[]
        for pitch in (-.49,.49):
            for roll in (-1.3,1.3):
                allp.append((g*b['s'])@np.array(basis(b['yaw'],pitch,roll)))
        v=np.vstack(allp)
        x=b['x']-.09*sin(j)
        y=b['y']
        ymin,ymax=(-141.,141.) if j<8 else (np.min(v[:,1])+y-.01,np.max(v[:,1])+y+.01)
        bounds.append([x+np.min(v[:,0])-.1,x+np.max(v[:,0])+.1,ymin,ymax])
    def minmargin(xx,yy,r,rows):
        margins=[]
        for a,b,c,d in rows:
            ux=np.maximum(0.,np.maximum(a-xx,xx-b))
            vy=np.maximum(0.,np.maximum(c-yy,yy-d))
            margins.append(np.hypot(ux,vy)-r)
        return round(float(np.min(margins)),4)
    banks=[]
    for s in (-1,1):
        for y,length,c in WHARVES:
            a,b=sorted([s*8.997,s*13.0])
            if c is not None:
                banks.extend([(a,b,y-length*.5,c-SLIP_R),(a,b,c+SLIP_R,y+length*.5)])
                banks.append((*sorted([s*8.574,s*13.]),c-SLIP_R,c+SLIP_R))
            else:banks.append((a,b,y-length*.5,y+length*.5))
    rr=float(np.max(np.linalg.norm(geometry('RiverLamp')[:,:2],axis=1)))
    result={'swept_hulls':len(bounds),'ambient':len(lamps_list),'ambient_all_margin':round(min(clearance_margin(x,y) for x,y,_ in lamps_list),4),'lamp_r':rr}
    for x,y,z,name in slipways():
        t=np.arange(2.425,161,.025)
        xx,yy=np.array([course(x,y,a) for a in t]).T
        close_lamps=[(a-.158,a+.158,b-.395,b+.395) for a,b,_ in lamps_list]
        local.append(dict(station=name,seconds_sampled=round(t[-1],2),samples=len(t),
                          hulls=minmargin(xx,yy,rr*.8,bounds),wharves=minmargin(xx,yy,rr*.8,banks),
                          lamps=minmargin(xx,yy,rr*1.8,close_lamps)))
    result['launches']=local
    ambient=[]
    separation=np.inf
    a=np.array(lamps_list)
    for i,(x,y,phase) in enumerate(lamps_list):
        if i:
            sep=np.max(np.abs(a[:i,:2]-[x,y])-[.316,.79],axis=1)-2*rr
            separation=min(separation,min(sep))
        for dx in (-.158,.158):
            for dy in (-.395,.395):
                ambient.append((x+dx,y+dy))
    xx,yy=np.array(ambient).T
    result['ambient_hulls']=minmargin(xx,yy,rr,bounds)
    result['ambient_wharves']=minmargin(xx,yy,rr,banks)
    result['ambient_pairs']=round(float(separation),4)
    result['pass']=min(result['ambient_wharves'],result['ambient_hulls'],result['ambient_pairs'],
        min(min(q['hulls'],q['wharves'],q['lamps']) for q in local))>0
    return result
if __name__=='__main__':
    result=run()
    out=json.dumps(result,indent=2)
    (ROOT/'QA/river_margin.json').write_text(out)
    print(out)
    if not result['pass']:raise SystemExit(1)
