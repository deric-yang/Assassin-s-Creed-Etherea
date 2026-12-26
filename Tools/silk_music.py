"""Chamber musicians share an eight-measure phrase.
Right-handed pipa. Fingers travel along the Tripo instrument itself.
The flute sits under the lower lip except on a pair of breath marks.
"""
from silk_score import *
def phrases(m):
    a,u,t=m.a,m.u,m.t
    release=pair(t,6.754,7.181,7.50,7.923)+pair(t,14.439,14.956,15.191,15.939)
    beat=8*a
    hum=sin(beat-.348)*.349+sin(beat*.5-.741)*.368+.353*sin(beat*.25)
    return a,t,release,beat,hum

def lute(m):
    a,t,breath,b,h=phrases(m)
    look=pair(t,2.03,2.915,3.9,4.933)+pair(t,9.18,10.98,13.05,14.423)
    fast=pair(t,4.315,4.779,5.65,6.801)+pair(t,11.842,12.458,13.39,14.321)
    m.seat(.011*sin(2*a))
    m.torso(.107+.087*sin(a*2.),.122+.037*h+.017*breath,-.046+.037*cos(2*a),
            .186-.421*look+.117*sin(3.*a),.481-.339*look+.067*h-.11*breath,-.043-.147*look+.03*cos(3*a),across=.078)
    root=pt(-.095+.006*cos(a*4),.657+.003*h,.183+.007*sin(a*4))
    scale=.856
    q=arc3(-.065+.066*cos(2*a),.186+.027*h-.019*breath,-.256-.063*h-.025*look)
    m.prop('BowerHarp',root,q,scale)
    def point(x,y,z):
        return root+mm(q,pt(x,y,z)*scale)
    # Traverse frets, leaving the thumb around the back of the neck.
    frets=[.521,.61,.607,.629,.512,.598,.518,.54,.527,
           .587,.552,.618,.651,.551,.612,.584,.51,
           .555,.619,.67,.614,.571,.54,.599,.629,.66,.63,
           .587,.526,.538,.561,.602,.521]
    from scipy.interpolate import CubicSpline
    c=CubicSpline(np.linspace(0,16,len(frets)),frets,bc_type='periodic')(t)+.004*cos(b*8)
    touch=point(.024+.249*(c-.535),c,.046-.314*(c-.534)+.006*cos(b*4))
    m.grip('l',touch,mm(q,pt(-.822+.094*sin(2*b),.332+cos(2.*b)*.113,-.282+m.zero)),
           q@[-.154,-.07,-.951],where=(.098,.145),pole=[.453,-.951,.19])
    # Alternating down strokes with two rolls and a damped pause.
    strum=(.066*cos(b*4)+.017*sin(b*6.)+.019*sin(b*2))*(1.-fast*.721)*(1.-breath*.911)
    strum+=.024*sin(b*12)*fast
    pluck=.015+.013*sin(b*4)+.013*cos(b*2)+.027*breath
    rise=.225+.029*cos(b*2)+.03*sin(b*.75)+.09*breath
    mark=point(-.044+strum-.016*breath,rise,.148+pluck-(rise-.225)*.341)
    m.grip('r',mark,mm(q,pt(.929+m.zero,-.255-.196*cos(2*b),-.311-.109*sin(2*b))),
           q@[.138,-.362,-.95],where=(.115,.147),pole=[-.873,-.331,.061])
    m.solve_feet()
def pipe(m):
    a,t,breath,b,h=phrases(m)
    glance=pair(t,5.294,6.401,7.215,8.281)+pair(t,13.611,14.742,15.201,15.899)
    m.seat()
    air=.606+.038*sin(a*2.)-.131*glance
    nod=.107+.031*h-.095*breath+.033*cos(b)
    roll=.104+.053*sin(3*a)
    m.torso(.207-.113*glance,.113+.027*h+.014*breath,-.049+.029*cos(3*a),
            air,nod,roll,across=.114)
    # Measured centre of the opening on this portrait, in cranial axes.
    mouth=m.P['Head']+mm(m.Q['Head'],pt(-.0268+m.zero,.067-.108*breath,.132+.038*breath))
    q=arc3(air-.013-.127*breath,.134+.211*breath,.173+.041*cos(a*2)+.112*breath)
    m.prop('SilkFlute',mouth,q)
    lower=.005*(.5+.5*cos(5*b))*(1.+.61*cos(2*b))
    left=mouth+mm(q,pt(-.245-.009*sin(b*2),.011+lower,.007+.009*cos(b*2)))
    m.grip('l',left,mm(q,pt(-.302-.149*sin(4*b),-.397-.14*cos(2*b),-.78+m.zero)),
        q@[.269,-.773,.298],where=(.106,.152),pole=[.344,-.617,.492])
    right=mouth+mm(q,pt(-.372-.006*cos(b*2),.012+.005*sin(b*3),.005+.008*cos(b*3)))
    m.grip('r',right,mm(q,pt(.096+.147*cos(3*b),.191+.16*cos(2*b),.862+m.zero)),
        q@[.031,-.805,-.633],where=(.102,.147),pole=[-.115,-.914,-.072])
    m.solve_feet()
def score(clip):
    m=Score(clip)
    if clip=='SilkPipe':pipe(m)
    elif clip=='SilkLute':lute(m)
    else:raise ValueError(clip)
    return m
