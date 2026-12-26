"""Seating plan of the Five Houses. Distinct chair, footrest, knee and cup
clearances. Station noise is seeded at bake time. A player can cross every
bridge, skirt a full table and stand on the apron before the players.
"""
from wine_people import *
import wine_lane as f
from quarter_plan import polar
from math import dist,cos,sin,radians
from random import Random
from collections import Counter
import json

class Banquet:
    def __init__(self,w):
        self.w=w
        self.guests=[]
        self.rng=Random(111908)
        self.number=0
        self.bowls=[]
    def folk(self,x,y,z,yaw,body,post,size=1.,path=(0.,0.,0.),**more):
        # The closed hand and the expression targets live on one mesh.
        # A good Mien or a matching Salute animation alone is insufficient.
        if post in ('Salute','Soloist') and body not in CERAMIC:
            raise ValueError(f'{body} has no MienStem for {post} at {x}, {y}, {z}')
        self.guests.append(dict(p=f.site(x,y,z),a=yaw,body=body,h=size,job=post,path=path,phase=round(self.rng.uniform(.021,68.39),4),**more))
    def decor(self,key,x,y,z,h=0.,yaw=0.,r=46,scale=(1.,1.,1.),solid=None,shadow=True,cam=False):
        self.w.bay(key,f.site(x,y,z),yaw,scale,h,r,shadow)
        if solid is not None:
            self.w.solid(f.site(x,y,z+.5*solid[2]),solid,yaw,view=cam,name='Song'+key)
    def table(self,x,y,z,count=4.,rot=0.,pair=False):
        art=self.decor
        n=self.number
        self.number+=1
        twos=n%2
        rng=self.rng
        chairs=[(i,s) for i in (-1,1) for s in (-1,1)]
        if pair:chairs=[(0,s) for s in [-1,1]]
        seats=rng.sample(chairs,int(count))
        if len(seats)==2 and seats[0][1]==seats[1][1]:
            seats[1]=(seats[1][0],-seats[1][1])
        def p(i,j,h=0.):
            return (*polar(x,y,rot,i,j),z+h)
        # A close frame at the top and a narrower foot under it. No solid
        # touches the toes or knees of the people on either side.
        art('SongDinner'+str(twos),x,y,z,yaw=rot,r=58)
        self.w.solid(f.site(*p(0.,0.,BOARD-.057)),(2.,1.031,.114),rot,view=False,name='SongWineBoard')
        self.w.solid(f.site(*p(0.,0.,.345)),(1.83,.424,.679),rot,view=False,name='SongWineFrame')
        options=[('RiverBream',.116,91.),('DuckPlatter',.129,3.),('MuttonDish',.191,87.)]
        dishes=[('ShrimpTray',.067,0.),('PeachTray',.258,-10.),('PearBowl',.192,-1.)]
        self.bowls.append(p(0.,0.,BOARD+.1))
        # Leave room at the ends for the warming stand and the candle.
        for where,(key,h,a) in [(-.403,options[n%3]),(.208,dishes[(2*n+n//3)%3]),(.76,('TiltingEwer',.301,23.))]:
            art(key,*p(where,.001,BOARD),h,rot+a+rng.uniform(-12,12),r=24,shadow=False)
        if z<f.level(1) or count>=2:
            self.w.lamp(f.site(*p(-.831,.03,BOARD+.614)),(1.,.493,.17),73.,2.84)
        people=rng.sample(GUESTS,4)
        first=rng.choice([-1.,1.])
        for j,(i,s) in enumerate(chairs):
            a=rot-s*90
            neck=(i,s) in seats
            angle=a+(0 if neck else rng.uniform(-14.,14.))
            u,v,k=p(i*.523,s*(1.011 if neck else .892))
            size=rng.choice([.968,.985,1.,1.012,1.023])
            art('SongStool',u,v,z,yaw=angle,r=38,scale=(size,)*3)
            self.w.solid(f.site(u,v,z+.2475*size),(.365*size,.45*size,.495*size),angle,view=False,name='SongStool')
            if not neck:continue
            serve=i*first<0 or (not i and s==first)
            if serve and people[j] not in CERAMIC:
                pool=[v for v in CERAMIC if v not in people]
                people[j]=pool[(j+7*n)%len(pool)]
            self.folk(u,v,k,angle,people[j],'Salute' if serve else 'Anecdote',size)
    def hall(self):
        art=self.decor
        for s in (-1,1):
            for i,x in enumerate([78.35,82.62,86.87,91.13,95.37]):
                self.table(x,s*3.841,f.HIGH,count=3 if (i+s)%4==0 else 4)
                if i in (0,2,3,4):
                    self.table(x,s*9.133,f.HIGH,2 if i==0 else 3)
            # Open shelves on the outside of the ground-level side aisle.
            # Leave both stair landings and the route along the aisle clear.
            for i,x in enumerate([78.35,82.62,86.87,91.13,95.37,99.65]):
                if i in (1,3,5):
                    art('SongSideboard',x,s*10.852,f.HIGH,yaw=-90*s,r=51,solid=(.478,3.73,3.55))
                else:
                    art('SongSilkScreen',x,s*11.047,f.HIGH,yaw=-90*s,r=67,scale=(1.,1.039,1.))
            # Frame the rear and river side entrances with rows of jars.
            for x in (73.03,104.37):
                art('MoonPhoenix',x,s*2.975,f.HIGH,1.925,180,r=53,solid=(.403,.42,1.65))
                self.w.lamp(f.site(x,s*2.975,f.HIGH+1.136),(1.,.463,.187),171.,3.97)
                for i,h in enumerate([1.046,.814,1.157,.763]):
                    # Place jars alongside, never across the stair approach.
                    art('WineVat',72.738 if x<89 else 106.574,s*(7.409+i*.884),f.HIGH,h,s*(38.+28*i),r=31,solid=(.496,.536,h*.92))
            art('TeaScreen',105.594,s*8.923,f.HIGH,2.31,r=53,solid=(.396,2.23,2.27))
        art('SongBackcloth',103.935,0.,f.HIGH+.54,r=76,solid=(.249,8.483,3.351),cam=True)
        for s in (-1.,1.):
            art('RedStand',101.136,s*4.317,f.HIGH+.54,1.672,180,r=52)
            self.w.lamp(f.site(101.276,s*2.529,f.HIGH+2.689),(1.,.547,.238),364.,4.915)
        # The actors sit facing the open river side of the stage.
        for s,key in [(-1.,STAGE[1]),(1.,STAGE[2])]:
            self.dulcimer(102.238,s*2.407,f.HIGH+.54,key)
        self.folk(101.848,0.,f.HIGH+.54,180.,'Musician','Soloist')
        # A low wash from wide silk lanterns. Candle lights alone have
        # too short a throw for the upper three galleries to see a toast.
        for x in [78.58,86.83,95.13,102.21]:
            for s in (-1,1):
                self.w.lamp(f.site(x,s*(3.66 if x<100 else 1.94),f.HIGH+3.89),
                            (1.,.495 if x<100 else .657,.216 if x<100 else .343),
                            1067. if x<100 else 923.,7.87)
        self.w.lamp(f.site(100.721,0.,f.HIGH+3.039),(1.,.654,.327),405.,5.11)
        # The service route never crosses a door or a chair.
        for i,(x,y,l,k) in enumerate([(76.82,-1.214,20.162,'Runner'),(85.133,1.213,12.643,'Potter'),
                                    (78.121,7.026,19.937,'Hostess'),(101.08,-7.076,-22.362,'Hauler')]):
            self.folk(x,y,f.HIGH,0.,k,'Tasting',path=(l,0.,0.))
    def dulcimer(self,x,y,z,key):
        self.decor('SongStool',x,y,z,yaw=180,r=47,solid=(.366,.459,.495))
        self.decor('SongLuteDesk',x-REACH,y,z+MUSIC-.701,yaw=180,r=52)
        self.decor('SilkZither',x-REACH,y,z+MUSIC,.164,r=57)
        self.w.solid(f.site(x-REACH,y,z+MUSIC-.032),(.504,1.612,.064),view=False,name='SongDesk')
        self.folk(x,y,z,180.,key,'Strings')
    def lofts(self):
        # The private rooms open onto a shared gallery overlooking the
        # main rostrum. Front partitions have no collision in the opening.
        art=self.decor
        for n in range(1,4):
            z=f.level(n)
            for s in (-1,1):
                for j,x in enumerate([76.23,80.49,84.75,89.,93.25,97.51,101.77]):
                    if n==3 and j in [1,3,5]:continue
                    art('SongSilkScreen',x,9.427*s,z,yaw=0,r=69,scale=(1.,.789,1.),
                        solid=(.137,3.041,3.775),cam=True)
                for j,x in enumerate([78.35,82.62,86.87,91.13,95.37,99.65]):
                    # Keep each stair landing open to the promenade. The
                    # five displaced tables have river-facing boxes over
                    # the rear stage instead. Their seats remain paired.
                    landing=j==(2 if s<0 else 3)
                    if not landing and (n<3 or j%2):
                        art('SongBeads',x,s*7.917,z,yaw=-s*90,r=57,scale=(1.,1.091,1.))
                    if not landing and (n==1 or not (j%2) or n==3):
                        art('SongSilkScreen',x,s*11.046,z,yaw=-90*s,r=98,
                            scale=(1.,1.039,1.),solid=(.137,4.069,3.89))
                    # Most of the guests sit on the lower levels. Keep
                    # some upper suites free to enter and walk through.
                    if not (n==3 and j%2):
                        full=(n==1 and (j+s)%3!=0) or n==2 and j in ([0,4] if s<0 else [1,5]) or n==3 and j==2
                        if landing:
                            self.table(103.814,s*3.044,z,count=2 if full else 0,rot=90.,pair=True)
                        else:
                            self.table(x,s*9.51,z,count=2 if full else 0,rot=90.,pair=True)
                for x in [73.903,104.097]:
                    art('PeonyClump',x+(-1. if x<90 else 1.),s*(3.75 if x<90 else 4.806),z,1.41,39.*n,r=48)
                if n!=3:
                    art('SongBeads',105.565,s*2.113,z,yaw=0.,r=65)
                    art('SongSilkScreen',105.726,s*2.078,z,yaw=0,r=86,scale=(1.,1.039,1.),solid=(.137,4.054,3.84))
    def wings(self):
        art=self.decor
        for name,x0,x1,s,total in f.ANNEXES:
            for n in range(total):
                z=f.level(n)
                private=name=='Cloud' and n==2
                if private:
                    # Use the original seating draws to hold every other
                    # face, chair, menu and action phase in place.
                    slot=(len(self.w.rows),len(self.guests),len(self.bowls))
                for j,x in enumerate([x0+2.18,x0+6.099,x1-6.099,x1-2.18]):
                    passage=abs(x-74.14)<1.64 or abs(x-104.18)<1.64
                    if not passage and j%2==n%2:
                        art('SongBeads',x,s*15.307,z,yaw=-90*s,r=69)
                        self.table(x,s*17.269,z,count=2 if n==0 or j==n else 0,pair=True,rot=90.)
                    if j==1 or j==2:
                        if j==1 and n==0:
                            art('SongSideboard',x,s*24.84,z,yaw=-90*s,r=57,solid=(.411,3.739,3.517))
                            art('SongBeads',x,s*21.234,z,yaw=-90*s,r=54)
                        else:
                            self.table(x,s*23.163,z,count=2 if j==1 or n==0 else 0,pair=True,rot=90.)
                            art('SongBeads',x,s*21.312,z,yaw=-90*s,r=59)
                    if n and (j in (0,3) or (j+n)%3):
                        art('SongSilkScreen',x,s*25.111,z,yaw=-90*s,r=130,
                            scale=(1.,.957,1.),solid=(.147,3.697,3.812))
                    if j in (0,3):
                        art('MoonPhoenix',x,s*21.985,z,h=1.67,yaw=-90*s,r=61)
                        self.w.lamp(f.site(x,s*21.915,z+1.086),(1.,.381,.133),116.,3.911)
                    if not passage:
                        self.w.lamp(f.site(x,s*16.962,z+2.639),(1.,.437,.19),147.,4.533)
                for x in [x0+4.128,x1-4.128,x0+8.]:
                    art('SongSilkScreen',x,s*23.161,z,yaw=0.,r=76,scale=(1.,.943,1.),
                        solid=(.137,3.668,3.874))
                end=x0 if x0<90. else x1
                art('RedStand',end+(1. if x0<90. else -1.),s*23.019,z,1.682,-90.*s,r=57)
                self.w.lamp(f.site((x0+x1)*.5,s*19.722,z+2.86),(1.,.456,.187),301.,5.262)
                if private:
                    i,j,k=slot
                    assert len(self.bowls)-k==4
                    del self.w.rows[i:]
                    del self.guests[j:]
                    del self.bowls[k:]
        for s,k,b in [(1,'Runner',-.1),(-1,'Hostess',.1)]:
            self.folk(73.249,s*19.55+b,f.level(1),0.,k,'Tasting',path=(31.135,0.,0.))
    def welcome(self):
        def station(key,line,name,verb,body,x,t,a,z=f.HIGH,d=1.36,reach=126.,post='Attendant'):
            u,v=polar(x,t,a,d)
            self.folk(x,t,z,a,body,post,key=key,line=line,who=name,call=verb,mark=f.site(u,v,z),face=a+180,reach=reach)
        # The first two tables share one bill. The student who takes
        # a letter out of his sleeve is sitting across from the tutor.
        master=next(n for n in self.guests if n['body']=='RiverElder' and n['p'][0]<78.
                    and abs(n['p'][1]-f.Y+2.83)<.01 and n['p'][2]==f.level(0))
        master.update(key='Master',line=159,who='许先生',call='和许先生聊聊他的学生',
                      mark=f.site(76.611,-3.376,f.HIGH),face=24.,reach=122.)
        # One welcome per level. Keep the narrow servers' lanes open.
        station('Door',155,'迎客郎','打听哪儿能看见灯船','GateClerk',71.171,2.574,196)
        station('Song',156,'晚晴','问晚晴今晚唱什么','Embroiderer',99.063,4.566,188.,d=1.19)
        station('Hired',157,'酒博士','打听今晚谁做东','Baker',73.162,-5.105,84.,d=1.312)
        station('Noodles',158,'卢嫂','听卢嫂说门口的客人','Herbalist',75.19,-8.787,32.,d=1.183)
        station('River',160,'船户娘子','问船家爱坐哪儿','SilkDyer',67.194,20.923,-91.,f.level(1),1.214)
        station('Way',161,'走堂','打听连廊的走法','Runner',89.72,-18.087,-87.,f.level(1),1.191)
        station('Tree',162,'栽树的婆婆','听婆婆说这株树','Matron',112.466,-4.41,293.,d=1.315)
        station('Hill',163,'看灯人','问灯市的方向','Hauler',44.423,5.326,39.,f.level(0)-f.PLINTH,1.153)
        station('Window',164,'采菱','听采菱说水上的人家','Hostess',20.164,11.278,59.,0.,1.31)
    def bake(self,check=False):
        self.hall()
        self.lofts()
        self.wings()
        self.welcome()
        from wine_garden import terrace_people
        terrace_people(self)
        import wake_runtime
        wake_runtime.vendors(self)
        import blaze_street
        blaze_street.cast(self)
        from silk_cast import station
        self.number-=4
        station(self)
        self.guests.sort(key=lambda c:({'Soloist':0,'Strings':1,'Tasting':2}.get(c['job'],3),c['p'][2]))
        data=dict(tables=self.number,guests=self.guests)
        print('BIAN wine',self.number,'tables',len(self.guests),Counter(p['job'] for p in self.guests))
        dest=f.ROOT/'Content/River/Data/Diners.json'
        payload=(json.dumps(data,ensure_ascii=False,indent=1)+'\n').encode()
        if not check:
            dest.write_bytes(payload)
            return
        if dest.read_bytes()!=payload:
            raise ValueError('Diners.json does not match the seating plan')
        stems={r['model']:set(r['targets']) for r in json.loads((f.ROOT/'Design/Stem.json').read_bytes())}
        clearance=json.loads((f.ROOT/'Design/StemClearance.json').read_bytes())
        grips=Counter((p['body'],p['job']) for p in self.guests if p['job'] in ('Salute','Soloist'))
        for name,job in sorted(grips):
            root=f.ROOT/'Content/River/People'/name
            for asset in [root/'MienStem'/f'SK_{name}MienStem.uasset',root/'Flow/Moves'/f'{name}{job}.uasset']:
                if not asset.is_file():raise FileNotFoundError(asset)
            if not {'Part','Blink'}<=stems.get(name,set()) or name not in clearance:
                raise ValueError(f'{name} needs expression targets and a grip check')
        print('BIAN grips',sum(grips.values()),'actors',len(grips),'combinations')
def author(w):Banquet(w).bake()
if __name__=='__main__':
    from quarter_plan import Ward
    import sys
    Banquet(Ward()).bake(check='--check' in sys.argv)
