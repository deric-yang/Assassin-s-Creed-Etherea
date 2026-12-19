"""Children's own binds remain at true scale. Each company keeps a clear
footprint in the street diagram. RiverKin drives the passing figures."""
CHILDREN={224,226,228,230,237,238,239,240}
CAST=[
 ('Hostess',-27.04,-.32,180, 'Walk', 2),
 ('Musician',-27.04,-.99,180,'Walk',4),
 ('RiverElder',16.65,-21.31,-90,'Walk',5),
 ('Traveller',17.32,-21.31,-90,'Walk',12),
 ('InkMaster',18.46,-34.73,4,'Walk',10),
 ('SilkDyer',19.17,-34.05,2,'Walk',7),
 ('Matron',92.47,-4.25,-42,'Talk',6),
 ('ReedGirl',93.28,-4.47,-45,'Wave',3),
 ('Hauler',95.76,-10.45,90,'Rest',4),
 ('Runner',95.76,-11.77,90,'Rest',4),
 ('SilkDyer',96.03,-7.87,-94,'Wave',8),
 ('Baker',98.04,-7.74,154,'Call',9),
 ('Potter',-30.82,-5.59,55,'Wave',7),
 ('Woodworker',-28.93,-5.83,132,'Talk',10),
 ('Musician',23.31,-37.57,45,'Wave',3),
 ('ReedGirl',26.52,-36.56,143,'Rest',2),
 ('Traveller',25.94,-33.66,-120,'Call',0),
 ('SilkDyer',22.63,-34.14,-32,'Nod',12),
]
def arrange(at,go,actors,preferred):
    for i,(body,x,y,yaw,act,tone) in enumerate(CAST,223):
        preferred[i]=body
        at(i,x,y,yaw,act)
        r=actors[i]
        if i in CHILDREN:
            # Relative eye level. The child meshes themselves are native scale.
            stature={'Musician':.598,'Traveller':.658,'SilkDyer':.752,'ReedGirl':.766}
            r.update(child=True,stature=stature[body])
        if i<=230:r.update(partner=(i+1 if i%2 else i-1))
        r.update(company='Family' if i<=230 else 'Lion' if i<=234 else 'Toys' if i<=236 else 'Pupils')
def refine(actors):
    for i,(body,x,y,yaw,act,tone) in enumerate(CAST,223):
        a=actors[i]
        a.update(dye=tone)
        if i in CHILDREN or i<=234:a.update(height=1.,width=1.)
        if i in (223,225,227,229):a.update(timing=.87 if i in (225,229) else .962)
def render(d,q):
    for i,(_,x,y,*etc) in enumerate(CAST,223):
        u,v=q(x,y)
        c='#f29f80' if i in CHILDREN else '#9ed295'
        d.ellipse((u-4,v-4,u+4,v+4),c);d.text((u+5,v-4),str(i),fill=c)
