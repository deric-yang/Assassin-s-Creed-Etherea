"""Keep ambiguous pronunciations in Review. This script NEVER calls a paid endpoint."""
from voices import ROOT, RAW, roster
import json,sys
items={
 'B04':'藕色的带子，正好配你这身青衣。',
 'B16':'豆腐刚出锅，给你舀一勺？',
 'B19':'你那件草编的雨衣补好了，试试肩膀宽不宽。',
 'B25':'打开一袋米，瞧瞧底下湿了没有。',
 'B32':'竹篮里还有几只活虾，回去赶紧下锅。',
 'B39':'磨墨的时候手要轻，别伤了这块好石头。',
 'B41':'每斗米都装平，谁也不吃亏。',
 'B43':'蜡烛明早才能做得，今夜先用这对吧。',
 'B50':'竹丝削得细，打出来的茶沫才均匀。',
 'B55':'快看这鱼鳞多亮，今早才捞的！',
 'B56':'装盐的篮子垫高些，这地上湿。',
 'B60':'湿鞋放在廊下，到天亮就干了。',
 'B66':'我还得照看半宿的灯，给我留杯热茶吧。',
 'B73':'这杆秤上的记号磨掉了，拿回来补。',
 'B74':'这么小的金发簪，光是雕花就用了半个月。',
 'B86':'灯芯细了省油，夜里读书可得用粗的。',
 'B87':'让小毛驴歇一会儿，磨盘也该擦一擦了。',
 'B96':'把酱缸盖好了，别让雨飘进去。',
 'B101':'这饺子包的是新鲜韭菜，趁热吃才香。',
 'B108':'河水再急我也不怕，就怕木头接得不牢。',
 'B118':'薄薄刷一层浆糊，这纸就不会皱。',
 'B120':'快收起那只燕子风筝，莫让雨打湿了。'
}
def prepare():
    cast=roster()
    file=ROOT/'Design/cast.tsv'
    old=file.read_text(encoding='utf8')
    folder=RAW.parent/'Review'/'Clarity'
    folder.mkdir(parents=True,exist_ok=True)
    for r in cast:
        name=r['Id']
        if name not in items or items[name]==r['Mandarin']:continue
        for ext in ['.mp3','.mp3.request.json','.mp3.alignment.json','.zh.txt']:
            f=RAW/(name+ext)
            target=folder/f.name
            assert not target.exists()
            if f.exists():f.rename(target)
        old=old.replace(r['Mandarin'],items[name])
    old=old.replace('I tend the lamps till second watch.','I have half the night left with these lamps.')
    file.write_text(old,encoding='utf8')
    (folder/'takes.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf8')
def check():
    from voice_audit import stage
    selected=[r for r in roster() if r['Id'] in items]
    assert all((RAW/(r['Id']+'.mp3')).is_file() for r in selected)
    stage(selected,'Clarity')
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    if sys.argv[1]=='check':check()
