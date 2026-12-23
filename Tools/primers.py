"""Measured positions for the rotating library and the school proof frame."""
# Angles are in UE yaw; each tooth is a 45 degree move. An octagon is
# represented by four narrow bars through opposite faces, not two cubes.
AXLE=(-121.56,-127.46,16.)
PROOF=(-58.539,-121.195,.015)
# First copy, autograph columns (reader starts at the right), pigment.
LEAVES=(
 ('灯','娘缝到五更','我念给她听','OldLacquer'),
 ('秤','爹说秤没偏','我看鱼在哭','Woad'),
 ('舟','客官不认字','我也会喊渡','Woad'),
 ('雪','夜里一场雪','瓦缝全补了','Jade'),
 ('盐','我写满一页','娘尝了说淡','DrySilk'),
 ('砚','爹教我写它','却不许我刻','Indigo'),
 ('桥','先生画一桥','我添讨钱人','OldLacquer'),
 ('月','师说只一轮','八瓯各有月','Jade'))
FINALS=('为石砚记','背书一名','八家初字')
EFFECTS={'PrimerWheel','ProofLeaf','ProofFirst','ProofPrivate','ProofEight',
         'ColophonFirst','ColophonPrivate','ColophonEight'}
BASES=('PrintedPupil','AxleCourt')
def layout(s):
    x,y,z=AXLE
    # Maximum swept radius of the handles is 1.061 m.
    for a in (0.,45.,90.,135.):
        s.box('RotatingArchive',(x,y,z+1.539),(2.068,.8566,3.078),'Timber',a,dress=False)
    s.box('ArchiveRoof',(x,y,z+3.244),(2.288,2.288,.418),'Tile',22.5,dress=False)
    s.box('ArchiveSpindle',(x,y,z+4.794),(.322,.322,3.558),'Timber',dress=False)
    x,y,z=PROOF
    s.box('PrinterFrame',(x,y,z+1.35),(2.49,.136,2.7),'Timber',dress=False)
def place(s):
    s.put('PrintedPupil',(0.,0.,0.),folder='North academy/Objects',limit=47.)
    s.put('AxleCourt',(0.,0.,0.),folder='Western halls/Objects',limit=54.)
    for x,y,z,lm,r,t in [
        (-120.068,-127.73,18.573,386,2.934,3048),
        (-121.526,-127.864,20.805,348,3.654,2416),
        (-58.75,-122.122,2.923,274,2.705,3166)]:
        s.glow((x,y,z),lm,r,t)
