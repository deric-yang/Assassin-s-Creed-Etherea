"""Read-only timing comparison for Mandarin takes. ASR differences are review items, not proof of errors."""
import json,re,difflib,sys
from voices import ROOT,roster
cast={r['Id']:r for r in roster()}
by={}
clean=lambda s:re.sub('[^一-鿿]','',s)
for span in ['001_027','028_054','055_081','082_108']+sys.argv[1:]:
    base=ROOT/'QA'/('Speech_'+span)
    data=json.loads(base.with_suffix('.transcript.json').read_text(encoding='utf8'))
    times=json.loads(base.with_suffix('.json').read_text(encoding='utf8'))
    for row in times:
        start=row['reelStart']
        end=start+row['duration']
        words=[w for w in data['words'] if w['type']=='word' and start-.18<=(w['start']+w['end'])/2<=end+.18]
        txt=''.join(w['text'] for w in words)
        r=cast[row['id']]
        by[r['Id']]=dict(id=r['Id'],span=span,utterance=r['Mandarin'],asr=txt,score=round(difflib.SequenceMatcher(None,clean(txt),clean(r['Mandarin'])).ratio(),3))
for key,row in by.items():
    if row['score']<1:print(key,row['score'],row['utterance'],'->',row['asr'])
print('Exact',sum(row['score']==1 for row in by.values()),'of',len(by))
(ROOT/'QA/voice_review.json').write_text(json.dumps(list(by.values()),ensure_ascii=False,indent=1),encoding='utf8')
