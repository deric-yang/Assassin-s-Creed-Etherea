"""Produce the in-game dialogue lookup without shipping production metadata."""
import json
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDIO = ROOT/'Design/Voices'
DATA = ROOT/'Content/River/Data/Visitors.json'
GROUPS = ['hello', *('book'+str(n) for n in range(1,8)), 'tales', 'wards','porches']


# Keep local captions independent of the shared body meshes.
PORCH_ROLES = """过路木匠 抱灯的母亲 提灯小女 看瓯的女子 挑夫 瓷客 观画人
刻书商 研墨的学子 抄方的小姑娘 看榜人 洒扫工 问难的学子 答疑的同窗
送纸人 老妪 茶房 扫阶人 女童 送香人 绣娘
诵经僧 行脚僧 引路人 香客 斋堂火工 试香人 诵经僧
访客 守钟僧 修廊木匠 诵经僧 抄经人 晾经人 祷告的母亲
诵经僧 登山小女 拣药人 放风筝的孩子 折鹤女子 行人 老妪
渔夫 砖商 看磨人 田埂上的孩子 渔父 饼家娘子 村女
行商 记农时的书生 绣娘 客商 赶船的女子 渔夫 修屋木匠
搬网人 饼师 船客 渔父 过路客 卖莲人 女童
老妪 削篙人 借书的学子 听课的学子 改诗的学子 背书的学子 助教
值日学子""".split()


def recordings():
    for stem in GROUPS:
        for row in json.loads((STUDIO/(stem+'.json')).read_text(encoding='utf8')):
            yield row


def visitor_data():
    by_key = {}
    heard = {}
    neighborhood = {}
    anchors = set()
    for row in recordings():
        k = row['key']
        assert k not in by_key and row['duration']>.4
        assert row['flags'] in ([],['listened'])
        assert len(row['wav'])==64
        by_key[k] = round(row['duration'],4)
        if k.startswith('D'):
            assert row['text'] not in heard
            heard[row['text']] = k
    for line in (STUDIO/'Porches.txt').read_text(encoding='utf8').splitlines():
        if not line or line.startswith('//'):
            continue
        key, voice, text, role, x, y = line.split('|')
        assert key in by_key
        # For couriers these are the START of the path, not the current position.
        pos = role,round(float(x)*100),round(float(y)*100)
        assert pos not in anchors
        anchors.add(pos)
        reader = int(key[1:])
        assert 1<=reader<=len(PORCH_ROLES)==71
        neighborhood[key] = dict(body=role,x=pos[1],y=pos[2],line=text,role=PORCH_ROLES[reader-1])
    assert len(by_key)==766 and len(heard)==111 and len(neighborhood)==71
    return dict(seconds=by_key,utterances=heard,porches=neighborhood)


def publish(verify):
    expected = (json.dumps(visitor_data(), ensure_ascii=False, sort_keys=True, indent=1)+'\n').encode('utf8')
    if verify:assert DATA.read_bytes()==expected, DATA
    else:DATA.write_bytes(expected)
    print('Checked 766 utterances, 111 subtitles and 71 ambient voices')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',action='store_true')
    publish(parser.parse_args().verify)
