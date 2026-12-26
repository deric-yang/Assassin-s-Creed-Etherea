"""White Passage. Pose controls in metres in the actor's rest frame.
The three workshops bring one item into the light and turn it. Keep the
forearms away from the breastplate when an enforcer closes the entrance.
"""
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import json,sys
from silk_score import *

@dataclass(frozen=True)
class Role:
    rig:str
    portrait:str
    seconds:float

PARTS={
    'AshSkiff':Role('Musician','SnowWidow',9),
    'AshCuff':Role('Baker','OchreHand',8),
    'AshDoor':Role('GateClerk','CypressMan',11),
    'AshOrder':Role('GateClerk','IronOrchid',10),
    'AshSweat':Role('GateClerk','JackalHelm',9),
    'AshBlock':Role('GateClerk','NightWarden',10),
    'AshLamps':Role('Embroiderer','',8),
    'AshRoof':Role('Hauler','',9),
    'AshMourner':Role('Matron','',12),
}
class Beat(Score):
    def __init__(self,key):
        spec=PARTS[key]
        super().__init__(key,spec,spec.seconds)
    def fingers(self,side):
        x=1 if side=='l' else -1
        if not self.spec.portrait:return self.zero
        if self.clip in ('AshSkiff','AshDoor'):return .583+.081*cos(self.a*2+x)
        if self.clip=='AshCuff':return .974+self.zero if x==1 else .539+.279*cos(2*self.a-.3)
        if self.clip=='AshSweat':return .71-.61*pair(self.u,.106,.263,.596,.741)+.081*cos(4*self.a+x)
        return .67+.236*cos(3*self.a+x)
    def balance(self,lean,heading=0.,slide=0.,dz=0.,split=.094):
        hip=float(self.r.P['pelvis'][1])-.027
        self.stand(pt(slide+.012*cos(self.a),hip-.035*lean+.003*cos(self.a*2),dz-.034-.029*lean),
                   yaw=heading,w=.096+.036*(self.r.name=='GateClerk'),split=split)
    def finish(self,seal=True):
        m=super().finish(seal)
        m.metadata=dict(source='Original White Passage pantomime',
                        operation='Two planted feet, positive elbow poles, wrist contact on the individual portrait')
        return m

def tray(m):
    # With both thumbs on their own side of the load. Turn by the ribcage
    # first, keeping the model level while the customer examines the hatch.
    ash=m.clip=='AshDoor'
    a,u,z=m.a,m.u,m.zero
    off=.119 if ash else 0.
    gaze=pair(u,.103,.241,.493,.716)
    offer=pair(u,.163,.295,.425,.649)
    rotate=pair(u,.321,.522,.566,.82)
    dip=pair(u,.726,.799,.813,.878)
    lift=.082*offer+.018*sin(a*2.)-.039*dip
    side=.258*rotate-.149*cos(a)
    pitch=.105+.116*offer+.061*dip
    m.balance(offer,.12*side,.034*sin(a+.45),.014*offer)
    m.torso(side*.751,pitch,.041*sin(a),-.08+.131*sin(a)+.126*rotate,
            .451-.442*gaze+.091*cos(2*a)+.15*dip,.052*cos(2*a),across=.127)
    item='SecretHatch' if ash else 'HalfScull'
    size=.233 if ash else .148
    angle=side+.149*rotate
    b=pt(.077*sin(a)+.026*rotate,1.033+off+lift,.309+.047*offer-.031*dip)
    q=arc3(angle,.043*cos(a*2)-.092*rotate,.026*sin(a*3)+.056*dip)
    m.prop(item,b,q@turn(1,pi*.5 if ash else 0.),size)
    for s,sg in SIGN.items():
        # Centre the pad just below the keel, leave the raised prow exposed.
        x=(.127 if ash else .108)*sg + (0. if ash else .008)
        target=b+q@[x,-.016 if ash else -.011,-.009]
        line=q@[-sg*.469,.044,.88]
        palm=q@[-sg*.143,.963,-.186]
        m.grip(s,target,line,palm,where=(.05,.093),pole=[sg*.578,-.853,-.122],amount=.995)
    m.solve_feet()

def cuff(m):
    a,u,z=m.a,m.u,m.zero
    offer=pair(u,.072,.254,.566,.874)
    reach=pair(u,.233,.416,.497,.716)
    glance=pair(u,.519,.747,.777,.896)
    m.balance(offer,-.025,.021*cos(a),.016*offer,split=.155)
    m.torso(-.05-.123*offer,.134+.126*reach,-.058*reach,
            .237*offer-.322*glance,.213+.403*reach-.218*glance,.076*sin(a),across=.122)
    # The cut link hangs free. A small damped swing follows the wrist,
    # out of phase with the potter's shift of weight.
    axis=arc3(-1.478+.237*cos(2*a),.044*cos(4*a-.67),.059*sin(4*a-.314))
    hook=pt(.183-.121*offer+.026*cos(2*a),1.14+.222*offer+.019*sin(3*a),.246+.073*offer)
    h=.342
    bottom=hook-axis@[0,.958*h,0.]
    m.prop('ColdShackle',bottom,axis,h)
    m.grip('l',hook+[-.001,.003,-.007],[-.889,-.232,.413],[.021,-.872,-.402],where=(.056,.086))
    mark=lerp(pt(-.196+z,.893+.027*sin(2*a),.18+.029*sin(3*a)),bottom+[-.059,.016,-.047],reach[:,None])
    m.grip('r',mark,pt(.691+.156*reach,-.432+.821*reach,.615-.071*reach),
           pt(.288-.544*reach,.837+.107*reach,-.291+z),pole=[-.644,-.705,-.235])
    m.solve_feet()

def hush(m):
    a,u,z=m.a,m.u,m.zero
    wolf=m.clip=='AshSweat'
    chief=m.clip=='AshOrder'
    block=m.clip=='AshBlock'
    front=pair(u,.118,.329,.476,.682)
    second=pair(u,.514,.677,.712,.905)
    back=pair(u,.603,.789,.823,.957)
    gaze=pair(u,.087,.228,.513,.636)
    policy=.321 if chief else -.317
    m.balance(front,.11*sin(a),-.031*sin(a),.006*front,split=.18 if block else .108)
    if wolf:
        # The hands tell his story before he gives his name away. Fingers
        # uncurl and the shoulders relax. Check behind the listener once.
        m.torso(-.234+.269*front+.241*second,.277-.133*gaze,.07*sin(a),
                -.243+.269*gaze+.921*back,.089+.358*front-.142*second,
                -.062+.114*second,across=.168)
        for s,sg in SIGN.items():
            show=pair(u,.117+.036*sg,.296+.022*sg,.559+.033*sg,.802+.053*sg)
            cup=pt(sg*(.204-.077*show)+.018*cos(a),1.037+.103*show+.067*second+.021*sin(4*a+sg),.216+.177*show)
            m.grip(s,cup,pt(-sg*(.859-.518*show),-.429+.564*show,.301+.65*show),
                   pt(-sg*(.939-.855*show),.232+.724*show,.089-.231*show),
                   pole=[.615*sg,-.774,-.31])
    else:
        look=.159*cos(2*a)+(.72 if chief else -.83)*second
        n=.128*front+.087*sin(a*2.)-.089
        m.torso(policy*(front-.343),.111+.084*front,.031*sin(a),look,n,.038*cos(a),across=.114)
        # Captain motions a visitor west. The doorman refuses with the
        # back hand low by the belt, forearm cutting across the doorway.
        side='r' if chief else 'l'
        sg=SIGN[side]
        home=pt(sg*.119,1.055+.025*sin(2*a),.205+.012*sin(a))
        if chief:
            signal=pt(sg*(.297+.237*second),1.296+.11*gaze,.387-.134*second)
            fingers=pt(sg*(-.589+1.182*front),-.481+.697*front,.673+.126*front)
            palm=pt(-sg*.688,-.87+.227*front,.551*front)
        else:
            signal=pt(sg*(.014-.076*gaze),1.282+.08*sin(2*a),.387+.024*cos(a))
            fingers=pt(-sg*(.618+.108*front),-.34+1.052*front,.72-.473*front)
            palm=pt(-sg*(.57-.389*front),-.706+.541*front,.244+.646*front)
        m.grip(side,lerp(home,signal,front[:,None]),fingers,palm,pole=[sg*.414,-.665,-.67])
        m.grip('l' if chief else 'r',pt(-sg*(.259+.018*sin(a)),.973+.031*sin(2*a+.56),.121+.057*second),
               [sg*.275,-.733,.637],[sg*.8,.229,-.378],pole=[-sg*.442,-.553,-.736])
    m.solve_feet()

def quiet(m):
    a,u,z=m.a,m.u,m.zero
    high=m.clip=='AshRoof'
    pray=m.clip=='AshMourner'
    start=pair(u,.164,.317,.459,.66)
    fall=pair(u,.324,.511,.604,.758)
    turn=pair(u,.604,.726,.776,.947)
    m.balance(fall,.097*cos(a),.027*sin(a),.016*start)
    h=float(m.r.P['upperarm_l'][1])
    if high:
        m.torso(.509*start-.108,.181+.162*start,.034*sin(a),
                .819*start-.319*turn,.227+.419*start-.274*turn,.088*sin(2*a),across=.086)
        for s,sg in SIGN.items():
            tip=start if s=='l' else z
            m.grip(s,pt(.194*sg+.263*tip,h-.399+.307*tip+.011*sin(a*3),.193+.198*tip),
                   pt(-sg*.326+.852*tip,-.498+.571*tip,.782+.141*tip),[-sg*.837,-.798,.263])
    elif pray:
        m.torso(.067*sin(a),.146+.428*fall,.049*cos(a),
                .212*turn,.197+.883*fall,.039*cos(2*a),across=.174)
        for s,sg in SIGN.items():
            mark=pt(.028*sg+.013*sin(a),h-.19+.108*start-.115*fall,.249+.093*fall)
            m.grip(s,mark,pt(-sg*.303+.013*sin(a),.879-.227*fall,.223+.436*fall),
                   [-sg*.903,-.339,.048],pole=[sg*.621,-.761,-.169])
    else:
        m.torso(-.128-.221*start,.115+.133*fall,.051*cos(a),
                -.223-.251*start+.314*turn,.114-.309*start+.418*fall,-.042*cos(a),across=.146)
        m.grip('l',pt(.089+.024*cos(a),h-.23+.029*cos(3*a),.236+.033*sin(a)),
               [-.911,-.246,.331],[-.081,-.21,-.961])
        m.grip('r',pt(-.07-.18*start,h-.306+.384*start+.024*sin(a*2),.232+.041*start),
               pt(.651-.58*start,.044+.849*start,.74-.413*start),
               pt(.093+.69*start,.913-.879*start,-.479+z))
    m.solve_feet()

def performance(key):
    m=Beat(key)
    if key in ('AshSkiff','AshDoor'):tray(m)
    elif key=='AshCuff':cuff(m)
    elif key in ('AshSweat','AshOrder','AshBlock'):hush(m)
    else:quiet(m)
    return m

def bake():
    from silk_proof import report,OUT
    from silk_encode import encode
    banks=defaultdict(list)
    proof=[]
    for key,member in PARTS.items():
        s=performance(key)
        row=report(s)
        motion=s.finish()
        notes=motion.metadata
        assert notes['source'].startswith('Original')
        miss=max(value[1] for value in row['pads'].values())
        peak=row['degrees'][0][0]
        print(key,miss,peak,'plant',row['soles'],flush=True)
        assert miss<2. and peak<5. and min(v[0] for v in row['soles'].values())>-.6
        if member.portrait:encode(key,actor=s)
        banks[s.r].append(motion)
        proof.append(row)
    receipts={}
    for r,clips in banks.items():
        _,receipts[r.name]=pack(r,clips,'AshWatches')
    (OUT/'Witnesses.json').write_text(json.dumps(dict(controls=proof,rigs=receipts),indent=2))
if __name__=='__main__':bake()
