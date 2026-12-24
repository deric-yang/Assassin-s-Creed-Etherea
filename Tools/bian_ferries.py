"""Working houses of the two forked streams. Local east is the door."""
from bian_apron import *
from bian_fixtures import mat
from bian_littoral import railing,door
from bian_shops import brackets
from bian_roofs import roof
from bian_precincts import hanging
from bian_studio import curtains
from forks import SHOREHOUSE
from math import ceil

def fish(m,p,k=1.):
    x,y,z=p
    m.rod('Straw',p,(x,y,z-.116),.008,5)
    p=V((x,y,z-.117))
    m.rod('Grey',p,p-.115*Z*k,.031*k,7,.009*k)
    m.lathe('BeddedStone',p-Z*.482*k,[(a*k,b*k) for a,b in ((0,.009),(.074,.062),(.212,.08),(.321,.04),(.394,.011))],10,.53)
    m.melon('Ink',p+V((.057,0.,-.392))*k,.014,.012,.015,6,4)
    for s in (-1,1):
        m.rod('Grey',p-Z*.104*k,p+V((.012,.077*s,-.027))*k,.013*k,5,.019*k)
        m.rod('Grey',p-Z*.315*k,p+V((.024,.069*s,-.24))*k,.029*k,6,.003*k)

def home(m,k,n):
    honey=('OldLacquer','Timber','Oak','Charred','Vermilion','Oak','Timber')[k]
    cloth=('Jade','Woad','Ochre','Madder','Jade','DrySilk','Laurel')[k]
    title=('鲜鱼行','渡口脚店','补网','候潮客舍','绣楼','芦编','沽酒')[k]
    m.part='House'
    m.box('Brick',(0,0,.002),(6.7,7.26,.312))
    for j in range(14):m.box('Stone',(0,-3.625+(j+.5)*7.25/14,.179),(6.72,7.25/14-.003,.061))
    m.box('Timber',(3.31,0,.091),(.132,7.24,.126))
    for i in range(n):
        z=(.21,3.69)[i]
        if i:
            m.box('Timber',(.48,0.,3.523),(7.709,7.22,.171))
            for j in range(23):
                m.box('Deck' if j%4 else 'Elm',(.48,-3.611+(j+.5)*7.222/23,3.649),(7.709,7.222/23-.003,.082))
            for j in range(9):m.box(honey,(.481,(j-4)*.868,3.391),(7.876,.166,.173))
            for d in (-1,1):
                railing(m,(4.19,d*1.29,z),(4.19,d*3.46,z),X,.82,honey)
                railing(m,(3.18,d*3.46,z),(4.19,d*3.46,z),Y,.82,honey)
        m.part='House'
        m.box('Lime',(-3.14,0,z+1.663),(.183,7.05,3.333))
        for j in (-1,0,1):
            door(m,-3.229,j*2.218,z+.637,1.873,1.874,honey,k+j,j!=0,-1)
            door(m,-3.041,j*2.218,z+.637,1.873,1.874,honey,k+j,False)
        for d in (-1,1):
            m.box('Lime',(0,d*3.49,z+1.665),(6.468,.151,3.33))
            m.box('Brick',(0,d*3.49,z+.196),(6.469,.184,.392))
            for x in (-3.12,-1.59,.025,1.72,3.12):
                m.post(honey,x,d*3.49,z-.18,3.624,.126,9)
            for h in (.437,2.771,3.206):
                m.box(honey,(0,d*3.49,z+h),(6.39,.203,.14))
            for j in range(4):
                c=V((-2.34+1.574*j,d*3.593,z+1.678))
                m.box(honey,c,(1.192,.061,1.652))
                m.box('Paper' if (j+k+i)%3==0 else 'Haze',c+d*Y*.035,(1.106,.041,1.536))
                for angle in (.0,.48,-.48):
                    m.box(honey,c+d*Y*.079+X*angle,(.057,.056,1.547))
                for hh in (-.536,-.403,.0,.402,.54):
                    m.box(honey,c+d*Y*.076+Z*hh,(1.11,.052,.041))
            for x,y,r in ((3.14,1.29,.101),(2.56,3.43,.095),(-3.1,1.16,.092)):
                m.post(honey,x,d*y,z,3.323,r,10)
                m.post('Stone',x,d*y,z,.212,r*1.47)
                m.ring('Brass',(x,d*y,z+.248),r*1.067,.015,10)
                if x>0:brackets(m,x,d*y,z+3.165,1,.736)
            for side in (-1,1):
                door(m,(2.44 if i else 2.6)+.085*side,d*(2.28 if i else 2.37),z+.028,2.33 if i else 2.19,2.53,honey,k+d,side==1,side)
            lantern(m,(3.44,d*2.594,z+3.03),.68,.743,'Lamp' if ((k+i)%3!=1) else 'Paper')
        m.box(honey,((2.44 if i else 2.6),0.,z+2.949),(.248,6.958,.761))
        m.box('Timber',(3.13,0.,z+3.141),(.217,7.184,.241))
        if not i:board(m,(3.283,0.,3.204),title,2.472,.591,honey)
        elif k in (1,3,4):curtains(m,(2.549,0.,z+2.855),-Y,2.15,2.685,cloth,.184)
        m.box('Oak',(0,0,z+3.29),(6.702,7.15,.126))
        m.part='Room'
        v=V((-2.421,-.098,z))
        table(m,v,.693,3.051,.894)
        lamp(m,v+V((.051,1.22,.894)),.784)
        for d in (-1,1):
            scroll(m,(-2.956,1.349*d,z+1.916),-Y,.484,1.939,'江流千古月' if d<0 else '窗纳两岸春',cloth)
        desk=V((.133,-2.305,z))
        table(m,desk,2.12,1.103,.774,honey)
        mat(m,(-.19,-2.34,z+.011),3.08,2.077)
        if i or k in (1,3,6):
            for j in (-1,1):
                stool(m,desk+Y*.86*j,.293,cloth)
                meal(m,desk+Z*.783+X*.364*j,j*pi/2)
            pitcher(m,.126,-2.57,z+.774,.734)
            cup(m,(.43,-1.986,z+.774))
            cup(m,(-.13,-2.157,z+.774))
            vase(m,v+Z*.894,.497,'Celadon',True)
            stems(m,v+Z*1.317,1.12)
            rolls(m,v+V((-.019,-.932,.902)),5)
            table(m,(.03,2.43,z),2.443,1.16,.421)
            mat(m,(.03,2.43,z+.433),2.325,1.09,'Woad','DrySilk')
            for q in range(4):m.box('DrySilk' if q%2 else cloth,(.858,2.429,z+.487+q*.111),(.549,1.036,.141))
            m.box('Hemp',(-.875,2.41,z+.562),(.301,.768,.208))
            hanging(m,V((-.104,3.386,z+2.892)),X,2.081,2.119,cloth)
        else:
            table(m,(.03,2.43,z),2.443,1.16,.541)
            for j in range(3):weave(m,-.804+.801*j,2.382,z+.54,.649,True)
            if k==0:
                m.rod('Bamboo',(1.937,-3.186,z+2.636),(1.937,-1.51,z+2.636),.04)
                for h in (-3.168,-1.519):m.rod('Cord',(1.937,h,z+2.636),(1.937,h,z+3.312),.017)
                for j in range(8):fish(m,(1.939,-3.076+j*.197,z+2.597),m.rng.uniform(.711,1.077))
                for j in range(3):cask(m,-.552+j*.683,-2.412,z+.779,.726)
            elif k in (2,5):
                for j in range(4):
                    m.post('Bamboo',-.521+.453*j,-2.397,z+.775,1.237,.027,8)
                    for h in range(9):m.ring('Straw',(-.521+.453*j,-2.397,z+.781+.041*h),.18,.024,12)
                for j in range(11):
                    t=V((1.892,-3.156+j*.156,z+2.619))
                    m.rod('Straw',t,t+Z*.61,.013,6)
                    for h in range(9):
                        s=t-Z*.181*h
                        m.rod('Straw',s,s-Z*.181,.007,4)
                        if j>0:m.rod('Cord',s,s-Y*.156,.007,4)
            else:
                for j in range(5):
                    a=V((-.597+.378*j,-2.632,z+.925))
                    m.rod(['Jade','Woad','Hemp','Madder','DrySilk'][j],a,a+Y*.753,.149)
                    for q in (.11,.616):m.ring('Straw',a+Y*q,.145,.016,10,Y)
            for j in range(5):pitcher(m,-2.4,-1.238+j*.44,z+.894,.951,'Hare' if j%2 else 'Celadon')
        lantern(m,V((.289,.261,z+3.148)),.61,.854,'Paper')
    roof(m,n*3.45+.332,8.27 if n==2 else 7.62,9.16,1.878,.0,rich=True)
    return m

def author():
    for k,(name,n) in enumerate(SHOREHOUSE):yield home(FittedKit(name),k,n)
