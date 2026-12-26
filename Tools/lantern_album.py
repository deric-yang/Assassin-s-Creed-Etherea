# -*- coding: utf-8 -*-
"""Assemble a local browser contact book from the QA masters. No image conversion."""
from pathlib import Path
import argparse, hashlib, json, re, struct, tempfile, zipfile
from html import escape
ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT/'QA'/'Standalone'
# Section title, count and labels are intentionally independent of file names.
# Each pair is new view, previous view. The slider starts with the earlier capture on the left.
STOPS = [
('井上天光', [
 ('白塔在望','戴上面具，过石桥，沿西岸台阶抬头。天光从崖缝落下来，能看见地面那座白塔。','Aperture/Age'),
 ('借面','柜上有三张面具。下井前先按 E 借一张，再按一次可以换样式。','Entry/Heads'),
 ('一线天','俯身看井里的红灯。返程要从这两根柱子之间上来。','Entry/Along'),
 ('还名龛','石阶上方长着一棵歪松。顺着挂在枝头的红绸，能看见龛里留着谁的脸。','Entry/Niche'),
 ('抬眼过关','过石阶，穿暗洞。直到看见这张脸，才算进了鬼市。','Aperture/Fox'),
 ('桥下莲灯','从廊桥的这一头朝水里看，能看见浮在暗河上的莲花灯。','Aperture/Crossing'),
 ('乌衣会','两个巷口都有人把守。想打听这里的规矩，可以问问戴黑狐面具的首领。','Aperture/Chief')
]),
('白事巷', [
 ('白事巷口','从东门进下街，到素雪纸扎铺找素娘。她正在为船夫扎一艘少了桨的纸船。','Pale/Gate'),
 ('纸楼','香烛之间立着一座纸屋。正门、侧窗、檐下的两层瓦，全是白的。','Pale/House'),
 ('留样阁','从两行纸人中间走过去，背过身，再回头。在图录里拖动金线，看最靠近你的那一对。','Archive/East','same:Archive/Before'),
 ('纸镜','走近梳妆台，看看照镜子的那一个。','Archive/Mirror'),
 ('一窑两火','青泥窑在冥器铺后面。走出铺门看得见窑火，手边是扎成捆的柴。','Pale/Furnace'),
 ('九泉冥器','泥人守着泥屋，陶船载着器物。柜上的小天地里谁还没有等到家书？','Pale/Clay'),
 ('案上一城','凑近格架，看看烧出来的屋宇、仪仗和装着金银的箱子。','Pale/Display'),
 ('万年棺材铺','纸屏边摆着两口寿材。一口还看得见木纹，一口已上了黑漆。到后院去找罗木匠。','Pale/Coffin'),
 ('后池','从窑院后门走到水边，有七家的信可读。你把消息交给谁，关系到哪些人家能点起灯。','Family/Plinth')
]),
('认灯走巷', [
 ('素雪纸扎铺','素娘扎的这只船和店里的其他纸器都不同。留意船头，桌上还摆着工具。','Pale/Ship'),
 ('糊作间','梁下垂着纸钱。回去找留样阁的楼梯，就从前院靠墙的那一面绕。','Pale/Work'),
 ('窑火背后','炉火照不到的地方，搁着一只盖子打开的箱子。','Pale/Slips'),
 ('封泥库','从留样阁穿木廊，越过窑院。到了这里，脚底下就是青泥窑。','Pale/Seals'),
 ('漆作','从工作台往里看，有一具还没盖棺的寿材。','Pale/Lacquer'),
 ('柏木行','绕过几捆柏木，往外走就是高街旁的小巷。','Pale/Store'),
 ('寄魂堂','有一块牌位连名字也没写。灯下看过牌位，从西侧的门出去就是后池。','Pale/Tablets'),
 ('上街','鹿灯立在前阶。顺着它的角往上找，可以在上街看见另一座鹿灯。','Antler/High'),
 ('青鱼','要去后阶，就找碧色的鱼。它背上托着一盏小灯。','Antler/Fish'),
 ('雪鸮','穿过糊作间，在外墙旁找这对圆眼睛。','Guides/Owl'),
 ('照壁','顺着石板走，纸鸮和它身后的窗棂会告诉你还有一条路。','Guides/Shed'),
 ('托灯','瓷鼠托着灯盘。低头找找它朝前伸出的小爪子。','Guides/Rat'),
 ('墨猫','留意木行转角的黑猫，它脖子上系着红布。','Guides/Cat')
]),
('小春台', [
 ('花楼深处','进丰乐楼，上到三层，循着西边的珠帘去找小春台。','Salon/Foyer'),
 ('隔帘有客','内室留出一张坐榻，红帘外通着妆台和回廊。','Salon/Box'),
 ('席间','贴近坐榻听完两个人各自的话。','Salon/Close'),
 ('一盏茶','青禾把壶嘴移到盏边，让茶水顺着杯壁落下去。','Silk/Tea'),
 ('斟酒','酒壶才抬到胸前，绮云倒酒时顺口揭穿了客人的小把戏。','Silk/Wine'),
 ('听弦','鹭娘坐在屏风旁。想听她说自己怎么跟上舞步，可以在这儿停一停。','Silk/Lute'),
 ('倚窗吹笛','紫竹吹起笛子时，汴河对岸也有人应她。','Salon/Bamboo'),
 ('两袖风','一青一朱，走到台口看她们对舞。','Salon/Stage'),
 ('回扇','蓝绡的扇上还有半首诗。听她说完，再顺着围栏走回大堂。','Salon/FanHeld')
]),
('前后对照', [
 ('借面井口','抬眼看借面柜。旧画面里，门上的梁木占去了大半视野。','Hinge/Booth','227:Hinge/Booth'),
 ('归还面具','从井下上来，旧山石挡住了柜子和人。看看遮住主角的石头挪开以后，柜子离人有多远。','Hinge/Exit','227:Hinge/Exit'),
 ('远望丰乐楼','白塔附近向楼群望去。可对照屋顶下方的回廊、外墙和成排的灯。','Distance/WhiteCrop','203:Distance/WhiteCrop'),
 ('隔河望楼','旧画面中央只剩了屋盖。观察楼下的门窗和二楼连廊。','Distance/Above','203:Distance/Above'),
 ('背面望楼','从侧后方看多层挑檐在雾里的轮廓。','Distance/Back','203:Distance/Back'),
 ('糊作间外','过纸马向后走，门旁的纸鸮把石板路照亮了。','Yards/Door12','227:Yards/Door12'),
 ('木行北巷','西边上街的转弯处。贴着崖壁绕到木行背后，再顺着灯走回廊桥。','Yards/Door36','227:Yards/Door36'),
 ('灯前转身','从丰乐楼栏杆旁斜着起步。两盏青灯都还在，留意转身时主角和灯架的位置。','Jade/Rail6_00','229:Jade/Rail6_00')
])]


REHEARSAL = {'203': {'Distance':'203B'}, '227': {'Yards':'22718','Hinge':'22727'},
             '229': {'Jade':'22906'}}
# A series may be repeated after a camera review. Keep every precise
# series name in the receipt so comparisons can be traced back.
ACTIVE = dict(Aperture='23003', Entry='23027', Hinge='23027', Yards='23018',
              Guides='23027', Archive='23007', Family='23008', Pale='23007',
              Antler='23002', Wake='23009', Backwater='23009', Salon='23002', Silk='23002', Distance='23012', Jade='23006')


# Read the very same labelled plan that is checked against the collision
# layout in yard_plate. Clickable names are matched to the walk frames,
# independent of the order of the other album pages.
TARGETS = {
    '素雪纸扎铺':'Pale/Ship','糊作间':'Pale/Work','留样阁':'Archive/East',
    '九泉冥器':'Pale/Clay','青泥窑':'Pale/Slips','封泥库':'Pale/Seals',
    '万年棺材铺':'Pale/Coffin','漆作':'Pale/Lacquer','柏木行':'Pale/Store',
    '寄魂堂':'Pale/Tablets','后池':'Family/Plinth'
}


SIGHTS = {
    '东门':'Pale/Gate','暗河桥':'Aperture/Crossing','鹿灯前阶':'Antler/High',
    '鱼灯后阶':'Antler/Fish','鼠灯':'Guides/Rat','纸作院':'Yards/Door12'
}


def place_plan():
    import xml.etree.ElementTree as xml
    from yard_plate import SHEET, drawing
    from pale_yards import TITLES
    plan=SHEET.read_text('utf-8')
    if plan.encode('utf-8')!=drawing() or set(TITLES.values())!=set(TARGETS)-{'后池'}:
        raise ValueError('Rebuild and check the workshop floor plan')
    names=[''.join(t.text.split()) for t in xml.fromstring(plan).iter('{http://www.w3.org/2000/svg}text')]
    if any(names.count(k)!=1 for k in TARGETS):
        raise ValueError('Workshop names must be unique on this drawing')
    order=[leaf[2] for _,stops in STOPS for leaf in stops]
    return plan, {k:order.index(path)+1 for k,path in TARGETS.items()}


def assemble(folder, release, probes):
    seen, records, reviewed = set(), {}, set()
    def copy(key):
        year, _, shot = key.partition(':')
        if not _:
            shot, year = key, release
        if year == 'same':
            year = release
        route, name = shot.split('/')
        serial = (probes if year==release else REHEARSAL[year])[route]
        if not re.fullmatch('[a-zA-Z0-9]+', serial) or not serial.startswith(year):
            raise ValueError(serial)
        case = ('heronEavesBalconyLanternSeaMouseKeysStills' if route=='Jade'
                else 'heronDawnHUD'+route) + serial
        base = ARCHIVE/('Eaves'+year)/'Saved/Checks'/case
        png = base/(name+'.png')
        report = json.loads((base/'report.json').read_bytes())
        if report["case"]!=case or not report["pass"] or report["null_rhi"] or not report["png_saved"]:
            raise ValueError(case)
        # A probe can finish on a cold driver while an early shot still
        # shows the title page. Keep the same skyline gate as boatwalk.
        if year==release and route=='Distance' and case not in reviewed:
            from check_skyline import inspect
            inspect(base, base.parents[2]/(case+'.log'))
            reviewed.add(case)
        data = png.read_bytes()
        size = struct.unpack('>II', data[16:24])
        if not data.startswith(b'\x89PNG\r\n\x1a\n') or size[1]*16 != size[0]*9:
            raise ValueError((png,size))
        file = f'scenes/{route}-{name}-{year}.png'
        if file in seen:
            raise ValueError('Duplicate frame '+file)
        seen.add(file)
        (folder/file).write_bytes(data)
        records[file] = {'case':case, 'source':png.name,'size':size,
                         'sha256':hashlib.sha256(data).hexdigest()}
        return file
    plan, names = place_plan()
    pages=[]
    for i,(part,leaves) in enumerate(STOPS):
        for title,desc,now,*past in leaves:
            row=dict(part=part, chapter=i, title=title, desc=desc, image=copy(now))
            if past:
                row['left'] = copy(past[0])
                row['turn'] = past[0].startswith('same:')
            pages.append(row)
    from lotus_pages import render
    trials={k:ARCHIVE/('Eaves'+release)/'Saved/Checks'/('heronDawnHUD'+k+probes[k])
            for k in ('Wake','Backwater','Family')}
    (folder/'Seven.html').write_bytes(render(trials,copy,names['后池']))
    from yard_routes import DEST, RECORD, page
    readings=json.loads(RECORD.read_bytes())
    if readings['build']!='Eaves'+release or page(readings)!=DEST.read_bytes().replace(b'\r\n',b'\n'):
        raise ValueError('Walk the trial again and check the route sheet')
    photos={}
    ordered=[leaf[2] for _,stops in STOPS for leaf in stops]
    markers={k:ordered.index(path)+1 for k,path in SIGHTS.items()}
    for room,number in {**names,**markers}.items():
        entry=pages[number-1]
        photos[room]=dict(number=number,src=entry['image'],title=entry['title'],desc=entry['desc'])
    (folder/'Walks.html').write_bytes(page(readings,photos))
    template=(ROOT/'Design/Survey/Album.html').read_text('utf-8')
    if template.count('/*plates*/[]')!=1:
        raise ValueError('Missing frame list')
    if template.count('<!--drawing-->')!=1 or template.count('/*rooms*/{}')!=1:
        raise ValueError('Missing room links')
    template=template.replace('<!--drawing-->',plan).replace('/*rooms*/{}',json.dumps(names,ensure_ascii=False))
    data=json.dumps(pages,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    template=template.replace('/*plates*/[]',data).replace('BOOK_EDITION',escape(release))
    (folder/'index.html').write_bytes(template.encode())
    (folder/'sources.json').write_bytes((json.dumps(records,indent=2)+'\n').encode())
    print(len(pages),'stops',len(records),'original frames')
    return records


PAGES = ('index.html','Walks.html','Seven.html','sources.json')


def archive_check(folder, output, records, installed=None):
    expected = {**{k:hashlib.sha256((folder/k).read_bytes()).hexdigest() for k in PAGES},
                **{k:v['sha256'] for k,v in records.items()}}
    with zipfile.ZipFile(output) as z:
        if sorted(z.namelist())!=sorted('Album/'+k for k in expected):
            raise ValueError('Check the album archive')
        for f,digest in expected.items():
            if hashlib.sha256(z.read('Album/'+f)).hexdigest()!=digest:
                raise ValueError(f)
            if installed and hashlib.sha256((installed/f).read_bytes()).hexdigest()!=digest:
                raise ValueError('Mismatch in published album: '+f)
    with output.open('rb') as f:
        h=hashlib.sha256()
        for chunk in iter(lambda:f.read(1024**2),b''):h.update(chunk)
    print(output.name,output.stat().st_size,h.hexdigest())


def package(folder, output, records):
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_STORED) as z:
        for f in (*PAGES,*records):
            z.write(folder/f,'Album/'+f)
    archive_check(folder,output,records)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('name')
    ap.add_argument('--probe',action='append',default=[],metavar='ROUTE=SERIAL')
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument('--package',action='store_true')
    mode.add_argument('--check',action='store_true',help='Check existing album and zip against the same recordings')
    args=ap.parse_args()
    if not re.fullmatch('Eaves[0-9]+',args.name):
        ap.error('Provide the local trial name')
    probes=ACTIVE.copy()
    for pair in args.probe:
        route,serial=pair.split('=')
        if route not in ACTIVE or not serial.startswith(args.name[5:]):
            ap.error('Check the probe name against the local trial')
        probes[route]=serial
    trial=ROOT/'Distribution'/args.name
    out=trial/'Album'
    archive=trial/'Bianjing-Album.zip'
    if args.check and not ((out/'index.html').is_file() and archive.is_file()):
        ap.error('Choose an existing illustrated album and its zip')
    if not args.check and (out.exists() or (args.package and archive.exists())):
        ap.error('Already published. Use a fresh trial directory.')
    with tempfile.TemporaryDirectory(dir=trial,prefix='Album-') as tmp:
        folder=Path(tmp)/'Album'
        (folder/'scenes').mkdir(parents=True)
        r=assemble(folder,args.name[5:],probes)
        if args.check:
            archive_check(folder,archive,r,out)
            return
        dest=folder.parent/archive.name
        if args.package:
            package(folder,dest,r)
        folder.rename(out)
        if args.package:
            dest.rename(archive)


if __name__=='__main__':
    main()
