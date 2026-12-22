"""Compile hand-authored Minglun Hall debates. No model or network at runtime.

A sheet has a name, a problem, three positions each with three rejoinders,
then three different ways to close the exchange. Each closing links to
three other debates. Opening slates and answer sheets share the same IDs.
"""
from pathlib import Path
from collections import Counter
import json
import argparse

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / 'Design/Disputes'
OUT = ROOT / 'Content/River/Data/Vellum.json'
WELCOMES = (
    '坐。你来得巧。学生们刚吵散了，嚷嚷着要请个没读过圣贤书的来评理。',
    '等一等，借你袖子挡挡风。好了，纸镇找着了。今日先问哪一件？',
    '上山的人都来问我神鬼。奇了，我倒有几桩人间的事想不明白。',
    '这三个难题，是学生夹在我的书里，趁我打盹时塞的。',
    '你来得正好。我这一席茶，欠个肯抬杠的客人。',
    '案上有三封信。寄信的人都说，只许说真话，不许讲大道理。',
    '今日换个规矩。若给你驳倒了，明日你来坐这把椅子。',
)
# Follow-up readings are connected by subject, not by a random draw.
# The first edge connects to the next sheet, making every question reachable.
KIN = (
    (7, 15, 17), (4, 5, 13), (11, 17, 21),
    (2, 13, 14), (14, 18, 21), (12, 19, 21),
    (1, 12, 20), (9, 17, 20), (3, 7, 18),
    (3, 14, 16), (2, 13, 18), (6, 14, 19),
    (4, 11, 15), (5, 10, 12), (1, 5, 19),
    (4, 10, 21), (1, 3, 8), (5, 9, 11),
    (6, 7, 20), (7, 8, 19), (3, 6, 16),
)


def slates():
    for i, answer in enumerate(WELCOMES):
        yield dict(id=f'M{i+336 if i else 0:03}', title='明伦问札', ask='', answer=answer,
                   links=[16 * (3*i + j) for j in range(3)])


def book(number):
    sheets = (IN / f'Book{number:02}.txt').read_text(encoding='utf8').strip().split('\n\n')
    assert 1 <= number <= 7 and len(sheets) == 3
    for which, body in enumerate(sheets):
        heading, *lines = body.splitlines()
        assert heading.startswith('# ') and 2 <= len(heading[2:]) <= 6 and len(lines) == 16
        topic = (number - 1) * 3 + which
        start = 16 * topic
        for i, line in enumerate(lines):
            ask, answer = line.split('|')
            assert ask.strip() == ask and answer.strip() == answer
            assert 3 <= len(ask) <= 23 and 8 <= len(answer) <= 72, line
            if i == 0:
                links = [start + k for k in (1, 5, 9)]
            elif i in (1, 5, 9):
                links = [start + i + j for j in (1, 2, 3)]
            elif i < 13:
                links = [start + j for j in (13, 14, 15)]
            else:
                # Three possible codas. Keep one consecutive reading and
                # rotate the other two, which echo this argument elsewhere.
                targets = [1 + ((topic + 1) % len(KIN))]
                others = [k for k in KIN[topic] if k not in targets]
                targets += [others[(i - 13 + j) % len(others)] for j in range(2)]
                links = [(j - 1) * 16 for j in targets]
            assert len(set(links)) == 3 and start + i not in links, (heading, links)
            yield dict(id=f'M{start + i + 1:03}', title=heading[2:], ask=ask, answer=answer, links=links)


def compile_book():
    lines = [row for number in range(1,8) for row in book(number)]
    openings = list(slates())
    for key in ('id', 'ask', 'answer'):
        vals = [r[key] for r in (lines if key == 'ask' else lines + openings)]
        assert len(set(vals)) == len(vals), (key, [k for k,v in Counter(vals).items() if v > 1])
    assert len(lines) == 336
    for source in lines + openings:
        assert len({lines[x]['ask'] for x in source['links']}) == 3
    # Starting at any sheet, all others must remain reachable.
    for root in range(0,len(lines),16):
        seen, stack = set(), [root]
        while stack:
            k = stack.pop()
            if k in seen:
                continue
            seen.add(k)
            stack.extend(lines[k]['links'])
        assert len(seen) == len(lines)
    return dict(version=1, openings=openings, lines=lines)


def emit(graph):
    return json.dumps(graph, ensure_ascii=False, indent=1) + '\n'


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true')
    args=parser.parse_args()
    data=compile_book()
    if args.verify:
        assert OUT.read_text(encoding='utf8') == emit(data)
    else:
        OUT.write_bytes(emit(data).encode('utf8'))
    print(len(data['lines']), 'distinct debates/answers', len(data['openings']), 'opening slates')
