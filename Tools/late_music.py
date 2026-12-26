"""Two local compositions for the five houses and the well.
Continue the project's own East Wind score and single-note library.
Keep them out of the six-petal instrument, which quotes the first six
neighbourhoods. The pair are carried on the sides of a double fan.
"""
import sys
from string_room import Players,ROOT,OUT,BANK,SOURCES,RACK,sha,data,store,RATE,midi

ALBUM=ROOT/'Design/Voices/Evening.json'
def feast():
    # Hand a cup around the room. A light pair of pickups always turns
    # into someone else's first beat. 4 + 12 + 10 + 6 + 12 + 4.
    t=Players('Stem',97,4,48,57,51379,2.21,.432)
    invitation='5- 1 2:2 1 2 3 0|2:2 5-:3 0 5- 6-|1 2 3:3 5 6 5|2:3 3 1:2 0:2'
    t.line('g',0,invitation,.899,pan=-.38)
    t.line('z',2,'0:4 8:2 ^9 8|6 5 3 2 3:3 2',.641)
    t.line('z',4,'/5:3 8 6 5 2 3|5 0 5 6 /8:3 9|A:2 8 6 5:2 3 2|3:2 2 1 2:3 0',.979)
    t.line('t',6,'3:3 5 6:4|5:2 5 3 /2:4|3:3 1 5- 6- 2:2|1:3 2 3:3 5|6:3 8 6:2 3:2|5:5 0:3',.914)
    t.line('g',8,'8 6 5:2 3:2 2:2|3 2 1 5- 6- 1 2 3|5 3 5:2 ^6 5 3 2|3 5 6:2 5 2 3 0',.762)
    t.line('a',12,'0:2 8 9 /A:2 9 8|9:3 6 8:2 6 5|^6:2 8:2 3 5 6:2|5:4 0 2 3 5',.727,pan=.114)
    t.line('s',13,'0 3 5 3 0 6 3:2|2:2 1:2 6-:2 1 2|3 2 1 5- 6-:2 0:2',.811)
    # Sit down at the next table for a quieter, longer answer.
    t.line('e',16,'/6:3 5 3:2 2 3|5:3 3 2:3 1|6-:4 1 2 3:2|2:6 0:2|0 3 6 5 6:3 8|/9:4 8:2 5:2|6:3 8 5:3 3|5:4 /3:3 2|1:3 6- 1:3 2|3:5 0 2 3',.934)
    t.line('h',19,'0 8 6 5 2 1 2:2|3:2 2:2 1:2 0:2',.621,pan=.482)
    t.line('z',22,'6 0 6 3 5 2 3 1|2 1 2:3 5 6 5|/8:2 8:2 6 5 2 3|1:4 0:4',.789,pan=-.37)
    # Three short answers, each higher, then all voices overlap.
    for n,kind in enumerate(['g','h','z']):
        t.line(kind,26+n*2,['5- 1 2:2 1 2 3 1|5-:4 0:4','2 3 5:2 3 5 6 5|2:4 0 1 2 3',
            '5 6 8:2 6 8 9 8|6:3 9 8 5 6 5'][n],.86,pan=-.36+.33*n)
        t.line('s',27+n*2,'1:2 0 2 3 0 2 3',.536)
    t.line('z',32,'/8:3 9 8 6 5 3|5:2 6:2 ^8:2 0:2|3 5 6 8 9:2 8 6|5:3 3 2:2 1 2',.854)
    t.line('a',34,'0 8 A:2 9 8 6 8|9:5 0 8 9|A:2 9:2 8 9 A:2|C:3 A 9:2 8 6|8:4 9 6 8:2|5:4 0:4',.743)
    t.line('t',36,invitation,.74)
    t.line('e',39,'0:3 5 3:3 2|5:2 3 5 6:3 8|9:2 8:2 6 5 3:2|2:2 1 2 5:3 3|1:6 0:2',.841)
    t.line('g',40,'8 6 5:2 3 2 3:2|5 3 2 1 6- 1 2 3|1:3 2 3 5 3 2|5- 6- 1:2 0 5- 6- 1',.791)
    t.line('z',44,'3:3 2 1 6- 1 3|5-:3 6- 2 1 6- 2|1:4 0 1 2:2|5-:3 0:5',.837)
    t.add('c',.114,'8',4.,.272)
    for j in [4,12,22,32,38,44]:
        t.sweep('z',4*j,'1 3 5 6 8' if j%8==4 else '6 5 3 2 1',.072,.48)
    for j,d in enumerate('1 5 3 2  5 1 6 2  1 6 2 5  1 3 2 5  6 2 1 5  6 3 2 5  1 5 1 2  3 6 5 2  1 6 2 5  1 3 6 2  3 6 5 1  1 5 1 5'.split()):
        beat=j*4
        low=midi(d,t.tonic)-12
        if j>=4 and j<46:
            t.add('v',beat-.123,low-12,4.52,.94,-.13)
        t.add('g' if j%3 else 'h',beat,low,2.86,.691,.29)
        if j not in (0,3,19,27,45,47):
            t.add('h',beat+1.52,low+7,1.62,.446,.31)
            t.add('g',beat+2.42,low+12,.68,.484,-.27)
        if j in (4,12,32,40):t.add('p',beat,48,.84,.712)
        if 3<j<16 or 25<j<44:
            for when,k,v in [(0,'p',.394),(1.49,'m',.42),(2.527,'w',.368),(3.017,'m',.436)]:
                t.add(k,beat+when,60 if k=='w' else 48,.516,v)
            if j%4==3:t.add('w',beat+3.52,60,.531,.412)
    return t

def behind():
    # Uneven distances between water drops. The fourth answer is missing.
    # The sheng-like air of the low reeds opens and closes with the rock.
    t=Players('Behind',55,4,29,53,70624,5.33,.667)
    for j,d in enumerate('6 6 2 3  6 1 2 6  6 5 3 6  1 1 2 6  5 2 3 3  6 2 1 5  6 3 2 6 6'.split()):
        low=midi(d,t.tonic)-24
        t.add('v',j*4-.27,low,5.63,1.01,-.22)
        if j not in (10,11,16,17,26,27):
            t.add('r',j*4+1.13,low+19,3.91,.573,.27)
        if j in (0,4,9,13,19,22,26):
            t.add('b',j*4-.94,low+12,7.62,.441,.01)
        if j%3==1 or j in (3,5,8,14,21):
            t.add('g',j*4+.11,low+12,1.53,.467,-.11)
        if j in (4,8,14,15,16,20,21,23,24,27):
            t.add('m',4*j,48,.52,.232)
            t.add('m',4*j+1.72,48,.616,.182)
    for j in [1,9,17,24]:
        t.line('z',j,'0:2 3:3 0 ^2 0|6-:3 0:2 1 0:2',.592,pan=-.457)
        t.add('c',j*4+5.486,'6',3.157,.332,.29)
        if j!=24:t.line('h',j+2,'0:3 2 0:2 3:2|5-:5 0:3',.521,pan=.472,lag=.14)
    t.line('t',3,'0:5 1 6-:2|/2:6 0:2|1:3 6- 3:4|2:6 0:2',.51)
    t.line('e',7,'0:3 6-:5|1:3 /2:5|3:5 0:3|0:2 2:3 1:3|6-:6 0:2',.616,pan=.344)
    t.line('g',10,'0:2 3 1 2:2 6- 0|3-:7 0|6-:2 1:2 2 0 5-:2|3-:4 0:4',.664)
    t.line('t',13,'1:6 0:2|/2:3 4 3:4|6-:7 0|0:2 3 2 1:2 6-:2|2:5 0:3',.595,pan=-.12)
    t.line('e',18,'0:4 3:4|/6:6 0:2|5:3 3 4:3 3|/2:4 1:2 6-:2|5-:4 0:4',.684,pan=.139)
    t.line('h',22,'0:5 3 2:2|6-:2 1:3 0:3|2:3 5- 0:4|6-:6 0:2',.581)
    for beat,key,vol in [(11.736,'6',.335),(50.77,'2',.439),(84.621,'6',.47),(107.53,'3',.52)]:
        t.add('c',beat,key,3.316,vol,pan=-.42 if beat>75 else .604)
    return t

if __name__=='__main__':
    if '--verify' in sys.argv:
        entries=data(ALBUM)
        assert [t['name'] for t in entries]==['Stem','Behind']
        for e in entries:assert sha(OUT/e['file'])==e['sha256']
        print('Verified 2 late pieces')
    else:
        tracks=[]
        for composer in [feast,behind]:
            track=composer()
            tracks.append(track.export())
            del track
        library={v['file']:v for v in (data(BANK/'Sources.json') if (BANK/'Sources.json').exists() else data(SOURCES)['files'])}
        for k in RACK:assert k in library and sha(BANK/k)==library[k]['sha256'],k
        store(ALBUM,tracks)
        store(ALBUM.with_name('EveningInstruments.json'),dict(license='CC0-1.0',
            notes='Individual notes for two original pieces. Credits in Design/EastWind.md.',
            files=[library[k] for k in sorted(RACK)]))
