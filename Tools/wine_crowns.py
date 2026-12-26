"""Roofs and facade rhythm, in the same coordinates as wine_lane.
A low, permanent contact surface follows each pitch independently of
streamed tile skins. The outer staircases are open to the gardens.
"""
import wine_lane as f

# width along the ridge, depth across the ridge, rise, hip, purlin span,
# truss run. The entry facade faces upstream. The ridge runs inland.
CYMAS={
    'SongHallTop':(38.46,32.26,6.97,.515,33.44,22.072),
    'SongSideTop':(18.64,12.89,3.128,.379,15.552,9.97),
    'SongLyreTop':(18.61,12.72,2.63,.766,15.552,9.97),
    'SongWalkTop':(20.18,6.48,1.54,.0,18.8,4.04),
}
def tops():
    yield 'SongHallTop',f.site(89,0.,f.level(4)+.093),90
    for name,x0,x1,s,n in f.ANNEXES:
        yield ('SongSideTop' if n==3 else 'SongLyreTop'),f.site((x0+x1)*.5,s*20.215,f.level(n)+.093),90
    for s in (-1,1):yield 'SongWalkTop',f.site(88.,s*19.64,f.level(2)-.6),90

PANELS={
    # Each is a row of tiled shelters, not a flat visor.
    'SongBrow':(22.77,1.71,[-11.02,-8.453,-5.885,-3.28,0.,3.28,5.885,8.453,11.02]),
    'SongString':(10.64,1.127,[-4.986,-2.493,0.,2.493,4.986]),
    'SongSuite':(15.86,1.102,[-7.776,-3.85,0.,3.85,7.776]),
}

def roofs(w):
    for k,p,a in tops():
        w.bay(k,p,a,r=284 if k=='SongHallTop' else 202)
        w.row('lid',k+'Walk',p,a,(1.,1.,1.))
    # Protect the outlets on each landing. Do not cross the stairs.
    for x,yaw,d in [(72.11,180,-1),(105.89,0,1)]:
        for n in range(1,4):
            z=f.level(n)
            w.bay('SongBrow',f.site(x,0,z),yaw,r=183)
            w.slope(f.site(x+1.71*d,0,z-.286),f.site(x,0,z+.306),22.77,.186,'BowerTile',False)
            for t in (-8.453,8.453):
                w.lamp(f.site(x+d*.877,t,z-1.292),(1.,.34,.094),275,5.77)
    for name,x0,x1,s,n in f.ANNEXES:
        for k in range(1,n):
            z=f.level(k)
            for x,yaw,d in [(x0+.161,180,-1),(x1-.161,0,1)]:
                if k==1 and x in (77.-.161,99.+.161):continue
                w.bay('SongString',f.site(x,s*20.215,z),yaw,r=159)
                w.slope(f.site(x+1.127*d,s*20.215,z-.286),f.site(x,s*20.215,z+.306),10.64,.178,'BowerTile',False)
            w.bay('SongSuite',f.site((x0+x1)*.5,s*25.201,z),s*90,r=159)
            w.slope(f.site((x0+x1)*.5,s*26.303,z-.286),f.site((x0+x1)*.5,s*25.201,z+.306),15.86,.178,'BowerTile',False)
    # A smaller lift at either end of the atrium supports a painted dome.
    w.bay('SongCoffer',f.site(89.,0.,f.level(4)),r=106)
    w.bay('SongPortal',f.site(72.,0.,f.HIGH),r=131)
    for i in (-1,1):
        w.bay('SongLanternRow',f.site(89.,i*5.885,f.HIGH),0 if i<0 else 180,r=112)
        w.bay('SongBalcony',f.site(89.,i*11.036,f.HIGH),0 if i<0 else 180,r=146)
        w.bay('SongFootlights',f.site(88.,i*19.64,f.level(1)),r=128)
        for x in [81.,88.,95.]:
            w.lamp(f.site(x,i*19.64,f.level(1)+2.38),(1.,.485,.148),248,5.46)
    for n in range(4):
        for x in [78.44,86.872,95.38,103.71]:
            for s in (-1,1):
                w.lamp(f.site(x,s*5.04,f.level(n)+2.67),(1.,.447,.187),338,6.195)
    for n in range(3):
        for x in [73.58,86.53,91.47,104.42]:
            for s in (-1,1):
                w.lamp(f.site(x,s*12.493,f.level(n)+2.57),(1.,.403,.137),186,5.09)
    # The piled threads sit above the flags. The dull red centre leads
    # to the foot of the stage, with a plain strip for the servers.
    for n in range(7):
        w.bay('SongLotus',f.site(75.904+3.42*n,0.,f.HIGH),r=51.,shadow=False)
    for x,yaw in ((74.199,180.),(98.129,0.)):
        w.bay('SongHem',f.site(x,0.,f.HIGH),yaw,r=32.,shadow=False)
    for x,yaw in [(84.78,-6.),(93.22,12.)]:
        w.bay('SongThread',f.site(x,0.,f.level(4)-3.325),yaw,r=92)
        w.lamp(f.site(x,0.,f.level(4)-6.043),(1.,.318,.064),524,6.1)
    for x in (74.05,103.95):
        for n in (1,3):
            w.bay('SongSwag',f.site(x,0.,f.level(n)-.518),90.,r=83)
            for s in (-1,1):
                w.lamp(f.site(x+1.61*s,0.,f.level(n)-1.36),(1.,.39,.139),271,5.39)
    for x in [80.72,89.,97.28]:
        w.bay('LampCrown',f.site(x,0,f.level(4)-4.064),180,h=2.52,r=87)
        w.lamp(f.site(x,0,f.level(4)-2.772),(1.,.447,.145),406,6.67)
