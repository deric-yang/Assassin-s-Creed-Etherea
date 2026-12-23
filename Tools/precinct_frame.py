"""Framing carried at the local height of a pitched or hipped upper storey.
All positions are in metres, in the kit's frame before the Y reflection.
The playable eaves, brackets, plan and tile skin do not move.
"""
from bian_mesh import arc
from bian_roofs import brackets

FRAME = 'Purlins and struts'


def support(m, e, width, depth, rise, hip, span, run, temple):
    """A set of stepped ties and short vertical posts beneath each purlin.
    Outer bays die into the hip, only the central bays carry the ridge pole.
    """
    a, b = depth*.5, width*.5
    reach = min(a, b*.87)
    oak = 'Vermilion' if temple else 'Timber'
    paint = 'Cinnabar' if temple else 'Oak'
    pad = 'Jade' if temple else 'Timber'
    m.part = FRAME
    # The high outer corner of each piece controls clearance. The upsweep
    # and the tile thickness are deliberately not counted as headroom.
    rows = []
    for x in arc(run*.5, 0., max(3, round(run/2.31))):
        u = 1.-(x+.091)/a
        length = min(span*.5+.106, b-reach*min(hip, 1.-x/a)-.117)
        z = e + rise*(.47*u+.53*u*u) - .214
        for s in ((-1,1) if x>.001 else (1,)):
            m.beam(oak, (x*s, -length, z), (x*s, length, z), .166, .21)
        rows.append((x,length,z))

    for yy in arc(-span*.5, span*.5, max(3, round(span/3.53))):
        m.part='Bracket sets'
        m.box(oak, (0., yy, e-.224), (run+.73, .264, .394))
        m.box('Jade' if temple else 'Oak', (0., yy, e-.413), (run+.18, .273, .065))
        for s in (-1,1):
            brackets(m,s*run*.5,yy,e-.931,s,1.03 if temple else .82,temple)
        m.part=FRAME
        # Return the outer trusses just inside the perimeter beam.
        y = max(-span*.5+.186, min(span*.5-.186, yy))
        prev=None
        for j, (x, length, z) in enumerate(rows):
            if length < abs(y)-.006:
                break
            crown = z-.09
            if prev:
                at, base = prev
                # Pairs of vertical supports and a stepped horizontal tie.
                # The lowest tie already spans both rows of perimeter posts.
                low=max(base-.29, e-.04)
                if x>.001 and crown>e+.363:
                    m.box(oak,(0., y, crown-.147),(2*x+.316,.233,.208))
                    m.box(pad,(0., y, crown-.256),(2*x+.354,.247,.046))
                for s in ((-1,1) if x>.001 else (1,)):
                    bottom = low-.026
                    head = crown-(.22 if x>.001 and crown>e+.363 else .0)
                    if head>bottom+.025:
                        m.box(oak,(s*x,y,.5*(head+bottom)),(.207,.215,head-bottom+.028))
                        if head>bottom+.165:
                            m.box(pad,(s*x,y,head-.048),(.341,.26,.105))
                # Short rake braces between two adjacent levels cannot
                # project through the shallower outer end of the tiles.
                for s in (-1,1):
                    m.beam(paint,(s*at,y,low-.03),(s*x,y,crown-.148),.144,.181)
            prev=x,crown
    m.part='Door casings'
