"""Illustrated epilogue for the walking album. Only use actual rendered letters."""
from pathlib import Path
import json
import re

from yard_lights import POOL, SHELF, review

ROOT = Path(__file__).resolve().parents[1]


def read_tales():
    # The fourth family changes its signature at the turning point. Read it
    # and the letters from the actual game so that a revision reaches print.
    code = (ROOT/'Source/Bianjing/RiverVigil.cpp').read_text(encoding='utf-8-sig')
    block = code.split('const FLetter Letters[]={', 1)[1].split('};', 1)[0]
    value = r'TEXT\("([^"]+)"\)'
    pattern = r'\{\s*' + r',\s*'.join([value]*3) + r',\s*(?:'+value+r'|nullptr)\s*\}'
    lines = re.findall(pattern, block)
    if len(lines)!=7 or [i for i,row in enumerate(lines) if row[-1]]!=[2,3,5]:
        raise ValueError('Check family order and positions in the two runs')
    rename=re.search(r'H\.Headline=Sheet==3 && Returned\?'+value+r':Letter\.Hand;',code)
    if not rename:raise ValueError('Check the fourth signature')
    people = []
    for n,(old,before,after,later) in enumerate(lines):
        new=rename[1] if n==3 else old
        people.append(dict(hands=[old,new,new],leaves=[before,after,later or after],
                           lights=[False,True,not bool(later)]))
    night=(ROOT/'Source/Bianjing/RiverNight.cpp').read_text(encoding='utf-8-sig')
    choice=re.findall(r'Ask\(19[01],'+value+r'\);',night)
    if len(choice)!=2:raise ValueError('Check the decision at the last altar')
    return dict(people=people,choices=choice)


def render(trials,copy,pond):
    from yard_story import backwater
    source = read_tales()
    for name,route in [('Backwater',backwater()),
                       ('Wake',(ROOT/'Design/Boatwalk/Wake.txt').read_text('ascii').splitlines())]:
        folder=trials[name]
        if (folder/'Walk.txt').read_text('ascii').splitlines()!=route:
            raise ValueError('Run '+name+' again after route changes')
        review(folder,name=='Backwater')
    control=trials['Family']
    if ((control/'Walk.txt').read_text('ascii').splitlines()!=
        (ROOT/'Design/Boatwalk/Family.txt').read_text('ascii').splitlines()):
        raise ValueError('Repeat the initial visit')
    before=json.loads((control/'report.json').read_bytes())
    if before['family_letters']<7 or before.get('home_letters',0):
        raise ValueError('Expected the seven unopened lights')
    # Six views of the shelf and rows below. The wide opening shot is
    # framed lower and closer to the edge. The later two use the same lens.
    source['wide']=[
        [copy('Wake/Still'),copy('Wake/Berths')],
        [copy('Wake/Lotuses'),copy('Wake/Returns')],
        [copy('Backwater/Lotuses'),copy('Backwater/Returns')]
    ]
    source['pool']=POOL
    source['first']=((.026,.79),(.205,.761),(.362,.738),(.502,.72),
                     (.646,.738),(.802,.761),(.981,.79))
    source['shelf']=SHELF
    source['letters']=[[copy(f'{name}/L{n}') for n in range(7)]
                       for name in ('Family','Wake','Backwater')]
    template=(ROOT/'Design/Survey/Seven.html').read_text('utf-8')
    template=template.replace('index.html#POND',f'index.html#{pond}')
    if template.count('/*letters*/null')!=1:raise ValueError('Missing letters')
    data=json.dumps(source,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    return template.replace('/*letters*/null',data).encode('utf-8')
