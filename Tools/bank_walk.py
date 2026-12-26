"""Build a repeatable walk into the river and back up every open slip.
Run from the project root and pass the probe name to Tools/play.ps1.
"""
from argparse import ArgumentParser
from math import cos
from bow_quay import offset
from pathlib import Path
import re

from forks import BRIDGES, LANDINGS, LOFT, SOUNDINGS

ROOT=Path(__file__).resolve().parents[1]


def gap(a,b,c,d):
    def distance(u,v,p):
        t=max(0.,min(1.,((p-u)/(v-u)).real))
        return abs(p-u-t*(v-u))
    # A perpendicular crossing, even if all four ends are clear.
    cross=((b-a).conjugate()*(d-c)).imag
    if abs(cross)>1.e-8:
        u=((c-a).conjugate()*(d-c)).imag/cross
        v=((c-a).conjugate()*(b-a)).imag/cross
        if 0<=u<=1 and 0<=v<=1:
            return 0.
    return min(distance(a,b,c),distance(a,b,d),distance(c,d,a),distance(c,d,b))


def clear():
    text=(ROOT/'Source/Bianjing/RiverDistrict.cpp').read_text('utf8')
    sections=text.split('FGuard Sections[]={',1)[1].split('};',1)[0]
    offset=re.search(r'Along=G.Reach==(\d+) && G.Bank==(\d+)\?([.0-9]+):\.5;',text)
    slide={(int(offset[1]),int(offset[2])):float(offset[3])}
    decks=[b[:4] for b in BRIDGES]+[('Step',p,q,w) for p,q,w in LANDINGS]+[('Loft',*LOFT,2.3)]
    clearances=[]
    for i,j,lit in re.findall(r'{(\d+),(\d+),(true|false)}',sections):
        i,j=int(i),int(j)
        a,b=[complex(s[0],s[j]) for s in SOUNDINGS[i:i+2]]
        turn=(b-a)/abs(b-a)
        # In game the guard is displaced slightly toward dry land.
        light=lit=='true'
        centre=a+(b-a)*slide.get((i,j),.5)-1j*turn*(1 if j%2 else -1)*(.112 if light else .017)
        half=turn*(.23 if light else 1.26)
        for label,p,q,w in decks:
            margin=gap(centre-half,centre+half,complex(*p[:2]),complex(*q[:2]))-w/2-(.225 if light else .11)
            clearances.append((margin,label,i,j))
    assert len(clearances)==18*len(decks)
    assert min(clearances)[0]>.25,min(clearances)
    print('Narrowest gap at a bridge or stair',min(clearances))


def orders():
    i=0
    for s in (-1,1):
        for end in (-1,1):
            for centre in (123.,150.,209.,232.):
                if s>0 and end>0 and centre==150.:
                    continue
                y=end*(centre+1.58*s*cos(centre*1.137))
                shift=offset(s,y)
                yield f'place - {shift+14.3*s} {y:.3f} 0.05 {180 if s>0 else 0} -14'
                yield 'wait - 0.342'
                yield f'paddle Sea{i} {shift+7.45*s} {y:.3f} -2 0.49 7'
                yield f'shore Ash{i} {shift+14.523*s} {y:.3f} 0 0.44 8'
                i+=1
    assert i==15


if __name__=='__main__':
    ap=ArgumentParser()
    ap.add_argument('probe',nargs='?')
    args=ap.parse_args()
    clear()
    if args.probe:
        assert re.fullmatch(r'heronDawnHUD[a-zA-Z0-9]+',args.probe)
        d=ROOT/'Saved/Checks'/args.probe
        d.mkdir(parents=True,exist_ok=True)
        with (d/'Walk.txt').open('x',encoding='ascii') as f:
            f.write('\n'.join(orders())+'\n')
