"""Author a separate set of goods for each registered stall keeper."""
from trades import *
import trade_artisans,trade_kitchens,trade_cloth,trade_healing
from bian_shops import stall
from bian_drapery import curtain

@pitch(81)
def stage(m):
    # Camera at +X, right is -Y. The player stands at the free edge of
    # the counter with the puppeteer visible on screen left.
    m.part='Pear stage'
    x,y=.108,-.483
    m.box('Timber',(x,y,.936),(.579,1.539,.139))
    m.box('Cinnabar',(.403,y,.936),(.025,1.493,.088))
    for j in range(9):
        m.box('Burnished',(.419,y+(j-4)*.162,.936),(.01,.041,.047),9)
    for s in (-1.,1.):
        a=y+.726*s
        m.box('Vermilion',(x,a,1.465),(.431,.061,.968))
        for u in [-.119,.278]:
            m.post('Timber',u+x,a,.987,1.02,.041,9)
            m.post('Brass',u+x,a,1.047,.043,.047,9)
            m.post('Burnished',u+x,a,1.879,.041,.047,9)
        curtain(m,'Madder',(.333,y+.668*s,1.875),.143,.788,.059,.031,0.,False,12,.024)
        m.ring('Burnished',(.371,y+.668*s,1.47),.057,.011)
    m.part='Silk'
    m.box('Timber',(-.142,y,1.428),(.051,1.466,.946))
    m.box('HempPaper',(-.113,y,1.431),(.011,1.385,.854))
    # Lacquer frame, pale silk, ornamental brass key along the canopy.
    for a in [1.034,1.874]:
        m.box('Oak',(-.083,y,a),(.038,1.412,.046))
        m.box('Brass',(-.059,y,a),(.012,1.383,.012))
    m.box('Timber',(.079,y,1.944),(.693,1.703,.087))
    m.box('Vermilion',(.427,y,1.944),(.031,1.617,.079))
    for a in [-1.,1.]:
        m.box('Burnished',(.446,y,1.944+a*.03),(.009,1.614,.006))
    for j in range(21):
        a=y+(j-10)*.078
        m.rod('Glaze',(.459,a,2.013),(-.241,a,2.052),.041,8)
        m.rod('Brass',(.46,a,2.013),(.471,a,2.013),.018,7)
    curtain(m,'Madder',(.395,y,1.905),1.482,.098,.012,.03,0.,False,25,.017)
    # Distant reed beds and a low bridge. A clear field in front for the
    # moving neck and beak, no lettering or borrowed silhouettes.
    m.part='Papercut'
    for j in range(23):
        a=y+(-.517 if j%2 else .527)+.147*cos(3.41*j)
        h=.093+.147*sin(.62*j)**2
        s=-1. if j%2 else 1.
        key=['Green','Jade','DeepCeladon'][j%3]
        m.pipe(key,[(-.091,a,1.041),(-.091,a+.023*s,1.061+h*.58),(-.091,a+.062*s,1.062+h)],[.007,.011,.003],5)
        if j%3==0:m.melon('Bamboo',(-.092,a+.062*s,1.062+h),.006,.009,.033)
    m.rod('Cream',(-.108,y+.338,1.607),(-.097,y+.338,1.607),.134,30)
    for z in (1.112,1.16):
        m.pipe('Oak',[(-.092,y-.034+.217*t,z-.073*t*t) for t in arc(-1,1,22)],.008)
    for i in range(7):
        t=(i-3)/3
        m.post('Oak',-.092,y-.034+.217*t,1.108-.073*t*t,.071,.008,6)
    m.part='Reel'
    # The working reel and spare silk bobbins fit to the left of the booth.
    for j in range(5):
        a=.561+.154*j
        roll(m,.089,a,DECK,['Jade','Madder','Cream','Indigo','Peach'][j],.069,.343,'Bamboo')
    shears(m,.37,.769,DECK)
    m.rod('Bamboo',(-.127,.946,1.018),(.421,.982,.899),.013)
    m.post('Oak',-.207,1.109,DECK,1.137,.026)
    m.rod('Timber',(-.207,1.109,2.002),(.223,1.109,2.002),.023)
    lamp(m,.221,1.109,1.733,.417,'Amber',True,.243)
    # A small light in front of the stage, aligned to the glow.
    m.rod('Bamboo',(.311,-1.319,2.031),(.311,-.85,2.042),.015)
    lamp(m,.308,-.85,1.883,.236,'Amber',True,.269)

def author():
    assert set(MAKERS)=={q.owner for q in PITCHES if q.owner!=37}
    for q in PITCHES:
        if q.owner==37:continue
        m=stall(q.shade,custom=True)
        m.name=q.mesh
        m.part='Stock'
        MAKERS[q.owner](m)
        yield m
