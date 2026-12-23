"""Keep the file:// index readable without file access, requests or a server."""
import argparse
from pathlib import Path
import re

GUIDE = Path(__file__).resolve().parents[1] / "Docs"
START = '<script type="text/plain" id="leavesText">\n'
END = '\n</script>'


def index(page, notes):
    notes = notes.removeprefix('\ufeff').strip()
    if '<' in notes or not notes.startswith('汴水听澜\n汴京春游小引\n'):
        raise ValueError('Expected a plain-text Chinese walkthrough')
    if page.count(START) != 1:
        raise ValueError('Missing or duplicate local notes')
    head, body = page.split(START)
    _, marker, tail = body.partition(END)
    if not marker:
        raise ValueError('Missing end of local notes')
    titles = []
    for block in re.split(r'\n\s*\n', notes)[1:]:
        if len(block) <= 15 and not re.search(r'[\n。？！]', block):
            if block in titles:
                raise ValueError('Duplicate heading ' + block)
            titles.append(block)
    links = re.findall(r'data-topic="([^"]+)"', page)
    links += re.findall(r"^ *'([^'\n]+)':\s*'", page, re.M)
    for title in links:
        if title not in titles:
            raise ValueError('Broken topic ' + title)
    return head + START + notes + marker + tail, titles


def verify(folder=GUIDE, update=False):
    file = folder / 'Daybook.html'
    page = file.read_text(encoding='utf-8')
    expected, titles = index(page, (folder / 'Walk.txt').read_text(encoding='utf-8-sig'))
    if page != expected:
        if not update:
            raise ValueError('Stale local guide. Run python Tools/daybook.py --sync before packaging')
        file.write_bytes(expected.encode('utf-8'))
    return titles


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sync', action='store_true', help='Refresh the embedded plain text')
    print(len(verify(update=parser.parse_args().sync)), 'local chapters')