"""Bays facing the lantern mountain. A boundary is the rear supporting
terrace. The building origin lies in front of it. Roof and contact volumes
share pitch, span and pivot with the construction sections.
"""
from blaze_plan import LANES,TOP
from dataclasses import dataclass

HALF=2.424
BAY=5.11
FLOOR=4.164
LAMP=2.81
WHEEL=179.487,30.894,TOP
GALLERY=179.736,-26.113,TOP
GARDEN=180.31,-5.982,TOP
LANDING=(173.824,31.65,TOP)

CAPS={
    # width, depth, rise, hip, column span and run
    'BlazeTile':(7.284,7.762,2.163,.287,5.11,4.845),
    'BlazeCrest':(7.888,7.826,3.04,.981,5.11,4.845),
    'BlazeGuild':(12.594,7.762,2.331,.553,10.22,4.845),
    'BlazeCollege':(12.928,7.877,2.616,.202,10.22,4.845),
    'BlazeMoon':(9.331,7.878,2.997,.941,6.373,5.224),
    'BlazeVane':(15.047,6.687,2.441,.492,12.31,3.963),
    'BlazeShade':(9.786,7.03,1.804,.398,7.186,4.548)
}

@dataclass(frozen=True)
class House:
    layer:int
    y:float
    levels:int
    cap:str
    shops:tuple
    face:int
    @property
    def x(self):
        return LANES[self.layer].x-4.461 if self.layer<3 else 179.836
    @property
    def z(self):return LANES[self.layer].base if self.layer<3 else TOP
    def centre(self):
        return (self.x,self.y,self.z)
    def units(self):
        for j,k in enumerate(self.shops):
            yield k,self.y+(j-(len(self.shops)-1)*.5)*BAY
    def roof(self):
        return ('Blaze'+self.cap,(self.x,self.y,self.z+self.levels*FLOOR))
    def check(self):
        k,_=self.roof()
        w,depth,h,hip,span,run=CAPS[k]
        assert len(self.shops)*BAY==span
        if self.layer>=3:return
        for y,width in LANES[self.layer].streets:
            # Leave overhang space at the sides of an actual climbing stair.
            assert abs(self.y-y)>w*.5+width*.5+.078,(self,y,w,width)

HOUSES=[
    House(0,-37.071,2,'College',('Gourds','Eggshell'),0),
    House(0,24.817,2,'Guild',('Wares','Grass'),1),
    House(0,44.349,1,'Tile',('Moon',),2),
    House(1,-48.671,2,'Guild',('Horse','Grass'),2),
    House(1,-30.267,1,'College',('Wares','Pear'),1),
    House(1,-10.804,3,'Guild',('Lantern','Brocade'),2),
    House(1,11.64,2,'College',('Peaches','Wares'),0),
    House(1,49.536,3,'Crest',('Lantern',),2),
    House(2,-41.45,2,'Tile',('Eggshell',),1),
    House(2,-21.13,2,'Guild',('Moon','Grass'),0),
    House(2,-.35,1,'College',('Brocade','Horse'),2),
    House(2,20.199,3,'Guild',('Wares','Lantern'),1),
    House(2,40.961,2,'Crest',('Gourds',),1),
    House(3,10.83,3,'College',('Lantern','Peaches'),2)
]
for h in HOUSES:h.check()

def caps():
    for h in HOUSES:yield h.roof()
    for title,(x,y,z),height in [
            ('Moon',GALLERY,21.144),('Vane',WHEEL,15.654),('Shade',GARDEN,5.184)]:
        yield 'Blaze'+title,(x,y,z+height)
