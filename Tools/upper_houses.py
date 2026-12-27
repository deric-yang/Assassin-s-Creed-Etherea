"""Upper floors of the five houses. No random rooms or copied dining bays.
The three trades differ in entrances, partitions, materials, light, idle
business, things the player can do, and people the player can speak with.
Metres above each floor except where specified. Positive X faces inland.
"""
from math import atan2,degrees
import wine_lane as f
import upper_cast as cast
from silk_cast import CUP
from quarter_plan import polar

GOLD=(1.,.557,.241)
PINK=(1.,.281,.179)
RICE=(1.,.724,.526)
JADE=(.437,.932,.843)
BLUE=(.391,.693,.971)

class House:
    def __init__(self,b,n):
        self.b=b
        self.w=b.w
        self.n=n
        self.z=f.level(n)

    def light(self,x,t,h,lm,r,hue=GOLD):
        self.w.lamp(f.site(x,t,self.z+h),hue,lm,r)

    def block(self,key,x,t,dx,dy,dz,a=0.,cam=False,base=0.):
        self.w.solid(f.site(x,t,self.z+base+dz*.5),(dx,dy,dz),a,view=cam,name='Song'+key)

    def art(self,key,x,t,h=0.,a=0.,up=0.,hit=None,r=43,stretch=(1.,1.,1.),cam=False,shadow=True):
        self.b.decor(key,x,t,self.z+up,h,a,r,stretch,hit,shadow,cam)

    def gate(self,key,x,t,a=0.,wide=3.084):
        self.art(key,x,t,a=a,r=64)
        for s in (-1.,1.):
            self.block('Jamb',*polar(x,t,a,0.,s*(wide*.5-.124)),.229,.244,3.823,a)

    def label(self,key,x,t,a=0.,up=3.419):
        self.art(key,x,t,a=a,up=up,r=56,shadow=False)

    def wall(self,x,t,w=4.,a=0.,key=None):
        if not key:key='RougePanel' if self.n==2 else 'MistPanel'
        self.art(key,x,t,a=a,hit=(.168,w-.02,3.955),r=59,stretch=(1.,w/4.,1.),cam=True)

    def drape(self,x,t,a=0.,s=1.):
        self.art('SongBeads',x,t,a=a,r=49,stretch=(1.,s,1.))

    def stool(self,x,t,a,guest=None,job='Gallery',size=1.):
        self.art('SongStool',x,t,a=a,r=32,stretch=(size,)*3,hit=(.361*size,.451*size,.495*size))
        if guest:self.b.folk(x,t,self.z,a,guest,job,size)

    def stand(self,x,t,a,name,h):
        self.art('RougeStand',x,t,a=a,hit=(.514,.511,.716))
        self.art(name,x,t,h,a,up=.716,r=28)

    def lamps(self,x,t,h=1.061,lm=183.,colour=GOLD):
        self.art('GoldLamps',x,t,h,a=0.,up=3.925-h,r=42,shadow=False)
        self.light(x,t,3.925-h*.617,lm,4.61,colour)

    def candle(self,x,t,h=.787):
        self.art('RougeCandle',x,t,up=h,r=26,shadow=False)
        self.light(x,t,h+.579,78.,2.619,PINK)

    def platter(self,x,t,a=0.,pair=False):
        self.b.table(x,t,self.z,2 if pair else 3,a,pair)

    def floor(self,x,t,d,w,h=cast.STAGE):
        self.w.floor(x-d*.5,x+d*.5,f.Y+t-w*.5,f.Y+t+w*.5,self.z+h,h,False,'BowerDais')

    def stairs(self):
        ways=['','TheatreWay','HouseWay','CisternWay']
        for j,(x,s)in enumerate(((86.6,-1),(91.4,1))):
            # Two arrivals and two departures. The last landing has no flight up.
            if self.n:
                self.label(ways[self.n],x,s*10.721,90.)
                self.light(x,s*9.297,3.13,421.,5.89,[None,GOLD,PINK,JADE][self.n])
            if self.n<3:
                a=74.14 if j==0 else 104.18
                self.art('HouseDirectory',a+1.421*(-s),s*9.693,a=-90.*s,hit=(.44,.914,2.194),r=41)
                self.light(a+.849*(-s),s*9.061,2.458,174.,3.895,RICE)

    def feather(self):
        # The central rostrum is visible from the stair by the kitchen
        # and from the other two levels. The cross aisle is free below it.
        art=self.art
        h=cast.STAGE
        art('SpringDais',97.51,-9.475,a=90.,r=68)
        self.floor(97.51,-9.475,8.125,2.947)
        for x in (93.544,101.476):self.block('Curtain',x,-9.45,.207,2.653,3.746,cam=True)
        self.block('Plumage',97.51,-10.861,7.862,.115,3.717,cam=True)
        art('PhoenixDance',97.51,-10.557,1.783,90.,up=1.857,r=57)
        guest=cast.PARTS['SpringPulse']
        art('SpringDrum',*polar(guest.x,guest.y,guest.angle,.524),a=guest.angle,up=h,
            hit=(.621,.615,.84))
        for x in [94.794,97.51,100.468]:
            self.light(x,-7.888,2.616,436. if x==97.51 else 337.,4.331,RICE)
        self.light(97.51,-9.987,3.687,173.,3.837,GOLD)
        self.gate('SpringGate',92.014,-7.158,180.,3.04)
        self.label('SpringSeat',97.498,-4.358,90.,3.634)
        # Fan-shaped, staggered seats point to the dancer, with a clear
        # central aisle. View from the lower hall still sees the railing.
        audience='Merchant Matron Hostess Fisher GateClerk InkMaster Baker SilkDyer Potter Embroiderer RiverElder Runner'.split()
        for i,d in enumerate([1.41,2.477,3.477]):
            for side in (-1.,1.):
                for row in (0,1):
                    x=97.51+side*(d-row*.371)
                    t=(-4.856 if row==0 else -3.415)-.108*i
                    a=degrees(atan2(-9.38-t,97.573-x))
                    self.stool(x,t,a,audience.pop(),size=[.968,1.,1.021][(row+i+int(side))%3])
        self.light(97.51,-4.327,2.896,391.,6.568,GOLD)
        art('VermilionGong',105.132,-2.376,2.328,177.,hit=(.643,1.792,2.265))
        art('BronzeBells',105.07,.77,2.023,180.,hit=(.511,3.037,1.961))
        self.b.folk(103.935,2.817,self.z,-44.,'Woodworker','Listen')
        self.label('SpringBell',104.646,.297,180.)
        self.lamps(103.504,-.638,1.17,379.)
        # Silk hanging, a collection of wind instruments and a high shelf
        # for the gold crown. These can all be seen from the stairwell.
        self.wall(82.598,-10.8,3.842,90.,'SilkCrane')
        self.wall(78.363,-10.8,3.846,90.,'SilkPlumage')
        self.drape(80.493,-9.439,0.,.747)
        art('GreenChimes',82.563,-10.539,1.649,90.,up=1.891)
        art('SongSideboard',78.368,-10.239,a=90.,hit=(.478,3.73,3.55))
        art('RougeTray',82.538,-9.728,a=90.,hit=(.694,2.055,.787))
        for i,key in enumerate(('TigerSheng','PeacockSequin','TigerSheng')):
            art(key,81.859+i*.68,-9.718,(.791,1.071,.756)[i],90.+(1-i)*27.,up=.787)
        self.label('SpringStrings',82.518,-8.131,90.)
        self.light(81.239,-8.839,2.343,349.,5.637,RICE)
        self.platter(91.042,-9.575,90.,True)
        self.lamps(91.124,-9.514)
        # Small ensemble on the opposite side plays towards the banquet.
        self.wall(72.407,-.117,4.113,0.,'SilkBlossom')
        for t in (-2.351,2.351):
            art('GoldLamps',73.617,t,1.127,180.,2.756)
            self.light(73.584,t,2.631,271.,4.82)
        art('QuailCage',72.974,-1.418,1.671,0.,up=2.245)
        art('MoonPhoenix',72.978,1.245,1.733,0.,hit=(.411,.381,1.632))
        for i,x in enumerate((78.36,82.639,86.813,95.414,99.672)):
            if i<3:
                self.platter(x,9.577,90.,True)
                self.drape(x,8.22,-90.,.951)
                self.lamps(x,9.39,.969,177.)
            else:
                self.wall(x,10.875,3.983,-90.,'SilkLotus' if i==3 else 'SilkCrane')
                art('SpringDrum',x-.74,9.517,a=-90.,hit=(.628,.628,.846))
                self.stand(x+.697,9.76,-90.,'PeacockSequin' if i==3 else 'TigerSheng',1.19)
                self.lamps(x,8.641,1.01,218.,BLUE)
        self.b.folk(97.411,9.573,self.z,13.,'Musician','Listen')
        self.practice()

    def practice(self):
        art=self.art
        art('SpringPractice',63.645,-20.18,r=61)
        self.floor(63.645,-20.18,3.713,7.721)
        self.block('StageRear',61.911,-20.18,.219,7.818,3.697,cam=True)
        self.light(65.384,-20.193,2.812,562.,6.441,RICE)
        for x,t,a,k in [(67.573,-21.98,151.,'Musician'),(67.958,-20.662,173.,'Traveller'),
                         (67.922,-19.256,-161.,'Embroiderer'),(67.586,-17.976,-145.,'Matron')]:
            self.stool(x,t,a,k)
        art('SpringDrum',63.655,-23.112,hit=(.59,.59,.821))
        art('VermilionGong',63.15,-17.099,1.795,9.,up=.165,hit=(.486,1.474,1.765))
        self.wall(69.457,-17.066,3.674)
        self.wall(69.457,-23.27,3.717)
        self.label('TheatreWay',69.468,-20.156)
        self.platter(72.05,-23.273,0.,False)
        art('SilkHorse',75.619,-24.531,2.041,101.,hit=(.596,1.678,1.901))
        art('PowderBox',75.978,-23.705,.369,112.)
        self.lamps(71.321,-19.366,1.023,262.)
        self.lamps(72.125,-23.148)
        # Rear stair leads directly to the costume store.
        self.label('SpringWardrobe',104.172,-15.411,90.)
        for x in [101.096,104.977,108.992,112.956]:
            self.wall(x,-25.015,3.872,90.,'SilkPlumage' if x>107. else 'SilkLotus')
        for i,x in enumerate([100.79,103.239,105.743]):
            art('SilkHorse',x,-24.374,2.32-i*.159,90.,hit=(.703,1.696,1.926))
            self.stand(x,-23.298,96.-i*9.,('PowderBox','SilverCenser','PeacockSequin')[i],(.367,.226,.793)[i])
        for i,t in enumerate([-22.63,-17.408]):
            art('LotusBoudoir',113.848,t,2.132,180.,hit=(1.27,2.247,2.07),cam=True)
            self.stool(112.694,t,0.)
            art('CopperWash',113.39,t+1.62,1.131,174.,hit=(.529,.572,1.076))
            self.light(111.854,t,2.268,392.,5.367,RICE)
            art('RobeLine',110.196,t,2.418,23.-i*46.,hit=(.526,1.81,2.193),cam=True)
        art('RougeDesk',101.037,-16.311,a=-90.,hit=(.711,2.21,.928))
        for x,k,h in [(100.347,'SilverCenser',.212),(100.976,'PeacockSequin',.739),(101.791,'JadePillow',.235)]:
            art(k,x,-16.331,h,-82.,.928)
        self.b.folk(105.231,-21.741,self.z,-71.,'Hostess','Listen')
        self.b.folk(111.181,-19.773,self.z,31.,'SilkDyer','Attendant')
        self.lamps(104.128,-21.431,1.226,414.)
        self.lamps(102.112,-17.435)
        # South bridge: a string rehearsal and a small patron's banquet.
        self.label('SpringStrings',74.166,15.487,90.)
        for i,t in enumerate([17.469,20.258,23.038]):
            self.b.dulcimer(66.64,t,self.z,('Matron','SilkDyer','Embroiderer')[i])
            self.lamps(65.237,t,.943,187.)
            self.stool(63.266,t,-12.+i*9.,('Baker','Fisher','Runner')[i])
        for x in (70.365,73.789):
            self.platter(x,23.066,0.,False)
            self.lamps(x,22.995)
        art('GreenChimes',61.485,20.293,2.614,0.,up=.782)
        self.wall(61.24,20.293,5.169,0.,'SilkCrane')
        art('QuailCage',69.451,16.462,1.646,10.,2.261)
        art('QuailCage',70.629,16.469,1.482,10.,2.412)
        self.label('SpringSeat',104.139,15.57,90.)
        for x,t in ((101.527,22.98),(105.782,22.86),(111.923,22.79),(111.923,17.186)):
            self.platter(x,t,90.,False)
            self.lamps(x,t,1.081,224.)
        self.wall(108.819,17.089,3.629,0.,'SilkBlossom')
        self.wall(108.819,23.303,3.629,0.,'SilkPlumage')
        art('BronzeBells',106.958,16.108,1.721,90.,hit=(.406,2.501,1.681))
        for s in [-1,1]:
            for j,x in enumerate([80.91,85.642,90.352,95.053]):
                art('GoldLamps',x,21.27*s,1.091+(.197 if j%2 else 0),90.*s,up=2.631,r=42,shadow=False)

    def rouge(self):
        # The original chamber in Cloud stays open. The other crossing leads
        # past the wine service into a newly partitioned flower house.
        art=self.art
        self.label('RougeLute',74.124,-11.434,90.)
        self.label('RougeHouse',104.133,11.393,-90.)
        for t in (-1.,1.):
            for x in (74.139,104.184):
                self.lamps(x,t*4.01,1.219,258.,PINK if x>80 else GOLD)
        self.wall(72.459,0.,5.927,0.,'SilkCrane')
        for t in (-2.236,2.236):
            art('PeonyClump',73.064,t,1.664,-12.*t,hit=(.411,.49,1.181))
        art('QuailCage',73.15,0.,1.87,36.,2.063)
        # Bookended conversation spots, between the two doorways. No
        # copied banquet tables in any of the nine bays on this floor.
        for s,x,facet in [(-1,78.344,'SilkLotus'),(-1,82.61,'SilkPlumage'),
            (-1,91.11,'SilkBlossom'),(-1,95.407,'SilkCrane'),(-1,99.616,'RougePanel'),
            (1,78.366,'RougePanel'),(1,82.657,'SilkLotus'),(1,86.91,'SilkBlossom'),
            (1,95.392,'SilkCrane'),(1,99.644,'RougePanel')]:
            self.wall(x,10.811*s,4.042,-90.*s,facet)
        for x,s in [(80.485,-1),(84.742,-1),(89.112,-1),(97.463,-1),(76.26,1),(84.799,1)]:
            self.drape(x,s*9.471,0.,.774)
        # Keep the wine nook's beads against the wall. From the final tread
        # the edge of a full width hanging covered the innermost character.
        self.drape(97.589,9.847,0.,.448)
        # A duet in the first bay and a curtained writers' alcove beyond.
        for x,s,a,body in [(77.964,-1,54.,'Merchant'),(81.837,-1,34.,'Fisher'),
            (86.91,1,-55.,'Potter'),(91.13,-1,102.,'SilkDyer')]:
            art('RougeCouch',x,s*9.946,a=-s*90.,hit=(.88,2.329,.495))
            self.b.folk(x,s*9.876,self.z,a,body,'Anecdote')
            self.stand(x+.969,s*8.758,-90.*s,'SilverCenser',.194)
            art('RougeCarpet',x,s*9.326,a=90.,stretch=(.872,.987,1.),shadow=False)
            self.lamps(x,s*8.447,1.079,211.,PINK)
        self.b.folk(79.672,-8.373,self.z,-126.,'Embroiderer','Attendant')
        self.b.folk(83.638,-8.671,self.z,-151.,'InkMaster','Listen')
        self.b.folk(92.119,-9.513,self.z,-119.,'Hostess','Listen')
        art('LotusBoudoir',95.429,-10.061,1.96,90.,hit=(1.14,2.064,1.861),cam=True)
        self.stool(95.446,-8.85,-90.)
        self.lamps(94.447,-8.371,1.193,281.)
        art('RobeLine',99.67,-9.713,2.24,62.,hit=(.614,1.699,2.19))
        art('SilkHorse',99.68,10.242,2.33,-90.,hit=(.682,1.792,2.196))
        art('PapercutShell',99.58,-10.63,1.814,90.,up=1.663)
        self.stand(100.737,8.911,-128.,'IrisTowels',.348)
        self.lamps(99.3,8.746)
        art('RougeDesk',78.39,9.861,a=-90.,hit=(.711,2.21,.928))
        art('PeacockSequin',78.168,9.839,.984,-74.,.928)
        self.candle(79.071,9.856,.928)
        self.b.folk(78.237,8.635,self.z,88.,'Hostess','Listen')
        art('GreenChimes',82.426,10.603,1.763,-90.,1.807)
        art('CopperWash',81.213,9.543,1.191,-21.,hit=(.644,.627,1.142))
        art('RobeLine',83.461,9.268,2.201,-50.,hit=(.619,1.651,2.066))
        self.lamps(81.277,8.628)
        # The water from the wine ewer hits a single, stationary cup.
        g=cast.PARTS['RougeWine']
        r=cast.PARTS['RougeReader']
        def local(d,side=0.):return polar(g.x,g.y,g.angle,d,-side)
        art('RougeTray',*local(1.16),a=g.angle+90.,hit=(1.061,1.679,.787),
            stretch=(1.531,.818,1.))
        art('SilkCup',*local(CUP['SilkWine'][2],CUP['SilkWine'][0]),a=g.angle,up=.787,r=19,shadow=False)
        art('SupperTray',*local(1.213,-.023),.234,g.angle+41.,.787,r=26)
        art('SpringFlask',*local(.825,.327),.367,g.angle+13.,.787,r=26)
        self.candle(*local(1.765,-.309))
        self.b.number+=1
        self.b.bowls.append((*local(1.213),self.z+.863))
        self.stool(r.x,r.y,r.angle)
        self.lamps(95.56,9.864,1.263,262.)
        self.light(94.631,8.271,2.041,191.,4.819,RICE)
        self.label('RougeSummons',98.424,7.242,180.,3.472)
        self.light(97.899,7.23,2.976,181.,3.284,PINK)
        art('GreenChimes',105.344,-.059,2.413,180.,1.117)
        self.wall(105.66,0.,5.939,180.)
        art('RougeCarpet',104.13,8.636,a=0.,stretch=(.871,1.,1.),shadow=False)
        self.lamps(104.241,.113,1.314,336.)
        self.lamps(102.643,10.789,1.139,212.,PINK)
        self.lamps(105.418,10.621,1.03,207.,PINK)
        self.flower()

    def flower(self):
        # Pearl annex. Two chambers with different entrances stand behind
        # the registration table. The parlour faces the lantern bridge.
        art=self.art
        self.gate('RougeGate',104.068,15.293,-90.)
        for u,v in [(99.283,102.63),(105.515,110.812),(110.812,114.625)]:
            self.wall((u+v)*.5,15.364,v-u,-90.,'SilkBlossom' if u<100 else 'SilkPlumage' if u>110 else 'RougePanel')
        for i,x in enumerate([101.229,105.031,108.917,112.787]):
            self.wall(x,25.061,3.872,-90.,('SilkBlossom','RougePanel','RougePanel','SilkLotus')[i])
        for x in (99.287,114.63):
            self.wall(x,17.846,4.977,0.,'SilkLotus' if x<100 else 'SilkCrane')
            self.wall(x,22.658,4.637,0.,'SilkPlumage' if x<100 else 'SilkBlossom')
        # Between the two chambers, a dressing nook and a small bath.
        self.wall(103.841,22.792,4.467,0.,'SilkLotus')
        self.wall(107.317,24.344,1.407)
        self.wall(109.358,23.802,2.467,0.,'SilkCrane')
        self.wall(109.358,19.493,.944)
        self.wall(111.982,19.576,5.145,-90.,'SilkCrane')
        self.wall(100.086,20.552,1.492,-90.)
        self.wall(105.108,20.662,2.668,-90.)
        self.gate('RougeVeil',102.312,20.553,-90.,3.351)
        self.gate('RougeVeil',109.368,21.259,180.,3.351)
        self.label('RougePearRoom',102.302,19.813,-90.,3.11)
        self.label('RougePlumRoom',108.709,21.239,180.,3.091)
        # Desk, ledger, scarlet wooden tags, tea and money by the entrance.
        self.label('RougeStay',105.631,16.993,180.,3.24)
        art('RougeDesk',105.523,17.548,a=-13.,hit=(.682,2.189,.928))
        art('RedTally',105.375,17.143,.374,167.,.928)
        self.candle(105.596,18.312,.928)
        art('SilverCenser',105.313,16.845,.187,209.,.928)
        art('GreenChimes',107.977,15.657,1.886,90.,1.617)
        art('RougeCarpet',104.128,17.211,stretch=(.762,.928,1.),shadow=False)
        art('SongSideboard',101.229,15.782,a=90.,hit=(.486,3.715,3.48))
        art('SilkHorse',99.897,17.757,2.107,3.,hit=(.624,1.661,2.05))
        self.stand(101.563,16.938,73.,'PowderBox',.403)
        art('PapercutShell',99.637,22.421,1.992,0.,1.435)
        self.light(104.17,17.217,2.661,277.,5.43,RICE)
        self.light(106.019,17.134,2.083,175.,3.368)
        self.lamps(101.188,17.077,1.187,237.,PINK)
        self.lamps(107.244,19.323,1.201,341.,GOLD)
        # Two people reclining together in the side parlour.
        sx,sy,a=cast.SEAT
        art('RougeCouch',sx,sy,a=a,hit=(.899,2.335,.495))
        art('RougeCarpet',111.18,17.409,a=90.,stretch=(.91,1.417,1.),shadow=False)
        for x,t,key,h in [(112.377,17.707,'GoldDucks',.281),(109.053,16.701,'SilverCenser',.197)]:
            self.stand(x,t,a,key,h)
        for y in (16.377,18.878):art('TwilightStand',114.037,y,1.983,170.,hit=(.393,.444,1.925))
        art('PeonyClump',113.736,17.634,1.219,174.,hit=(.376,.394,1.164))
        self.light(111.631,17.907,2.185,315.,4.656,RICE)
        self.lamps(110.634,16.806,1.123,241.,PINK)
        self.drape(111.955,19.166,90.,1.288)
        self.drape(108.568,17.261,0.,.922)
        # Deep red bed, lamp under the canopy, fan and slipper stand.
        art('BlossomAlcove',101.389,23.489,2.251,-90.,hit=(2.565,2.093,.632))
        self.block('BedHead',101.384,24.763,2.048,.126,2.114,cam=True)
        self.stool(101.163,21.945,-45.)
        art('RougeCarpet',101.646,21.154,a=90.,stretch=(.806,1.003,1.),shadow=False)
        art('DryShoes',102.064,21.894,.139,-64.)
        art('CopperWash',99.933,21.321,1.048,-31.,hit=(.51,.585,.976))
        self.stand(103.221,22.388,-142.,'SilverCenser',.198)
        art('RougeStand',99.932,22.839,a=-23.,hit=(.515,.505,.716))
        self.candle(99.929,22.838,.716)
        self.lamps(102.864,23.018,1.053,272.,PINK)
        self.light(102.057,20.641,2.39,214.,4.303,RICE)
        # Receiving bench in the anteroom. A folded screen hides the tub.
        art('LotusBoudoir',105.676,24.144,1.915,-90.,hit=(1.073,1.99,1.791),cam=True)
        self.stool(105.58,22.787,91.)
        art('CedarBath',108.243,23.934,.823,-100.,hit=(1.174,1.203,.673))
        art('RobeLine',108.23,22.978,2.064,-96.,hit=(.345,1.417,1.918))
        self.lamps(105.978,21.787,1.13,271.)
        # Pale carved moon gate bed and low gilded table.
        art('IbisAlcove',112.585,23.871,2.574,-90.,hit=(1.943,2.508,.688))
        self.block('BedHead',112.571,24.774,2.494,.127,2.477,cam=True)
        art('RobeLine',114.004,21.192,2.188,178.,hit=(.528,1.63,2.071))
        art('SilkHorse',110.034,24.022,1.874,-9.,hit=(.544,1.461,1.819))
        art('DryShoes',111.565,22.453,.132,183.)
        art('RougeCarpet',111.983,21.693,a=90.,stretch=(.917,1.143,1.),shadow=False)
        self.stand(112.489,20.527,146.,'PowderBox',.393)
        self.lamps(112.898,22.386,1.288,301.,PINK)
        self.light(109.46,20.852,2.173,151.,4.316,RICE)
        self.light(111.389,22.267,1.76,117.,3.52,GOLD)

    def baths(self):
        art=self.art
        self.gate('MistGate',92.861,-7.495,180.,3.224)
        self.label('MistHearth',97.736,-8.807,90.)
        self.label('MistDress',82.33,8.413,-90.)
        self.label('MistRest',79.668,-8.287,90.)
        self.label('MistPrivate',98.792,8.071,-90.,3.367)
        self.label('MistOpen',104.097,-6.423,-90.,3.454)
        # Reception. Behind the basin keeper hang the shoes and oil.
        self.wall(90.917,-10.776,3.911,90.)
        art('RougeDesk',90.43,-8.484,a=90.,hit=(.71,2.204,.928))
        art('PoolHerbs',90.836,-8.491,.191,117.,.928)
        art('SilverCenser',89.736,-8.489,.194,72.,.928)
        art('LeafBowl',90.144,-8.34,.095,121.,.928)
        art('PapercutShell',90.857,-10.475,2.318,90.,1.191)
        self.light(90.193,-7.968,2.492,319.,4.816,RICE)
        self.light(92.634,-8.253,3.208,221.,4.473,JADE)
        # Wood-fired boilers are diagonally staggered. A second set
        # of small kettles cools beside the basket of medicinal leaves.
        for i,x in enumerate([95.287,99.469]):
            self.wall(x,-10.876,4.13,90.)
            h=2.703 if i==0 else 2.126
            art('OrchidKettle',x,-9.837,h,72.+i*36.,hit=(.59*h,.537*h,.764*h),cam=True)
            art('HotStones',x+1.25,-8.85,.523,98.-i*32.,hit=(.54,.541,.416))
            art('CedarBucket',x-1.183,-8.973,.626,61.+i*87.,hit=(.324,.357,.387))
            art('MistBreath',x,-9.778,a=45.,up=h*.913,stretch=(.617,.852,.567),r=29,shadow=False)
            self.light(x,-8.88,.683,114.,3.233,PINK)
            self.light(x,-8.574,2.785,263.,4.146,GOLD)
        self.stand(97.524,-9.598,74.,'PoolHerbs',.127)
        # Long communal pool. Only the lip, back rest and wood stairs
        # collide. Both getting in and climbing out use the same treads.
        cx,cy=104.211,0.
        art('MistBasin',cx,cy,r=49)
        self.block('BathWall',cx+1.056,cy,.297,7.82,1.)
        self.block('BathWall',cx-1.056,cy,.297,7.82,1.)
        self.block('BathSeat',cx+.71,cy,.494,7.165,.497)
        for s in [-1.,1.]:
            self.block('BathRim',cx,cy+3.79*s,1.87,.26,1.)
        self.block('BathBottom',cx,cy,1.87,7.29,.073)
        art('MistDischarge',cx+1.068-.325,-1.536,up=1.489,r=34,shadow=False)
        for j,t in enumerate((-2.661,-1.423,.126,1.849,2.962)):
            art('MistBreath',cx+.169,t,a=j*34.,up=.879,r=29,shadow=False,
                stretch=(1.+.127*j,1.,.89+.164*(j%2)))
        for t in [-2.453,2.507]:
            self.light(104.143,t,2.728,277.,5.829,JADE)
            art('GoldLamps',104.212,t,.954,180.,2.943,shadow=False)
        # Lattice behind the steam, with one sculpted waterspout per bay.
        for i,t in enumerate([-2.093,2.093]):
            self.wall(105.679,t,4.162,180.)
            art('MistCorbel',105.232,t,a=180.,up=.979,r=38)
            art('BathDragon' if not i else 'MagnoliaPlinth',105.232,t,.827,180.,2.019)
        self.light(102.58,.51,2.187,177.,4.919,RICE)
        art('MistSteps',104.155,5.721,a=-90.)
        self.w.slope(f.site(104.155,5.886,self.z),f.site(104.155,4.061,self.z+.991),1.179,.171,
            'BowerStair',False)
        for s in [-1,1]:
            self.block('StepHand',104.155+s*.594,4.925,.085,1.641,1.069,base=.448)
        # Underwater cedar footboard to get out from inside the pool.
        for i in range(3):
            t=2.914+i*.302
            h=.286+i*.254
            self.block('BathStep',104.028,t,1.063,.319,h)
        self.w.slope(f.site(104.028,2.598,self.z+.082),f.site(104.028,3.762,self.z+1.),1.066,.157,
            'BowerStair',False)
        # Test water at the bar. The kettle and the target are animated
        # and positioned from the same spot on the cooper's measure.
        maid=cast.PARTS['MistPour']
        art('MistMeasure',*polar(maid.x,maid.y,maid.angle,CUP['SilkTea'][2],-CUP['SilkTea'][0]),
            hit=(.372,.372,.881))
        art('CedarBucket',104.399,-4.651,.675,7.,hit=(.4,.448,.412))
        art('CraneSteam',105.034,-4.832,1.873,173.,hit=(.365,.452,1.725))
        self.light(103.156,-5.655,2.257,313.,4.506,GOLD)
        # Flower bath, at right angles to the main pool. Folding screens
        # leave a separate approach to the small cedar tubs.
        art('MistOrchid',98.843,9.49,a=90.,hit=(2.639,4.199,.996),r=48)
        art('MistDischarge',97.441,10.389,a=90.,up=1.489,r=29,shadow=False)
        for j,x in enumerate((97.436,98.076,99.751,100.486)):
            art('MistBreath',x,9.497,a=48.*j,up=.873,r=28,stretch=(.923,1.,1.03-j*.048),shadow=False)
        for x in (97.812,99.836):
            self.wall(x,11.016,2.015,-90.)
        art('GreenChimes',98.893,10.714,1.793,-90.,1.874)
        art('RobeLine',96.378,9.284,2.463,13.,hit=(.503,1.613,2.25),cam=True)
        art('RobeLine',101.443,9.457,2.344,-6.,hit=(.476,1.835,2.178),cam=True)
        art('MistRail',101.88,9.391,a=1.,hit=(.421,2.054,1.921))
        art('CedarBath',94.071,9.625,1.117,-64.,hit=(1.45,1.493,.861))
        art('CedarBucket',95.385,8.662,.684,-113.,hit=(.411,.411,.393))
        art('DryShoes',93.66,8.293,.134,-37.)
        art('MistMat',94.757,9.332,a=90.,stretch=(1.,.858,1.),shadow=False)
        self.drape(92.846,9.387,0.,.764)
        self.light(98.259,8.42,2.418,248.,4.72,RICE)
        self.light(100.293,9.667,2.986,177.,4.862,JADE)
        self.lamps(94.748,8.737,1.281,254.)
        self.dressing()

    def dressing(self):
        art=self.art
        # Dressing screens form an oblique path from the smaller stairs
        # round to the broad outer gallery.
        for i,x in enumerate((78.403,82.504,86.677)):
            self.wall(x,10.887,4.074,-90.)
            art('MistMat',x,9.199,a=90.,shadow=False)
            if i==0:
                art('SilkHorse',78.731,10.268,2.039,-90.,hit=(.576,1.654,1.978))
                self.stool(77.33,9.336,-73.)
                art('IrisTowels',77.347,9.312,.303,-73.,.495)
            if i==1:
                art('MallowShelf',82.204,10.195,2.426,-90.,hit=(.843,2.514,2.172),cam=True)
                art('CopperWash',84.161,9.984,1.29,-98.,hit=(.573,.616,1.091))
            if i==2:
                art('RobeLine',87.712,9.456,2.591,-48.,hit=(.647,1.93,2.369),cam=True)
                art('MistRail',86.127,10.336,a=-91.,hit=(.419,2.024,1.92))
                self.stand(85.486,9.582,-81.,'IrisTowels',.319)
            art('DryShoes',x+(.543 if i<2 else -.471),8.521,.123,-46.-82.*i)
            self.light(x,8.643,2.852,261.,5.773,JADE if i%2 else RICE)
        art('RobeLine',80.267,9.24,2.792,-14.,hit=(.594,1.884,2.496),cam=True)
        self.b.folk(81.196,8.968,self.z,43.,'Hostess','Listen')
        # Open-air cooling alcove. Deliberately leave central river sightline.
        for t,a,name in [(-3.989,41.,'CraneSteam'),(4.491,-18.,'PeonyClump')]:
            art(name,72.898,t,1.986,a,hit=(.465,.512,1.87))
            self.light(73.126,t,2.639,272.,4.785,BLUE)
        art('GoldLamps',74.18,-.179,1.042,88.,2.964,shadow=False)
        self.light(74.172,-.19,2.881,234.,5.229,RICE)
        # Sober-up bench, pot of tea, cloth and neck-rest.
        for x in (78.387,82.456):
            self.wall(x,-10.824,3.993,90.)
            art('MistMat',x,-9.475,a=90.,shadow=False)
        art('RougeCouch',79.742,-9.716,a=76.,hit=(.919,2.283,.495))
        art('JadePillow',78.983,-9.973,.182,79.,.496)
        self.stand(78.117,-8.889,96.,'IrisTowels',.369)
        self.stand(81.313,-9.387,99.,'LeafBowl',.167)
        art('SilkTeaStand',83.511,-9.55,a=98.,hit=(.776,.665,.714))
        art('SpringFlask',83.431,-9.676,.389,110.,.714)
        art('SilkCup',83.636,-9.482,a=94.,up=.714)
        self.b.folk(82.697,-10.068,self.z,58.,'Herbalist','Listen')
        self.light(79.17,-8.778,2.219,334.,4.23,RICE)
        self.light(82.366,-9.431,2.841,253.,4.691,JADE)
        art('GreenChimes',79.119,-10.493,1.946,90.,1.651)
        art('PapercutShell',82.659,-10.462,1.726,90.,1.691)

def author(b):
    for n in range(4):
        x=House(b,n)
        x.stairs()
        if n==1:x.feather()
        if n==2:x.rouge()
        if n==3:x.baths()
    cast.station(b)
