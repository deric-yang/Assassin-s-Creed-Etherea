"""The four courts around the five houses. Keep the carriage road, three
ascents and the loop behind the stage clear. The lower fruit and tea shops
serve as the threshold between the port and the lantern terraces."""
import wine_lane as f
import garden_plan as g
from random import Random

H=f.HIGH

def terrace_people(banquet):
    folk=banquet.folk
    for j,(_,x,t,z) in enumerate(g.SHOPS):
        for s in [-1.,1.]:
            folk(x-.136,t+s*2.62,z,181.+s*7.,('Potter','Baker','Hostess','Herbalist')[j*2+(s>0)],'Market')
            folk(x-2.339,t+s*3.011,z,-s*13.,('Fisher','Musician','Traveller','Woodworker')[j*2+(s>0)],'Listen')
        folk(x-3.674,t-2.501,z,21.,'GateClerk' if j else 'Matron','Listen')
    for j,(_,x,t,z) in enumerate(g.OPEN):
        folk(x-.12,t-1.027,z,163.,'Embroiderer' if j else 'Traveller','Market')
        folk(x-1.885,t-.341,z,-16.,'SilkDyer' if j else 'InkMaster','Listen')
        folk(x-1.893,t+1.02,z,-58.,'Baker' if j else 'GateClerk','Listen',.948)
    for x,a,q,z,body,gait,scale in [
        (35.39,-16.7,14.631,f.PLINTH,'Musician','Spring',1.011),
        (33.407,18.91,-12.239,f.PLINTH,'Musician','Grace',1.065),
        (45.734,-13.71,13.59,2*f.PLINTH,'Baker','Tipsy',1.074),
        (68.171,11.02,-9.908,H,'Musician','Grace',1.021),
        (69.737,-12.58,9.144,H,'Traveller','Dash',.984),
        (117.148,22.12,2.398,H,'Musician','Grace',1.099),
        (117.11,-19.027,-3.823,H,'Traveller','Dash',1.04)]:
        folk(x,a,z,90. if a<q else -90.,body,'Market',scale,(0.,q-a,0.),gait=gait)
    for x,t,a,body in [(63.22,-6.25,63.,'Herbalist'),(63.79,-5.209,-122.,'Matron'),
                       (113.327,3.752,-137.,'InkMaster'),(111.922,3.268,17.,'Potter'),
                       (119.644,-1.324,48.,'SilkDyer'),(120.689,1.037,-118.,'Embroiderer')]:
        folk(x,t,H,a,body,'Market' if a>0. else 'Listen')

def author(w):
    for x,t,z,lm,r in [
        (25.89,-12.629,3.741,2164.,10.517),(26.39,13.625,3.441,2354.,10.412),
        (37.497,-6.14,6.06,3110.,11.619),(37.62,7.136,6.05,2920.,11.42),
        (48.111,-14.6,10.19,3071.,10.64),(48.11,14.6,10.19,3017.,10.624),
        (57.773,0.,12.76,4775.,14.232),(67.99,-19.121,14.47,3917.,13.216),
        (68.193,18.891,14.17,3861.,13.131),(69.82,0.,20.611,4449.,15.213)]:
        w.lanterns(f.site(x,t,z),lm,r)
    rng=Random(109104)
    def draw(key,x,t,z,h=0.,yaw=0.,r=82,scale=1.,shadow=True):
        w.bay(key,f.site(x,t,z),yaw,(scale,)*3,h,r,shadow)
    def box(x,t,z,d,l,h,name,view=False):
        w.solid(f.site(x,t,z+.5*h),(d,l,h),view=view,name='Song'+name)
    def shine(x,t,z,lm=169.,d=4.053,color=(1.,.422,.174)):
        w.lamp(f.site(x,t,z),color,lm,d)
    def lamp(x,t,z,yaw=0.):
        draw('FetePeaches',x,t,z,yaw=yaw,r=134)
        box(x,t,z,.35,.35,3.815,'Rod')
        shine(x-.21,t,z+2.59)
    def flower(x,t,z,k=1.,name='RedStand'):
        draw(name,x,t,z,k,rng.uniform(0.,357.),r=48)
        if k>1.329:box(x,t,z,.418,.418,k*.616,'Vase')
    def tree(x,t,z,k,a):
        draw('FetePlanter',x,t,z,scale=k)
        draw('FeteBlossom',x,t,z+.341*k,yaw=a,scale=k,r=149)
        box(x,t,z,1.838*k,1.838*k,.394*k,'Urn')
        box(x-.078,t+.087,z,.884*k,.884*k,2.971*k,'Tree')
        shine(x+.767,t-.49,z+3.014*k,122.,3.941)
    def pool(x,t,z,k,a):
        draw('FetePool',x,t,z,yaw=a,scale=k)
        j=-1 if a==180. else 1
        draw('PineStone',x-j*1.263*k,t-j*.214*k,z+.4*k,k*2.99,rng.uniform(0.,115.),r=79)
        box(x,t,z,6.046*k,3.634*k,.351*k,'Pool')
        box(x-j*1.263*k,t-j*.214*k,z+.3*k,.816*k,1.02*k,2.6*k,'Grotto')
    for key,x,t,z in g.lids():
        draw(key,x,t,z,r=208)
        w.row('lid',key+'Walk',f.site(x,t,z),0.,(1.,)*3)
    for name,x,t,z in g.SHOPS:
        draw('Fete'+name,x,t,z,r=156)
        box(x+1.156,t,z,1.029,9.89,4.16,'Shop',True)
        fruit=name=='Fruit'
        for s in (-1.,1.):
            box(x,t+s*4.93,z,3.391,.24,4.075,'Shop',True)
            box(x-1.11,t+s*2.5,z,.925,3.681,.853,'Counter')
            box(x-1.558,t+s*1.641,z,.303,.303,4.338,'Pier')
            dish=['PeachTray','PearBowl'] if fruit else ['TiltingEwer','PearBowl']
            for i,y in enumerate([.979,2.012,2.618,3.278,3.943]):
                kind=dish[(i+(s<0))%2]
                h=.338 if kind!='PearBowl' else .282
                draw(kind,x-1.06,t+s*y,z+.858,h,rng.uniform(0.,340.),33,shadow=False)
            draw('FruitStack' if fruit else 'WineVat',x+.088,t+s*4.239,z,.893,s*86.,54)
            shine(x-1.82,t+s*3.017,z+2.293,238.,4.674)
            flower(x-1.54,t+s*5.625,z,1.527,'PeonyClump' if fruit else 'RedStand')
    for name,x,t,z in g.OPEN:
        draw('Fete'+name,x,t,z,r=141)
        box(x+1.531,t,z,.222,8.136,4.036,'Bench',True)
        for s in (-1.,1.):
            box(x,t+s*4.062,z,3.11,.172,.93,'Rail')
            box(x-1.558,t+s*4.062,z,.348,.356,4.221,'Pier')
            box(x+.844,t+s*2.14,z,.494,3.061,.435,'Seat')
            flower(x-.837,t+s*3.438,z,1.431,'LotusBasin')
            shine(x-1.27,t+s*2.74,z+2.192)
            draw('PeachTray' if s>0 else 'TiltingEwer',x+.86,t+s*2.633,z+.435,.237,31.)
    for x,t,z in g.TOWERS:
        draw('FeteWatch',x,t,z,r=263)
        box(x,t,z,5.18,6.246,4.277,'Beacon',True)
        box(x,t,z+4.327,4.881,5.42,5.652,'Beacon',True)
        for s in (-1.,1.):shine(x-3.161,t+s*1.826,z+2.451,242.,4.662)
    for i,(x,z) in enumerate([(34.661,f.PLINTH),(47.093,f.PLINTH*2.)]):
        draw('FeteGarland',x,0.,z,r=159)
        for s in (-1.,1.):
            box(x,s*5.072,z,.329,.324,5.274,'Garland')
            shine(x-.412,s*3.557,z+2.759,213.)
            lamp(x+.048,s*19.392,z)
    for s in (-1.,1.):
        for x,t,z in [(24.68,5.13,0.),(24.81,19.892,0.),(34.98,25.591,f.PLINTH),
                       (46.924,25.062,f.PLINTH*2.),(59.613,24.727,H),(66.017,4.898,H),
                       (79.084,22.218,H),(96.227,22.191,H),(115.163,12.826,H),(120.49,19.071,H)]:
            lamp(x,t*s,z)
        # These hanging fish face the stair. They are visible from the river.
        for x,t,z in [(36.024,8.197,f.PLINTH),(48.921,8.704,f.PLINTH*2.)]:
            draw('FetePaper',x,s*t,z,r=139)
            draw('GiltPike',x-.168,s*t,z+1.111,2.391,s*7.,r=119)
            box(x,s*t,z,.489,2.539,3.988,'Carp')
            shine(x-.76,s*t,z+1.842,136.,3.647)
    draw('FeteArch',g.ENTRY,0.,H,r=202)
    for s in (-1.,1.):
        for v in (-1.,1.):
            for t,z in [(4.213,6.36),(7.797,4.31)]:
                box(g.ENTRY+v*1.244,s*t,H,.528,.528,z,'Gate')
                box(g.ENTRY+v*1.244,s*t,H,1.08,1.076,.352,'Base')
        shine(g.ENTRY-1.571,s*3.31,H+2.891,304.,5.131)
        shine(g.ENTRY-1.74,s*7.622,H+2.483,216.)
        flower(59.83,s*9.17,H,1.366,'PeonyClump')
        tree(65.237,s*10.761,H,.906 if s<0 else .838,s*67.)
        tree(120.252,s*23.491,H,.711,s*138.)
        tree(85.162+s*2.264,s*24.43,H,.666,s*43.)
        pool(111.76,s*10.661,H,1.,180. if s<0 else 0.)
        pool(90.042-s*2.296,s*24.083,H,.781 if s<0 else .697,0. if s<0 else 180.)
        for x in [80.867,95.42]:
            flower(x,s*25.74,H,1.739,'LotusBasin')
            flower(x,s*12.793,H,1.227,'PeonyClump')
        for x in (107.098,114.443):
            flower(x,s*13.896,H,1.861,'RedStand')
    tree(g.REAR,0.,H,1.234,56.)
    x=g.GARDEN
    draw('FeteMoon',x,0.,H,r=172)
    box(x+1.829,0.,H,.238,5.354,4.27,'Pavilion',True)
    for s in (-1.,1.):
        box(x,s*2.664,H,3.672,.193,.989,'Rail')
        box(x-1.837,s*2.664,H,.381,.372,4.427,'Pier')
        box(x,s*2.191,H,2.992,.521,.48,'Seat')
        draw('TiltingEwer' if s<0 else 'PearBowl',x-.869,s*2.21,H+.479,.264,s*12.)
        shine(x-1.384,s*1.66,H+2.428,227.)
        flower(x,s*3.637,H,1.321,'PeonyClump')
    flower(x+1.178,0.,H,1.783,'RedStand')
