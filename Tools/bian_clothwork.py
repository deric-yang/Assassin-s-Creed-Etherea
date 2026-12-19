"""Hand tools for actual keyed hand locations. Local +X along the length."""
from bian_mesh import *
from bian_indigo import spar
from bian_rigging import lash
from bian_colour import folded
def paddle(key,length):
    m=Kit(key)
    m.part='Fire polished bamboo'
    m.rod('Bamboo',-X*.074,X*(length-.173),.0159,12,.014)
    for x,n in ((-.072,5),(.084,3),(.295,4),(.722,3)):
        lash(m,x*X,X,.0164,n,.002,0,'Charred')
    for x in (.345,.537,.821):
        m.rod('Elm',X*(x-.003),X*(x+.004),.0166,12)
    m.part='Paddle darkened with use'
    shapes=[]
    for u,r,w in [(.25,.023,.014),(.174,.047,.019),(.08,.071,.018),(.011,.065,.016),(.0,.056,.012)]:
        shapes.append([X*(length-u)+Y*(r*cos(tau*j/12))+Z*(w*sin(tau*j/12)) for j in range(12)])
    m.profile('Charred',shapes)
    lash(m,X*(length-.238),X,.024,4,.003,0,'Straw')
    return m
def winder():
    m=Kit('Winder')
    m.part='Skein'
    m.rod('Elm',-X*.224,X*.224,.014,14)
    for s in (-1.,1.):
        for pos in (.125,.011):
            m.rod('Bamboo',X*(s*pos-.008),X*(s*pos+.008),.084,16)
        m.rod('Brass',X*(s*.223-.009),X*(s*.223+.009),.018,14)
        for j in range(12):
            t=tau*j/12
            d=Y*cos(t)+Z*sin(t)
            m.rod('Elm',d*.011+X*.136*s,d*.078+X*.136*s,.004,7)
        centre=.069*s*X
        k='Woad' if s>0 else 'Madder'
        m.rod(k,centre-X*.054,centre+X*.054,.062,18)
        for j in range(-11,12):
            m.ring('Hemp' if j in (-9,10,3) else k,centre+X*.0046*j,.062+.003*sin(j*.819),.0025,16,X)
        for j in range(3):
            d=Y*cos(tau*j/3)+Z*sin(tau*j/3)
            m.rod('Straw',centre-X*.045+d*.067,centre+X*.043+d*.067-X*.007,.0026,5)
    return m
def press():
    m=Kit('WoodPress')
    m.part='Waxed base'
    spar(m,'Elm',-X*.238-Z*.069,X*.238-Z*.069,.121,.046,.014)
    spar(m,'Charred',-X*.227-Z*.093,X*.227-Z*.093,.113,.009,.003)
    m.rod('Oak',-X*.222,X*.222,.018,12)
    for x in (-.211,0.,.211):
        m.rod('Elm',X*x-Z*.062,X*x+Z*.009,.016,8)
        m.ring('Brass',X*x,.021,.004,12,X)
    return m
def author():
    yield from (paddle('Ferment',1.287),paddle('Plunger',1.407),winder(),press())
