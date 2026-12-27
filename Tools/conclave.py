"""Produce one local VO file per utterance, exclusively. No online code is shipped.

Run the 'record' action only on a reviewed group of lines. If the request
receipt exists, this action will not issue another POST, even for missing audio.
Use 'recover' to look up failed requests by text and speaker in service history.
"""
from pathlib import Path
import json
import argparse
from minglun import ROOT, book, slates

RAW = ROOT / 'SourceAssets/Audio/Conclave'


def row(key, voice, line):
    return {'Id':key, 'Voice':voice, 'Mandarin':line}


def selection(group):
    if group in ('wards','porches','chants','outskirts','lamplight'):
        path = ROOT / 'Design/Voices' / (group.title()+'.txt')
        lines = [s.split('|') for s in path.read_text(encoding='utf8').splitlines()
                 if s.strip() and not s.startswith('//')]
        return [row(*a[:3]) for a in lines]
    if group == 'hello':
        return [row(r['id'],'Gavin',r['answer']) for r in slates()]
    if group.startswith('book'):
        return [row(r['id'],'Gavin',r['answer']) for r in book(int(group[4:]))]
    if group.startswith('tales'):
        from reeds import build, vo
        n = group[5:]
        assert n in ('','1','2','3','4','5','6')
        return [r for r in vo(build()['tales']) if r['Id'].startswith('Q'+n)]
    raise ValueError(group)


# Phonetic cues are confined to the studio. Subtitles, choices and
# narrative IDs always come from the original Chinese script.
DICTION = {
    '艄公':'稍公','篙':'高','罾':'增','红绡':'红消','粘着':'沾着','三更':'三耕',
    '西塔脚下':'西塔，脚下','一盏灯。':'一盏灯！','垒塔':'垒，塔',
    '鹭鸶':'路丝','桂榜':'桂，榜','轻些':'轻些呀','都洇':'都因','凫水':'浮水','束脩':'束修',
    '监工拿绳一量':'监工，拿绳一量','身长刻':'身长，刻',
    '老婆婆同我约好了':'老婆婆，同我约好了','师父教的':'师父，教的',
    '米是我':'米，是我','明儿我':'明儿，我','读卷的':'读倦的',
    '方士临走':'方士，临走','「我获救」':'我获救','「我们」':'我们',
}

# Every pickup preserves the previous take/receipt and has its own ID.
PICKUPS=set("""
D004 D015 D025 D033 D050 D052 D073 D077 D080 D083 D090 D093 D100 D103 D110 P001 P011 P033 P055 P060 P065
M038 M079 M094 M123 M129 M130 M132 M134 M138 M139 M143 M173 M243 M246
Q165542bb038 Q2390ff5b0ba Q30be5d7cc02 Q30fdf156c3f Q4247fd15ab3
Q4a71d82e523 Q4af66d8efc2 Q5de5202d8d9
""".split())


PICKUP_THREE={
    'Q30fdf156c3f':('老婆婆同我约好了','姥婆婆同我，约好了！'),
    'Q30be5d7cc02':('米是我','米呀，是我'),
    'D025':('红绡别系太牢，得叫','红消别系太牢，逮叫'),
    'D052':('还粘着','还沾，着'),
    'P055':('下罾得','下网得'),
}

CLEAN={
    'D215':('绛绡院','绛霄院'),
    'D271':('绛绡院','绛霄院'),
    'D273':('绛绡院','绛霄院'),
    'D179':('碎泥全揉进','碎泥全揉进'),
    'D194':('可惜了','可惜了'),
    'D196':('这双手','这双手'),
    'D114':('红穗。穗子','红碎。穗子'),
    'P077':('再投进','再投进'),
    'P079':('爹爹，','爹，爹！'),
    'D014':('红绡系','红消，系'),
    'D027':('红绡。','红消。'),
    'D028':('红绡替','红消，替'),
    'Q30fdf156c3f':('老婆婆同我约好了','老婆婆跟我约好了'),
    'D025':('红绡别系太牢，得叫风','红消别系太牢，得让风'),
}

def pickup(k):
    if k in ('D241','D242'):return 'parlour'
    if k=='D268':return 'poet'
    if k=='D155':return 'welcome'
    if k in CLEAN:return 'clean'
    if k in PICKUP_THREE:return 'reading'
    if k in PICKUPS:return 'diction'
    if not k.startswith('M'):
        return ''
    # The first unguarded group often ends during the release of the
    # final syllable. Keep its receipts and make room for a natural decay.
    i = int(k[1:])
    if (i<=48 or i>=337) and i not in (3,339,341):return 'tail'
    if i in (50,52,77):return 'tail'
    return ''


def take(r):
    # Eleven v3 can clip the last unstressed phoneme even with a terminal
    # pause marker. Record a soft test syllable after the pause for editing.
    # The editor keeps only the utterance. Retain all raw receipts separately.
    staged = dict(r)
    k = r['Id']
    tail = ' [short pause] 嗯。'
    if k in ('M050','M051','M052'):
        tail = ' [short pause]'
    if k.startswith('M') and (int(k[1:]) <= 48 or int(k[1:]) >= 337):
        tail = ''
    if pickup(k):
        staged['Id'] += '_' + pickup(k)
        tail = ' [short pause] 嗯。'
    if pickup(k)=='clean':
        staged['Mandarin'] = staged['Mandarin'].replace(*CLEAN[k])
    if pickup(k)=='reading':
        staged['Mandarin'] = staged['Mandarin'].replace(*PICKUP_THREE[k])
    if pickup(k)=='diction':
        for written, cue in DICTION.items():
            staged['Mandarin'] = staged['Mandarin'].replace(written, cue)
    staged['Mandarin'] += tail
    return staged


def verify(r):
    audio = RAW / (r['Id'] + '.mp3')
    receipt = audio.with_suffix('.mp3.request.json')
    if not receipt.is_file():
        assert not audio.is_file(), audio
        return 'new'
    meta = json.loads(receipt.read_text(encoding='utf8'))
    from voices import VOICES
    call = meta['request']
    assert call['voice_id'] == VOICES[r['Voice']] and call['model_id'] == 'eleven_v3', r['Id']
    assert call['text'] == r['Mandarin'] and call['language_code'] == 'zh', r['Id']
    if audio.is_file():
        assert audio.stat().st_size == meta['bytes'] and audio.stat().st_size > 1000, audio
        return 'ok'
    return 'unsettled'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('check','record','recover'))
    parser.add_argument('groups', nargs='+')
    parser.add_argument('--only', nargs='+')
    args = parser.parse_args()
    rows = [take(r) for g in args.groups for r in selection(g)]
    assert len(rows) == len({r['Id'] for r in rows})
    if args.only:
        rows = [r for r in rows if r['Id'] in args.only]
        assert len(rows) == len(args.only)
    import voices
    voices.RAW = RAW
    if args.action == 'recover':
        voices.recover(rows)
        return
    if args.action == 'record':
        for r in rows:
            status = verify(r)
            if status == 'new':
                voices.generate(r)
            if verify(r) != 'ok':
                raise RuntimeError('Inspect and recover first: ' + r['Id'])
    for state in ('new','unsettled','ok'):
        entries = [r for r in rows if verify(r) == state]
        print(state, len(entries), sum(len(r['Mandarin']) for r in entries),
              'characters', [r['Id'] for r in entries[:5]])


if __name__ == '__main__':
    main()
