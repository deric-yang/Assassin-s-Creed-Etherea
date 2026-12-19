"""Acclaim source parser for the selected Carnegie Mellon captures.
Store original files with the calibration and cast forward as +Z in metres.
"""
from stride_raw import *
CMU=BASE.parent/'CMU'
MOVES=('09_01','09_05','35_01','35_18','35_26','127_03','127_04','127_05','127_06','127_07','127_08','127_15','127_16','127_25','141_01','141_19','143_01','143_02','143_03','13_33','14_34','14_35','01_02','01_12','125_01','125_04','125_06','126_10','126_11','126_12','126_03','126_05','79_02','75_01','127_21','127_26','10_01','10_02','10_03','10_05','10_06','11_01',
       '113_19','113_20','114_07','114_08','114_09','83_34','111_27','143_17',
       '16_51','16_53','16_17','16_19','36_02','78_31','102_29')
def rate(key,n=None):
    # Older Vicon exports use DEC F, later files IEEE little endian.
    hdr=(CMU/(key+'.c3d.header')).read_bytes()
    assert hdr[1]==80
    val=hdr[20:24]
    if val==bytes.fromhex('f0430000'):
        assert len(hdr)<=515 or hdr[515]==85
        fps=120.
    else:fps=float(np.frombuffer(val,dtype='<f4')[0])
    assert fps in (60.,120.)
    start,end=np.frombuffer(hdr[6:10],dtype='<u2').astype(int)
    if n is not None:assert end-start+1==n,(key,start,end,n)
    return fps
def ledger():
    paths=sorted({CMU/(key.split('_')[0]+'.asf') for key in MOVES}|{CMU/(key+'.amc') for key in MOVES}|{CMU/(key+'.c3d.header') for key in MOVES})
    record=dict(owner='CMU Graphics Lab',source='https://mocap.cs.cmu.edu/',
                credit='The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.',
                permission='The CMU motion capture library describes the motion data as free for all uses. Raw acquisitions are kept outside builds.',
                derivative='Fitting to normalized Tripo skeletons, cutting travelling cycles, timing, contact and garment corrections, upper-body and support leg timing for juggling. Pivot and turning-step motion studies include non-shipping acquisitions.',
                files={p.name:dict(url='https://mocap.cs.cmu.edu/subjects/'+p.stem.split('_')[0]+'/'+p.name,bytes=p.stat().st_size,
                         sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths})
    for k in MOVES:
        note=record['files'][k+'.c3d.header']
        note.update(url=note['url'].removesuffix('.header'),byte_range=[0,note['bytes']-1],fps=rate(k))
    (CMU/'provenance.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
def read(key):
    spec=(CMU/(key.split('_')[0]+'.asf')).read_text(encoding='ascii')
    source=spec.split(':bonedata')[1].split(':hierarchy')
    assert 'order TX TY TZ RX RY RZ' in spec
    scale=.0254/float(spec.split(':units')[1].split('length ')[1].split()[0])
    axes={}; offset={}; dof={}; parent={}
    for block in source[0].split('begin')[1:]:
        d={l.strip().split()[0]:l.split()[1:] for l in block.splitlines() if l.strip()}
        name=d['name'][0]
        assert d['axis'][-1]=='XYZ'
        axes[name]=R.from_euler('xyz',np.array(d['axis'][:3],float),degrees=True).as_matrix()
        offset[name]=np.array(d['direction'],float)*float(d['length'][0])*scale
        dof[name]=[('rx','ry','rz').index(v) for v in d.get('dof',[])]
    for row in source[1].split('begin')[1].split('end')[0].strip().splitlines():
        key0,*children=row.split()
        parent.update({k:key0 for k in children})
    data={}
    frame=0
    for row in (CMU/(key+'.amc')).read_text(encoding='ascii').splitlines():
        if not row or row[0] in (':','#'):continue
        if row.isnumeric():
            frame+=1
            assert int(row)==frame
            continue
        name,*values=row.split()
        data.setdefault(name,[]).append([float(q) for q in values])
    n=frame
    root=np.asarray(data['root'])
    rot={'root':R.from_euler('xyz',root[:,3:],degrees=True).as_matrix()}
    pos={'root':root[:,:3]*scale}
    for name,top in parent.items():
        assert top in rot
        angles=np.zeros((n,3))
        if dof[name]:angles[:,dof[name]]=np.asarray(data[name])
        q=R.from_euler('xyz',angles,degrees=True).as_matrix()
        bind=axes[name]
        rot[name]=rot[top]@bind@q@bind.T
        pos[name]=pos[top]+rot[name]@offset[name]
    lookup=dict(Hips=('root','root'),Spine=('root','lowerback'),Spine1=('lowerback','upperback'),
                Spine2=('upperback','thorax'),Spine3=('thorax','thorax'),Neck=('thorax','lowerneck'),
                Neck1=('lowerneck','upperneck'),Head=('upperneck','head'),HeadEnd=('head','head'))
    for s,d in [('Left','l'),('Right','r')]:
        for k,a,b in [('UpLeg','hipjoint','femur'),('Leg','femur','tibia'),('Foot','tibia','foot'),('ToeBase','foot','toes'),
                      ('ToeBaseEnd','toes','toes'),('Shoulder','thorax','clavicle'),('Arm','clavicle','humerus'),
                      ('ForeArm','humerus','wrist'),('Hand','wrist','hand'),('HandMiddle1','fingers','fingers'),('HandThumb1','thumb','thumb')]:
            lookup[s+k]=('thorax' if a=='thorax' else d+a,d+b)
    P={k:pos[v[0]] for k,v in lookup.items()}
    Q={k:rot[v[1]] for k,v in lookup.items()}
    return Note(name=key,n=n,fps=rate(key,n),P=P,Q=Q,asf=offset)
if __name__=='__main__':
    ledger()
    for key in MOVES:
        o=read(key); p=o.P
        speed=np.linalg.norm(np.gradient(gf(p['Hips'][:,[0,2]],4,axis=0),axis=0)*o.fps,axis=1)
        print(key,o.n,'speed',np.round(np.percentile(speed,[10,50,90]),3),
            'min toe L/R',*[round(np.min(p[side+'ToeBaseEnd'][:,1])*100,1) for side in ['Left','Right']],
            'min ankle',round(np.min(p['LeftFoot'][:,1])*100,1),'crown',round(np.max(p['HeadEnd'][:,1])*100,2))
