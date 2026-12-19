"""Planks with worn arrises and flush fastenings. The A-B line is the walk plane."""
from bian_mesh import *
def board(m,key,a,b,w,h=.092,up=Z,pins=True,loose=False):
    a,b=V(a),V(b);d,side,n=frame(a,b,up)
    u=m.rng.uniform;L=(b-a).length
    if L<.14:return
    # Every piece has its own plane and slivers missing from one or two edges.
    skew=u(-.023,.024);crown=u(.0006,.005);tilt=u(-.008,.006)
    bow=u(-.006,.007) if not loose else u(-.016,.018)
    profiles=[]
    for f in (0,.061,.289,.63,.933,1):
        p=a+f*(b-a)+n*(bow*sin(pi*f)+tilt*(f-.5))
        l=w*.5-u(.0002,.0043);r=w*.5-u(.002,.004)
        left=u(.003,.022) if m.rng.random()<.21 else .006
        right=u(.003,.014)
        def pt(x,z):return p+(side+d*skew)*x+n*z
        profiles.append([pt(-l,-h),pt(r,-h),pt(r,-right-.003),pt(r-right,0),pt(.003,crown),pt(-l+left,-.001),pt(-l,-left)])
    m.profile(key,profiles)
    if pins:
        for e,f in enumerate([.076/L,1-.076/L]):
            if e and m.rng.random()<.111:continue
            for offset in [-.263,.263] if w>.206 else [0]:
                p=mid(a,b,f)+side*(w*offset+u(-.011,.011))+n*(bow*sin(pi*f)+tilt*(f-.5))
                material='Iron' if m.rng.random()>.36 else 'Charred'
                m.rod(material,p-n*.009,p+n*.005,u(.009,.014),6)
    if L>1.11 and m.rng.random()<.51:
        rev=m.rng.random()<.54
        start=u(.04,.11);end=u(.127,.414);t=u(-.29,.29)*w
        path=[]
        for j,f in enumerate(arc(start,end,5)):
            v=1-f/L if rev else f/L
            c=mid(a,b,v)+n*(bow*sin(pi*v)+tilt*(v-.5)+crown*.9+.0018)+side*(t+u(-.004,.004))
            q=side*(.0041-j*.000739)
            path.append([c-q,c+q])
        m.patch('Charred',path,False,not rev)
