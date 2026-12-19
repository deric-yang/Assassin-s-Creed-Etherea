"""Keep the split-bamboo stays between two physical palms during a pickup and a handover."""
from tea_motion import *
KITE_RX=.138
SPAN=.124
GRIP_Z=.067
def contact(side):
    return np.array([KITE_RX,SPAN if side=='l' else -SPAN,GRIP_Z])

def wrist(host,side,target,bend):
    # palm long axis from the shoulder, with a little ulnar deviation
    left=side=='l'
    sign=1 if left else -1
    axis=unit(target-host.P['upperarm_'+side])
    down=-.53 if host.name=="FerryRunner" else .109
    forward=unit(axis+np.array([-.31*sign,down,.118]))
    roll=np.array([0,1,-.28])
    return orient(forward*sign,roll)

def reach(host,t,side,goal,weight,bend=-.344):
    point=host.inv@(goal-host.origin)
    host.solve(t,side,point,wrist(host,side,point,bend),weight,bend)

# Wrapped threads catch on the shoulder cape. Convert the same bind-space
# transform to a world-space target in both authored clips.
CARRIED=[-.412,0.,1.081,0,-2.,7.]
def catch(actor,pos,rot,weight):
    bone='spine_03'
    axes=actor.axes
    pivot=actor.rest[actor.ids[bone],:3,3]
    pose=axes@actor.W[bone]@axes.T
    center=pose@(np.array(CARRIED[:3])-axes@pivot)+axes@actor.P[bone]
    joint=actor.P[bone]
    pivot_world=axes@joint
    base=pos-pivot_world;end=center-pivot_world
    rot_frame=blend(rot,pose@ly(CARRIED[4])@lx(CARRIED[5]),weight)
    norm=np.linalg.norm
    q=pivot_world+unit(lerp(base,end,weight))*(lerp(norm(base),norm(end),weight)+.079*sin(np.pi*weight))
    return q,rot_frame

def recover():
    p=Skin('FerryRunner','Pier01','Kneel',(0.,0.,0.),(1.,1.,1.),0.)
    trace=PchipInterpolator([0,.55,.902,1.56,1.94,2.31,2.48,2.91,3.213,3.611,4.65],
                            [0,.401,.844,1.937,2.93,3.96,4.167,4.595,4.912,5.182,5.19])
    travel=PchipInterpolator([0,.988,1.249,1.515,1.885,2.303,2.489,2.855,3.005,3.26,3.441,3.776,4.095,4.335,4.66],
        [[.589,.0,.509,-5,7,0],
         [.589,.0,.509,-5,7,0],
         [.589,.0,.509,-5,7,0],
         [.592,.014,.572,-4,12,6],
         [.59,.038,.638,-2,15,12],
         [.571,-.012,.607,1,8,-6],
         [.604,0.,.557,.0,7,0],
         [.655,.015,.842,0,8,-4],
         [.637,.058,1.007,4,8,3],
         [.412,.299,1.165,31,4,15],
         [.172,.526,1.19,71,0,21],
         [-.182,.543,1.167,107,1,5],
         [-.373,.336,1.147,141,2,-5],
         [-.418,.0,1.112,180,6,8],
         [-.418,.0,1.112,180,6,8]])
    for n in range(140):
        t=n/30.
        p.reset(float(trace(t)))
        head=span(t,.244,.998,2.477,3.289)
        turn=span(t,3.05,3.632,4.117,4.603)
        p.body(lean=-7.39*head,turn=-9.1*turn,roll=5.81*turn,nod=-32.73*head-22.*span(t,2.335,2.6,3.319,3.55),gaze=-7.61*head-18.17*turn)
        x,y,z,yaw,pitch,tilt=travel(t)
        rot=lz(180+yaw)@ly(pitch)@lx(tilt)
        pos,rot=catch(p,np.array([x,y,z]),rot,ease(t,3.83,4.263))
        for s in 'lr':
            w=span(t,.546,1.033,3.042,3.373) if s=='l' else span(t,.735,1.215,4.311,4.601)
            reach(p,t,s,pos+rot@contact(s),w,-.344+1.07*ease(t,3.77,4.08))
        p.record(t,p.axes.T@pos,p.axes.T@rot@frame(0.))
    return p

GAP=.962
def return_home():
    # Frame origin at the courier's feet, X faces the string winder.
    p=Skin('FerryRunner','r01','Rest',(0.,0.,0.),(1.,1.,1.),0.)
    a=Skin('ReedGirl','r01','Rest',(GAP,0.,.009),(.978,1.024,.978),180.)
    travel=PchipInterpolator([0,.31,.657,1.042,1.427,1.689,1.98,2.327,2.61,2.943,3.284,3.51,3.901,4.324,4.866,5.2],
       [[-.418,.0,1.112,180,6,8],
        [-.418,.0,1.112,180,6,8],
        [-.368,.327,1.138,141,1,-3],
        [-.155,.561,1.151,102,-2,6],
        [.203,.511,1.174,62,-7,16],
        [.375,.269,1.171,27,-5,6],
        [.381,.048,1.171,4,-5,7],
        [.448,0.,1.148,0,-2,0],
        [.466,0.,1.143,0,.0,0],
        [.474,0.,1.122,0,-3,2],
        [.525,.049,1.073,2,8,6],
        [.561,.109,1.069,5,14,13],
        [.606,.356,1.184,13,5,9],
        [.658,.536,1.148,-3,-9,-3],
        [.658,.536,1.148,-3,-9,-3],
        [.658,.536,1.148,-3,-9,-3]])
    for n in range(157):
        t=n/30
        p.reset(0.)
        turn=span(t,.04,.83,1.322,1.94)
        lean=span(t,1.53,2.442,3.177,3.75)
        p.body(lean=18.33*lean,turn=-19.03*turn-4.*lean,roll=3.78*turn,nod=4.-19.33*lean,gaze=-15.13*turn-14.016*ease(t,3.52,4.416))
        a.reset(0.)
        bend=span(t,1.673,2.392,3.057,3.716)
        put=span(t,3.431,4.12,4.58,5.14)
        a.body(lean=21.1*bend+10.35*put,nod=7.7-13.*bend+3.174*put+5.2*span(t,.142,.41,.505,.849),
               roll=-18.9*put,turn=17.*put,gaze=18.15*put+7.415*sin(t*2.872))
        x,y,z,yaw,pitch,tilt=travel(t)
        rot=lz(180+yaw)@ly(pitch)@lx(tilt)
        pos,rot=catch(p,np.array([x,y,z]),rot,1.-ease(t,.313,.963))
        for s in 'lr':
            w=span(t,1.46,2.026,2.675,3.017) if s=='l' else span(t,0.,.37,2.787,3.099)
            reach(p,t,s,pos+rot@contact(s),w,.72-1.064*ease(t,.59,1.077))
            grip=np.array([-.082,(-.121 if s=='l' else .201),.134])
            w=span(t,1.701,2.607,4.32,4.885) if s=='l' else span(t,1.968,2.634,3.48,3.944)
            reach(a,t,s,pos+rot@grip,w)
        p.record(t,p.axes.T@pos,p.axes.T@rot@frame(0.))
        a.record(t,a.axes.T@(pos-a.origin),a.axes.T@rot@frame(0.))
    return p,a

def write(actor,folder,key):
    assert max(q[-1] for q in actor.errors)<.183
    samples=actor.finish(folder,key)
    path=actor.here/folder/'motion.json'
    info=json.loads(path.read_text())
    info['animations'][key]['source']=actor.base+' with custom joint solve by Tools/kite_motion.py'
    path.write_text(json.dumps(info,indent=2))
    return samples

def main():
    take=recover()
    give,owner=return_home()
    pick=write(take,'Ridge01','Gather')
    shared=write(give,'String01','Pass')
    other=write(owner,'String01','Receive')
    assert np.allclose(shared,other,atol=.00001)
    rig=ly(CARRIED[4])@lx(CARRIED[5])
    stowed=[*list(np.array(CARRIED[:3])*100),*rig[:,0],*rig[:,2]]
    (ROOT/'Design/ridge_moves.json').write_text(json.dumps({'FerryRunner':'Ridge01'},indent=2))
    (ROOT/'Design/string_moves.json').write_text(json.dumps({'FerryRunner':'String01','ReedGirl':'String01'},indent=2))
    (ROOT/'Content/River/Data/Swallow.json').write_text(json.dumps(dict(collect=pick,offer=shared,gap=GAP,anchor=[stowed]),separators=(',',':')))
if __name__=='__main__':main()
