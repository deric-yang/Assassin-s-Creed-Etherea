"""Produce and verify the little book from labelled engine captures, not renders."""
from pathlib import Path
import json,hashlib,subprocess,shutil,argparse
from fengle_survey import VIEWS,ROOT,W,H
from upper_cast import TROUPE
from silk_cast import CAST

# Names, cue, illustration, room, ink and invitation from left to right.
ROOMS=[
 ('戏', '二层','百鸟朝春',1,'从厨房旁的楼梯上来，循鼓声穿过青帘。金鸟在台上，鼓师坐在它的左边。',[
  ('Inspectvenue/Dancing','SpringBird','青鸾','等她收袖','找青鸾看一场合舞。往后退两步，留意她转身的那一下，袖口会接上屏风里的金翅膀。'),
  ('Rhythm/OnTime2','SpringPulse','陶青','接五声鼓','和鼓师说你也想试试。听他先敲，留意金印，按空格或鼠标左键。两声挨在一起时，不必追着连敲。'),
  ('Poetry/Feather3','SpringSong','流莺','扇面上的字','执扇的人叫流莺。请她念几句开场词，听听最后一句。若有人替琥珀讨回署名，她还会念另一首。'),
  ('Chambers/Trial2','SpringSwift','燕双','红毯上独练','折回楼梯，往西北角去。燕双正等人替她看一趟转身。先看眼睛，再看那两只袖子。'),
  ('Inspectvenue/Silks','SpringBird','看客','走到台下','换到观众这边看。有人抢了一拍，有人忙着和同桌说话。台上的鼓师到底在等谁？')
 ]),
 ('宿','三层东','绛绡院',2,'沿南边回廊向东走。过了天井旁的小桥，红灯下挂着留宿的牌子。过夜要两文，只坐坐也行。',[
  ('Inspectvenue/Invitation','RougePeony','红绫','绫香阁的清早','走到里间的月洞床边，问红绫为什么一大早就关门。若彼此愿意，可以约她留宿。确认交钱才会放下帐子。'),
  ('Inspectvenue/Tally','RougeHost','柳妈妈','柜上还挂着谁','先问她今晚哪两位姑娘留客，再问价钱。去厢房和姑娘当面商量，不想留下，随时告辞。'),
  ('Inspectvenue/Couple','RougeLap','丹娘与许四郎','榻的两边','在榻边停一停，听丹娘说说抱着她的客人。换到榻的另一边，再听许四郎自己讲，为什么到现在都不敢回家。'),
  ('Chambers/Pear1','RougePear','香梨','梨雪阁的灯','香梨住在门边那间红帐厢房。问问她攒钱想做什么。若留到天亮，听她说起河上第一条船。'),
  ('Inspectvenue/Book','RougeWine','琥珀与温生','被划掉的署名','去回廊找斟酒的琥珀，再去桌子另一头问问温生。记得把他的答复带回来，随后去二层听流莺念《水灯》。')
 ]),
 ('曲','三层西','小春台',0,'回到三层的另一边，向西绕过天井。穿过花屏就进了花厅，屏风旁有琵琶，后面是珠帘隔开的酒席。',[
  ('Salon/Stage','SilkWillow','菱歌','两人赌一支舞','往并肩起舞的两人身前走，听听菱歌和同伴下了什么赌注。看第二遍时，留意是谁先抬手。'),
  ('Salon/Pipa','SilkLute','鹭娘','坐近了听弦','鹭娘在台边弹琵琶。先听一会儿，再问她怎样跟上每次都不尽相同的舞步。'),
  ('Salon/Tea','SilkTea','青禾','沿杯壁斟茶','从台口往里走，在窗边看青禾提壶。客人盏里究竟装着什么？另一边的绮云知道内情。'),
  ('Salon/Fan','SilkFold','蓝绡','半首诗','出了席，扇子还没收。靠近蓝绡，看看她扇上没写完的那首诗。'),
  ('Salon/Lovers','SilkPearl','珠儿','帘子后头','沿着珠帘走到雅间，听珠儿在笑什么。她身旁那位客人，应酬了半晚，念叨的全是家里的猫。')
 ]),
 ('浴','四层','云津汤院',3,'登顶后找白墙竹帘。柜上借浴衣，炉边试水温。热池边有木阶，走下去就能下水。',[
  ('Inspectvenue/Pool','MistBask','罗二叔','留一席热水','不用花钱也能沿木阶下到热池。出水口旁坐着罗二叔，他最清楚刚放进池里的水能烫成什么样。'),
  ('Inspectvenue/Changing','MistKeeper','兰嫂','换一身轻便','先向兰嫂寄存刀剑，借一身白浴衣。想换回来可以还衣牌，也可以径直下楼，衣物会自动归还。'),
  ('Baths/Flume4','MistPour','小泉','铜闸添水','问小泉能不能添点热水。等铜闸打开，水会从龙口下方流出来，池面逐渐起一层雾。'),
  ('Baths/Herb5','MistKeeper','菖蒲汤','草药入池','在柜上交一文，选菖蒲汤。顺着白汽入水，掬一捧热水洗去一路风尘。'),
  ('Baths/Petal6','MistFlower','素心','闻到桃花香','另一池撒的是桃花，价钱也一样。问坐在花瓣旁的素心，出了浴堂，怎样才能把香气带回街上。')
 ])
]

PICS={x.clip:x for x in (*CAST,*TROUPE)}

def title(characters):
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    # Short headings printed with the same licensed brush as the game.
    font=TTFont(ROOT/'Content/River/Type/MaShanZheng-Regular.ttf')
    cmap=font.getBestCmap()
    ink=font.getGlyphSet()
    units=font['head'].unitsPerEm
    symbols={}
    for char in sorted(set(characters)):
        pen=SVGPathPen(ink)
        ink[cmap[ord(char)]].draw(pen)
        symbols[char]=pen.getCommands()
    return [units,font['hhea'].ascent,symbols]

def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

def render(src,dest,width):
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error',
      '-y','-threads','1','-i',str(src),'-vf',f'scale={width}:-2:flags=lanczos',
      '-frames:v','1','-q:v','2','-threads','1',str(dest)],check=True)
    assert dest.read_bytes()[:3]==b'\xff\xd8\xff'

def publish(output,game,tag,preview=False):
    output=output.resolve()
    ins=ROOT/'QA/Standalone'/game/'Saved/Checks'
    view=output/'Views/Loft'
    view.mkdir(parents=True,exist_ok=True)
    render(ROOT/'SourceAssets/Handscroll/FourHalls.png',view/'Steps.jpg',1428)
    doc={'book':[],'type':title('丰乐楼夜游帖'+''.join(p[0]+p[2]for p in ROOMS))}
    for j,(char,nm,name,page,way,entries) in enumerate(ROOMS):
        part=dict(mark=char,floor=nm,name=name,which=page,walk=way,stops=[])
        x0,y0,sx,sy,_=VIEWS[page]
        for i,(source,role,person,caption,story) in enumerate(entries):
            route,label=source.split('/')
            run='heronDawnHUD'+('' if route=='Salon' else 'Loft')+route+tag
            p=ins/run
            if preview:
                if route=='Salon':p=ROOT/'QA/Standalone/Eaves230/Saved/Checks/heronDawnHUDSalon23002'
                else:p=ROOT/'Saved/Checks'/('heronDawnHUDLoft'+route+'231'+dict(Poetry='C',Baths='B').get(route,'A'))
            proof=json.loads((p/'report.json').read_text('utf-8-sig'))
            assert proof['case']==p.name and proof['pass'] and not proof['null_rhi']
            a=PICS[role]
            # This plate includes the bleed around the drawing. The seats
            # and the herb pool are the subject in two of the wider shots.
            u,v={'看客':(97.51,-3.69),'菖蒲汤':(104.21,2.69)}.get(person,(a.x,a.y))
            x,y=round((18+(u-x0)*sx)*100/W,2),round((10+(v-y0)*sy)*100/H,2)
            assert 0<=x<=100 and 0<=y<=100,(x,y,role)
            picture=p/(label+'.png')
            target=view/f'Visit{j*5+i:02d}.jpg'
            render(picture,target,1600)
            part['stops'].append(dict(person=person,title=caption,note=story,x=x,y=y,
                proof=p.name+'/'+picture.name,original=digest(picture),sha=digest(target)))
        doc['book'].append(part)
    doc['painting']=digest(view/'Steps.jpg')
    doc['edition']='校样' if preview else game
    (view/'Lines.js').write_bytes(('window.journey='+json.dumps(doc,ensure_ascii=False,indent=1)+';\n').encode())
    if output!=ROOT/'Docs':
        shutil.copyfile(ROOT/'Docs/Fengle.html',output/'Fengle.html')
    verify(output,preview=preview)
    print(len(doc['book']),'halls at',output)

def verify(path,preview=False):
    view=path/'Views/Loft'
    data=json.loads((view/'Lines.js').read_text('utf8').strip().removeprefix('window.journey=').removesuffix(';'))
    assert digest(view/'Steps.jpg')==data['painting']
    assert (path/'Fengle.html').read_text('utf8').count('Views/Loft/Lines.js')==1
    assert len(data['book'])==4
    for j,part in enumerate(data['book']):
        assert len(part['stops'])==5 and part['which']==ROOMS[j][3]
        for i,item in enumerate(part['stops']):
            assert digest(view/f'Visit{j*5+i:02d}.jpg')==item['sha']
            if not preview:assert data['edition'].removeprefix('Eaves') in item['proof']
            assert item['note']==ROOMS[j][5][i][-1]

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('output',type=Path)
    ap.add_argument('--preview',action='store_true')
    ap.add_argument('--check',action='store_true')
    ap.add_argument('--trial',default='Eaves231')
    ap.add_argument('--tag',default='23102')
    a=ap.parse_args()
    if a.check:verify(a.output,preview=a.preview)
    else:publish(a.output,a.trial,a.tag,a.preview)
