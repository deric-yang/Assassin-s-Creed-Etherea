"""Children's copybook. The wooden drum, its bearing and the printer's proof.
The turning part is local to the axle. Its eight faces are real relief work.
"""
from bian_fixtures import *
import primers as pr

def axis(i):
    a=tau*i/8
    return X*cos(a)+Y*sin(a)

def bevel(m,key,p,rows,n=8):
    # Apothem, for landing cross-beams on faces and brackets at corners.
    m.profile(key,[[p+Z*h+axis((i+.5)*8/n)*(r/cos(pi/n)) for i in range(n)]
                   for h,r in rows])

def pool(m,dye,p,u,r,h,k=1.,n=13):
    v=Z.cross(u)
    m.profile(dye,[[p+v*t+u*cos(a)*r+Z*sin(a)*h
        for a in arc(0.,-tau*(n-1)/n,n-1)] for t in (0.,k*.003)])

def palm(m,o,u,i,k=1.,dye='SealingWax',paper='Hemp'):
    # The child's left hand is pressed palm down. A crescent marks the
    # heel of the sixth impression, seven other hands have an ink dot.
    n=Z.cross(u)
    u0=u*k;v=Z*k
    p=lambda a,b:o+u0*a+v*b
    pool(m,dye,p(0,-.019),u,k*.051,k*.046,k,19)
    pool(m,dye,p(-.002,-.039),u,k*.044,k*.045,k,16)
    for j,(x,y,dx,dy,r) in enumerate((
        (-.037,.001,-.019,.051,.010),(-.015,.009,-.008,.072,.011),
        (.008,.012,.005,.078,.012),(.032,.008,.016,.067,.011),
        (.036,-.033,.042,.033,.014))):
        if i in (2,6):dx*=.632 if j<4 else .93
        if i==7 and j==3:dx*=1.35
        if i==0 and j==0:dy*=.73
        shift=.005 if i in (4,7) else 0.
        a=p(x,y)
        b=p(x+dx,y+dy+shift)
        m.rod(dye,a,b,r*k,8,r*.846*k)
        m.melon(dye,b,r*.842*k,r*.842*k,r*.842*k,9)
    if i==5:
        pts=[p(.015+cos(t)*.021,-.043+sin(t)*.021)+n*.005*k for t in arc(2.913,5.74,10)]
        m.pipe(paper,pts,.004*k,6,n)
        pool(m,paper,p(-.021,-.042)+n*.004*k,u,.003*k,.003*k,k)
    else:
        pool(m,paper,p(-.02+.007*i,-.036)+n*.006*k,u,k*.004,k*.004,k)
    # Split palm line and faint heel. Ink is flat; the fingers are
    # slightly raised so grazing light separates them from the paper.
    m.pipe(paper,[p(x,y)+n*k*.004 for x,y in ((-.034,-.014),(-.004,-.005),(.014,-.008),(.023,-.019))],
           k*.0018,5,n)
    m.pipe(dye,[p(x,y)+n*k*.001 for x,y in ((-.028,-.082),(-.011,-.088),(.017,-.085))],
           k*.0027,5,n)

def pupil(m,o,u,i,k=1.):
    n=Z.cross(u)
    w,l,r,dye=pr.LEAVES[i]
    c=lambda a,z:o+u*(a*k)+Z*(z*k)
    m.beam('Hemp',c(-.256,0),c(.256,0),.024,.915*k)
    for s in (-1,1):
        m.beam(dye,c(s*.236,-.001)+n*.013-u*(.003*k),c(s*.236,-.001)+n*.013+u*(.003*k),.004,.862*k)
        m.beam(dye,c(-.236,s*.432)+n*.013,c(.236,s*.432)+n*.013,.004,.005*k)
    glyph(m,w,c(.055,.194)+n*.019,u,Z,k*.233,'Ink')
    for j,ch in enumerate('初字'):
        glyph(m,ch,c(-.129,.228-j*.079)+n*.019,u,Z,k*.056,'OldLacquer')
    for x,phrase in ((.122,l),(.018,r)):
        for j,ch in enumerate(phrase):glyph(m,ch,c(x,-.015-j*.089)+n*.019,u,Z,k*.076)
    palm(m,c(-.131,-.188)+n*.016,u,i,k*.853)
    pool(m,dye,c(-.132,-.342)+n*.015,u,k*.025,k*.025,k)
    for j in range(4):pool(m,'Hemp',c(-.132+(.008 if j&1 else -.008),-.342+(.008 if j&2 else -.008))+n*.02,u,k*.004,k*.004,k)

def turntable(m):
    m.part='Spindle'
    p=V()
    bevel(m,'OldLacquer',p,[(.35,.693),(.424,.814),(.547,.779),(.601,.706),(2.688,.706),(2.706,.83)])
    for z,r,d in ((.389,.802,'Elm'),(.581,.868,'Woad'),(.723,.899,'Vermilion'),
                  (.783,.894,'Elm'),(1.022,.871,'DrySilk'),(1.225,.944,'Elm'),(2.38,.884,'Woad'),
                  (2.677,.887,'Vermilion'),(2.808,.922,'Elm')):
        bevel(m,d,p,[(z-.034,r-.035),(z-.012,r),(z+.027,r),(z+.038,r-.03)])
        bevel(m,'Burnished',p,[(z+.001,r+.0025),(z+.009,r+.0025)])
    for i,(character,_,__,dye) in enumerate(pr.LEAVES):
        a=45*i
        n=axis(i);u=axis(i-2)
        pt=lambda x,y,z:n*x+u*y+Z*z
        m.part='Sutra bay %02d'%(i+1)
        m.box('Timber',pt(.743,0,1.739),(.084,.618,1.806),a)
        m.box('Charred',pt(.769,0,.908),(.121,.682,.157),a)
        # The two open shelves hold wrapped sutras. Match their exposed
        # rollers and red ties to the copying desk behind the player.
        for j in range(7):
            for z in (.874,2.462,2.571):
                c=pt(.871,(j-3)*.091,z+.005*cos(j))
                m.rod(m.rng.choice(['Hemp','Cream','Cloud']),c-n*.204,c,.042,11)
                m.rod('Timber',c,c+n*.031,.018,8)
                m.ring('OldLacquer',c-n*.018,.0422,.004,12,n)
                if z>2.55:m.rod('Burnished',c+n*.03,c+n*.033,.018,8)
        m.box(dye,pt(.816,0,1.806),(.073,.579,1.097),a)
        for s in (-1,1):
            m.box('Burnished',pt(.852,s*.268,1.806),(.018,.012,1.005),a)
            m.box('Burnished',pt(.853,0,1.806+s*.502),(.016,.546,.013),a)
            m.box('Woad',pt(.847,s*.294,1.801),(.074,.031,1.155),a)
            for z in (1.304,2.308):
                m.melon('Brass',pt(.894,s*.292,z),.019,.019,.019)
            m.rod('Brass',pt(.787,s*.249,1.115),pt(1.013,s*.249,1.115),.029)
        # A continuous octagonal rim, gripped a little way off the joints.
        m.rod('Oak',pt(.968,-.401,1.115),pt(.968,.401,1.115),.032,12)
        for s in (-1,1):
            m.rod('Brass',pt(.968,s*.221,1.115),pt(.968,s*.264,1.115),.037,12)
            m.rod('Burnished',pt(.967,s*.204,1.115),pt(.967,s*.221,1.115),.035,10)
        pupil(m,pt(.861,0,1.806),u,i)
        c=axis(i+.5)*.902
        m.lathe('Vermilion',c,[(.494,.038),(.622,.054),(2.517,.05),(2.687,.062),(2.795,.076)],12)
        for z in (.719,1.272,2.337,2.595,2.729):
            m.lathe('Brass',c,[(z-.042,.056),(z-.03,.068),(z+.026,.068),(z+.04,.056)],12)
        # Bracket arms extend under the tiny roofs.
        for s in (-1,1):
            for j in range(3):
                start=pt(.791,s*(.326-.044*j),2.724+.06*j)
                m.beam('Jade' if j%2 else 'DrySilk',start,start+n*(.185+.084*j),.073,.064)
                m.box('Burnished',start+n*(.185+.083*j),(.028,.067,.04),a)
    m.part='Roof of the turning cabinet'
    bevel(m,'OldLacquer',p,[(2.896,.843),(2.952,1.088),(2.995,1.099)])
    bevel(m,'Tile',p,[(2.983,1.116),(3.033,1.102),(3.105,.76),(3.209,.508),(3.378,.316)])
    for i in range(8):
        u,v=axis(i-.5),axis(i+.5)
        for j in range(17):
            t=j/17
            n=u.lerp(v,t)/cos(pi/8)
            shift=.076*pow(abs(2*t-1),6)
            pts=[n*r+Z*(z+s*shift) for r,z,s in ((1.135,3.003,1.),(1.036,3.054,.6),
                 (.773,3.106,.24),(.505,3.217,.1),(.297,3.38,0.))]
            m.pipe('Glaze' if j else 'Brass',pts,.019 if j else .042,7)
            m.melon('Burnished' if j%4==0 else 'Glaze',pts[0],.027,.027,.026,8)
        c=v*1.192+Z*3.007
        m.rod('Burnished',c,c-Z*.118,.007)
        m.lathe('Brass',c, [(-.217,.064),(-.194,.056),(-.139,.045),(-.121,.022)],11)
        m.melon('Burnished',c-Z*.228,.016,.016,.021)
    for z,r,k in ((3.411,.32,'Timber'),(3.49,.279,'OldLacquer'),(3.571,.25,'Burnished')):
        m.lathe(k,p,[(z-.062,.181),(z-.014,r),(z+.009,r),(z+.059,.184)],24)

def mounting(m):
    o=V(pr.AXLE)
    m.part='Fixed lotus foot'
    bevel(m,'IncenseStone',o,[(-.048,.983),(.056,1.005),(.111,.974),(.122,.919),(.269,.909),(.306,.952),(.342,.926)])
    bevel(m,'Brass',o,[(.318,.944),(.331,.951),(.351,.895)])
    for i in range(8):
        n=axis(i);u=axis(i-2)
        pt=lambda x,y,z:o+n*x+u*y+Z*z
        m.box('Timber',pt(.924,0,.194),(.03,.706,.154),45*i)
        for s in (-1,1):
            m.box('Brass',pt(.942,0,.194+s*.07),(.016,.684,.012),45*i)
            m.melon('Brass',pt(.958,s*.304,.194),.023,.023,.023)
        if i!=0:
            for j in range(-2,3):
                a=pt(.95,.104*j,.194)
                for t in arc(0,pi,4):pool(m,'Brass',a+u*(.028*cos(t))+Z*(.04*sin(t)-.013),u,.01,.027)
    # Fixed head bearing, carved knee braces and pendants. The axle
    # runs up into the main tie without cutting into the roof tiles.
    m.part='High bearing'
    m.lathe('Elm',o,[(3.282,.14),(3.645,.139),(3.727,.192),(4.583,.151),(6.407,.176)],24)
    for z in (3.698,3.86,4.606,5.71):
        bevel(m,'Brass',o,[(z-.079,.142),(z-.016,.19),(z+.025,.19),(z+.057,.163)])
    for i in range(3):
        bevel(m,['Vermilion','Jade','Elm'][i],o,[(4.511+.184*i,.178+.241*i),
                                                (4.647+.184*i,.409+.229*i)])
    for i in range(8):
        n=axis(i)
        m.beam('OldLacquer',o+n*.645+Z*5.07,o+Z*5.975,.104,.107)
        m.box('Brass',o+n*.784+Z*5.016,(.111,.596,.084),i*45)
        for j in (-1,0,1):
            a=o+n*.784+axis(i-2)*(.221*j)+Z*4.991
            b=a-Z*(.271+.053*sin(2*i+j))
            m.rod('Brass',a,b,.009,7)
            m.melon('Celadon',b,.028,.028,.046)
            m.rod('DrySilk',b-Z*.036,b-Z*.212,.016,7,.033)
    m.box('Timber',o+Z*6.269,(2.729,.238,.222))
    m.box('Vermilion',o+Z*6.403,(2.578,.162,.053))
    for j in (-1,1):
        m.beam('Elm',o+X*j*1.126+Z*6.292,o+Z*5.667,.15,.1)
    # A lantern high above the working rim, on its own short bracket.
    m.beam('Elm',o+Z*5.326,o+X*1.191-Y*.599+Z*5.326,.103,.128)
    lantern(m,o+X*1.14-Y*.568+Z*5.284,.812,.643)

def framed(m,o,a,w,h,base='Timber'):
    n=axis(a/45);u=axis(a/45-2)
    p=lambda x,y,z:o+n*x+u*y+Z*z
    m.box(base,o,(.059,w,h),a)
    for s in (-1,1):
        m.box('Elm',p(.033,s*(w*.5-.014),0.),(.062,.039,h+.082),a)
        m.box('Elm',p(.037,0.,s*(h*.5-.014)),(.069,w+.02,.042),a)
        m.box('Brass',p(.042,s*(w*.5-.044),0.),(.009,.007,h-.03),a)
        m.box('Brass',p(.042,0.,s*(h*.5-.041)),(.009,w-.079,.008),a)
        for t in (-1,1):m.melon('Burnished',p(.072,s*(w*.5-.015),t*(h*.5-.015)),.009,.009,.009,9)

def proof(m):
    o=V(pr.PROOF);n=-Y;u=-X
    m.part='Frame and backing'
    for x in (-1.145,1.145):
        p=o+X*x
        m.box('Oak',p+Z*1.37,(.077,.096,2.74))
        for z in (.146,.884,2.58):m.box('Brass',p+Z*z,(.092,.111,.053))
        m.melon('Brass',p+Z*2.741,.06,.052,.066)
    for z in (1.201,2.562):
        m.box('Elm',o+Z*z,(2.44,.086,.098))
        m.box('Oak',o+Z*z-Y*.056,(2.501,.036,.017))
    # Centre panels sit in one plane. The angled wings protect pasted
    # sheets from the heat of the lamp. A bare red thread shows the
    # empty place; new copies hang from these same two clips.
    for s in (-1,1):
        c=o+Z*1.891+u*.335*s
        framed(m,c,-90.,.662,1.31,'Reserve' if s>0 else 'Jade')
        for j in (-1,1):
            p=c+u*.169*j+Z*.563+n*.065
            m.box('Oak',p,(.03,.031,.089))
            m.box('Burnished',p-Z*.011-Y*.021,(.034,.012,.021))
            m.rod('Cinnabar',p,p+Z*.193,.006)
            m.rod('Oak',p-Z*.095,p-Z*.062,.019)
        for j,ch in enumerate('候校' if s>0 else '待刊'):
            glyph(m,ch,c+Z*(.068-.131*j)+n*.034,u,Z,.094,'Burnished')
        # Inward-folded side panels, ochre rolling cloud and a flowering
        # branch against a field of paper; framed craft note underneath.
        a=-90+17*s
        r=axis(a/45-2);f=axis(a/45)
        side=o+Z*1.856+u*.68*s+r*.237*s
        framed(m,side,a,.47,1.103,'Hemp')
        for j,ch in enumerate('芸窗同校' if s>0 else '初学存真'):
            glyph(m,ch,side+f*.042+Z*(.338-.143*j),r,Z,.104,'Ink')
        for j in range(3):
            b=side+f*.043-r*(.161-.047*j)-Z*.432
            c=b+r*(.15+.071*j)+Z*(.098+.073*j)
            m.pipe('Ink',[b,b+r*.053+Z*.062,c],.006,6,f)
            for z in (-.074,.013):
                for t in arc(0,tau*.8,4):
                    q=c+r*(z+.02*cos(t))+Z*(z+.017*sin(t))
                    pool(m,'Cinnabar',q,r,.011,.013)
        for z in (1.47,2.277):m.rod('Brass',o+Z*z+u*.675*s,o+Z*(z+.147)+u*.675*s,.023)
    m.beam('Cinnabar',o+Z*2.411+u*.596+n*.056,o+Z*2.411-u*.596+n*.056,.007,.007)

def draft(m):
    # All moving sheets and titles have local origins.
    pupil(m,-X*.335-Y*.081+Z*1.891,-X,5,1.012)

def edition(m,i):
    o=Z*1.891+X*.335
    colour=('OldLacquer','Woad','Jade')[i]
    for j in range(1 if i<2 else 8):
        a=j*.002
        m.box('Cloud' if j==0 else ('Hemp' if j%2 else 'Cream'),o-Y*(.064+j*.004)+X*a-Z*a,(.504,.004,.923))
    c=o-Y*(.082 if i<2 else .108)
    if i==1:
        m.box('Hemp',c,(.499,.012,.915))
        for j,ch in enumerate('仅书纸背'):
            glyph(m,ch,c+X*.138-Z*(.089*j-.071)-Y*.01,-X,Z,.071,'Ink')
        # The lower corner is turned up by a brass paperweight. The
        # father's name follows the slope of the folded verso.
        m.beam('Cream',c-X*.114+Y*.002-Z*.402,c-X*.114-Y*.092-Z*.094,.012,.204,X)
        v=(Z-Y*.307).normalized()
        for j,ch in enumerate('石砚'):
            glyph(m,ch,c-X*.115-Y*.076-Z*.16-v*(.102*j),-X,v,.087,'OldLacquer')
        m.rod('Brass',c-Y*.11-Z*.106-X*.225,c-Y*.11-Z*.106+X*.074,.014,10)
    else:
        m.box(colour,c,(.497,.012,.918))
        m.box('Cloud',c-Y*.014-X*.141+Z*.112,(.142,.009,.536))
        for j,ch in enumerate(pr.FINALS[i]):
            glyph(m,ch,c-X*.141+Z*(.293-.116*j)-Y*.025,-X,Z,.099)
        if i==2:
            for j in range(8):
                p=c+X*(.129-.116*(j%2))+Z*(.236-.164*(j//2))-Y*.022
                palm(m,p,-X,j,.604,'Cream','Jade')
        else:
            for j,ch in enumerate('造像所得尽作束脩'):
                glyph(m,ch,c+X*.027+Z*(.257-.078*j)-Y*.015,-X,Z,.061,'Hemp')
            m.box('Cinnabar',c+X*.146-Z*.261-Y*.013,(.089,.011,.102))
            glyph(m,'刊',c+X*.146-Z*.262-Y*.026,-X,Z,.066,'Hemp')
        for j in range(6):
            p=c+X*.224+Z*(.381-.153*j)
            m.rod('Cream',p-Y*.014,p+X*.042-Y*.014,.004)
            if j:m.rod('Cream',p-Y*.014,p-Y*.014+Z*.153,.004)

def pedestal(m,i):
    c=X*.956+Z*.194
    m.box(('OldLacquer','Woad','Jade')[i],c,(.018,.547,.127))
    for j,ch in enumerate(pr.FINALS[i]):
        glyph(m,ch,c+X*.013-Y*(.118*(j-1.5)),-Y,Z,.095,'Hemp')

def author():
    for key,func in [('PrimerWheel',turntable),('AxleCourt',mounting),('PrintedPupil',proof),('ProofLeaf',draft)]:
        m=FittedKit(key)
        func(m)
        yield m
    for i,suffix in enumerate(('First','Private','Eight')):
        for stem,fn in (('Proof',edition),('Colophon',pedestal)):
            m=FittedKit(stem+suffix)
            fn(m,i)
            yield m
