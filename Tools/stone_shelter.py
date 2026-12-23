"""Shared cuts for broken limestone and a short-range visibility bake.
Coordinates in the Kit are Blender metres, including its reflected Y.
The world-space material uses UV0 only for shelter and bed variation.
"""
from math import sin,cos,sqrt,tanh
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bian_mesh import Kit
import bpy

def joint(x,y,z):
    # Weathering follows the same tilted plane through adjacent blocks.
    h=z+.167*x+.117*y+.25*sin(x*.72-y*.56)
    strike=cos(4.83*h+.52*sin(y*.92-x*1.12)+.38*cos(h*7.19))
    groove=pow(max(0.,strike),5)*.084
    a=.051*cos(.881*x-2.81*y+.51*z)*sin(y*.973+h*1.671)-groove
    b=.048*sin(1.552*x-.671*y+1.463*h)*cos(.727*y+3.151*h)-groove
    c=.078*cos(.829*x+.771*y)*sin(y*.473+h*2.191)+.019*sin(x*6.7-y*4.33+.64*z)
    # Thin inclined fissures intersect the mass. Vary the bedding offset
    # between them. A curved natural split should not draw one ruler-straight
    # highlight from the stone wall down into the ravine.
    s=.76*x+.837*y-.178*z+.122*sin(3.182*h+1.493*x)
    t=.92*x-.57*y+.21*z+.102*sin(2.16*s+.688*y)
    fork=max(0.,cos(s*3.03+.451*sin(t*.72)))**5
    step=tanh(2.876*sin(4.151*h+cos(t*1.87)))*.071
    split=.054*sin(3.471*s+.73*y)+.042*cos(5.22*t-2.282*h)
    a+=step-.134*fork+split*.86
    b+=step-.082*fork-split*.73+.063*sin(t*5.129-h)
    c+=.111*tanh(1.96*sin(2.336*t+1.019*h+s))+.041*cos(4.517*s)-.081*fork
    return V((.159*tanh(a*6.92),.159*tanh(b*6.92),c))

def length(pts,a,b):
    return (pts[a]-pts[b]).length_squared

def split(pts,faces,limit,detail=None):
    # A shared edge is always cut on both of its incident triangles.
    cuts={}
    def seam(a,b):
        if detail is None:
            if length(pts,a,b)<=limit**2:return -1
        else:
            weight=max(detail[a],detail[b])
            if weight<=0. or length(pts,a,b)*weight*weight<=limit*limit:return -1
        key=(a,b) if a<b else (b,a)
        if key not in cuts:
            cuts[key]=len(pts)
            pts.append((pts[a]+pts[b])*.5)
            if detail is not None:detail.append(.5*(detail[a]+detail[b]))
        return cuts[key]
    out=[]
    for a,b,c in faces:
        i,j,k=seam(a,b),seam(b,c),seam(c,a)
        n=int(i>=0)+int(j>=0)+int(k>=0)
        if n==0:out.append((a,b,c))
        elif n==3:out.extend(((a,i,k),(b,j,i),(c,k,j),(i,j,k)))
        else:
            while i<0 or (n==2 and j<0):
                a,b,c=b,c,a
                i,j,k=j,k,i
            if n==1:out.extend(((a,i,c),(b,c,i)))
            else:
                out.append((i,b,j))
                if length(pts,i,c)<length(pts,j,a):out.extend(((i,j,c),(a,i,c)))
                else:out.extend(((j,a,i),(a,j,c)))
    return out

def hemisphere():
    yield V((0.,0.,1.))
    for i in range(17):
        z=.02+.968*(i+.5)/17.
        r=sqrt(1.-z*z)
        t=2.39996323*i
        yield V((r*cos(t),r*sin(t),z))


def arris(pts,faces,clear,passes):
    """Weather corners at ravine scale, not only at the final 49 cm sampling.
    Keep narrow leaves of rock and the headroom mask. Move a vertex only
    along its own normal direction; averaging all three axes used to pull
    short triangles into the bottom of tall ones at tributary seams.
    """
    mesh=bpy.data.meshes.new("Edge fans")
    mesh.from_pydata(pts,[],faces)
    mesh.update()
    neighbors=[[] for p in pts]
    for e in mesh.edges:
        i,j=e.vertices
        neighbors[i].append(j)
        neighbors[j].append(i)
    normals=[v.normal.copy() for v in mesh.vertices]
    bpy.data.meshes.remove(mesh)
    for strength,radius in passes:
        updated=[]
        for p,n,js in zip(pts,normals,neighbors):
            weight=offset=.0
            if n.length_squared>.01:
                for j in js:
                    v=pts[j]-p
                    d=1./(.049+v.length)
                    weight+=d
                    offset+=v.dot(n)*d
            if weight and abs(offset)>.0001:
                q=p+n*(radius*tanh(strength*offset/(weight*radius)))
                if clear(V((q.x,-q.y,q.z))):p=q
            updated.append(p)
        pts[:]=updated

def relief(m,is_clear):
    mesh=bpy.data.meshes.new('Initial bed')
    mesh.from_pydata(m.v,[],m.f)
    mesh.calc_loop_triangles()
    pts=[V(v) for v in m.v]
    faces=[tuple(p.vertices) for p in mesh.loop_triangles]
    bpy.data.meshes.remove(mesh)
    for r in (6.075,3.071,1.58,.862,.494):
        faces=split(pts,faces,r)
        if r==1.58:arris(pts,faces,is_clear,[(.541,.122),(.383,.098)])
        if r==.862:arris(pts,faces,is_clear,[(.319,.069)])
    # Sink some of the weaker strata. There must still be a continuous
    # walkway through the rockwork on each side of the enclosed bridges.
    for p in pts:
        q=p+joint(*p)
        if is_clear(V((q.x,-q.y,q.z))):p.xyz=q
    arris(pts,faces,is_clear,[(.253,.043)])
    mesh=bpy.data.meshes.new('Splinter')
    mesh.from_pydata(pts,[],faces)
    mesh.update()
    normals=[v.normal.copy() for v in mesh.vertices]
    bpy.data.meshes.remove(mesh)
    bvh=BVHTree.FromPolygons(pts,faces,all_triangles=True)
    samples=tuple(hemisphere())
    values=[]
    for p,n in zip(pts,normals):
        x,y,z=p
        base=p+n*.007
        visible=.0
        turn=n.to_track_quat('Z','Y')
        for d in samples:
            direction=turn@d
            dist=bvh.ray_cast(base,direction,1.98)[3]
            visible+=1. if dist is None else .073+.909*pow(min(1.,dist/1.98),.741)
        shade=visible/len(samples)
        bed=.528+.212*cos(2.115*z-.87*x+.85*y)+.194*sin(.917*x+.546*y-z*.61)+.055*n.z
        values.append((shade,bed))
    m.v=[tuple(p) for p in pts]
    m.f=faces
    m.uv=[values[i] for f in faces for i in f]
    m.group.clear()
    m.index=[0]*len(m.f)
    m.smooth=[True]*len(m.f)
    print(m.name,'relief',len(pts),len(faces),'occlusion',round(sum(u for u,v in values)/len(pts),4),flush=True)

class Limestone(Kit):
    def build(self):
        obj=super().build()
        mesh=obj.data
        # Retain a soft break on sawn faces without flat-shading the
        # whole rock. The additional normals are exported to the glTF.
        corners=[]
        normals=[v.normal.copy() for v in mesh.vertices]
        for polygon in mesh.polygons:
            a=polygon.normal
            for i in polygon.vertices:
                b=normals[i]
                c=b.lerp(a,.004+.19*min(1.,max(0.,.828-a.dot(b))))
                corners.append(c.normalized())
        mesh.normals_split_custom_set(corners)
        mesh.update()
        return obj
