"""Offline two-storey route sheet for writers. Keep raw runs out of Git.

From an unchanged Windows build run the six Rounds probes. Record their
reports once with --record Eaves230=23042 and --override WPC=23041.
The compact readings can then regenerate the sheet on a clean checkout.
"""
import argparse
from hashlib import sha256
import json
from math import dist
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from yard_circuit import ROOT, CASES, lanes, route, walk
from yard_plate import SHEET, SCALE, WEST, HEAD, BED, NOOK, ORIGINS

SOURCE = ROOT/'Design/Survey/Circuits.html'
RECORD = ROOT/'Design/Survey/Circuits.json'
DEST = ROOT/'Docs/Design/Walks.html'


def read_run(build,case,stamp):
    if not re.fullmatch('Eaves[0-9]+',build) or not re.fullmatch('[0-9]{1,14}',stamp):
        raise ValueError('Choose the package name and the numeric tag of the walk')
    run='heronDawnHUD'+case+stamp
    src=ROOT/'QA/Standalone'/build/'Saved/Checks'/run
    raw=(src/'report.json').read_bytes()
    stats=json.loads(raw)
    rows=walk(case)
    if (src/'Walk.txt').read_text('ascii').splitlines()!=rows:
        raise ValueError(f'Replay {case}, the walk has changed')
    expected=dict(case=run,null_rhi=False,completed=len(rows),
        resets=0,blocked=0,matched_lines=13,blocked_unmasked=1,folded_maps=4,
        marked_room=sum(x.startswith('doorstep ') for x in rows),
        on_foot=sum(x.startswith(('go ','run ')) for x in rows),
        home_letters=sum(x.startswith('letter - ') and x.endswith(' 1') for x in rows),
        family_letters=9,folio_checks=2,owned_checks=5)
    expected['pass']=True
    for key,want in expected.items():
        if stats.get(key)!=want:raise ValueError((run,key,want,stats.get(key)))
    if not stats['png_saved'] or not 250<stats['metres']<750:raise ValueError(run)
    return dict(report=run,sha256=sha256(raw).hexdigest(),
                metres=round(stats['metres'],3),steps=stats['on_foot'],
                guides=stats['marked_room'],walk=signature(case))


def signature(case):
    return sha256(('\n'.join(walk(case))+'\n').encode('ascii')).hexdigest()


def axis(p,floor):
    x,y,z=p
    return [round(ORIGINS[floor]+(x-WEST)*SCALE,2),round(222+(y-HEAD)*SCALE,2)]


def step_points(start,finish,points):
    # Clip only the prologue by the river. Both the actual lower entrance
    # and the elevated one are kept, including vertical changes on stairs.
    pts=list(points)
    while len(pts)>1 and pts[1][1]<HEAD:
        pts.pop(0)
    if pts[0][1]<HEAD:
        a,b=pts[:2]
        if a[2]!=b[2] or b[1]<=a[1]:raise ValueError('Check the entrance at the two gates')
        f=(HEAD-a[1])/(b[1]-a[1])
        pts[0]=(a[0]+f*(b[0]-a[0]),HEAD,a[2])
    runs=[[],[]]
    changes=[]
    for a,b in zip(pts,pts[1:]):
        if a[2]!=b[2]:
            if abs(a[0]-b[0])<.02:stairs='纸作院木梯'
            elif max(a[1],b[1])<80:stairs='鹿灯前阶'
            else:stairs='鱼灯后阶'
            changes.append(stairs+('上楼' if a[2]<b[2] else '下楼'))
        for level in {a[2],b[2]}:
            lines=runs[int(level==NOOK)]
            hit=axis(a,level)
            if not lines or lines[-1][-1]!=hit:lines.append([hit])
            lines[-1].append(axis(b,level))
    if any(p[2] not in (BED,NOOK) for p in pts):raise ValueError(pts)
    level='下街' if pts[-1][2]==BED else '上街'
    return dict(src=start,end=finish,runs=runs,
                last=axis(pts[-1],pts[-1][2]),floor=int(pts[-1][2]==NOOK),
                metres=round(sum(dist(a,b) for a,b in zip(pts,pts[1:])),1),
                via='、'.join(changes) if changes else level+'平路')


def cards(catalog):
    graph,goals=lanes()
    cards=[]
    for case in CASES:
        code=case[-3:]
        entry=catalog['walks'][code] if catalog else None
        if entry and (entry['walk']!=signature(case) or
                      not re.fullmatch('heronDawnHUD'+case+r'\d+',entry['report'])):
            raise ValueError('The route changed. Walk again before recording '+case)
        x,y,z=next(row.split()[2:5] for row in walk(case) if row.startswith('run - -206.32 49 '))
        here=tuple(map(float,(x,y,z)))
        before='B' if code.startswith('W') else 'A'
        parts=[]
        for end in code+'DM':
            points=[here]+[p for p,_ in route(graph,here,goals[end])]
            parts.append(step_points(before,end,points))
            before,here=end,goals[end]
        if parts[0]['floor']!=int(code.startswith('W')):raise ValueError('Entry changed')
        cards.append(dict(code=code,legs=parts,source=entry))
    return cards


def plates():
    """Crop the two panels without changing the original technical sheet."""
    root=ET.parse(SHEET).getroot()
    for node in root.iter():node.tag=node.tag.split('}')[-1]
    # All lettering stays searchable. Survey dimensions belong in the full
    # plate. Leave the centre of each room clear for a moving guide.
    for node in list(root):
        if node.tag in ('title','desc','style'):
            root.remove(node)
        elif node.tag=='text':
            size=int(node.get('font-size'))
            if size<=14 or float(node.get('y'))<214 or float(node.get('y'))>941:
                root.remove(node)
            elif size==19:
                node.set('y',str(round(float(node.get('y'))-18.,1)))
                node.set('class','room')
                # Keep the vertical path through the main shops readable even
                # in the overview. Do not shift the measured door or route.
                title=node.text
                spine={'素雪纸扎铺':617,'万年棺材铺':983,'九泉冥器':402}
                if title in spine:
                    x=spine[title]
                    node.text=None
                    for pos,anchor,text in [(x-11,'end',title[:2]),(x+11,'start',title[2:])]:
                        ET.SubElement(node,'tspan',{'x':str(pos),'text-anchor':anchor}).text=text
                elif title in ('青泥窑','糊作间','寄魂堂','漆作'):
                    x={'青泥窑':370,'糊作间':578,'寄魂堂':655,'漆作':943}
                    node.set('x',str(x[title]))
                    if title=='青泥窑':
                        node.set('style','font-size:17px')
            else:
                if node.text=='去木行的后阶':
                    node.set('x','406')
                    node.text='通柏木行'
                node.set('class','note')
    for item in root:
        if item.tag=='circle' and item.find('title') is not None:
            item.set('class','speaker')
    def layer(names):
        return ''.join(ET.tostring(t,encoding='unicode') for t in root if (t.tag=='text')==names)
    return f'<g id="buildings">{layer(False)}</g><g id="names">{layer(True)}</g>'


def page(catalog, album=None):
    template=SOURCE.read_text('utf-8')
    slots={'<!--plate-->':plates(),
           '/*album*/null':json.dumps(album,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'),
           '/*journeys*/[]':json.dumps(cards(catalog),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'),
           'EDITION':catalog['build'] if catalog else '路引预览'}
    for key,body in slots.items():
        if template.count(key)!=1:raise ValueError('Check template tag '+key)
        template=template.replace(key,body)
    return template.encode('utf-8')


def sheets(spec,override):
    name,tag=spec.split('=')
    labels={case[-3:]:tag for case in CASES}
    for pair in override:
        key,v=pair.split('=')
        if key not in labels:raise ValueError('Unknown route '+key)
        labels[key]=v
    return dict(build=name,walks={case[-3:]:read_run(name,case,labels[case[-3:]]) for case in CASES})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    op=parser.add_mutually_exclusive_group()
    op.add_argument('--record',metavar='BUILD=TAG')
    op.add_argument('--check',action='store_true')
    op.add_argument('--preview',action='store_true')
    parser.add_argument('--override',action='append',default=[],metavar='ORDER=TAG')
    args=parser.parse_args()
    if not args.record and args.override:parser.error('Use --override with --record')
    if args.preview:
        path=ROOT/'QA/RoutePreview.html'
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(page(None))
        print('Preview only',path)
    else:
        records=sheets(args.record,args.override) if args.record else json.loads(RECORD.read_bytes())
        output=page(records)
        if args.check:
            if DEST.read_bytes().replace(b'\r\n',b'\n')!=output:
                raise SystemExit('The recorded route diagram needs review')
        else:
            if args.record:
                RECORD.write_bytes((json.dumps(records,indent=2)+'\n').encode('utf-8'))
            DEST.write_bytes(output)
        print(DEST,len(records['walks']),'recorded itineraries')
