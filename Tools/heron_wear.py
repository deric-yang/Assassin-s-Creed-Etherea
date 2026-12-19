"""Compile the garment's coverage, torn fibre height, wear and hand sewing.
Each channel is a scalar field in the cut's UV space. No atlas sampling from the face."""
from pathlib import Path
from scipy.ndimage import map_coordinates,gaussian_filter,zoom
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
base=root/'SourceAssets/Characters/NightHeron'
def scale(a,lo,hi):
    t=np.clip((a-lo)/(hi-lo),0.,1.)
    return t*t*(3.-2*t)
def fract(rng,shape,stride,detail=.725):
    a=0.
    for i,(coarse,weight) in enumerate(((1,1.),(2,.66),(4,.39),(8,.26),(16,.157),(32,.108),(64,.069))):
        g=[min(n,max(4,round(n/t*coarse))) for n,t in zip(shape,stride)]
        grain=rng.standard_normal(g,dtype='f')
        if g==list(shape):
            a+=grain*weight
            break
        a+=zoom(grain,[n/m for n,m in zip(shape,g)],order=1)*weight
    return a/(a.std()+1.e-6)
def tile(rng,N):
    # Periodic weather field, roughness, thread grain and hairline abrasion.
    def f(u,v):
        a=gaussian_filter(rng.standard_normal((N,N),dtype='f'),(u,v),mode='wrap')
        return a/a.std()
    l=f(35,35)*.71+f(12,12)*.39+f(4,4)*.3+f(1,1)*.2
    w=f(6,1)*.46+f(.3,.3)*.55+f(1,5)*.27+f(1.3,1.3)*.33
    scratch=f(10,.55)+.59*f(.64,16)
    fibre=f(21,.57)*.7+.31*f(49,1.2)+.262*f(3.1,.3)
    return np.stack([.5+l*.193,.5+w*.219,scale(scratch,1.22,2.54),.5+fibre*.22],-1)
def panel(k,rng,N):
    w=(N,N)
    y,x=(np.indices(w,dtype='f')+.5)/N
    burn=fract(rng,w,(152,105))
    fray=fract(rng,w,(11,9))
    thread=fract(rng,w,(69,2))
    cloud=fract(rng,w,(60,64))
    weft=fract(rng,w,(1,43))
    knot=fract(rng,w,(12,2.8))
    # Slashes descend along the grain. Save enough whole cloth for the bird.
    tears=[
      [(.08,.055,.096),(.192,.029,.137),(.34,.01,.161),(.393,.052,.061),
       (.521,.026,.092),(.74,.045,.154),(.792,.022,.092),(.892,.021,.142)],
      [(.104,.071,.104),(.262,.026,.211),(.406,.072,.063),(.64,.053,.103),(.921,.041,.08)],
      [(.082,.028,.123),(.298,.059,.139),(.503,.036,.21),(.628,.019,.085),(.81,.082,.137)],
      [(.111,.064,.25),(.327,.057,.12),(.493,.093,.235),(.773,.068,.334),(.876,.043,.189)]][k]
    edge=1.-y-(.043 if k==0 else .061 if k<3 else .076)
    edge=edge+burn*.014+cloud*.008+fray*.004
    for tx,tw,h in tears:
        column=x-tx+(1.-y)*(.09*np.cos(tx*23.1))+.004*cloud+.0015*fray
        edge-=h*np.clip(1.-abs(column/tw),0.,1.)**.82
    side=np.minimum(x,1.-x)
    edge=np.minimum(edge,side-(.0021+(.012 if k==3 else .0046)*scale(y,.31,.94)*np.clip(burn+.4*fray,0.,2.4)))
    # Contact holes in irregular families. Small crescent tears, some repaired.
    holes=[
     [(.16,.744,.016,.023),(.181,.792,.008,.009),(.601,.829,.026,.019),(.63,.844,.009,.024),(.796,.574,.012,.023),(.706,.809,.008,.012),(.234,.46,.004,.014)],
     [(.861,.74,.024,.045),(.816,.696,.008,.014),(.71,.873,.023,.024),(.434,.621,.026,.018)],
     [(.106,.677,.023,.036),(.276,.837,.011,.026),(.636,.712,.031,.021),(.635,.741,.014,.012)],
     [(.58,.606,.047,.037),(.23,.727,.019,.036),(.278,.669,.034,.025),(.842,.498,.04,.044)]][k]
    for hx,hy,wid,hgt in holes:
        arc=((x-hx+.21*(y-hy))/wid)**2+((y-hy)/hgt)**2
        edge=np.minimum(edge,(np.sqrt(arc)-1.+.118*fray+.15*cloud)*min(wid,hgt))
    # A mended diagonal split and its contrasting saddle stitching. The seam
    # ends are irregular and the two sides pull towards each other.
    patch=np.zeros(w,dtype='f')
    if k!=3:
        cx,cy,angle,rx,ry=[(.303,.693,-.215,.068,.089),(.552,.789,.454,.081,.063),(.37,.526,.24,.105,.062)][k]
        u=(x-cx)*np.cos(angle)+(y-cy)*np.sin(angle)+.0017*fray
        v=(y-cy)*np.cos(angle)-(x-cx)*np.sin(angle)+.001*fray
        dist=(np.abs(u/rx)**5+np.abs(v/ry)**5)**.2
        band=(1-scale(dist,.98,1.01))
        patch=band*(.29+.083*burn+.04*knot)
        outline=scale(dist,.883,.918)*(1.-scale(dist,.93,.986))
        patch=np.maximum(patch,outline*(.46+.12*weft))
        line=np.abs(u+.12*v+.003*np.sin(v*133.)+.001*thread)
        inner=1.-scale(np.abs(v),ry*.676,ry*.84)
        patch=np.maximum(patch,(1.-scale(line,.0021,.0057))*inner*.572)
        threadline=1.-scale(abs((v+.44*u+.001*burn+.01)%.021-.0105),.0015,.0033)
        saddle=(1.-scale(abs(u+.08*v),.013,.019))*inner*threadline
        running=(1.-scale(abs(dist-.791),.018,.051))*scale(np.sin(np.arctan2(v/ry,u/rx)*23.6),-.48,.18)
        patch=np.maximum(patch,np.maximum(saddle,running)*(.98+.064*knot))
        edge=np.minimum(edge,line+.024*(1.-inner)-.0029+.0008*fray+saddle*.014)
    # A few long uncut warp threads bridge the cuts. Wider areas of bleached
    # exposed fibres and rubbed mud are separate from the actual missing yarn.
    depth=scale(y,.53,1.)
    string=scale(thread,.76,1.51)*(.072*depth+.006)*scale(side,.001,.016)
    edge+=.0026*thread+.00121*knot+.00085*weft+string+.013*knot*depth**3
    worn=1.-scale(edge,.003,.043+.023*depth)
    exposed=scale(.012-edge+.0053*cloud+.003*knot,-.009,.008)
    fibre=np.maximum(exposed*.89,worn*(.55+.31*thread+.164*weft))
    damp=scale(y-.036*cloud-.031*burn,.547,.964)
    specks=scale(fray+.49*weft+.27*knot,1.52,2.54)
    abrasion=(.13+.058*cloud+.059*burn+.034*fray+.035*knot+worn*.249+
               damp*(.251+.16*cloud+.118*burn+.25*specks)+.195*specks*scale(y,.36,.91))
    coverage=scale(edge,-.0016,.0016)
    return np.stack([coverage,fibre,abrasion,patch],-1)
def save(path,data):
    pixels=(np.clip(data,0.,1.)*255.+.5).astype('uint8')
    Image.fromarray(pixels).save(base/path)
if __name__=='__main__':
    rng=np.random.default_rng(46347)
    N=1024
    buf=np.empty((2*N,2*N,4),'f')
    for k in range(4):
        x,y=k%2*N,k//2*N
        buf[y:y+N,x:x+N]=panel(k,rng,N)
    save('T_Selvedge.png',buf)
    save('T_Scour.png',tile(rng,512))
