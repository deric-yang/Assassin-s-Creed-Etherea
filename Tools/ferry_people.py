"""Additional working positions using the project's intact market performances.

Each booking has its own identity and chronology. The default is to share the entire performance.
A new take must supply its own script, lip curve and recorded voice.
Run after the main Riverfolk table. Positions are in floor coordinates.
"""
from pathlib import Path
import json,math
from forks import HOMES,local
from orchards import BAYS
DATA=Path(__file__).resolve().parents[1]/'Content/River/Data'

def write():
    with (DATA/'Riverfolk.json').open(encoding='utf-8') as f:
        table=json.load(f)['residents']
    assert len(table)==240
    names={r['name'] for r in table}
    extra=[]
    def hire(cast,name,trade,x,y,z,yaw,pose='Talk',second=None):
        orig=table[cast-1]
        assert not orig.get('child') and int(orig['id'][1:])==cast
        assert not any(r['cast']==orig['id'] for r in extra),name
        assert name not in names,name
        names.add(name)
        i=len(table)+1+len(extra)
        route=[[round(x,4),round(y,4),round(4.96+i*3.037%4.12,3),pose,round(yaw,2)]]
        if second:
            u,v,angle=second
            route.append([round(u,4),round(v,4),round(3.14+i*3.91%4.18,3),'Nod',angle])
        extra.append(dict(id=f'B{i}',cast=orig['id'],name=name,trade=trade,
            places=route,carry='',bridge=False,rhythm='post' if not second else 'stroll',
            grade={'axis':0,'knots':[[x-10,z],[x+10,z]]},
            timing=orig['timing'],height=round(orig['height']*(.976+((i*13)%9)*.006),4),
            dye=orig['dye'],width=orig['width'],speed=orig['speed'],phase=round((i*.61803399)%1,5),
            skin=orig['skin'],voice=orig['voice'],line=orig['line']))
    hire(106,'葛大娘','掌锅娘子',73.15,-13.752,.326,109,'Nod',(74.052,-13.752,119))
    hire(88,'齐巧','收酒坛的',72.831,-11.826,.326,-50,'Talk')
    hire(52,'春荞','抻面师傅',72.86,12.566,.326,-47,'Nod',(72.84,10.377,19))
    hire(101,'穗娘','包饺子的',70.02,12.84,.326,-63,'Talk')
    hire(98,'葛掌柜','司药',88.47,15.428,.326,-90,'Nod',(90.31,15.428,-104))
    hire(97,'青柏','医馆学徒',89.348,10.932,.326,-125,'Talk')
    for (x,y,a,key),job in zip(BAYS,[(40,'景文','代书人'),(38,'方三','装书先生'),
        (37,'栀娘','晒笺人'),(95,'杏枝','补伞匠'),(79,'陆大成','旧书行伙计')]):
        hire(*job,x+.18,y-.323,.202,a,'Nod' if key=='PrintRoom' else 'Talk')
    # Stand beside rather than on the straw mat under each of the tables.
    for j,job in enumerate([(55,'向五','卖鱼郎'),(90,'禾嫂','酱菜铺主'),(3,'汪叔','结缆匠'),
        (49,'洪掌柜','客栈东家'),(133,'青络','整理花绢的'),(19,'巧妹','蓑衣匠'),
        (189,'杜鹃','茶娘'),(24,'罗二娘','编筐的'),(51,'含秋','点茶娘子'),
        (135,'阿善','歇脚的船户'),(32,'小荷姐','河鲜商'),(2,'秋棠','煨姜汤的')]):
        x,y,a,n=HOMES[j]
        left=j%3==0
        px,py,z=local(x,y,a,-1.354 if left else .398,-.71 if left else 1.179,.21)
        hire(*job,px,py,z,a+(28 if left else -44),'Talk' if j%2 else 'Nod')
    hire(94,'易三','看水尺的',40.79,134.363,.038,59,'Talk')
    hire(63,'殷七','记舱账的',54.412,130.181,.041,102,'Nod')
    hire(13,'胡二伯','摆渡人',47.14,141.237,.039,-69,'Wave')
    hire(188,'严四','送行头的',86.551,148.197,.038,-67,'Nod')
    hire(149,'滕师傅','狮馆铜匠',94.417,138.255,.013,79,'Talk')
    # Across the book lane. Keep their face bookings, but give the two
    # shops their own four conversations and matching mouth curves.
    from noodle_lane import BAKE,SOUP,mark
    hire(6,'苏麦娘','胡炉掌灶',*mark(BAKE,-1.388,-1.795),-68,'Nod')
    hire(42,'芝兰','胡饼铺伙计',*mark(BAKE,2.199,-1.871),-48,'Talk')
    hire(53,'安三','槐下掌勺',*mark(SOUP,-1.411,1.373),-104,'Nod')
    hire(156,'槐姐','面馆掌柜',*mark(SOUP,3.232,-1.752),-37,'Talk')
    from oven_call import DESIGN,parts
    evidence=json.loads((DESIGN/'Voices.json').read_bytes())
    for resident,performance in zip(extra[-4:],parts()):
        key=resident['id']
        assert key==performance['Id'] and resident['name']==performance['Name']
        assert evidence[key]['line']==performance['Mandarin'] and evidence[key]['performer']==performance['Voice']
        resident.update(reading=key,line=performance['Mandarin'],voice=performance['Voice'])
    # Never infer missing voice files from the text table.
    for r in extra:
        for stem,base in [('VO_','Audio'),('MI_','People/Livery')]:
            key=r.get('reading',r['cast']) if stem=='VO_' else r['cast']
            p=DATA.parent/base/(stem+key+'.uasset')
            assert p.is_file(),str(p)
    buf=json.dumps({'residents':extra},ensure_ascii=False,separators=(',',':'))+'\n'
    (DATA/'Littoral.json').write_bytes(buf.encode())
    print(len(extra),'cast',extra[0]['id'],extra[-1]['id'])

if __name__=='__main__':write()
