"""Compare each meeting and its voice against the seating plan.
Place is for voice checks. The two continuous routes are in wine_walk.
"""
from pathlib import Path
import sys,json
from quarter_plan import ROOT,real

def visits(fast):
    guests=json.loads((ROOT/'Content/River/Data/Diners.json').read_bytes())['guests']
    suited={n['key']:n for n in guests if 'key' in n and not n.get('upper')}
    lengths=json.loads((ROOT/'Content/River/Data/Visitors.json').read_bytes())['seconds']
    voices={'Song':[165,166,167,171],'Noodles':[168],'Master':[169,170]}
    assert len(suited)==20
    assert sorted(n['line'] for n in suited.values() if n.get('chamber'))==list(range(201,211))
    for key in ['Door','Window','Hill','Way','River','Tree','Hired','Noodles','Master','Song']:
        n=suited[key]
        yield 'place - '+' '.join(real(float(v)) for v in [*n['mark'],n['face'],-8.])
        yield 'wait - '+('1.42' if key in ('Door','Way','Hired','Song') else '.893')
        beats=[n['line']]+voices.get(key,[])
        for i,number in enumerate(beats):
            yield 'use -' if i==0 else 'one -'
            yield 'wait - '+('1.73' if not i else '1.056')
            ident='D'+str(number)
            yield f'say {key}{i} Feast{key} {ident} {3 if key=="Door" else int(i+1<len(beats))}'
            if not fast:yield 'wait - '+real(lengths[ident]-(.752 if i==0 else .51))
        yield 'exit -'
        yield 'wait - 1.296'
    yield 'own - DoubleFan'
    yield 'key - B'
    yield 'wait - 1.404'
    yield 'inspect - DoubleFan'
    for op,mark,id,side in [('Enter','Front',6,0),('Enter','Back',7,1),
                            ('Q','Face',6,0),('R','Fold',-1,0)]:
        yield 'key - '+op
        yield 'wait - 1.23'
        yield f'fan {mark} {id} {side}'
        if not fast:yield 'wait - 4.52'
    yield 'key - B'
    yield 'wait - 1.42'
    yield 'use -'
    yield 'wait - 1.88'
    yield 'say Name FeastSong D171 0'
    yield 'exit -'
    yield 'wait - 1.26'

if __name__=='__main__':
    print('\n'.join(visits('--quick' in sys.argv)))
