"""The lists below also drive the 3-D signs and the merchant positions.
Coordinates are in metres, local X looks out across the street.
"""
from math import sin,cos,hypot,atan2,degrees
from quarter_plan import polar
from shadow_lane import BED,NOOK

# shop id, sign, location, angle, silhouette, furnishings
LOTS=[
    ('Serpent','白蛇药局',-199.526,12.68,BED,180,1,'apothecary'),
    ('Smith','夜磨刀',-199.526,22.23,BED,180,0,'blade'),
    ('Fathom','无主典当',-199.526,31.74,BED,180,2,'pawn'),
    ('Honey','蜜煎果子',-199.526,41.31,BED,180,1,'dining'),
    ('Eel','姜辣鱼',-199.526,51.06,BED,180,0,'dining'),
    ('Ferry','泊月酒家',-235.366,11.78,BED,0,2,'wine'),
    ('Silk','纸衣铺',-235.366,21.34,BED,0,0,'silk'),
    ('Veil','百戏面具',-235.366,30.83,BED,0,1,'masks'),
    ('Lotus','莲花灯',-235.366,40.17,BED,0,0,'fire'),
    ('Votive','寄灯处',-235.366,57.18,BED,0,1,'fire'),
    ('Silence','琵琶巷',-250.486,-4.66,NOOK,0,1,'silk'),
    ('Pearl','绛珠楼',-250.486,4.84,NOOK,0,0,'bower'),
    ('Red','红绡房',-250.486,14.23,NOOK,0,0,'bower'),
    ('Frost','白露堂',-250.486,23.72,NOOK,0,1,'wine'),
    ('Leaf','沉香苑',-250.486,33.42,NOOK,0,0,'pawn'),
    ('Wind','风月歌馆',-250.486,42.97,NOOK,0,0,'bower'),
    ('Paper','纸轿行',-250.486,52.45,NOOK,0,1,'silk')]
STANDS=[
    (-211.89,-2.46,40.,2),(-211.37,11.83,2.7,1),(-211.92,18.42,-7.4,0),
    (-212.96,31.48,3.6,2),(-211.38,38.54,-8.4,1),(-211.24,55.29,10.36,0),
    (-225.92,-4.,126.,0),(-225.57,14.,187.,1),(-225.34,31.32,171.,0),(-225.51,39.06,183.,2),
    (-225.05,57.03,185.,0),(-231.11,-7.33,90.,2),(-245.66,60.248,-81.,1)]
MASKS=['LotusLark','RushFox','PitchOwl','SnowCat','LakeHare','RedDeacon']

class Ground:
    def __init__(self,w,x,y,z,turn=0):
        self.w=w;self.x=x;self.y=y;self.z=z;self.a=turn
    def pos(self,x,y,z):
        return (*polar(self.x,self.y,self.a,x,y),self.z+z)
    def bay(self,k,x,y,z,h=0.,a=0.,s=(1.,1.,1.),r=45.,shadow=False,pitch=0,roll=0):
        self.w.bay(k,self.pos(x,y,z),self.a+a,s,h,r,shadow,pitch,roll)
    def shape(self,x,y,z,dx,dy,dz,view=False,a=0):
        self.w.solid(self.pos(x,y,z),(dx,dy,dz),self.a+a,view=view)
    def lamp(self,x,y,z,lm=169.,r=4.783,c=(1.,.277,.061)):
        self.w.lamp(self.pos(x,y,z),c,lm,r)

def hall(w,row):
    k,label,x,y,z,angle,form,purpose=row
    r=Ground(w,x,y,z,angle)
    if k in ['Silk','Lotus']:
        # Low stalls leave view corridors across the roofs from the tier above.
        for s in [-1,1]:
            r.bay('DuskHood'+str(1 if s<0 else 2),.317,2.284*s,.027,r=64,shadow=True,s=(1.52,.981,.95))
            r.shape(-1.51,2.284*s,1.41,.27,4.54,2.903,True)
            r.shape(.281,2.284*s,2.786,4.02,4.567,.401,True)
            r.shape(1.819,4.391*s,1.47,.239,.219,2.93,True)
            r.bay('DuskDesk',1.46,2.193*s,.031,r=44)
            r.shape(1.46,2.193*s,.469,1.02,3.146,.924)
            for i in range(4):
                key=MASKS[(i+3*s)%len(MASKS)] if k=='Silk' else 'FeastCup'
                r.bay(key,1.386,(1.441+.519*i)*s,.938,.343,a=19*cos(i),r=33)
            r.bay('TallowRack',-.087,3.316*s,.041,.72)
            r.bay('TempleHood',2.186,4.372*s,2.06,.714)
            r.lamp(1.268,2.223*s,1.932,176.,4.315,(1.,.22,.068))
        r.bay('Dusk'+k+'Sign',2.292,0,2.467,r=51,s=(.836,.813,.84))
        r.bay('WineVat',-1.984,-3.779,.024,1.041,a=-13)
        r.bay('WineVat',-2.172,-2.993,.031,.733)
        r.lamp(-2.519,-.042,4.478,337.,6.493,(.316,.776,1.))
        return r
    r.bay('DuskManor'+str(form),0,0,0,r=85,shadow=True)
    r.bay('Dusk'+k+'Sign',2.724,0,3.,r=49)
    r.shape(-2.471,0,1.84,.237,8.627,3.746,True)
    r.shape(0,0,4.476,5.331,8.587,1.712,True)
    for s in [-1,1]:
        r.shape(0,s*4.178,1.836,5.215,.189,3.764,True)
        r.shape(2.464,s*3.533,1.79,.312,1.189,3.65,True)
        r.shape(2.49,s*1.574,1.83,.342,.364,3.77,True)
        r.shape(-1.917,s*1.929,1.294,.832,3.57,2.622,True)
        if s<0 and purpose=='apothecary':
            r.bay('GourdRack',-1.89,s*1.913,.033,2.746)
        elif s>0 and purpose=='blade':
            r.bay('DuskIron',-1.971,s*1.912,.034,s=(1.,1.259,1.268))
        elif s<0 and purpose in ('masks','fire'):
            for i in range(4):
                for j in range(3):
                    r.bay(MASKS[(i+j*4)%6] if purpose=='masks' else 'DawnLight',-2.147,s*(.462+i*.746),.635+j*.648,.521,0,r=38)
        else:r.bay('DuskWard'+str(1 if purpose in ('blade','pawn','apothecary') else 0),-1.912,s*1.923,.036)
        r.bay('DawnLight',-.64,s*2.908,2.054,.994,r=41)
        r.bay('DuskShrine',2.824,s*3.784,.033,r=38)
    if x<-232 and z==BED:
        r.lamp(-3.78,.533,5.29,278.,5.337,(1.,.341,.137))
        for s in [-1,1]:r.bay('TallowRack',-2.993,s*3.016,.037,.668)
    r.lamp(.426,-.253,2.473,387.,5.744,(1.,.535,.227))
    r.lamp(3.861,3.178,2.569,163.,4.821,(1.,.16,.042))
    r.lamp(3.343,-1.29,5.37,195.,5.421,(1.,.263,.062))
    if purpose in ['wine','bower','dining']:
        # The inside aisle leads from both the centre and the left-hand door.
        for s in [-1,1]:
            if purpose=='bower' and s<0:continue
            r.bay('DuskDesk',.11,s*2.814,.036,a=90,s=(.721,.651,.943))
            r.shape(.11,s*2.814,.464,2.032,.679,.86)
            r.bay('TableStill' if purpose!='bower' else 'PeachTray',-.282,s*2.771,.884,.217 if purpose!='bower' else .356,a=7*s)
            r.bay('CenserBird' if purpose=='bower' else 'DuckPlatter',.487,s*2.79,.884,.342 if purpose=='bower' else .132,a=19*s)
        r.bay('WineVat',1.794,3.39,.036,.961,-25)
        r.bay('WineVat',1.397,3.689,.036,.566,46)
        r.shape(1.738,3.443,.389,.683,.721,.818)
        if purpose=='bower':
            r.bay('DuskVeil',1.637,0,.039,r=43)
            if row[0]=='Pearl':
                r.bay('SongStool',-.623,-.79,.037,r=48)
                r.shape(-.623,-.79,.2845,.365,.45,.495)
                r.bay('SongStool',2.221,2.298,.037,a=-123,r=48)
                r.shape(2.221,2.298,.2845,.365,.45,.495,a=-123)
                r.lamp(3.14,2.248,2.39,138.,3.954,(1.,.553,.302))
            r.bay('TeaScreen',-1.256,-2.534,.035,2.376,a=13)
            r.shape(-1.256,-2.534,1.09,.444,2.236,2.223,True,13)
            r.bay('RushFiddle',-1.211,-3.343,.041,.56,a=6,pitch=62)
            r.bay('BloomUrn',.822,-3.356,.046,1.169,a=14)
            r.shape(.83,-3.35,.48,.691,.691,.944)
            r.lamp(.79,-1.826,1.2,77.,3.216,(1.,.077,.065))
        elif purpose=='wine':
            r.bay('TempleHood',2.803,-3.691,1.617,.638,a=16)
            r.bay('WineMark',3.617,-2.497,1.98,.772,r=45)
    else:
        r.bay('DuskDesk',1.429,.326,.036)
        r.shape(1.429,.326,.45,.938,3.137,.92)
        r.bay('CoinString',1.578,.317,.929,.086,a=33,r=32)
        # Pairs of offerings share one wax-and-copper casting.
        r.bay('DuskShrine',-1.036,3.521,.033,r=43)
        if purpose=='apothecary':
            r.bay('PearlSerpent',3.147,-2.74,2.973,1.885,r=72)
            r.bay('InkFlask',1.323,-.342,.922,.378)
            r.bay('CenserBird',1.45,1.421,.921,.452)
            r.bay('LimePot',.63,3.531,.036,.816)
            r.lamp(3.98,-2.021,3.229,203.,4.42,(.074,1.,.539))
        if purpose=='blade':
            r.bay('BladeCase',1.386,1.137,.926,.426,90)
            r.bay('DuskIron',-.104,-3.52,.033,a=90)
            r.shape(-.104,-3.52,1.014,2.41,.426,2.08)
            r.bay('PicketBrazier',3.612,3.417,.031,.943)
        if purpose=='pawn':
            r.bay('PledgeBox',1.394,1.401,.921,.453)
            r.bay('BrokenOath',1.41,-.254,.928,.243)
            r.bay('JadeChime',.113,-3.029,.039,1.294)
            r.shape(.113,-3.029,.649,1.128,1.377,1.286)
        if purpose in ('silk','masks'):
            for i in range(5):
                r.bay(MASKS[(i+form)%6],1.362,-.34+i*.438,.927,.311,a=15*cos(i))
            r.bay('DuskVeil',2.333,0,0,s=(.82,.97,.912),r=41)
        if purpose=='fire':
            for j in range(3):r.bay('FeastCup',1.49,-.118+.735*j,.932,.369)
            r.bay('FineTripod',-.225,.845,2.128,1.014)
    return r

def stalls(w):
    for j,(x,y,a,code) in enumerate(STANDS):
        g=Ground(w,x,y,NOOK if x<-239.4 else BED,a)
        g.bay('DuskHood'+str(code),0,0,0,r=66,shadow=True)
        g.bay('DuskDesk',.741,0,0,r=55)
        g.shape(.741,0,.441,.933,3.119,.887)
        g.shape(-1.211,0,1.381,.177,4.576,2.823,True)
        g.shape(.024,0,2.92,2.67,4.76,.364,True)
        for s in [-1,1]:
            g.shape(.96,2.213*s,1.431,.461,.186,2.89,True)
        for row in range(3):
            for i in range(7):
                if code==0:key=MASKS[(i+j+row*3)%6]
                elif code==1:key=['BrokenOath','JadeChime','FineTripod','DawnLight','InkFlask'][(i+j+row)%5]
                else:key=['SnowCat','RushFox','LakeHare','DawnLight'][(i+row*3)%4]
                g.bay(key,-1.041,(i-3)*.609,.731+row*.617,.341+.146*abs(cos(7*i+j*154+row*3)),a=.6*cos(i)*10,r=33)
        if code==0:
            for i in range(4):g.bay(MASKS[(i+3*j)%6],.696,-.674+.598*i,.906,.373,31*cos(i),r=33)
        elif code==1:
            g.bay('CenserBird',.632,-.49,.894,.483,28)
            g.bay('PledgeBox',.733,.783,.894,.557,4)
            g.bay('CoinString',.856,.05,.896,.101,-20)
        else:
            g.bay('InkFlask',.76,-.534,.89,.326,21)
            g.bay('FeastCup',.682,.437,.89,.326)
            g.bay('FineTripod',.866,1.081,.89,.597)
        if code==2:g.bay('TempleHood',1.275,-2.267,1.811,.636)
        g.bay('WineVat',.064,1.782,0,.812,5)
        g.bay('DuskShrine',1.433,-2.04,0,r=39)
        g.lamp(1.026,-.367,1.981,213.,4.301,[(1.,.267,.111),(1.,.462,.186),(.162,.871,.716)][code])

def city(w):
    for row in LOTS:hall(w,row)
    # The three processions read at different depths from the bridge.
    # Borrow the distant skyline slots even in daylight under the hill.
    for j,(x,z,ys) in enumerate([(-205.72,BED,(1.,12.,23.5,34.,44.,54.6)),
            (-229.47,BED,(-2.,9.,20.,31.,43.,54.)),
            (-244.21,NOOK,(3.2,14.,24.5,35.,45.5,56.))]):
        for i,y in enumerate(ys):
            cool=(i+j)%3==1
            w.row('lamp','Grotto',(x,y,z+(5.32 if cool else 4.96)),0,
                  (.163,.689,.96) if cool else (1.,.336,.126),847. if cool else 712.,10.55)
    stalls(w)
    for z,x,y,a in [(BED,-232.318,-3.151,40.),(NOOK,-245.62,54.421,-38.),(BED,-203.68,58.677,9.)]:
        c=Ground(w,x,y,z,a)
        c.bay('MothChair',0,0,.04,2.493,r=68)
        c.shape(0,0,1.066,1.331,1.578,2.331,True)
        for s in [-1,1]:c.bay('DuskShrine',1.,.947*s,0,r=41)
        c.lamp(1.06,.21,1.181,163.,5.393,(1.,.125,.059))
    # A line is hung between real posts at both ends. Use one set of
    # fittings and two spans, including festoons above the canal itself.
    def hang(x,y,u,v,z,h,cloth=False):
        a=degrees(atan2(v-y,u-x))
        for cx,cy,o in [(x,y,a),(u,v,a+180.)]:
            w.bay('DuskStandard',(cx,cy,z),o,(.96,.96,h/5.637),r=63)
            w.solid((cx,cy,z+h*.5),(.232,.232,h),o)
        w.bay('DuskPennants' if cloth else 'DuskCord',(.5*(x+u),.5*(y+v),z+h),a-90,(1.,hypot(v-y,u-x)/10.,.924),r=68,shadow=False)
    for i,y in enumerate([-1.314,10.272,16.019,28.79,35.11,43.418,53.117,59.079]):
        u=1.771*cos(i*3.495)
        hang(-232.116,y,-223.197,y+u,BED,5.371+.6*sin(2*i),i%4==2)
        hang(-247.31,y-.32,-240.301,y+u,NOOK,4.909+.317*sin(i),i in [1,2,5])
        if i:hang(-203.077,y+.774,-215.913,y-u,BED,5.887+.473*cos(i),i in (1,5))
        if i in (1,3,5,7):
            hang(-223.104,y+1.86,-215.864,y+2.71,BED,6.88+.507*sin(i),i==5)
    for j,cy in enumerate([9.44,20.49,28.102,38.31,51.23,58.112]):
        w.lamp((-241.43,cy+1.294,NOOK+3.388),(1.,.339,.097) if j%2 else (.14,.73,.865),379.,6.21)
        w.bay('TallowRack',(-240.28,cy,NOOK+.031),21*j,h=.598,r=34,shadow=False)
    for j,cy in enumerate([10.2,28.85,55.2]):
        w.lamp((-213.61,cy,BED+5.166),(1.,.201,.076),393,7.19)
        w.lamp((-227.31,cy-2.8,BED+5.41),(1.,.217,.065),259,7.1)
