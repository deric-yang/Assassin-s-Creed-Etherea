"""Compile the six original tales, check every choice with and without evidence."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'Design/Reeds'
OUT=ROOT/'Content/River/Data/Reeds.json'
VMAP={'Jessica','George','Sarah','Gavin','Matilda','Roger'}


def key(name):
    assert re.fullmatch('[A-Za-z][A-Za-z0-9]*',name),name
    return name


def columns(text,n):
    fields=text.split('|')
    assert len(fields)<=n,text
    return fields+['']*(n-len(fields))


def cursor(pair):
    u,v=pair.split(':')
    return key(u),key(v)


# The album is a fixed 2x2 on each silk sheet. Explicitly bind panel and
# preferred voice to the ending, never to the order of its prose in the file.
CODA={
    'Byline': {'his':(0,'Xiu'),'her':(1,'Wei'),'both':(2,'Wei')},
    'Clay': {'keep':(0,'Jin'),'break':(1,'Jin'),'named':(2,'Fa')},
    'Glass': {'leave':(0,'Shen'),'young':(1,'Shen'),'meal':(2,'Shen')},
    'Ferry': {'guest':(0,'Han'),'smith':(1,'Shi'),'rower':(2,'He'),'empty':(3,'Shi')},
    'Curtain': {'loop':(0,'Nai'),'gong':(1,'Nai'),'still':(2,'Lan'),'twice':(3,'Nai')},
    'Cricket': {'dry':(0,'Deng'),'free':(1,'Qiu'),'loud':(2,'Fen'),'pass':(3,'Deng')},
}


def parse(path):
    meta={}
    actors={}
    stages={}
    stops={}
    for no,raw in enumerate(path.read_text(encoding='utf8').splitlines(),1):
        if not raw.strip() or raw.startswith('//'):continue
        prefix=raw[0]
        try:
            if prefix=='%':
                title,place,teaser,evidence=columns(raw[1:],4)
                assert title and place and teaser and not meta
                meta=dict(id=key(path.stem[2:]),title=title,area=place,premise=teaser,clue=key(evidence))
            elif prefix=='@':
                tag,name,skin,voice,pose,scale=columns(raw[1:],6)
                assert tag not in actors and voice in VMAP
                actors[key(tag)]=dict(id=tag,name=name,body=key(skin),voice=voice,pose=key(pose),scale=float(scale or 1))
            elif prefix==':':
                tag,title,locations=columns(raw[1:],3)
                assert tag not in stops
                p=[float(x) for x in locations.split(',')]
                if len(p)==4:p.append(1.43)
                assert len(p)==5 and 1.1<=p[-1]<=2.,locations
                stops[key(tag)]=dict(id=tag,place=title,at=p)
            elif prefix=='[':
                tag,desc=raw[1:].split(']',1)
                title,hint,awards,move,limit=columns(desc,5)
                ending=tag.startswith('*')
                tag=tag.lstrip('*')
                assert tag not in stages and title and hint
                scene=dict(id=key(tag),caption=title,notice=hint,items=[key(q) for q in awards.split(',') if q],
                           moves=dict(cursor(s) for s in move.split(',') if s),end=ending,seconds=0,default='',parts={})
                if limit:
                    seconds,default=limit.split('>')
                    scene.update(seconds=int(seconds),default=key(default))
                stages[tag]=scene
                now=None
            elif prefix=='>':
                assert now
                route,label=raw[1:].split(' ',1)
                dest,_,test=route.partition('?')
                assert not test or key(test.lstrip('!#'))
                now['lines'].append(dict(say=label,next=key(dest),test=test))
            elif prefix=='=':
                actor,other=cursor(raw[1:])
                assert actor not in scene['parts'] and actor in actors
                scene['parts'][actor]=stages[other]['parts'][actor]
                now=None
            else:
                actor,text=raw.split(' ',1)
                text,_,note=text.partition('|')
                assert len(note)<=77 and '|' not in note
                assert actor in actors and actor not in scene['parts']
                assert 2<=len(text)<=77,(text,len(text))
                scene['parts'][actor]=now=dict(text=text,lines=[])
                if note: now['observation']=note
        except Exception as exc:
            raise ValueError(f'{path.name}:{no} {raw}') from exc
    assert actors and 'start' in stages
    cast={}
    mapping=CODA[meta['id']]
    assert set(mapping)=={tag for tag,s in stages.items() if s['end']}
    assert sorted(a[0] for a in mapping.values())==list(range(len(mapping)))
    for tag,(panel,witness) in mapping.items():
        assert panel in range(4) and witness in actors
        stages[tag].update(panel=panel,afterword=witness)
    for a in actors:assert a in stops
    for s in stages.values():
        assert s['parts'].keys()==actors.keys(),(meta['title'],s['id'])
        assert all(p in stops and a in actors for a,p in s['moves'].items())
        assert len(s['notice'])<=57
        for who,part in s['parts'].items():
            bottom=folio_bottom(s['notice'],part['text'],part.get('observation',''))
            assert bottom<=536, (meta['title'],s['id'],who,'recalled text reaches the progress rule',bottom)
            voice=actors[who]['voice']
            record=(voice,part['text'])
            # Immutable IDs per approved text and voice. Inserting lines can't
            # relabel any submitted recording, including a shared memory.
            code='Q'+path.stem[0]+hashlib.sha256('|'.join(record).encode()).hexdigest()[:10]
            assert cast.setdefault(code,record)==record
            part['vo']=code
            labels=[r['say'] for r in part['lines']]
            assert len(labels)<=3 and len(set(labels))==len(labels) and all(1<=len(x)<=30 for x in labels),labels
            for c in part['lines']:
                assert not s['end'] and c['next'] in stages and c['next']!=s['id'], c
                test=c['test']
                if test:
                    if test.startswith('#'):assert test[1:]==meta['clue'],c
                    else:assert test.lstrip('!') in stages,c
        if s['seconds']:
            lead=[a for a,v in s['parts'].items() if v['lines']]
            assert len(lead)==1 and 7<=s['seconds']<=22 and s['default'] in stages
            assert not stages[s['default']]['seconds']
            s['speaker']=lead[0]
    meta.update(people=list(actors.values()),points=list(stops.values()),scenes=list(stages.values()))
    test_story(meta)
    return meta


def folio_bottom(hint, line, note):
    """Authoring check in RiverPouch's design units, including hanging punctuation from RiverRice."""
    def rows(body, width):
        count=0
        for text in body.splitlines():
            if not text: count+=1
            while text:
                stop=min(width,len(text))
                while stop<len(text) and text[stop] in '！？。」，；、〕》”’：……）—』': stop+=1
                while stop>1 and text[stop-1] in '「《（“‘『': stop-=1
                text=text[stop:]
                count+=1
        return count

    top=20+144
    witness=top+31*rows(hint,22)+16
    end=witness+35+30*rows(line,23)
    return end+47+28*rows(note,24) if note else end


def check_clay_pages(stages, paths, clue):
    """Catch missing setup before the player commits. A reader still needs to judge clarity."""
    cues = {
        "the lost family": r"卖瓜.{0,5}母女",
        "promised inscription": r"无一人遇难",
        "the sealed memory": r"封进佛耳",
        "two lines": r"两条绳",
        "the child held on": r"他没松手.{0,15}救命绳",
        "the speaker cut the towline": r"拴小船.{0,5}我割断的",
        "the sinking boats": r"渡船一起往下沉|两条船都要沉",
        "the twelve families": r"十二户",
        "what they stand to lose": r"过冬",
        "cost of testimony": r"炭钱.{0,4}得等",
    }
    for ending in ("named", "break"):
        recalled = stages[ending]["parts"]["Fa"]["text"]
        if not re.search(r"松手.{0,3}师父.{0,3}别割", recalled):
            raise ValueError(("Unanswered call in Clay", ending))
    if "别割" in stages["keep"]["parts"]["Fa"]["text"]:
        raise ValueError("The sealed memory must remain inaccessible this winter")
    outcomes = set()
    for ending, order in paths:
        scene = "start"
        pages = []
        previous = None
        for actor, choice in order:
            part = stages[scene]["parts"][actor]
            if previous != actor:
                pages.append(part)
            target = part["lines"][choice]["next"]
            if target in {"keep", "break", "consent"}:
                # Every route must carry this evidence in speech, even without the field notes.
                heard = "\n".join(p["text"] for p in pages)
                missing = [cue for cue, exp in cues.items() if not re.search(exp, heard)]
                if target == "consent":
                    if not clue or "第二道刀口" not in heard:
                        missing.append("the other knife mark")
                if missing:
                    raise ValueError(("Clay", ending, order, missing))
                outcomes.add(ending)
                break
            scene, previous = target, actor
            pages.append(stages[scene]["parts"][actor])
        else:
            raise ValueError(("Unreviewed decision in Clay", ending, order))
    expected = {"keep", "break", "named"} if clue else {"keep", "break"}
    if outcomes != expected:
        raise ValueError(("Missing Clay outcomes", outcomes, expected))


def test_story(story):
    stages={s['id']:s for s in story['scenes']}
    endings={k for k,s in stages.items() if s['end']}
    assert len(endings)>=3
    assert any(s['moves'] for s in story['scenes'])
    reached=set()
    edges=set()
    timed=set()
    for clue in (False,True):
        paths=[]
        def visit(k,seen,talkers,last,order):
            assert k not in seen,(story['id'],seen,k)
            stage=stages[k]
            reached.add(k)
            seen=seen|{k}
            if stage['end']:
                assert len(talkers)>=2 and len(order)>=4,(story['title'],k,order)
                paths.append((k,order))
                return
            advanced=False
            if stage['seconds']:
                assert last==stage['speaker'],stage['id']
                timed.add(k)
                visit(stage['default'],seen,talkers,last,order+['wait'])
            for actor,part in stage['parts'].items():
                for idx,c in enumerate(part['lines']):
                    test=c['test']
                    if test:
                        if test.startswith('#'):active=clue
                        elif test.startswith('!'):active=test[1:] not in seen
                        else:active=test in seen
                        if not active:continue
                    advanced=True
                    edges.add((k,actor,idx))
                    visit(c['next'],seen,talkers|{actor},actor,order+[(actor,idx)])
            assert advanced,(story['title'],k,seen)
        visit('start',set(),set(),None,[])
        got={k for k,order in paths}
        if story['id'] == 'Clay':
            check_clay_pages(stages, paths, clue)
        if clue:assert endings==got,(story['title'],endings-got)
        else:assert len(got)>=2 and endings!=got,(story['title'],got)
        if __name__=='__main__':print(story['title'],'clue' if clue else 'open',len(paths),'paths',len(got),'endings',len(timed),'timers')
    all_edges={(k,a,i) for k,s in stages.items() for a,v in s['parts'].items() for i in range(len(v['lines']))}
    assert reached==set(stages) and all_edges==edges,(set(stages)-reached,all_edges-edges)


def build():
    files=sorted(SOURCE.glob('[1-9]_*.txt'))
    assert len(files)==6
    tales=[parse(p) for p in files]
    assert sum(bool(s['seconds']) for t in tales for s in t['scenes'])>=2
    names=[p['name'] for t in tales for p in t['people']]
    assert len(set(names))==len(names)
    import posts
    posts.compile_notes(tales)
    return dict(version=1,tales=tales)


def vo(tales):
    lines={}
    for tale in tales:
        people={p['id']:p for p in tale['people']}
        for s in tale['scenes']:
            for a,b in s['parts'].items():
                entry=dict(Id=b['vo'],Voice=people[a]['voice'],Mandarin=b['text'])
                assert lines.setdefault(b['vo'],entry)==entry
    return list(lines.values())


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--verify',action='store_true')
    cli.add_argument('--act',type=int,choices=range(1,7))
    args=cli.parse_args()
    if args.act:
        parse(next(SOURCE.glob(f'{args.act}_*.txt')))
    else:
        obj=build()
        b=(json.dumps(obj,ensure_ascii=False,indent=1)+'\n').encode()
        if args.verify:assert OUT.read_bytes()==b
        else:OUT.write_bytes(b)
        all_lines=vo(obj['tales'])
        print(sum(len(t['scenes']) for t in obj['tales']),'scenes',sum(s['end'] for t in obj['tales'] for s in t['scenes']),'outcomes',
              len(all_lines),'lines',sum(len(q['Mandarin']) for q in all_lines),'characters')
