"""Install upper city shop fronts without changing the walking survey.
The 3.36 m return lane above the second street is the narrowest one.
All booths and stone lights belong outside that measured path.
"""
from math import pi,sin,cos,degrees
from random import Random
from sunset_plan import HOUSES,WHEEL,GALLERY,GARDEN,TOP,FLOOR,HALF,caps
from blaze_plan import LANES,WIDE
from wine_lane import Y

STOCK={
    'Gourds':('GourdRack',.932,90.),
    'Grass':('BloomUrn',1.087,-30.),
    'Eggshell':('TiltingEwer',.517,107.),
    'Wares':('CenserBird',.618,160.),
    'Moon':('SilkZither',.153,.0),
    'Horse':('FineTripod',.731,-118.),
    'Lantern':('LampCrown',.91,57.),
    'Brocade':('PledgeBox',.467,0.),
    'Peaches':('PeachTray',.244,67.),
    'Pear':('PearBowl',.281,-63.)
}
def shops(w):
    def hit(x,y,z,d,l,h,cam=False,tag='Office'):
        w.solid((x,y,z+h*.5),(d,l,h),view=cam,name='Beam'+tag)
    for house in HOUSES:
        x,y,z=house.centre()
        n=house.levels
        for j,(stock,t) in enumerate(house.units()):
            idx=(house.face+j)%3
            w.bay('BlazeStreet'+str(idx),(x,t,z),r=208)
            w.bay('BlazeMerch'+stock,(x,t,z),r=59,shadow=False)
            key,h,yaw=STOCK[stock]
            w.bay(key,(x-.128,t+.754,z+.868),yaw,h=h,r=48)
            hit(x,t,z-.051,5.216,5.091,.178)
            hit(x+2.023,t,z,.991,4.831,4.056,True)
            hit(x-.109,t,z,.978,3.288,.878)
            for s in [-1.,1.]:
                hit(x,t+2.383*s,z,4.919,.159,4.155,True)
                hit(x-HALF,t+2.293*s,z,.283,.485,4.143)
            hit(x,t,z+3.933,5.074,5.041,.202,True)
            if n>1:
                hit(x+.352,t,z+4.131,4.182,4.954,(n-1)*FLOOR,True,'Upper')
                for m in range(1,n):
                    height=z+FLOOR*m
                    w.bay('BlazeBalcony'+str((idx+m)%3),(x,t,height),r=222)
                    hit(x-2.427,t,height-.203,1.734,4.83,.201,True,'Balcony')
                    hit(x-3.199,t,height,.132,4.83,.957,False,'Fence')
                    for s in [-1.,1.]:
                        hit(x-HALF,t+s*2.385,height,.258,.258,4.111)
            w.lamp((x-.829,t,z+2.312),(1.,.491,.242),197.+23.*idx,4.856)
            if not j:
                w.lamp((x-3.814,t+2.71,z+2.576),(1.,.316,.118),215.,5.61)
        if n>1 or house.layer==2:
            w.lanterns((x-5.267,y,z+2.232*n),2011.+277.*n,9.947,(1.,.367,.141))

def summit(w):
    x,y,z=WHEEL
    def box(x,y,z,d,l,h,title,cam=False):
        w.solid((x,y,z+h*.5),(d,l,h),view=cam,name='Beam'+title)
    w.bay('BlazeArch',WHEEL,r=301)
    w.bay('FireWheel',(x,y,z+4.859),0.,h=9.231,r=314)
    box(x,y,z+3.623,4.37,12.32,.741,'Lintel',True)
    box(x,y,z+4.415,1.38,10.176,10.053,'Wheel',True)
    for s in [-1,1]:
        a=y+s*6.155
        for q in [-1,1]:
            b=x+q*1.9815
            box(b,a,z,1.457,1.457,.617,'Shoe')
            box(b,a,z+.533,.731,.731,14.983,'Leg')
            w.lamp((b-.616,a+.224*s,z+2.664),(1.,.328,.125),267.,5.513)
        box(x,a,z+3.41,3.643,.425,11.92,'Return')
        w.lamp((x-1.447,y+s*3.248,z+6.327),(1.,.487,.139),353.,6.781)
    w.lanterns((x-4.167,y,z+8.864),3330.,12.67)
    x,y,z=GALLERY
    w.bay('BlazePlinth',GALLERY,r=285)
    for k in range(4):
        w.bay('BlazeDrum',(x,y,z+4.469+k*4.144),45.*(k%2),r=317)
    box(x,y,z,4.734,4.734,20.99,'Moon',True)
    for j in range(8):
        a=(j+.5)*pi/4
        b=j*pi/4.
        box(x+3.719*cos(a),y+3.719*sin(a),z,.459,.459,4.537,'Pillar')
        w.solid((x+2.488*cos(b),y+2.488*sin(b),z+10.5),(.317,2.074,21.),degrees(b),view=True,name='BeamFace')
        if not j%2:w.lamp((x+4.131*cos(b),y+4.131*sin(b),z+2.376),(1.,.451,.251),276.,6.336)
    for i in range(5):box(x,y,z+4.0+i*4.139,7.205,7.205,.724,'Eave',True)
    w.lanterns((x-4.663,y,z+12.425),3381.,12.174)
    x,y,z=GARDEN
    w.bay('BlazeBower',GARDEN,r=217)
    for i in [-1,1]:
        box(x,y+3.593*i,z,4.647,.229,4.921,'TeaRoom',True)
        box(x+.102,y+i*2.612,z,1.05,2.376,.742,'TeaTable')
        for s in [-1,1]:box(x+s*2.274,y+2.707*i,z,.291,1.893,4.981,'TeaScreen')
        w.bay('BloomUrn' if i<0 else 'TiltingEwer',
              (x+.144,y+i*2.041,z+.716),76.*i,h=.837 if i<0 else .421,r=46)
        w.bay('TableStill',(x+.17,y+i*3.064,z+.716),-25.*i,h=.241,r=44)
        w.lamp((x-.419,y+i*1.694,z+2.774),(1.,.446,.147),239.,5.447)
    for k,where in caps():
        w.bay(k,where,r=306)
        w.row('lid',k+'Walk',where,0.,(1.,1.,1.))

def garlands(w):
    for i,t in enumerate(LANES):
        for y,width in t.streets:
            slim=width!=WIDE
            if slim and i!=2 and y not in (-39.,16.,51.):continue
            # The two columns stand on the approach, just outside the
            # stair copings. A full-width passage remains under the lamps.
            x=t.toe-.254
            z=t.base
            w.bay('BlazeSpan'+str(int(slim)),(x,y,z),r=193)
            for s in [-1.,1.]:
                a=y+s*(2.6085 if slim else 4.115)
                w.solid((x,a,z+2.364),(.422,.422,4.728),name='BeamLight')
                w.lamp((x-.267,a-.773*s,z+3.134),(1.,.39,.11),231.,5.216)
            if not slim:w.lanterns((x+1.827,y,z+3.86),1857.,9.927)
        # The two side returns are small viewing gardens out of the stream.
        for s in (-1.,1.):
            planes=[(164.212,52.6),(179.041,52.391)] if i==0 else [(179.377,44.376)] if i==1 else []
            for x,a in planes:
                y=a*s;z=t.high
                w.bay('FetePool',(x,y,z),r=124)
                w.bay('PineStone',(x+1.541,y-.131*s,z+.395),66.*s,h=3.116,r=116)
                w.bay('LotusBasin',(x-1.676,y+.14*s,z+.386),34.*s,h=1.054,r=65)
                w.solid((x,y,z+.174),(5.997,3.624,.348),name='BeamGarden')
                w.solid((x+1.541,y-.131*s,z+1.311),(1.234,.943,2.073),name='BeamRock')
                for d in (-3.785,3.785):
                    w.bay('FetePeaches',(x+d,y,z),0. if d<0 else 180.,r=138)
                    w.solid((x+d,y,z+1.582),(.36,.35,3.286),name='BeamRod')
                    w.lamp((x+d*.871,y,z+2.828),(1.,.449,.238),263.,5.27)
    for y,x in [(29.54,153.01),(36.4,153.71)]:
        z=LANES[0].high
        w.bay('FetePlanter',(x,y,z),r=93)
        w.bay('FeteBlossom',(x,y,z+.344),88.*y,r=172)
        w.solid((x,y,z+.212),(1.864,1.864,.422),name='BeamBowl')
        w.solid((x,y,z+1.887),(.84,.84,2.984),name='BeamTree')
        w.lamp((x-.828,y,z+3.071),(1.,.48,.25),271.,5.168)

def cast(b):
    rng=Random(1107731)
    voices=['Runner','Woodworker','Musician','Matron','Herbalist','Fisher','InkMaster','Embroiderer',
            'Traveller','Hostess','Potter','Baker','Merchant','GateClerk','SilkDyer']
    def actor(x,y,z,a,body,mode='Market',scale=1.,step=.0,style=None):
        b.folk(x,y-Y,z,a,body,mode,scale,(0.,step,.0),**({'gait':style} if style else {}))
    for i,h in enumerate(HOUSES):
        for j,(stock,y) in enumerate(h.units()):
            actor(h.x+1.014,y-.139,h.z+.127,170.+12.*rng.random(),voices[(i*7+j*3)%15])
            if (i+j)%4:
                actor(h.x-1.484,y+.503,h.z+.127,-27.13,voices[(i*4+3+j*5)%15],'Listen',rng.uniform(.911,1.044))
    for i,(x,y,v,z) in enumerate([(131.477,-53.427,-23.714,.0),(132.037,21.631,52.731,.0),
                                   (146.648,31.398,1.332,4.68),(146.61,-41.473,-17.109,4.68),
                                   (158.953,42.321,19.617,9.),(159.17,-31.741,-7.416,9.),
                                   (175.885,17.616,-.791,TOP)]):
        style,body,k=[('Spring','Musician',.987),('Tipsy','Baker',1.07),('Grace','Musician',1.095),
                      ('Dash','Traveller',.946)][i%4]
        actor(x,y,z,90. if v>y else -90.,body,'Market',k,v-y,style)
    for x,y,a,t in [(177.681,29.954,-19.,'Traveller'),(181.294,32.443,151.,'GateClerk'),
                    (181.187,-6.184,171.,'InkMaster'),(178.955,-6.309,-4.,'Potter'),
                    (176.317,-17.614,-119.,'Herbalist'),(175.171,-18.423,43.,'Runner')]:
        actor(x,y,TOP,a,t,'Listen' if a>0. else 'Market')

def standards(w):
    # Saddled to the existing collidable rails. Keep the centre clear
    # for the use animation and the moving point of view.
    from wine_lane import level,Y
    from sunset_plan import LANDING
    for x,y,z,k in ((172.131,LANDING[1],TOP,'BlazeCoral'),(72.,Y,level(3),'BlazeMint')):
        for s in (-1.,1.):
            a=y+(3.852 if k=='BlazeCoral' else 2.36)*s
            w.bay(k,(x,a,z+.019),r=78.)
            w.lamp((x+.34,a,z+1.827),(1.,.429,.174) if k=='BlazeCoral' else (.274,.681,1.),74.,3.38)

def author(w):
    standards(w)
    shops(w)
    summit(w)
    garlands(w)
