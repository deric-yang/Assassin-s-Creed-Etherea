"""Open water-worn stones for the two borrowed views at the academy.

Use a smooth volume difference. A ridge and the wall of each aperture
are a single surface, so a ray can pass through the eye of the stone.
Coordinates here are in metres, before reflection into Blender.
"""
import numpy as np
import bpy
from math import sin,cos
from mathutils.bvhtree import BVHTree
from bian_mesh import V, X, Y, Z
from stone_shelter import Limestone, hemisphere


def field(short,spacing):
    # The two stones have different strata and holes. Oblique cuts
    # travel all the way through the central body, along local Y.
    o=np.array((-2.28,-1.39,-1.44),dtype='f4')
    dim=np.ceil((np.array((2.551,1.5,5.184))-o)/spacing).astype(int)
    x,y,z=np.ogrid[tuple(slice(0,d,1) for d in dim)]
    x,y,z=tuple(a.astype('f4')*spacing+c for a,c in zip((x,y,z),o))
    h=z if not short else z*1.184
    def smin(a,b,r):
        return np.minimum(a,b)-.25/r*np.maximum(0,r-np.abs(a-b))**2
    phase=2.061 if short else -.315
    s=x*.83+h*.24+np.cos(y*2.312-x*.224)*.33
    strata=h+x*.182+.083*np.sin(x*4.14+h*2.91)+.038*np.cos(y*9.53+phase+2*x)
    w=2.793*x-2.541*y+.223*z
    X1=x+.142*np.sin(strata*4.091+phase)+.061*np.cos(s*8.1+y*4.81)+.012*np.cos(5.6*w)
    Z1=h+.104*np.cos(4.171*s+1.24*y)+.05*np.sin(7.21*y+2.71*w)
    Y1=y+.077*np.sin(7.22*x-1.389*h)+.108*np.sin(6.85*strata-3.31*x)
    X1=X1*(-.921 if short else 1.)
    def egg(u,v,t,a,b,c,k=0.):
        return (np.sqrt(((X1-u+k*(Z1-t))/a)**2+((Y1-v)/b)**2+((Z1-t)/c)**2)-1.)*min(a,b,c)
    grade=[
        (-.073,.04,.124,1.312,.713,.63),
        (-.57,.142,1.436,.575,.532,1.48,.23),
        (.349,-.062,1.63,.504,.546,1.91,-.176),
        (-.197,.023,2.026,.839,.499,.424,.37),
        (-.312,-.23,2.634,1.276,.402,.826,-.141),
        (.471,-.161,3.38,.637,.45,.937,-.141)]
    if not short:
        grade.extend([(-1.159,-.046,1.389,.228,.443,.804,.374),
            (-.751,.221,3.397,.507,.368,.623,-.433),
            (.226,.214,3.579,.81,.417,.363,-.361),
            (.777,.147,4.089,.636,.365,.569,.022),
            (1.219,-.087,2.936,.417,.396,.917,.316),
            (1.091,.016,1.516,.418,.336,.524,-.61)])
    else:
        grade.extend([(.064,-.114,1.751,1.391,.44,.461,.212),
            (-1.11,-.137,2.029,.429,.452,1.213,-.327),
            (-.738,.176,1.684,.712,.518,.627,-.187),
            (-.311,.104,3.35,.464,.427,.71,-.272)])
    vol=egg(*grade[0])
    for block in grade[1:]:vol=smin(vol,egg(*block),.245)
    holes=[(-.056,1.20,.286,.443,.131),(-.351,2.676,.395,.367,-.255),(.831,3.885,.21,.22,.29),
           (.683,2.473,.184,.204,.128),(-.779,.558,.138,.152,-.25)]
    if short:holes=[(-.531,1.219,.33,.389,-.292),(.143,2.662,.363,.464,.411),
                    (-1.031,2.577,.172,.249,.122),(.275,.584,.127,.189,.094)]
    for u,t,a,c,k in holes:
        d=(np.sqrt(((X1-u+k*(Z1-t)+.119*y)/a)**2+((Z1-t-.12*y)/c)**2)-1.)*min(a,c)
        vol=-smin(-vol,d,.182)
    vol+=.012*np.sin(14.83*strata+.85*np.cos(4.7*w))+.008*np.cos(8.17*s-11.68*y)*np.sin(9.12*Z1)
    assert all(np.min(np.take(vol,[0,-1],axis=i))>0 for i in range(3))
    return vol,spacing,o


def skin(vol,spacing,origin):
    # Average twelve possible edge crossings around the boundary of
    # a cell. Every grid edge that changes sign emits one oriented quad.
    # Four sign changes around one sampling square would emit a
    # non-manifold edge. Resolve at the corner nearest the surface
    # (less than a sampling interval); verify the result after meshing.
    for _ in range(18):
        edits=0
        for j in range(3):
            k=(j+1)%3
            a,b=vol,np.roll(vol,-1,j)
            c,d=np.roll(b,-1,k),np.roll(vol,-1,k)
            p=np.stack(np.nonzero(((a>0.)==(c>0.)) & ((b>0.)==(d>0.)) & ((a>0.)!=(b>0.))),1)
            if not len(p):continue
            corners=[p+i*np.eye(3,dtype='i4')[j]+l*np.eye(3,dtype='i4')[k] for i,l in ((0,0),(1,0),(1,1),(0,1))]
            grid=np.stack(corners)
            vals=np.abs(vol[tuple(np.moveaxis(grid,-1,0))])
            choice=grid[vals.argmin(0),np.arange(len(p))]
            ind=tuple(choice.T)
            vol[ind]=-np.sign(vol[ind])*spacing*.867
            edits+=len(p)
        if not edits:break
    assert not edits,'ambiguous stone corner'
    outside=vol>0.
    delta=np.zeros(vol.shape+(4,),dtype='f4')
    joints=[]
    unit=np.eye(3,dtype='i4')
    for axis in range(3):
        a,b,c=unit[axis],unit[(axis+1)%3],unit[(axis+2)%3]
        p=np.stack(np.nonzero(outside!=np.roll(outside,-1,axis)),1)
        q=p+a
        low,high=vol[tuple(p.T)],vol[tuple(q.T)]
        position=(p+(low/(low-high))[:,None]*a)*spacing+origin
        cells=[p,p-b,p-b-c,p-c]
        for cell in cells:
            idx=tuple(cell.T)
            delta[idx]+=np.pad(position,((0,0),(0,1)),constant_values=1.)
        joints.append((cells,low>0.))
    valid=delta[:,:,:,3]>0
    index=np.full(vol.shape,-1,dtype='i4')
    index[valid]=np.arange(valid.sum(),dtype='i4')
    nodes=delta[valid]
    pts=nodes[:,:3]/nodes[:,3,None]
    faces=[]
    for cells,reverse in joints:
        quad=np.stack([index[tuple(v.T)] for v in cells],axis=1)
        quad[reverse]=quad[reverse,::-1]
        faces.append(quad)
    # A shallow piece of broken edging belongs to the bed rather than
    # the air. Export only the main joined rock with all of its openings.
    quads=np.vstack(faces)
    assert quads.min()>=0
    ids=np.arange(len(pts),dtype='i4')
    a=quads.ravel();b=np.roll(quads,-1,1).ravel()
    while True:
        prior=ids.copy()
        np.minimum.at(ids,a,ids[b])
        np.minimum.at(ids,b,ids[a])
        ids=ids[ids]
        if np.array_equal(prior,ids):break
    main=np.bincount(ids).argmax()
    keep=ids==main
    index=np.cumsum(keep)-1
    quads=index[quads[keep[quads[:,0]]]]
    assert keep.mean()>.97
    tris=np.vstack((quads[:,(0,1,2)],quads[:,(0,2,3)]))
    borders=np.sort(np.column_stack((quads.ravel(),np.roll(quads,-1,1).ravel())),axis=1)
    _,count=np.unique(borders[:,0]*int(keep.sum())+borders[:,1],return_counts=True)
    assert count.min()==count.max()==2
    return pts[keep],tris


def limestone(m,which,p):
    mesh=bpy.data.meshes.new('Washed stone')
    verts,links=skin(*field(which,.053))
    mesh.from_pydata(verts.tolist(),[],links.tolist())
    mesh.update()
    bvh=BVHTree.FromPolygons(verts.tolist(),links.tolist(),all_triangles=True)
    weather=[]
    samples=tuple(hemisphere())
    for v in mesh.vertices:
        x,y,z=v.co
        a=v.normal
        q=v.co+a*.005
        visible=.0
        up=a.to_track_quat('Z','Y')
        for sample in samples:
            dist=bvh.ray_cast(q,up@sample,1.345)[3]
            visible+=1. if dist is None else .058+.921*pow(min(1.,dist/1.345),.675)
        weather.append((.094+visible/len(samples)*.764,.374+.146*sin(z*3.428-x*1.48)+.066*cos(y*2.)+.162*a.z))
    bpy.data.meshes.remove(mesh)
    u,v=(-Y,X) if which else (X,Y)
    # Orient the holes toward the corresponding open doors.
    m.part='Hollow for the qin' if which else 'The climbing vine'
    off=len(m.v)
    m.ids([V(p)+x*u+y*v+z*Z for x,y,z in verts.tolist()])
    for face in links.tolist():
        m.face('BeddedStone',[off+i for i in face],[weather[i] for i in face],True)
    print('STONE',m.part,len(verts),'verts',len(links),'faces',
          verts.min(0).round(3),verts.max(0).round(3),flush=True)

def author():
    from chambers import GARDENS
    m=Limestone('RidgeFootGardens')
    for i,(x,y,z,w,d,h) in enumerate(GARDENS):
        limestone(m,i,(x,y,z+h-.061))
    yield m
