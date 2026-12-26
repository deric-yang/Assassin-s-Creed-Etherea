"""The western upper gallery of Fengle House, set out in metres.

The main stair exits at 74.1. Keep an uninterrupted passage through the
curtain to the edge of the stage. Marks are separate from the performers,
particularly the two sides of the private box and the musicians' stools.
"""
import wine_lane as f
from quarter_plan import polar
from math import atan2,degrees,dist
from dataclasses import dataclass

@dataclass(frozen=True)
class Part:
    title:str
    action:str
    x:float
    y:float
    angle:float
    mark:tuple
    portrait:str
    clip:str
    height:float=0.
    rig:str='Musician'

PODIUM=.173
SEAT=.495
TOP=.787
BENCH=(74.038,-24.052,116.)
PATRON=polar(*BENCH,.096,-.124)
# +X in a performer's rest space is to their left.
# The singer sits across both knees, facing the near side of the screen.
LAP=(.046,.273)
SINGER=polar(*PATRON,BENCH[2],LAP[1],-LAP[0])
CAST=[
    Part('梅娘','问梅娘花厅的座次',75.821,-17.122,143.,(74.368,-16.224),'PlumHost','SilkWelcome'),
    Part('绮云','听绮云揭穿客人的小把戏',69.736,-23.326,180.,(69.652,-22.121),'SaffronPour','SilkWine'),
    Part('鹭娘','问鹭娘如何跟上舞步',62.413,-16.861,-16.,(63.675,-16.722),'HeronLute','SilkLute',PODIUM),
    Part('青禾','看青禾沿杯壁斟茶',67.502,-16.601,0.,(67.614,-17.919),'JadeTea','SilkTea'),
    Part('蓝绡','读蓝绡扇上没写完的诗',71.29,-16.557,-111.,(71.057,-17.911),'IndigoFan','SilkFold'),
    Part('珠儿','问珠儿在笑什么',*SINGER,BENCH[2]-78.,(74.549,-22.405),'PearlSongstress','SilkPearl'),
    Part('菱歌','听菱歌说跳舞时的赌约',64.337,-18.632,0.,(65.864,-18.381),'LotusDancer','SilkWillow',PODIUM),
    Part('绛雪','问绛雪何时该拍手',64.398,-21.716,0.,(65.853,-21.898),'RubyDancer','SilkOriole',PODIUM),
    Part('紫竹','听紫竹讲隔河应笛的人',62.413,-23.622,16.,(63.674,-23.812),'ReedPipes','SilkPipe',PODIUM),
    Part('顾三郎','听他说欠下的曲钱',*PATRON,BENCH[2],(72.702,-23.271),'','SilkPatron',0.,'Merchant'),
]
TIME={'SilkWelcome':8.,'SilkWine':8.,'SilkLute':16.,'SilkTea':10.,'SilkFold':9.,
      'SilkPearl':12.,'SilkPatron':12.,'SilkWillow':16.,'SilkOriole':16.,'SilkPipe':16.}
PARTS={v.clip:v for v in CAST}
# Kettle measures from the centre of the performer's shoes in local
# X (left), Y (up), Z (forward). The cup is fixed to the tabletop.
CUP={'SilkWine':(-.044,TOP+.088,.568),'SilkTea':(.046,TOP+.086,.563)}
SCREENS=('SilkLotus','SilkCrane','SilkBlossom','SilkPlumage')

def station(b):
    z=f.level(2)
    art=b.decor
    def lamp(x,t,h,lm,r,c=(1.,.463,.219)):
        b.w.lamp(f.site(x,t,z+h),c,lm,r)
    def seat(x,t,a,offset=0.):
        art('SongStool',x,t,z+offset,yaw=a,r=28,solid=(.365,.447,.495))
    def rail(x,t,a,scale=1.,panel=None):
        art('SongSilkScreen' if panel is None else SCREENS[panel],x,t,z,yaw=a,r=74,scale=(1.,scale,1.),
            solid=(.159,3.81*scale,3.85),cam=True)
    # Entry and the suspended curtains divide the shared floor into
    # three rooms. Pillars, guard rails and exit to the stair stay put.
    for x,t,a,scale in [(74.06,-15.289,90.,.762),(73.651,-21.29,90.,.963)]:
        art('SilkDoors',x,t,z,yaw=a,r=58,scale=(1.,scale,1.))
        for k in [-1.,1.]:
            b.w.solid(f.site(x+k*1.846*scale,t,z+1.936),(.19,.243,3.87),view=False,name='SongSilkPort')
    rail(71.006,-23.186,0.,.994,0)
    rail(71.37,-21.29,90.,.267)
    rail(76.041,-21.29,90.,.326)
    for i,x in enumerate([63.149,67.04,70.992,74.847]):
        rail(x,-25.047,90.,.99,(0,3,1,2)[i])
    for i,y in enumerate([-17.409,-21.117]):
        rail(61.372,y,0.,.964,(1,2)[i])
    art('SilkFootlights',63.449,-20.17,z,r=71)
    b.w.solid(f.site(63.449,-20.17,z+PODIUM*.5),(3.971,8.58,PODIUM),view=False,name='SongPodium')
    for t in [-16.861,-23.622]:seat(62.413,t,-16. if t>-20. else 16.,PODIUM)
    art('PlumFold',61.955,-20.116,z+PODIUM,2.316,2.,49,solid=(.42,3.206,2.308))
    for t in (-16.269,-24.156):
        art('TwilightStand',65.092,t,z+PODIUM,1.66,12.,44,solid=(.201,.227,1.66))
        lamp(65.456,t,1.591,91.,2.962)
    for t in (-18.22,-22.08):
        art('MandarinCrown',65.36,t,z+2.777,.846,60.,48,shadow=False)
        lamp(65.32,t,2.817,402.,5.413)
        lamp(63.249,t,2.364,158.,3.991,(.917,.626,.464))
    lamp(66.713,-20.24,1.899,217.,5.731,(1.,.656,.411))
    # Castings have their vertical pivot on the floor, at the centre of
    # the projected bounds. The actual cushion top sits at .489 heights.
    x,t,a=BENCH
    art('PhoenixSeat',x,t,z,1.007,a,43,solid=(.742,1.42,.51))
    art('RiverParrot',75.858,-24.27,z+1.579,.811,-94.,32)
    art('SilkStand',75.858,-24.27,z,yaw=180.,solid=(.558,.58,1.579))
    art('RedNiche',76.384,-22.808,z,1.814,180.,44,solid=(.45,1.975,1.756))
    art('MandarinCrown',73.762,-22.613,z+2.674,.994,0.,48,shadow=False)
    lamp(73.624,-22.464,2.524,257.,4.316)
    lamp(74.417,-23.527,1.858,74.,2.793,(1.,.584,.379))
    art('SilkTeaStand',72.076,-24.249,z,yaw=22.,solid=(.793,.656,.714))
    art('FireDuck',72.108,-24.281,z+.714,.312,114.,27)
    art('TwilightStand',71.597,-21.859,z,1.783,-43.,36)
    lamp(71.689,-22.,1.485,76.,2.047)
    # Cosmetics by the window. The bronze mirror faces inwards.
    art('LakeDressing',76.32,-19.42,z,1.991,180.,46,solid=(.728,1.683,1.729),cam=True)
    art('SilkTeaStand',76.142,-20.823,z,0.,90.,42,solid=(.797,.661,.714))
    art('GroomingBox',76.102,-20.817,z+.714,.403,157.,27)
    art('SilkTeaStand',76.127,-18.038,z,0.,90.,42,solid=(.797,.661,.714))
    art('PowderShards',76.112,-18.033,z+.714,.252,172.,25)
    lamp(75.297,-19.123,2.119,213.,3.851)
    lamp(74.85,-16.478,2.732,232.,4.032)
    art('TwilightStand',72.342,-15.646,z,1.842,81.,41)
    art('PlumFold',70.919,-15.696,z,1.798,-90.,53,solid=(.239,2.647,1.781),cam=True)
    seat(71.29,-16.557,-111.)
    lamp(71.712,-17.25,2.055,166.,4.217)
    # Two sets of warmers. The vessel is in the performer's hands, the
    # receiving cup stays on its saucer. Counter ends are offset by .34m.
    for job,body,friend in [('SilkWine','Matron','Woodworker'),('SilkTea','InkMaster','Embroiderer')]:
        n=PARTS[job]
        x,t,a=n.x,n.y,n.angle
        def loc(forward,left=0.,h=0.):return *polar(x,t,a,forward,-left),z+h
        art('SilkTable',*loc(1.282),yaw=a,solid=(1.838,.847,TOP))
        b.number+=1
        b.bowls.append(loc(1.282,0.,TOP+.131))
        side,h,d=CUP[job]
        art('SilkCup',*loc(d,side,TOP),yaw=a,r=23,shadow=False)
        art('SupperTray',*loc(1.272,-.125,TOP),.228,a+15.,28,shadow=False)
        art('SpringFlask',*loc(.897,.146,TOP),.338,a-25.,27,shadow=False)
        art('JadeBranch',*loc(1.923,.241,TOP),.429,a+12.,28,shadow=False)
        for lead,dx,who,face in [(2.638,0.,body,180.),(1.568,-.905,friend,-90.)]:
            px,py,_=loc(lead,dx)
            seat(px,py,a+face)
            b.folk(px,py,z,a+face,who,'Anecdote' if dx else 'Salute')
        mx,my,_=loc(.49,-.722)
        lamp(mx,my,1.865,199.,3.437,(1.,.612,.443))
        mx,my,_=loc(1.355,0.)
        art('MandarinCrown',mx,my,z+2.826,.884,a,42,shadow=False)
        lamp(mx,my,2.847,214.,4.675)
    for i,n in enumerate(CAST):
        u,v=n.mark
        # Distinct trigger centres keep both seats selectable without
        # any special-case input priority. An opening faces the speaker.
        look=degrees(atan2(n.y-v,n.x-u))
        assert min(dist(n.mark,o.mark) for o in CAST if o!=n)>1.25
        b.folk(n.x,n.y,z+n.height,n.angle,n.rig,n.clip,portrait=n.portrait,
               key=n.clip,line=201+i,who=n.title,
               call=n.action,mark=f.site(u,v,z+(PODIUM if u<65.41 else 0.)),face=round(look,3),
               reach=103. if n.clip in ('SilkPatron','SilkPearl') else 112.,chamber=True)
