"""A double-skinned kite held together by cane and tied thread. Composed in UE axes."""
from bian_mesh import *
from bian_rigging import lash,coil
from bian_goods import weave
from bian_offering import kite

def bird():
    m=Kit('Swallow')
    m.part='Two painted wings'
    def skin(y,z):
        return V((.022+.038*z-.021*(abs(y)/.43)+.025*y*y,y,z))
    def pane(points,key):
        mid=sum(points,V())/len(points)
        if (points[1]-points[0]).cross(points[2]-points[0]).x>0:points=points[::-1]
        m.profile(key,[[q-X*.002 for q in reversed(points)],[q+X*.002 for q in reversed(points)]])
    for s in [-1,1]:
        def w(a,b):return skin(a*s,b)
        root=w(0,.028)
        edge=[(0,.215),(.094,.269),(.262,.307),(.425,.321),(.366,.242),(.344,.243),
              (.305,.203),(.278,.144),(.226,.092),(.14,.033),(.055,-.082),
              (.113,-.224),(.22,-.449),(.087,-.348),(0,-.272),(0,.215)]
        ribs=[w(y,z) for y,z in edge]
        tints=['Ink','Rag','Sealed','Ink','Rag','Ink','Sealed','Rag','Ink','Rag','Rag','Sealed','Ink','Sealed','Rag']
        for i,(a,b) in enumerate(each(ribs)):
            if i<14:
                pane([root,a,b],tints[i])
                m.rod('Bamboo',a-X*.0026,b-X*.0026,.0029,5)
        for k in (2,3,6,8,12):
            m.rod('Bamboo',root-X*.005,ribs[k]-X*.005,.0044 if k in (3,12) else .0024,6)
        # Vertical bamboo and silk lashings align to each target used by the actors' hands.
        p=w(.139,.086)
        m.rod('Bamboo',root,p,.0049,7)
        m.rod('Bamboo',p,ribs[2],.0038,6)
        m.melon('Cord',p,.009,.013,.012)
        for d in [-1,1]:
            q=w(.182,.196)+X*.007*d
            for j,(key,r) in enumerate([('Ink',.075),('Ochre',.068),('Rag',.061),('Cinnabar',.053),('Ink',.04),('Glaze',.029)]):
                m.rod(key,q+X*d*(j*.0015),q+X*d*((j+1)*.0015),r,24)
            m.melon('Rag',q+X*d*.0097+Y*.012*s+Z*.014,.002,.007,.006)
            # The three thin sweeps continue the arc of the eye into the wing tip.
            for j in range(3):
                pts=[w(.235+.154*t-j*.011,.219+.088*t+.016*sin(pi*t)-.019*j*(1-t))+X*.0076*d for t in arc(0,1,10)]
                m.pipe('Ochre' if j==1 else 'Rag',pts,.0021,4,X)
        m.part='Hemp thread and bows'
        for j in range(2):
            a=ribs[12]+V((-.006,j*s*.018,-.039*j))
            b=a+V((-.012,j*s*.018,-.045))
            m.rod('Cord',a,b,.002,4)
            for k in (-1,1):
                pane([b,b+k*.025*Y-Z*.012,b+k*.019*Y+.008*Z],'Sealed')
        m.part='Two painted wings'
    a=skin(0,-.278);b=skin(0,.259)
    m.rod('Bamboo',a,b,.0067,8)
    m.melon('Ink',skin(0,-.017),.022,.038,.243,13,11)
    m.melon('Ink',skin(0,.198),.04,.056,.076,16,9)
    m.rod('Ochre',skin(0,.246),skin(0,.301)+X*.022,.027,7,.001)
    for s in [-1,1]:
        m.melon('Brass',skin(s*.034,.214)+X*.029,.009,.008,.008)
        q=skin(.139*s,.086)-X*.009
        m.cord('Hemp',q,skin(0,-.076)-X*.052,.021,.0019,8)
        # The bird changes hands by two sets of loops, leaving the paper intact.
        for off,span,z in [(.138,.124,.067),(-.082,.121 if s<0 else .201,.134)]:
            grip=V((off,span*s,z))
            for a,b in [(.087,.014),(.213,.171),(.111,.226)]:
                m.cord('Hemp',skin(s*a,b),grip,.009,.0017,9)
            m.rod('Bamboo',grip-.034*Y,grip+.034*Y,.0064,8)
            lash(m,grip,Y,.0069,4,.0017,key='Sealed')
        m.melon('Brass',skin(s*.034,.214)-X*.029,.009,.008,.008)
    for z in (-.266,.111,.156):
        lash(m,skin(0,z),Z,.011 if z<0 else .039,4,.0029,key='Ochre')
    return m

def stand():
    # Coordinates in the paired actors' frame. The far pegs catch the crossbar.
    m=Kit('KiteRest');m.part='Mended strings'
    for y in (.399,.689):
        m.beam('Oak',(.485,y,.061),(.863,y,.061),.04,.042)
        a=V((.746,y,.065));b=V((.699,y,1.318))
        m.rod('Bamboo',a,b,.021,8,.014)
        m.rod('Oak',(.509,y,.091),(.737,y,.555),.019,8)
        m.rod('Bamboo',(.634,y,1.223),(.724,y,1.223),.009,7)
        lash(m,(.703,y,1.224),Z,.021,5,.0029)
        m.rod('Brass',(.7,y,1.293),(.7,y,1.335),.018,7)
    m.beam('Timber',(.739,.364,.088),(.739,.731,.088),.044)
    m.rod('Bamboo',(.714,.278,.819),(.714,.853,.819),.018,8)
    m.box('Timber',(.691,.539,.023),(.399,.396,.046))
    coil(m,(.628,.565,.046),.123,4,.012,tail=False)
    return m

def author():
    return [bird(),stand()]
