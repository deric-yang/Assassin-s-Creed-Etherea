"""The working upper houses of Fengle. All coordinates in local metres.
The two royal blue doors on the ground floor still lead to the same stairs.
Marks are visitors' positions, independent of the cast's stage positions.
"""
from dataclasses import dataclass
from math import degrees,atan2,dist
from quarter_plan import polar
from silk_cast import LAP
import wine_lane as f

@dataclass(frozen=True)
class Actor:
    clip:str
    portrait:str
    title:str
    action:str
    floor:int
    x:float
    y:float
    angle:float
    mark:tuple
    seconds:int
    height:float=0.
    rig:str='Musician'
    seated:bool=False
    dress:str=''
    reach:float=113.

# The customer faces the lanterns. The singer's legs turn into the room.
SEAT=(110.866,16.705,110.)
OVER=polar(*SEAT,LAP[1],-LAP[0])
STAGE=.165
# Floor, pivot, facing and conversation marker. Keep the three aisles clear.
TROUPE=[
 Actor('SpringBird','BirdDancer','青鸾','看青鸾领舞《百鸟朝春》',1,97.593,-9.389,90.,(97.59,-6.02),16,STAGE,dress='dance',reach=145.),
 Actor('SpringSong','PearlSinger','流莺','请流莺念一段开场词',1,100.171,-9.471,108.,(100.035,-7.393),8,STAGE,dress='stand'),
 Actor('SpringPulse','TeaDrummer','陶青','听陶青说鼓点',1,94.696,-9.797,74.,(94.755,-7.332),8,STAGE,rig='Baker'),
 Actor('SpringSwift','WispSwallow','燕双','学燕双的水袖身段',1,64.23,-20.188,0.,(66.137,-20.164),16,STAGE,dress='dance'),
 Actor('RougeHost','LakeMatron','柳妈妈','问绛绡院如何留宿',2,106.341,17.649,151.,(104.516,18.238),8,dress='stand',reach=145.),
 Actor('RougePear','NightPear','香梨','与香梨商量留宿',2,101.163,21.945,-45.,(102.493,20.812),9,seated=True,dress='chair'),
 Actor('RougePeony','PlumSlipper','红绫','问红绫今夜可留客',2,110.388,21.147,168.,(108.785,21.123),10,dress='stand'),
 Actor('RougeLap','CinnabarBloom','丹娘','听丹娘和客人说话',2,*OVER,SEAT[2]-78.,(111.847,18.582),12,seated=True,dress='lap',reach=105.),
 Actor('RougeVisitor','PearlGuest','许四郎','问他为何不敢回家',2,*SEAT,(109.364,18.364),12,rig='Baker',seated=True,reach=102.),
 Actor('RougeReader','NightScholar','温生','问他在抄谁的诗',2,96.042,9.499,-173.,(96.301,7.778),10,rig='Baker',seated=True),
 Actor('RougeWine','AmberPerfume','琥珀','等琥珀斟一盏酒',2,93.695,9.349,5.,(93.764,7.606),10,dress='stand'),
 Actor('MistKeeper','OrchidKeeper','兰嫂','问云津汤院怎么洗浴',3,90.416,-9.305,121.,(89.329,-7.403),9,reach=143.),
 Actor('MistFlower','CypressMist','素心','听素心说花汤的香气',3,98.782,10.137,-100.,(98.47,7.454),12,seated=True),
 Actor('MistPour','TeaBath','小泉','请小泉添水试温',3,103.422,-5.147,69.,(103.279,-6.891),10,dress='stream'),
 Actor('MistBask','RestingJun','罗二叔','听罗二叔谈池里的规矩',3,104.744,1.137,174.,(102.531,1.115),12,rig='Baker',seated=True),
 Actor('MistCloth','PoolReed','韩掌柜','问韩掌柜醒酒的方子',3,79.68,-9.578,76.,(80.078,-7.891),10,rig='Baker',seated=True),
]
PARTS={r.clip:r for r in TROUPE}
CAST={r.portrait:r for r in TROUPE}

def station(b):
    assert len(CAST)==len(TROUPE)==len(PARTS)
    for i,v in enumerate(TROUPE):
        z=f.level(v.floor)
        u,t=v.mark
        assert min(dist(v.mark,p.mark)for p in TROUPE if v!=p and v.floor==p.floor)>1.85,v
        look=degrees(atan2(v.y-t,v.x-u))
        b.folk(v.x,v.y,z+v.height,v.angle,v.rig,v.clip,portrait=v.portrait,
            key=v.clip,line=211+i,who=v.title,call=v.action,mark=f.site(u,t,z),
            face=round(look,3),reach=v.reach,chamber=True,upper=v.floor+1,seated=v.seated)
