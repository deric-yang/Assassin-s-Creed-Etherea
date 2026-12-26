"""Compare light for each of the seven families in the three independent rendered views.

For the fixed Wake and Backwater cameras only. Measure source bytes,
including antialiasing and real occlusion. Do not alter the pictures.
"""
import argparse
import json
from pathlib import Path
from PIL import Image


POOL = ((.080,.537),(.236,.497),(.373,.462),(.500,.445),
        (.629,.463),(.767,.497),(.919,.535))
SHELF = tuple((x,.548) for x in (.180,.278,.383,.497,.600,.706,.819))


def light(file,points,dx,dy):
    with Image.open(file) as f:
        if f.width<1280 or f.width*9!=f.height*16 or f.mode not in ('RGB','RGBA'):
            raise ValueError('Check the 16:9 colour capture at '+str(file))
        pixels=f.load()
        for u,v in points:
            samples=hot=0
            for y in range(round(f.height*(v-dy)),round(f.height*(v+dy)),2):
                for x in range(round(f.width*(u-dx)),round(f.width*(u+dx)),2):
                    r,g,b=pixels[x,y][:3]
                    samples+=1
                    hot+=int(r>248 and g>227 and b>179)
            yield 100*hot/samples


def review(folder,private):
    report=json.loads((folder/'report.json').read_bytes())
    if (report['case']!=folder.name or not report['pass'] or report['null_rhi'] or
        not report['png_saved'] or report['home_letters']!=(4 if private else 7)):
        raise ValueError('Check rendered walk and family count in '+str(folder))
    desired='1100101' if private else '1111111'
    for name,values,low,high in (
        ('Pool',light(folder/'Lotuses.png',POOL,.031,.039),5,18),
        ('Window',light(folder/'Returns.png',SHELF,.018,.038),6,10),
        ('Letters',(next(light(folder/f'L{i}.png',[(.347,.516)],.175,.131)) for i in range(7)),5,18)
    ):
        data=list(values)
        read=''.join('1' if v>=high else '0' if v<=low else '?' for v in data)
        print(f'{name:7} {read}  '+', '.join(f'{v:.1f}' for v in data))
        if read!=desired:
            raise ValueError(f'Review the {name} lights at {folder}. Expected {desired}, saw {read}')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--private',action='store_true')
    args=parser.parse_args()
    review(args.folder,args.private)
