"""The night dispatch. Original layered travelling kit fitted on the river courier.
Measurements in metres. X points forward and left is negative Y in actor space.
"""
from pathlib import Path
import bpy,sys,numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from bian_mesh import *
OUTFIT=ROOT/'SourceAssets/Characters/FerryRunner/Mantle'
PATTERN=json.loads((OUTFIT/'pattern.json').read_text())
SWATCH.update({
    'Plum':'341718','Mail':'454948','Cuir':'473328','Horn':'a47944',
    'AshSilk':'393f43','OchreThread':'c4a165','SealCord':'8c241b','Rush':'82795e',
    'Silver':'828688','Winter':'272d31','Enamel':'324c51','Ironwood':'692e26'})

def around(t):return V((cos(t),sin(t),0))
def loop(m,key,pts,rad=.0022,n=6,axis=Z):
    m.pipe(key,pts,rad,n,axis,True)
def bead(m,key,q,r,n=8):
    m.melon(key,q,r,r,.9*r,n,4)
def strip(m,key,fn,nu,nv,flip=False,smooth=True):
    m.patch(key,[[fn(j/nu,i/nv) for j in range(nu+1)] for i in range(nv+1)],smooth,flip)
def path(m,key,fn,n=16,r=.002,ref=Z,sides=5):
    m.pipe(key,[fn(i/n) for i in range(n+1)],r,sides,ref)
def bell(m,P,k):
    m.lathe('Horn',P,[(z*k,r*k) for z,r in [(0,.009),(.003,.013),(.018,.012),(.021,.009),(.025,.002)]],9)
    m.ring('Silver',P+Z*k*.004,.012*k,.0019*k,9)
    bead(m,'Cuir',P-Z*.002*k,.004*k)
def cord(m,A,B,n,k=.0021):
    D,R,S=frame(A,B)
    for j,key in enumerate(('Plum','SealCord')):
        m.pipe(key,[mid(A,B,t)+k*(R*cos(n*t*tau+pi*j)+S*sin(n*t*tau+pi*j)) for t in arc(0,1,6*n)],k,4)
def collar(m):
    m.part='spine_03'
    def cowl(a,v,lift=0.):
        r=.126+.078*max(0.,v)**1.25+lift
        wave=.008*cos(3.*a+v*4.3)+.005*sin(a*7+v*3)
        x=-.031+(r+wave)*cos(a)
        y=-.004+(r+.058*v+wave)*sin(a)
        z=1.552-.168*v+.026*sin(a*2.4+v*4.)*sin(a*.5)**2-.031*max(0.,cos(a))
        return V((x,y,z))
    strip(m,'Winter',lambda u,v:cowl(tau*u,v),72,10,True)
    for j in range(4):
        def roll(u,v):
            a=tau*u
            t=.03+j*.235+.273*v+.043*cos(3*a+1.4*j)
            return cowl(a,t,.004+.009*sin(v*pi)+.003*j)+Z*(.019*cos(a+.61*j))
        strip(m,'SealCord' if j==2 else ('AshSilk' if j==3 else 'Winter'),roll,72,5,True)
        for v in (.87,.933):
            path(m,'Plum' if j==2 else 'Cuir',lambda u:roll(u,v),72,.0024)
    # Engraved clasps on the slanted scarf
    for j in (-1,1):
        P=cowl(.7*j,.653,.013)
        d=around(.7*j)
        m.rod('Horn',P-d*.013,P+d*.011,.026,19)
        m.rod('Enamel',P+d*.011,P+d*.013,.02,16)
        bead(m,'OchreThread',P+d*.013,.008)
    m.part='clasp'
    # Flexible shoulder yoke. Lower edges rise at both arms.
    def cape(u,v,lift=0.):
        a=(u-.5)*4.684
        flanks=abs(sin(a))
        r=.132+.136*(1.-(1.-min(v*1.486,1.))**2)
        r+=.021*v+lift+.009*sin(7*a+v*3)+(.0011+.0067*v)*cos(21.*a-1.44*v)
        x=-.034-r*cos(a)-.017*v
        y=-.004+(r+.058*v)*sin(a)
        z=1.532-v*(.379-.196*flanks**3)+.017*cos(a*3+v*4.69)
        z+=v*v*(.023*sin(10.*a+v)+.011*cos(17*a+v)+.009*cos(28*a+v*7))
        return V((x,y,z))
    strip(m,'Winter',cape,84,13)
    for j in range(3):
        def pleat(u,v):
            return cape(u,.038+j*.259+.392*v+.036*cos(5.4*4.684*(u-.5)+j),.025-.008*j+.006*sin(pi*v))
        strip(m,'AshSilk' if j!=1 else 'Winter',pleat,84,7)
        path(m,'Cuir',lambda u:pleat(u,.99),111,.0042)
        path(m,'OchreThread',lambda u:pleat(u,.926),111,.0017)
        if j==2:
            path(m,'Cuir',lambda u:pleat(u,.79),111,.0021)
            for k in range(42):
                def stitch(t):return pleat((k+t*.85)/42.,.887-.07*sin(t*pi))
                path(m,'Horn' if k%4 else 'Silver',stitch,5,.00146,sides=4)
    # Shoulder fastening running from the emblem to each lapel
    for side in (-1,1):
        def strap(t,d):
            u=.5+side*(.061+.356*t)
            v=.331-.058*cos(t*tau)+d
            return cape(u,v,.041)
        strip(m,'Cuir',lambda u,v:strap(u,(v-.5)*.144),32,4,side<0)
        for edge in [-1,1]:
            path(m,'Horn',lambda t:strap(t,edge*.054),35,.0028)
        for n in range(9):
            bead(m,'Silver',strap((n+.45)/9,0)+Z*.002,.0052)
    m.part='spine_03'
    # Brass ferry seal, dark enamel inlay and linked cords on the nape.
    P=V((-.331,-.086,1.358))
    D=V((-.942,-.225,.346)).normalized()
    R=V((D.y,-D.x,0)).normalized()
    U=R.cross(D).normalized()
    m.rod('Cuir',P-D*.048,P,.075,27)
    m.rod('Horn',P,P+D*.009,.069,36)
    m.rod('Enamel',P+D*.009,P+D*.012,.062,36)
    guide=lambda x,z,d=.014:P+D*d+R*x+U*z
    for radius in [.059,.048]:
        m.ring('OchreThread',guide(0,0),radius,.0019,38,D)
    for j in range(9):
        bead(m,'Silver',guide(.0535*sin(j*tau/9),.0535*cos(j*tau/9),.015),.0026,7)
    for z in [0.,-.012]:
        path(m,'OchreThread',lambda t:guide(.073*(t-.5),z+.017*sin(t*pi)),13,.0028,U)
    for j in (-1,1):
        path(m,'Horn',lambda t:guide(j*.029,.022-.045*t),6,.0032,D)
    for j in range(3):
        path(m,'Silver',lambda t:guide((t-.5)*(.033-.009*j),-.021-.006*j+.003*sin(t*tau+j*.5)),9,.0015,U)


def passage_tube(m):
    # Sealed bamboo register inside a leather sleeve. Carried diagonally on
    # two saddles. The long end clears the brim to the right of the head.
    m.part='register'
    A=V((-.322,-.175,.793))
    B=V((-.481,.466,1.682))
    D,R,U=frame(A,B)
    def at(f,x=0,y=0):return mid(A,B,f)+R*x+U*y
    def roll(a,b,r,key,n=25,r2=None):
        m.rod(key,at(a),at(b),r,n,r2)
    roll(.012,.867,.061,'Ironwood',28,.054)
    for i in range(20):
        r=.0061
        u=tau*(i+.5)/20.
        m.rod('Cuir' if i%3 else 'Plum',at(.019,.057*cos(u),.057*sin(u)),at(.853,.051*cos(u),.051*sin(u)),r,6,r*.87)
    for t in [0.,.164,.29,.703,.835]:
        r=.0672-.0091*t
        roll(t,t+.034,r,'Cuir')
        for v in (t+.004,t+.028):
            m.ring('Horn',at(v),r,.0037,25,D)
        for i in range(9):
            a=i*tau/9.
            bead(m,'Silver',at(t+.017,r*cos(a),r*sin(a)),.0046)
    for t in (.39,.612):
        roll(t-.032,t+.029,.07-t*.004,'Mail',22)
        for side in (-1,1):
            start=at(t+.021*side)+X*.046
            heel=start+X*(.151 if t>.55 else .175)+Y*(.042*side-.051)-Z*.034
            m.beam('Cuir',start,heel,.038,.057)
            m.pipe('Horn',[start+Z*.019,mid(start,heel,.55)+Z*.022,heel+Z*.012],.0042,6)
        for i in range(4):
            u=(i+1)*tau/8-.44
            bead(m,'Horn',at(t,.069*cos(u),.069*sin(u)),.0082)
    # A narrow cap, the ring stamped on the side and the sealing wax.
    roll(-.007,.011,.052,'Horn',28,.066)
    roll(-.014,-.007,.035,'Mail',26,.051)
    roll(.859,.894,.057,'Horn',28,.053)
    roll(.892,.986,.055,'Mail',27,.05)
    for q in [.877,.898,.978]:
        m.ring('OchreThread',at(q),.0565 if q<.94 else .051,.0032,25,D)
    roll(.983,1.,.058,'Horn',26,.046)
    roll(.999,1.013,.043,'Winter',22,.029)
    for j in range(11):
        a=j*tau/11
        path(m,'Silver',lambda v:at(.906+v*.063,.053*cos(a+.13*sin(v*tau)),.053*sin(a+.13*sin(v*tau))),8,.0021,D,4)
    m.ring('Horn',at(1.039),.031,.006,19,R)
    for i in range(27):
        path(m,'SealCord',lambda u:at(.728+i*.00376+.0037*u,.057*cos(u*tau),.057*sin(u*tau)),23,.00241,D,4)
    seal=at(.784,.034,.057)
    m.rod('Horn',seal-U*.009,seal+U*.009,.033,21)
    m.rod('SealCord',seal+U*.01,seal+U*.014,.027,17)
    for i in (-1,1):
        m.rod('Plum',seal+U*.017+R*.009*i-D*.013,seal+U*.017+R*.009*i+D*.012,.0023,6)
    for j in (0,1):
        end=at(.623-j*.046,.084+j*.013,.079+j*.008)
        cord(m,seal,end,6)
        bell(m,end-Z*.021,1.)
        for i in range(7):
            a=tau*i/7
            path(m,'SealCord' if i!=1 else 'Plum',lambda u:end+around(a)*(.009+u*.0035)+V((-.028*u,.026*u,-.021-u*(.119+.016*sin(3*a)))),8,.0025,Z,4)

def belt(m):
    m.part='sash'
    def waist(u,v,offs=.0):
        a=tau*u
        x=-.016+(.164+offs+.025*(1.-v))*cos(a)
        y=.011+(.198+offs+.011*(1.-v))*sin(a)
        z=.878+.175*v+.026*cos(a+v)+.011*sin(a*3.+v*2)
        return V((x,y,z))
    strip(m,'Cuir',waist,67,9)
    for j in range(4):
        def wrap(u,v):
            return waist(u,j*.206+.28*v+.08*sin(u*tau+j*1.076),.014+.013*sin(pi*v)-.001*j)
        strip(m,'SealCord' if j!=1 else 'Plum',wrap,68,6)
        path(m,'Plum',lambda u:wrap(u,.911),73,.0029)
    strip(m,'Winter',lambda u,v:waist(u,.2+.468*v,.0315),64,4)
    for j in range(20):
        def plate(u,v):
            return waist((j-.455+u*.893)/20,.226+.424*v,.033+.007*sin(u*pi))
        strip(m,'Horn' if j in (18,2) else 'Mail',plate,5,4)
        path(m,'Horn',lambda u:plate(u,.901),6,.0028)
        path(m,'Silver',lambda u:plate(u,.133),6,.0023)
        for f in (.19,.76):
            bead(m,'Horn',plate(f,.518),.0059)
    # A brass D-ring and tooled side pouch
    m.part='pelvis'
    P=V((-.096,-.219,.844))
    m.ring('Horn',P+Z*.049,.036,.006,18,Y)
    for x in (-.047,.047):
        m.rod('Cuir',P+V((x,0,-.047)),P+V((x,.016,.083)),.015,8)
    m.melon('Cuir',P,.091,.057,.092,21,8)
    for j in (-1,1):
        m.pipe('Plum',[P+V((.083*cos(a),-.034+.003*j,.086*sin(a))) for a in arc(-pi,pi,26)[:-1]],.0044,6,Y,True)
    for j in range(3):
        x=.036*(j-1)
        m.rod('Horn',P+V((x,-.052,.001)),P+V((x,-.064,.001)),.009,10)


def limb(m,key,side):
    name=key+('_l' if side==-1 else '_r')
    m.part=name
    rows=PATTERN['limbs'][name]
    leg=key=='calf'
    upper=key=='upperarm'
    V0=X if leg else Z
    V1=Y if leg else X
    ax0=0 if leg else 2
    ax1=1 if leg else 0
    flip=leg or side<0
    axis=Z if leg else Y
    def point(t,a,depth=0.):
        u=(t-rows[0]['t'])/(rows[-1]['t']-rows[0]['t'])*(len(rows)-1)
        i=max(0,min(int(u),len(rows)-2))
        c=mid(rows[i]['c'],rows[i+1]['c'],u-i)
        r=mid(rows[i]['r'],rows[i+1]['r'],u-i)
        x=.004+.93*r[ax0]+.104*r[ax1]+depth
        y=.005+.93*r[ax1]+.115*r[ax0]+depth
        return c+V0*(x*cos(a))+V1*(y*sin(a))
    # Braided edging on dark indigo underwraps. The rig bends at the seams.
    start=.073 if upper else .128
    end=.769 if leg else .91
    def wrap(u,v):
        t=start+(end-start)*v
        return point(t,u*tau,.0025*sin(v*tau*4)+.0025*cos(5*tau*u+v*8))
    strip(m,'Winter' if leg else 'Cuir',wrap,25,16,flip)
    for t in (start+.01,end-.067,.4):
        def seam(u,v):return point(t+.055*v,tau*u,.0043+.0018*sin(v*pi))
        strip(m,'Plum',seam,27,2,flip)
        path(m,'Cuir' if upper else 'SealCord',lambda u:seam(u,.77),25,.0037,axis)
    if upper:
        # Overlapping wing-shaped lames. The outward arm has broader scales.
        count=4 if side<0 else 3
        for k in range(count):
            def lame(u,v):
                a=(u-.5)*(3.35-.24*k)
                f=(1.-abs(u-.5)*1.9)
                t=.027+k*.76/count+(.852/count+.092*f+.028*sin(5*a))*v
                return point(t,a,.043-.007*k+.003*cos(8*a)+.004*sin(pi*v)+.008*sin(pi*u))
            strip(m,'Mail' if k!=1 else 'Enamel',lame,26,7,flip)
            path(m,'Cuir',lambda u:lame(u,.999),34,.0052,axis)
            path(m,'Horn',lambda u:lame(u,.888),34,.0021,axis)
            for i in range(8):
                u=(i+.64)/8.35
                bead(m,'Horn',lame(u,.578),.0054,7)
            for u in (.039,.961):
                path(m,'Silver',lambda t:lame(u,t),6,.0028,axis)
            for u in (.176,.814):
                for w in (-1,1):
                    path(m,'SealCord',lambda t:lame(u+w*.018*(t-.5),.56+.35*t)+V0*.0039,4,.003,axis)
        return
    n=7 if leg else 6
    for j in range(n):
        def lath(u,v):
            a=(2.619 if leg else 4.525)*((j+.073+.881*u)/n-.5)
            line=.157+(.53 if leg else .66)*v+.04*cos(a*2.34)*(.5-v)
            return point(line,a,.0098+.005*sin(pi*u)+.0023*sin(pi*v))
        strip(m,'Mail' if j%2==0 else 'Winter',lath,5,11,flip)
        for v in (.106,.901):
            bead(m,'Horn' if leg else 'Silver',lath(.5,v),.0049,7)
        for u in (.069,.931):
            path(m,'Cuir' if leg else 'Horn',lambda v:lath(u,v),10,.0022,axis,4)
    for j in range(2):
        t=.256+j*(.308 if leg else .395)
        def band(u,v):
            a=tau*u
            return point(t+.073*v+.024*sin(a+1.73*j),a,.016+.003*sin(v*pi))
        strip(m,'Cuir' if not leg else 'Plum',band,27,4,flip)
        path(m,'Horn' if j else 'SealCord',lambda u:band(u,.86),33,.0027,axis)
        for u in [.04,.116,.855,.93]:
            bead(m,'Silver',band(u,.4),.0045,7)
    if not leg:
        # Embossed strap lozenge
        P=point(.482,0,.013)
        m.rod('Horn',P,P+Z*.011,.027,4,.023,False)
        m.rod('Plum',P+Z*.011,P+Z*.013,.0174,4,.016,False)
        bead(m,'Silver',P+Z*.013,.0067)


def tails(m,s):
    m.part='skirt_l' if s==-1 else 'skirt_r'
    # Split below the belt to let the two knees work independently.
    # Each outer leaf is hemmed on three sides, with a wet scalloped edge.
    def fold(u,v,off=0.):
        a=(.075+u*(pi-.13)+v*(.183-.306*u))*s
        h=1.-abs(sin(a))
        wave=.006*sin(a*13.+v*4.)+.006*sin(a*23.+v*2.)+.008*cos(a*7.-v*3.)
        flare=.052*v**1.64+off+wave*(.3+.7*v)
        x=-.022-.019*v+(.162+.014*knot(v*3.4)+flare)*cos(a)
        y=.006+(.191+.021*knot(v*3.4)+.009*s+flare)*sin(a)
        z=.965-v*(.355-.036*h+.03*max(-cos(a),0)+.013*sin(a*5.+1.1*s))
        z+=v**3*(.015*cos(a*18)+.004*cos(a*29))
        return V((x,y,z))
    strip(m,'Winter',fold,42,16,s>0)
    for j in range(4):
        def leaf(u,v):
            a=(j+.995*u+.015*v)/4
            h=.857+.07*cos(j*1.73)+.044*cos(.4*pi+u*4.)+.072*sin(pi*u)
            return fold(a,h*v,.014+.001*j+.004*cos(9*u+v*2.))
        strip(m,'AshSilk' if j in (1,3) else 'Winter',leaf,15,12,s>0)
        path(m,'Horn' if j==0 else 'Cuir',lambda u:leaf(u,.97),21,.003)
        path(m,'Plum',lambda u:leaf(u,.919),21,.004)
        path(m,'Plum',lambda u:leaf(.933,u),16,.0031)
        if j in (0,3):
            path(m,'OchreThread',lambda u:leaf(.941,.38+.575*u),16,.0016)
            for i in range(5):
                path(m,'Horn',lambda t:leaf((i+.17+.66*t)/5,.841+.033*cos(t*tau)),8,.0015,sides=4)
    # Side guards, each riveted to the same split coat
    for j in range(3):
        def guard(u,v):
            a=.287+u*.387-.026*v
            t=.096+j*.132+(.181+.063*sin(pi*u))*v
            return fold(a,t,(.025+.005*(3-j)+.007*sin(pi*u))*(.19+.81*knot((t-.123)*5.2)))
        strip(m,'Enamel' if j==1 else 'Mail',guard,23,6,s>0)
        path(m,'Cuir',lambda u:guard(u,.99),28,.0057)
        path(m,'Horn',lambda u:guard(u,.869),28,.0021)
        for u in (.09,.27,.46,.61,.78,.907):bead(m,'Horn',guard(u,.631),.0056,7)


def doublet(m):
    m.part='doublet'
    def line(t,a,off=0.):
        w=.006*sin(a*11.+t*4.)+.004*sin(a*8.-t*9.)+.003*sin(a*4.-6*t)
        off-=.019*knot((.342-t)*5.2)
        rx=.149+.029*sin(t*pi*.86)
        ry=.177+.045*t
        z=.948+.413*t
        return V((-.011-.024*t+(rx+off+w)*cos(a),.007+(ry+off+w)*sin(a),z))
    strip(m,'Winter',lambda u,v:line(v,tau*u),64,15)
    for j in range(6):
        def wrap(u,v):
            a=tau*u
            t=.083+.125*j+.164*v+.022*sin(a*2.+.66*j)-.036*sin(a*3.-1.2*j)
            return line(t,a,.006+.009*sin(pi*v))
        strip(m,'AshSilk' if j in (2,4) else 'Winter',wrap,64,6)
        path(m,'Cuir' if j%3 else 'Plum',lambda u:wrap(u,.921),66,.0038)
    # Two bandoliers converge on the docket clip at the hip.
    for s in (-1,1):
        def strap(t,v):
            a=s*(1.16-.961*t)+.28*(v-.5)
            h=.912-.613*t+.056*(v-.5)*s
            return line(h,a,.018+.008*sin(pi*v)+.002*s)
        strip(m,'Cuir' if s==1 else 'Plum',strap,24,5,True)
        for v in (.087,.937):
            path(m,'Horn',lambda u:strap(u,v),25,.0021)
        for j in range(4):
            bead(m,'Horn',strap(.201+.154*j,.51),.0053,6)
    p=line(.351,0,.022)
    m.rod('Mail',p-X*.009,p+X*.012,.036,6)
    m.rod('Horn',p+X*.012,p+X*.015,.032,6)
    m.rod('Enamel',p+X*.015,p+X*.017,.024,6)
    bead(m,'Silver',p+X*.017,.009)
    for s in [-1,1]:
        path(m,'Cuir',lambda t:line(.418+s*.129+.016*cos(t*tau),pi+(t-.5)*2.24,.03),28,.022)
        path(m,'Horn',lambda t:line(.418+s*.129+.015*cos(t*tau),pi+(t-.5)*2.24,.052),28,.0021)

def cut():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m=Kit('Fittings')
    collar(m)
    passage_tube(m)
    belt(m)
    doublet(m)
    for side in (-1,1):
        for name in ['upperarm','lowerarm','calf']:
            limb(m,name,side)
        tails(m,side)
    obj=m.build()
    for mat in obj.data.materials:
        if mat.name.removeprefix('Mat_') in ('Mail','Horn','Silver'):
            p=mat.node_tree.nodes.get('Principled BSDF')
            p.inputs['Metallic'].default_value=.72
            p.inputs['Roughness'].default_value=.306
    mesh=obj.data
    mesh.calc_loop_triangles()
    def pull(seq,attr,dtype,dim=1):
        a=np.empty(len(seq)*dim,dtype=dtype)
        seq.foreach_get(attr,a)
        return a.reshape((-1,dim)) if dim>1 else a
    vid=pull(mesh.loops,'vertex_index',np.int32)
    normals=pull(mesh.corner_normals,'vector',np.float32,3)
    coords=pull(mesh.uv_layers.active.data,'uv',np.float32,2)
    loops=pull(mesh.loop_triangles,'loops',np.int32,3)
    slots=pull(mesh.loop_triangles,'material_index',np.int32)
    pos=np.array(m.v,dtype=np.float32)
    groups=np.full(len(m.v),-1,dtype=np.int32)
    for i,indices in enumerate(m.group.values()):groups[indices]=i
    assert min(groups)>=0 and len(mesh.vertices)==len(m.v)
    np.savez(OUTFIT/'Fittings.npz',pos=pos,loops=loops,vid=vid,normal=normals,uv=coords,
             mat=slots,slots=m.slots,groups=groups,names=list(m.group.keys()),
             colors=np.array([linear(SWATCH[k]) for k in m.slots]))
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTFIT/'Fittings.blend'),compress=True)
    print('FITTINGS',len(m.v),'vertices',len(loops),'triangles',len(m.slots),'materials',m.slots)
if __name__=='__main__':cut()
