"""Typeset an original atlas of location marks from Zhi Mang Xing.
FreeType supplies glyph outlines. Synthetic dry bristle coverage and feathering
are computed once in the build. No reference image or screenshot is sampled.
"""
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageFont
from fontTools.ttLib import TTFont
import hashlib
home=Path(__file__).resolve().parents[1]
source=home/'Content/River/Type/ZhiMangXing-Regular.ttf'
out=home/'SourceAssets/Handscroll'
chars='汴河青溪蓝染坊虹桥苇南埠影戏巷牡丹看台棚蹴鞠场望火楼巡院东门城垣水绞车阁鳌山灯市油行作绢街柳荫茶飞廊纸马桑畦渡头木排听澜京图记春游狮百莲塘小儿畔归鹤酒旗鱼社内外西上宋清明月轮塔潮栖云含章天王殿闻钟大雄宝寮松间岭风脊试泉亭观藏经书叠翠寺伦堂僧候禾芦湾渔浦北郭麦坞竹涧草燕尾坡丝壶长庆馆双汊肆梁家香汤饼济生药铺刺客信条胡炉槐下烤面弩丰乐借井鬼'
side=288
columns=13
rows=(len(chars)+columns-1)//columns
def field(rng,dims,sz):
    a=rng.standard_normal(sz,dtype=np.float32)
    return nd.zoom(a,(dims[0]/sz[0],dims[1]/sz[1]),order=1)
def ink(char):
    n=side
    rng=np.random.default_rng(932+ord(char))
    probe=ImageFont.truetype(str(source),n)
    x,y,r,b=probe.getbbox(char)
    style=ImageFont.truetype(str(source),round(.874*n*n/max(r-x,b-y)))
    shape=style.getmask(char,mode='L')
    w,h=shape.size
    plane=np.array(shape,dtype='f4').reshape(h,w)/255.
    y,x=np.nonzero(plane>.34)
    plane=plane[y.min():y.max()+1,x.min():x.max()+1]
    alpha=np.zeros((n,n),dtype='f4')
    h,w=plane.shape
    assert h<n-8 and w<n-8
    ax,ay=(n-w)//2,(n-h)//2
    alpha[ay:ay+h,ax:ax+w]=plane
    on=alpha>.5
    dist=(nd.distance_transform_edt(on)-nd.distance_transform_edt(~on)).astype('f4')
    dist+=.69*(alpha-.5)
    grain=field(rng,on.shape,(n,n))
    # The brush travels diagonally, pressure builds towards the centre.
    v,u=np.mgrid[:n,:n].astype('f4')
    rays=field(rng,on.shape,(17,n))
    bristle=nd.map_coordinates(rays,(v,u+.39*v+4*np.sin(.048*v)),order=1,mode='wrap')
    # Coarse fibres, individual hairs, light abrasions in broad downstrokes.
    dist+=grain*.756+bristle*.86+field(rng,on.shape,(31,24))*.795
    a=np.clip(.55+.456*dist,0.,1.)
    a*=1.-.57*np.clip((bristle-1.46)*2.35,0.,1.)*np.clip((9.-dist)*.14,0.,1.)
    a*=np.clip(.989+grain*.022,.82,1.)
    a=np.maximum(a,.18*nd.gaussian_filter(a,sigma=1.7))
    return a
def make():
    import re
    hud=(home/'Source/Bianjing/RiverHUD.cpp').read_text('utf8')
    places=hud.split('FString Place(',1)[1].split('FString Guidance(',1)[0]
    used=''.join(re.findall(r'TEXT\("([^"]+)"\)',places))
    used+=re.search(r'constexpr TCHAR Title\[\]=TEXT\("([^"]+)"\)',hud).group(1).replace('·','')
    missing=sorted(set(used)-set(chars))
    assert not missing,('Add ink characters for the new district',missing)
    assert max(columns,rows)*side<=4096
    table=TTFont(str(source)).getBestCmap()
    missing=[c for c in chars if ord(c)not in table]
    assert not missing,missing
    target=np.zeros((rows*side,columns*side),dtype=np.uint8)
    for i,char in enumerate(chars):
        v,u=divmod(i,columns)
        target[v*side:(v+1)*side,u*side:(u+1)*side]=np.rint(255*ink(char))
    pixels=Image.new('RGBA',(target.shape[1],target.shape[0]),'white')
    pixels.putalpha(Image.fromarray(target))
    pixels.save(out/'Locations.png',compress_level=6)
    print(len(chars),pixels.size,hashlib.sha256((out/'Locations.png').read_bytes()).hexdigest())
    bg=Image.new('RGB',pixels.size,'#344859')
    bg.paste(pixels,(0,0),pixels)
    bg.thumbnail((1080,1080),Image.Resampling.LANCZOS)
    bg.save(home/'QA/Script_Locations.png')
    (home/'Source/Bianjing/RiverInk.inl').write_text(
        '// Typeset by Tools/ink_names.py using the unmodified OFL typeface.\n'
        f'static constexpr TCHAR Marks[]=TEXT("{chars}");\n'
        f'static constexpr int32 InkColumns={columns},InkRows={rows};\n',encoding='utf8')
if __name__=='__main__':make()
