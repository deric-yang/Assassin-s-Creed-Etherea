"""Typeset sixteen short readings on one contact sheet with real baselines.
Every character comes from the game's own OFL font. Layout is read from
the right. Rebuild when changing the copy for a cut block or a desk.
"""
from pathlib import Path
import hashlib
import random

from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont

ROOT=Path(__file__).resolve().parents[1]
# Original quatrains and three short excerpts from the Heart Sutra.
SHEETS=[
 ('晚渡','向晚津人少 山钟到水长 一灯过柳暗 回首认他乡'),
 ('客窗','夜雨翻书响 先生倚案眠 恐惊窗下梦 拈笔画流泉'),
 ('赠绣','小妹题诗好 谁将雁字删 春闱灯影里 添我一重山'),
 ('课余','解带松阴里 先生亦少年 棋枰余半局 白子落茶烟'),
 ('临溪','矶头人唤渡 褪尽旧青衫 日落江声转 桥西见一帆'),
 ('惜时','未肯千金换 今朝花一枝 折来簪镜里 留待鬓霜时'),
 ('春眺','飞絮随风起 行人上画桥 城中千树白 不觉路迢迢'),
 ('试茗','提壶分涧水 竹影浸茶瓯 客问何时去 松风又满楼'),
 ('夜市','酒旗斜挂处 灯火认归船 一曲梨园唱 红妆似旧年'),
 ('闻蛩','空阶来促织 一夕报秋声 莫近闲人榻 闲人梦易惊'),
 ('闻钟','客在云深处 闻钟未见僧 蓦然回首望 林杪一层灯'),
 ('山居','野水通禅榻 柴门带落晖 一僧携月返 满袖白云归'),
 ('听泉','诸峰寒翠合 万壑响潺湲 老衲持灯立 轻言水月间'),
 ('无碍','色不异空空不异色 色即是空空即是色 受想行识亦复如是'),
 ('空相','是诸法空相 不生不灭 不垢不净 不增不减'),
 ('照见','观自在菩萨 行深般若波罗蜜多时 照见五蕴皆空 度一切苦厄'),
]
def make():
    rng=random.Random(13873)
    font=ROOT/'Content/River/Type/MaShanZheng-Regular.ttf'
    fallback=font.with_name('LXGWWenKai-Medium.ttf')
    # FreeType reports a non-empty box even for .notdef (notably 湲 in
    # 听泉). Use the same fallback as RiverHUD and verify both fonts.
    regular=TTFont(str(font)).getBestCmap()
    other=TTFont(str(fallback)).getBestCmap()
    rare=set()
    img=Image.new('RGB',(2048,4096))
    pen=ImageDraw.Draw(img)
    def text(g,x,y,k,color):
        chosen=font
        if ord(g) not in regular:
            assert ord(g) in other and other[ord(g)]!='.notdef',g
            rare.add(g)
            chosen=fallback
        f=ImageFont.truetype(str(chosen),k)
        a,b,c,d=f.getbbox(g)
        assert a<c and b<d
        pen.text((int(x-.5*(a+c)),int(y-.5*(b+d))),g,font=f,fill=color)
    for j,(title,content) in enumerate(SHEETS):
        x=512*(j%4);y=1024*(j//4)
        ink='#312725'
        bg=['#ead4a5','#ebdfc5','#dfcca7','#e8d9ba'][j%4]
        cinnabar='#b54c33'
        pen.rectangle((x,y,x+511,y+1023),bg)
        for k in range(2100):
            a=x+rng.randrange(5,506);b=y+rng.randrange(4,1014)
            pen.line((a,b,a+rng.randrange(-2,3),b+rng.randrange(2,7)),rng.choice(['#e1cdaf','#e6d6b9','#c5b594']))
        for w,c in ((34,3),(40,1)):
            pen.rectangle((x+w,y+w,x+512-w,y+1024-w),outline='#946047',width=c)
        rows=content.split()
        for i,line in enumerate(rows):
            n=len(line)
            left=x+446-327*(i+.51)/len(rows)
            pen.line((left-172/len(rows),y+72,left-172/len(rows),y+951),'#c1a685',2)
            for k,g in enumerate(line):
                text(g,left+rng.uniform(-4,4),y+123+k*min(144,685/max(1,n-1))+rng.uniform(-8,8),
                     int(min(335/len(rows),757/n)*rng.uniform(.932,1.018)),ink)
        for i,g in enumerate(title):text(g,x+81,y+404+i*94,57,ink)
        pen.rectangle((x+53,y+732,x+109,y+824),cinnabar)
        for i,g in enumerate('汴印'):text(g,x+81,y+753+i*43,39,bg)
        if j%3==0:
            for u in range(11):pen.ellipse((x+380+u*3,y+854-u*7,x+408+u*3,y+887-u*7),outline=cinnabar,width=2)
    dest=ROOT/'SourceAssets/Prints/Chambers/StudySheets.png'
    img.save(dest)
    print('WenKai fallback', ''.join(sorted(rare)))
    print('Typeset',len(SHEETS),'double ruled readings',hashlib.sha256(dest.read_bytes()).hexdigest())
if __name__=='__main__':make()
