"""Local, CPU-only speech observations. Run in the installed FunASR runtime.
Models, weights, and libraries never enter the game or the workshop.
The CIF estimates are reviewed against the project's scripts and waveforms.
"""
import sys,os,json,hashlib,math,csv,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'SourceAssets/Audio/Prepared'
QA=ROOT/'QA/Mien'
import numpy as np
import torch,soundfile,yaml
from scipy.signal import resample_poly
from pypinyin import lazy_pinyin,Style
from funasr import AutoModel,__version__
def diction(text):
    return lazy_pinyin(text,style=Style.NORMAL,errors='ignore',strict=False)
class Decipher:
    def __init__(self,folder):
        folder=Path(folder)
        cfg=yaml.safe_load((folder/'config.yaml').read_text(encoding='utf-8'))
        assert cfg['model']=='Paraformer' and cfg['tokenizer']=='CharTokenizer'
        cfg.update(device='cpu',ngpu=0,ncpu=3,disable_update=True,disable_pbar=True,init_param=None)
        tok=cfg['tokenizer_conf']
        tok.update(token_list=str(folder/'tokens.json'),seg_dict_file=str(folder/'seg_dict'))
        fe=cfg['frontend_conf']
        fe.update(cmvn_file=str(folder/'am.mvn'))
        self.step=fe['frame_shift']*.001*fe['lfr_n']
        runtime=AutoModel(**cfg)
        self.model,kw=runtime.model,runtime.kwargs
        self.tokens=kw['tokenizer']
        self.front=kw['frontend']
        f=folder/'model.pt'
        weights=torch.load(str(f),map_location='cpu',weights_only=True)
        if 'state_dict' in weights:weights=weights['state_dict']
        missed,extra=self.model.load_state_dict(weights,strict=False)
        print('parameters',len(weights),'missing',missed[:3],'extra',extra[:3],flush=True)
        assert not [k for k in missed if not k.endswith(('num_batches_tracked','pe'))]
        del weights
        self.model.eval()
        h=hashlib.sha256()
        with f.open('rb') as r:
            for block in iter(lambda:r.read(1048576),b''):h.update(block)
        self.label=dict(engine='funasr '+__version__,weights=folder.name,sha256=h.hexdigest(),
                        seconds_per_frame=self.step)
    @torch.inference_mode()
    def read(self,f):
        x,sr=soundfile.read(str(f))
        assert x.ndim==1
        audio=torch.from_numpy(resample_poly(x,16000,sr).astype('f')).reshape(1,-1)
        features,ns=self.front(audio,torch.tensor([audio.shape[1]]))
        output,seq=self.model.encode(features,ns)
        if isinstance(output,tuple):output=output[0]
        embeddings,num,alpha,peak=self.model.calc_predictor(output,seq)
        size=num.round().long()
        logits,_=self.model.cal_decoder_with_predictor(output,seq,embeddings,size)
        conf,labels=logits[0,:int(size[0])].max(-1)
        words=self.tokens.ids2tokens(labels.cpu().tolist())
        a=alpha.cpu().numpy().ravel()
        idx=peak.cpu().numpy().ravel()
        return dict(wav=hashlib.sha256(f.read_bytes()).hexdigest(),seconds=len(x)/sr,
             words=words,pinyin=diction(''.join(s for s in words if not s.startswith('<'))),
             score=np.round(conf.cpu().numpy().astype(float),4).tolist(),
             alpha=a.round(6).astype('d').round(6).tolist())
def main():
    model=Decipher(sys.argv[1])
    print(model.label,flush=True)
    QA.mkdir(exist_ok=True,parents=True)
    full='--all' in sys.argv
    extend='--add' in sys.argv
    dest=QA/('Syllables.json' if full or extend else 'Pilot.json')
    rows={}
    if extend:
        assert not full and len(sys.argv)>3
        book=json.loads(dest.read_text(encoding='utf8'))
        assert book['model']==model.label
        rows.update(book['words'])
    lines={}
    for book in ('cast','encounters'):
        with (ROOT/('Design/'+book+'.tsv')).open(encoding='utf-8-sig',newline='') as f:
            for r in csv.DictReader(f,delimiter='|'):
                lines[r['Id']]=r['Mandarin']
    for f in sorted(SOURCE.glob('VO_*.wav')):
        key=f.stem[3:]
        if not full and key not in sys.argv[2:]:continue
        r=model.read(f)
        text=lines[key]
        clean=re.sub('[^一-鿿]','',text)
        assert clean and len(diction(clean))==len(clean)
        r['script']=text
        r['syllables']=diction(clean)
        rows[key]=r
        print(key,r['words'],len(r['alpha']),r['syllables'],flush=True)
    if extend:
        assert set(sys.argv[3:])<=set(rows)
        assert all(hashlib.sha256((SOURCE/('VO_'+k+'.wav')).read_bytes()).hexdigest()==r['wav'] for k,r in rows.items())
    dest.write_text(json.dumps(dict(model=model.label,words=rows),ensure_ascii=False,indent=1),encoding='utf-8')
if __name__=='__main__':main()
