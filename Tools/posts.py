"""Six public installations. Furniture stays still while the loose evidence changes.
Lengths are in metres in the same local +Y front frame as bian_mesh.
"""
from pathlib import Path

# At rest the public bench has one standing space in front of the counter.
# name, centre(x,y,z), yaw, full collision extent, reader x/y, wide focus z/width
PLACES={
    'Byline':('Bill',-64.15,-118.366,0.015,0,3.33,0.74,3.07,-.431,1.393,1.438,4.812),
    'Clay':('Oath',-171.47,-87.43,15.2,90,1.82,0.644,.517,.782,.962,1.098,3.552),
    'Glass':('Vanity',90.496,-6.432,0,0,1.73,0.744,.885,-.402,1.144,1.081,2.885),
    'Ferry':('Oar',14.98,61.187,0,-90,1.88,0.743,2.114,.509,1.158,1.142,3.073),
    'Curtain':('Pit',43.542,-66.25,0,0,2.52,0.922,1.747,-.47,1.42,.951,3.83),
    'Cricket':('ReedCup',24.964,-58.931,0,0,2.274,0.848,2.01,-.451,1.326,1.11,3.276),
}


def blockout(s):
    for name,x,y,z,yaw,w,d,h,*_ in PLACES.values():
        s.box('Trace_'+name,(x,y,z+h*.5),(w,d,h),'Timber',yaw,dress=False)


def place(s):
    for name,x,y,z,yaw,*_ in PLACES.values():
        s.put('Trace'+name,(x,y,z),yaw,folder='Stories/Furniture',limit=44)


def notes():
    book={}
    for line in Path(__file__).resolve().parents[1].joinpath('Design/Reeds/Traces.txt').read_text(encoding='utf8').splitlines():
        if not line or line.startswith('//'):continue
        if line.startswith('%'):
            tale,caption=line[1:].split('|')
            assert tale not in book
            name,x,y,z,yaw,_,_,deck,u,v,h,w=PLACES[tale]
            view=book[tale]=dict(title=caption,body='Trace'+name,at=[x,y,z,yaw],stand=[u,v],wide=[h,w],
                                envelope=deck if tale in ('Clay','Glass') else 0.,leaves={})
        else:
            scene,who,first,prompt,second,camera=line.split('|')
            focus=[float(q) for q in camera.split()]
            assert len(focus)==5 and .3<focus[3]<2. and .1<focus[2]<2. and 0<=focus[4]<=60
            assert scene not in view['leaves'] and max(len(first),len(second))<=58 and len(prompt)<=16
            view['leaves'][scene]=dict(who=who,read=first,ask=prompt,detail=second,focus=focus,
                                        mesh='Trace'+name+scene[0].upper()+scene[1:])
    assert book.keys()==PLACES.keys()
    return book


def compile_notes(tales):
    book=notes()
    assert set(t['id'] for t in tales)==book.keys()
    for t in tales:
        gt=t['trace']=book[t['id']]
        assert gt['leaves'].keys()=={'start'}|{s['id'] for s in t['scenes'] if s['end']}
        actors={a['id'] for a in t['people']}
        assert all(note['who'] in actors for note in gt['leaves'].values())
