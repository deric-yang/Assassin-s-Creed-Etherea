"""A two-plane reference for staging scenes in the burial market.

Read openings from the same survey as the collision hulls, labels from the
map and encounter points from the street cast. No placement is authored here.
"""
from html import escape
from pathlib import Path
from xml.etree.ElementTree import fromstring
import argparse
import re

from night_flower import ledger
from pale_yards import (BED, NOOK, EDGE, EAST, WEST, END, HEAD, POOL, RISES, LOFT, ROOMS, TITLES,
                        ground, vault, platforms, handrails, GUIDES)
from yard_walk import doors

ROOT = Path(__file__).resolve().parents[1]
SHEET = ROOT/'Docs/Design/Passages.svg'
SCALE = 9.46
ORIGINS = {BED: 73, NOOK: 864}
DARK = '#253c3b'
GOLD = '#ac6d25'
SEA = '#3c716d'
RED = '#9f3e2d'


def drawing():
    people = {p.get('k'): p['p'] for p in ledger()['guests']}
    places = {key: people[key] for key in ('Hull', 'Link', 'Plan', 'Watch', 'Tiger',
                                          'Wolf', 'Candles', 'Eaves', 'Empty')}
    header = (ROOT/'Source/Bianjing/RiverDoorway.h').read_text('utf-8-sig')
    places['Mail'] = tuple(map(float, re.search(r'Mail\(\)\{return \{([^}]+)', header)[1].split(',')))
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1112" viewBox="0 0 1600 1112">',
           '<title>鬼市 · 白事巷的门与楼层</title>',
           '<desc>从两侧进巷。下街沿河，西边高台与留样阁由木廊相连。红点为现有对话与信件的位置。</desc>',
           '<style>text{font-family:"Songti SC","SimSun","Noto Serif CJK SC",serif}</style>',
           '<rect width="1600" height="1112" fill="#fcf7eb"/>']
    add = out.append

    def label(x, y, title, size=18, ink=DARK, align="middle", bold=False):
        weight = 700 if bold else 400
        add(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{align}" fill="{ink}" '
            f'font-weight="{weight}" font-size="{size}">{escape(title)}</text>')

    def mark(x, y, tip):
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{RED}" stroke="#fff" '
            f'stroke-width="1.7"><title>{escape(tip)}</title></circle>')

    def stroke(a, b, c, d, color, width=2):
        add(f'<path d="M{a:.1f} {b:.1f} L{c:.1f} {d:.1f}" stroke="{color}" stroke-width="{width}"/>')

    def light(cx,cy,tip):
        add(f'<g transform="translate({cx:.1f} {cy:.1f})">'
            f'<title>{escape(tip)}</title>'
            f'<path d="M0 -5.7 4.8 0 0 5.7 -4.8 0Z" fill="{SEA}" stroke="#ffffec" stroke-width="1"/>'
            '<circle r="1.5" fill="#ffda8c"/></g>')

    label(68, 51, '汴  京   /   场  景  踏  勘      ·      鬼  市', 17, RED, 'start', True)
    label(66, 111, '白事巷的门与楼层', 43, DARK, 'start', True)
    label(1531, 67, '三处作坊院    ·    十间厅室    ·    四十二道门', 23, DARK, 'end', True)
    label(1531, 107, '从暗河往巷内看，图上方为来路。横轴 X 向右，纵轴 Y 向下，单位为米。', 17, SEA, 'end')
    stroke(67, 138, 1533, 138, '#cbbda7', 1.5)
    stroke(800, 160, 800, 950, '#cbbda7', 1)
    names = {'Watch':'黑狐', 'Tiger':'乌衣会门卫', 'Wolf':'戴狼面的人', 'Hull':'素娘', 'Link':'青面陶匠',
             'Plan':'罗木匠', 'Candles':'订纸屋的女客', 'Eaves':'扶栏的伙计', 'Empty':'守灵人', 'Mail':'后池来信'}
    for floor, origin in ORIGINS.items():
        def x(a):
            return origin + (a-WEST)*SCALE

        def y(b):
            return 222 + (b-HEAD)*SCALE

        def rectangle(bounds, fill):
            a, b, c, d = bounds
            add(f'<rect x="{x(a):.1f}" y="{y(c):.1f}" width="{x(b)-x(a):.1f}" '
                f'height="{y(d)-y(c):.1f}" fill="{fill}"/>')

        def line(a, b, c, d, color, width=2):
            stroke(x(a), y(b), x(c), y(d), color, width)

        def note(a, b, text, ink=SEA, size=16):
            label(x(a), y(b)+5, text, size, ink)

        def stairs(a, b, c, d, vertical=False):
            rectangle((a,b,c,d), '#f1d39d')
            for i in range(1,12):
                if vertical:
                    j = c+(d-c)*i/12
                    line(a, j, b, j, GOLD, 1)
                else:
                    j = a+(b-a)*i/12
                    line(j, c, j, d, GOLD, 1)

        label(origin, 180, '甲   下街与后池' if floor == BED else '乙   上街与二层木廊', 26, DARK, 'start', True)
        label(x(EAST), 179, f'标高  {floor:.2f} m', 19, SEA, 'end')
        rectangle((WEST, EAST, HEAD, END), '#eceae3')
        for a,b,c,d,z in ground():
            if z == floor:
                rectangle((a,b,c,d), '#f6ead0')
        if floor == NOOK:
            for b in platforms():
                rectangle(b, '#e8cca0')
            for b in LOFT:
                line(EDGE, b, -214, b, DARK)
        rectangle(POOL, '#b2d4c9' if floor == BED else '#d1ded9')
        for j in range(-260,-192,10):
            line(j, HEAD, j, END, '#d8d1bf', .75)
            label(x(j), y(HEAD)-8, str(j).replace('-','−'), 13, SEA)
        for j in range(70,140,10):
            line(WEST, j, EAST, j, '#d8d1bf', .75)
            label(x(WEST)-10, y(j)+4, str(j), 13, SEA, 'end')
        for (a,b),(c,d) in vault():
            line(a,b,c,d,DARK,3)
        line(EDGE, HEAD, EDGE, END, '#948975', 2)
        for j in RISES:
            stairs(EDGE, EDGE+9.08, j-2.28, j+2.28)
        stairs(-212.99,-210.47,87.28,96.86,True)
        for a,b in handrails():
            line(*a[:2], *b[:2], DARK, 1.8)
        for r in ROOMS:
            if r.z != floor:
                continue
            a,b,c,d = r.plan
            rectangle(r.plan, '#fff9eb')
            for side,at,start,end in r.seams():
                edge = (start,at,end,at) if side in 'NS' else (at,start,at,end)
                line(*edge, DARK, 3.5)
            title = TITLES[r.name]
            offset = {'QuietHouse':2.43, 'WhiteHall':-1.2, 'WhiteStudio':-1.4}.get(r.name, 0.)
            label(x((a+b)/2+offset), y((c+d)/2)-7, title, 19, DARK, 'middle', True)
            note((a+b)/2+offset, (c+d)/2+1.73, f'{b-a:g} × {d-c:g}', SEA, 14)
        for k,axis,at,l,h,z in doors():
            if z != floor:
                continue
            add(f'<g><title>{k} · {h-l:.2f} m</title>')
            line(*((l,at,h,at) if axis else (at,l,at,h)), GOLD, 4.6)
            add('</g>')
        if floor == BED:
            note(-249.9,88,'上街见乙图')
            note(-249.9,91.4,'高差 4.31 米')
            note(-228.34,127.65,'后  池')
            note(-229.85,92.9,'窑院')
            note(-204.42,92.9,'纸作院')
            note(-215.7,67.06,'东门',DARK)
            note(-220.06,116.32,'去木行的后阶')
        else:
            note(-205,128,'后池见甲图')
            note(-244.53,92.84,'漆作院')
            note(-252.5,66.03,'西门',DARK)
            note(-217.63,96.6,'木廊',DARK)
            note(-221,69,'前阶')
            note(-221,113.5,'后阶')
            note(-204.28,91.77,'通留样阁')
        for key, cn in [('SnowOwl', '雪鸮'),('JadeRat', '瓷鼠'),('InkCat', '墨猫')]:
            for i,(a,b,azimuth) in enumerate(GUIDES[key],1):
                here = NOOK if a < EDGE else BED
                if here == floor:
                    light(x(a), y(b), f'{cn} {i} · X {a:g}  Y {b:g}  Z {here:g}  · {azimuth:g}°')
        for k, (a,b,z) in places.items():
            if abs(z-floor) < .2:
                mark(x(a), y(b), names[k])
    stroke(67, 966, 1533, 966, '#cbbda7', 1.5)
    mark(77,1001,'对白与信件')
    label(96,1007,'现有对白与信件',17,DARK,'start')
    stroke(298,1001,329,1001,GOLD,5)
    label(344,1007,'本层门洞',17,DARK,'start')
    stroke(502,1001,533,1001,DARK,4)
    label(547,1007,'院墙与外缘',17,DARK,'start')
    light(726,1001,'引路灯')
    label(743,1007,'引路灯　雪鸮 · 瓷鼠 · 墨猫',17,DARK,'start')
    label(1519,1007,'外轮廓尺寸含墙柱，摆放物件前还要看现场。',17,SEA,'end')
    label(68,1064,'前阶从鹿灯通往棺材铺，后阶从鱼灯通往柏木行。由纸扎铺院内上楼，可越过窑院，从封泥库绕进漆作。',20,DARK,'start')
    stroke(1410,1056,1410+10*SCALE,1056,DARK,3)
    for k in (0,5,10):
        xpos = 1410+k*SCALE
        stroke(xpos,1051,xpos,1061,DARK,2)
    label(1457,1081,'10 m',15,DARK)
    add('</svg>')
    svg = '\n'.join(out)+'\n'
    fromstring(svg)
    return svg.encode('utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    content = drawing()
    if args.verify:
        if SHEET.read_bytes().replace(b'\r\n', b'\n') != content:
            raise SystemExit('Regenerate Docs/Design/Passages.svg')
    else:
        SHEET.write_bytes(content)
    print(SHEET)
