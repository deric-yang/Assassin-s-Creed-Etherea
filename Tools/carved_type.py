"""Use the actual game fonts for the carving tools, including inside Blender.

These two TTFs expose Unicode cmap 4 or 12. Blender draws .notdef as a
rectangle, so checking the presence of triangles after tessellation isn't
enough. ink_check.py compares the character sets with fontTools.
"""
from functools import lru_cache
from pathlib import Path
from struct import unpack_from

TYPE=Path(__file__).resolve().parents[1]/'Content/River/Type'
FACES=('MaShanZheng-Regular','LXGWWenKai-Medium')

@lru_cache(maxsize=3)
def codes(stem):
    b=(TYPE/(stem+'.ttf')).read_bytes()
    def u16(i):return unpack_from('>H',b,i)[0]
    def u32(i):return unpack_from('>I',b,i)[0]
    base=next(u32(i+8) for i in range(12,12+16*u16(4),16) if b[i:i+4]==b'cmap')
    records=[(u16(i),u16(i+2),base+u32(i+4)) for i in range(base+4,base+4+8*u16(base+2),8)]
    maps={u16(p):p for platform,encoding,p in records if platform==0 or (platform==3 and encoding in (1,10))}
    table=set()
    if 12 in maps:
        p=maps[12]
        for i in range(p+16,p+16+12*u32(p+12),12):
            a,z,gid=unpack_from('>III',b,i)
            table.update(range(a+(gid==0),z+1))
    else:
        p=maps[4]
        n=u16(p+6)//2
        for j in range(n):
            end=p+14+2*j
            offset=end+6*n+2
            delta=u16(end+4*n+2)
            for ch in range(u16(end+2*n+2),u16(end)+1):
                if u16(offset):
                    raw=u16(offset+u16(offset)+2*(ch-u16(end+2*n+2)))
                    if raw==0:continue
                else:raw=ch
                if (raw+delta)&65535:table.add(ch)
    return frozenset(table)

def face(char):
    for stem in FACES:
        if ord(char) in codes(stem):return TYPE/(stem+'.ttf')
    raise ValueError('No outline for '+char)
