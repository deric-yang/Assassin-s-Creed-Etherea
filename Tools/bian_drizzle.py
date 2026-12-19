"""Local trajectory of the oil and wrung-out skein. Parameter t is normalized travel."""
from bian_mesh import *

def author():
    m=Kit('OilStream')
    t=list(arc(0,1,18))
    m.part='Honey thread'
    m.pipe('WovenGold',[(i,0,-.158*i-.842*i*i) for i in t],[.054-.018*q for q in t],7,Y)
    m.pipe('HempPaper',[(i,-.041+.013*i,-.158*i-.842*i*i) for i in t],.0091,5,Y)
    yield m
    m=Kit('IndigoDrop')
    m.part='Drops from the fold'
    m.melon('ColdPaper',(0,0,0),.004,.004,.012,6,3)
    m.melon('ColdPaper',(0,0,.032),.002,.002,.0056,5,3)
    yield m
    m=Kit('VatRing')
    m.part='Wet ring'
    m.ring('ColdPaper',(0,0,0),.044,.0021,14)
    yield m
