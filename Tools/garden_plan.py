"""Draw the uphill procession from a single measured section.
x inland, t towards the old town, relative to the banquet hall axis.
"""
import wine_lane as f

# width along Y, span along X, height of the ridge, hip, lateral and
# transverse spans. Both the ridge and invisible contact use these.
EAVES={
    'FeteShopTop':(12.7,6.177,1.706,.541,9.846,3.116),
    'FeteStageTop':(10.724,6.04,1.551,.407,8.123,3.115),
    'FeteTowerTop':(7.621,6.978,2.827,.939,5.419,4.824),
    'FeteTowerSkirtTop':(8.437,7.55,1.647,.951,6.184,5.135),
    'FeteGateTop':(11.01,4.887,1.786,.432,8.423,2.487),
    'FeteLintelTop':(5.176,4.35,1.113,.475,3.32,2.506),
    'FeteMoonTop':(7.707,5.839,1.871,.774,5.328,3.673),
}
# A pair of stall fronts, two opposing street stages, two lantern
# towers and the inner gate. Keep the centre and both side stairs.
SHOPS=[('Tea',29.39,-13.217,0.),('Fruit',29.39,13.217,0.)]
OPEN=[('Dawn',41.324,-14.59,f.PLINTH),('Sunset',41.324,13.184,f.PLINTH)]
TOWERS=[(53.342,s*14.641,2*f.PLINTH) for s in (-1.,1.)]
ENTRY=61.356
GARDEN=120.433
HALL=f.HIGH
REAR=112.306
def lids():
    for _,x,t,z in SHOPS:yield 'FeteShopTop',x,t,z+4.507
    for _,x,t,z in OPEN:yield 'FeteStageTop',x,t,z+4.311
    for x,t,z in TOWERS:
        yield 'FeteTowerSkirtTop',x,t,z+4.331
        yield 'FeteTowerTop',x,t,z+9.938
    yield 'FeteGateTop',ENTRY,0.,HALL+6.372
    for s in [-1,1]:yield 'FeteLintelTop',ENTRY,s*6.09,HALL+4.35
    yield 'FeteMoonTop',GARDEN,0.,HALL+4.408
