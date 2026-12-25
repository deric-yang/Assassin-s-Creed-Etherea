"""Bake small vitreous inlays, block prints and letterpress characters.
Uses the licensed Ma Shan Zheng outline already used for the wooden plaques.
Run in Blender after trousseau.py. Points are planar in a one-em box.
"""
from pathlib import Path
import sys, base64, struct, json
sys.path.insert(0,str(Path(__file__).parent))
from bian_precincts import ROOT,letter

def run():
    out=ROOT/'Content/River/Data'
    items=json.loads((out/'Parcels.json').read_text(encoding='utf8'))['goods']
    characters='汴京藏十两高家止归渡还好娘正反收欠米半碗十七文胭脂一盒学士十二义士同行名册明日通宝埠东绣药绢印读过一枣甜卢纶借名帖魏次来南歌春水天地三更牡丹棚壹席汴梁河上旧事山川愿'
    # Evidence handled in the satchel, roles on the playbook and cutter's trial copy.
    characters+=('邹氏义救十二户无一人遇难账谢恩何大平赵二陈元保陆四金阿郎宋月张贵李成钱桂沈五方七吴春生义士碑样'
                 '前后甲乙丙丁戊己庚辛壬癸廿排岁正川白米半碗小遇日暮六十年同收'
                 '娘我已经长大莫等了你往台下看老旦小旦女儿唱反串执手'
                 '城南水淹树兄背妹问一枣甜不妹答未可知'
                 '教头邓石师傅方屠户樊四赵七脚夫陈十一对着孔认一句自己最怕的话'
                 '明日通宝还河绣薛梁守安章朱彭徐'
                 '壹抄名帖卢纶券印牡丹棚故人无名纸上书灯'
                 '绣儿替我尝一颗城南水漫至膝腰我获救们一枣甜不你台下看老旦女儿娘等手问知谱押输赢')
    for v in items:characters+=v['title']+v['letter']
    atlas={}
    for c in sorted(set(characters)):
        if not '\u3400'<=c<='\u9fff':continue
        p,t=letter(c)
        data=struct.pack('<HH',len(p),len(t))
        data+=b''.join(struct.pack('<hh',round(x*60000),round(y*60000)) for x,y in p)
        data+=b''.join(struct.pack('<HHH',*tri) for tri in t)
        atlas[c]=base64.b64encode(data).decode()
    dest=out/'Inlay.json'
    dest.write_bytes((json.dumps(atlas,ensure_ascii=False,indent=1)+'\n').encode())
    print('Cast',len(atlas),'characters',dest.stat().st_size)

if __name__=='__main__':run()
