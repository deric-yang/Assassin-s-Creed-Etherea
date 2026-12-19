"""Barks on seeing steel. The paid records stay in the local cast vault."""
import csv,sys,json
from voices import ROOT,RAW,generate,recover
def rows():
    with (ROOT/'Design/alarm.tsv').open(encoding='utf8') as f:
        return list(csv.DictReader(f,delimiter='|'))
def take(group):
    for row in group:
        generate(row)
        if not (RAW/(row['Id']+'.mp3')).is_file():return False
    return True
if __name__=='__main__':
    job=sys.argv[1]
    group=[r for r in rows() if not sys.argv[2:] or r['Id'] in sys.argv[2:]]
    if job=='record':
        if not take(group):sys.exit(1)
    elif job=='recover':recover(group)
