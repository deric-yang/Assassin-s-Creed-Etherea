"""Things made by hand along the bridge and the two cloth lanes."""
from trades import *
from bian_press import bind,well,tools,brush,scroll,paper

@pitch(4)
def ribbons(m):
    hues=['Peach','Green','Woad','Vermilion','Cream','Indigo','Jade','Madder']
    # The narrow silk samples turn over the lip and fall under gravity.
    for i in range(12):
        key=hues[(i+3)%8]
        y=(i-5.5)*.196
        m.rod('Bamboo',(-.12,y-.09,.978),(-.12,y+.09,.978),.045,9)
        m.rod(key,(-.12,y-.072,.978),(-.12,y+.072,.978),.111,13)
        path=[(-.014,.078),(.053,.02),(.152,.005),(.466,.005),(.552,.002),
              (.569,-.011),(.575,-.054),(.58,-.142),(.568,-.245),
              (.581,-.373+.083*cos(i*5)),(.603,-.497+.068*cos(i*5))]
        def p(j,u,bias=0.):
            x,h=path[j]
            t=j/10.
            return V((x+.007*sin(4*u+.7*j)+bias*(j>=5),y+.127*u+.013*sin(j*.9+i)*t,
                      DECK+h+.005*t*sin(u*7+i*1.3)+bias*(j<5)))
        m.patch(key,[[p(j,u) for u in arc(-.5,.5,5)] for j in range(11)],True)
        for a in [-.424,.424]:
            m.pipe('Burnished',[p(j,a,.002) for j in range(11)],.0025,4)
        for a in [-.35,0,.35]:
            t=p(10,a)
            m.rod(key,t,t-.041*Z,.009,6,.004)
    m.part='Lengths'
    for j in range(3):
        x=-.287
        m.rod('Bamboo',(x,-1.17,1.762+j*.132),(x,-.643,1.762+j*.132),.013,7)
    for a in [-1.167,-.645]:
        m.post('Timber',-.287,a,.884,1.172,.017,7)
    for j in range(6):
        y=-1.097+.079*j
        m.rod(hues[j],(-.287,y-.031,2.026),(-.287,y+.031,2.026),.046,9)
        m.box(hues[j],(-.233,y,1.701+.011*j),(.012,.056,.668-.022*j))

@pitch(28)
def lengths(m):
    height=[]
    for i in range(7):
        height.append(folded(m,-.081,-1.054+i*.351,.592,.333,
             [['Indigo','Woad','Cloud','DeepCeladon','Woad'],['Indigo','Jade','Woad','Celadon'],
              ['DeepCeladon','Indigo','Woad']][i%3]))
    for i in range(5):
        m.post('Indigo' if i%2 else 'Celadon',.336,-.866+.198*i,DECK,.498+.062*cos(i*4),.096,11)
        m.post('Bamboo',.336,-.866+.198*i,DECK,.548+.062*cos(i*4),.036,7)
        m.ring('Cream',(.336,-.866+.198*i,DECK+.32),.097,.008)
    for j in range(4):
        i=4+j//2
        roll(m,-.104,-1.054+i*.351+.073*(2*(j%2)-1),height[i],
             ['Woad','Indigo','Cream','Celadon'][j],.066,.508)

@pitch(27)
def samples(m):
    for y,ink in [(-.864,'Indigo'),(.887,'DeepCeladon')]:
        m.lathe('Timber',(.026,y,DECK),[(0,.182),(.31,.252),(.314,.234),(.218,.219)],13,smooth=False)
        m.post(ink,.026,y,DECK+.242,.034,.228,13)
        for h,r in [(.036,.198),(.256,.245)]:
            m.ring('Iron',(.026,y,DECK+h),r,.008,13)
        m.rod('Bamboo',(.103,y,1.013),(-.209,y+.145,1.461),.017)
    # A pegged dyed-to-undyed value scale on a drying rail.
    centre=-.71
    for s in (-1,1):m.post('Bamboo',-.351,centre+.504*s,DECK,.884,.015,8)
    m.rod('Bamboo',(-.351,centre-.545,1.692),(-.351,centre+.545,1.692),.018,8)
    for i,key in enumerate(['Woad','Indigo','DeepCeladon','Jade','Celadon','Cloud']):
        y=centre+(i-2.5)*.153
        def wet(u,t):
            return (-.364+.029*sin(t*5+u*3),y+u*.131+.011*sin(5*t),1.711-t*(.498+.061*cos(i*3))+.022*t*sin(5*u))
        m.patch(key,[[wet(u,t) for u in arc(-.5,.5,6)] for t in arc(0,1,9)],True)
        m.box('Bamboo',(-.367,y,1.688),(.023,.021,.078))
        roll(m,.047,(i-2.5)*.166,DECK,key,.069,.472)

@pitch(40)
def scribe(m):
    m.box('Woad',(-.067,-.014,DECK+.003),(.648,1.247,.006))
    for i in range(4):scroll(m,.063,-1.109+i*.083,DECK,['Cream','Green','Indigo','Cream'][i])
    for j in range(3):bind(m,.066,.681+.196*j,DECK,2+j)
    z=paper(m,-.043,-.162,DECK+.006,.519,.414,5)
    for k in [-1,1]:m.box('Celadon',(-.084,-.162+.238*k,z+.012),(.274,.036,.024),k*1.4)
    # A partly written letter, with the closing line left blank.
    for j,n in enumerate((8,5,7,10,9)):
        for i in range(n):
            for h in [-1,1]:
                m.box('InkPaper',(.078-i*.025,.02-j*.036+.004*h,z+.001),(.016-m.rng.random()*.007,.005,.001),h*i)
    well(m,.094,.387,DECK+.007)
    tools(m,-.181,.462,DECK+.007)
    brush(m,(-.232,.136,z+.008),(-.096,.386,z+.063))
    for j in range(2):
        m.box('Russet',(.214,.169+j*.065,z+.032),(.041,.041,.073))
        m.melon('Brass',(.214,.169+j*.065,z+.079),.02,.014,.019)

@pitch(82)
def bathing(m):
    x,y=-.03,-.875
    m.lathe('Oak',(x,y,DECK),[(0,.215),(.308,.28),(.311,.258),(.211,.238)],14,smooth=False)
    for h in [.051,.256]:
        m.ring('Timber',(x,y,DECK+h),.223+h*.209,.012,14)
    m.post('Celadon',x,y,DECK+.249,.014,.248,16)
    m.rod('Bamboo',(x-.211,y,1.098),(x+.366,y-.128,1.342),.018,8)
    for x,n in [(-.208,4),(.216,5)]:
        for y in (-.282,.13,.542,1.001):
            folded(m,x,y,.38,.357,['Cloud','Celadon','Cloud','BambooWhite','Cream'][:n+(1 if y>.3 else -2)])
