"""Paper-makers' quarter. Roof lines, stacked shopfronts and a narrow covered walk."""
from bian_mesh import *
from bian_shops import lattice,rail
from bian_roofs import roof,brackets,porch
from bian_drapery import hang_chain,curtain
from bian_goods import lamp,signet,pitcher
from bian_carpentry import board
from bian_paving import ORIGIN,pivot
from math import ceil
import paper_walk as p

def band(m,x,y,z,w,h):
    # Broken-key pattern above sliding shutters.
    m.part='Frets'
    for k in (-1,1):
        m.box('Oak',(x,y,z+h*k*.5),(.074,w,.06))
    n=max(2,round(w/.48))
    for i in range(n):
        mid=y+w*((i+.5)/n-.5)
        L=w/n*.44
        m.box('Timber',(x,mid-L,z),(.05,.043,h))
        m.box('Timber',(x,mid+L,z),(.05,.043,h))
        for s in (-1,1):
            m.box('Oak',(x+.012,mid,z+s*h*.302),(.054,L*1.82,.032))
            m.box('Oak',(x+.008,mid+s*.426*L,z+s*h*.157),(.039,.041,h*.285))
    m.box('Timber',(x+.007,y,z),(.067,w,.032))

def post(m,x,y,z,h,dye):
    m.part='Posts'
    m.post('Stone',x,y,z-.04,.174,.217,8,.198)
    m.post('Brick',x,y,z+.116,.177,.181,12,.15)
    m.post(dye,x,y,z+.23,h-.23,.134,12,.117)
    m.post('Charred',x,y,z+.257,.076,.148,12)
    m.post('Iron',x,y,z+.371,.037,.138,12)
    m.post('Oak',x,y,z+h-.285,.151,.133,12,.151)

def doors(m,k,l,h,x,y,w,s,n):
    """The upper shutters are pierced wood, with a few rooms lit from behind."""
    u=m.rng.uniform
    shutter=k in ('Silk','Dyer','Rear') or s==0
    cap=l+h
    m.part='Shutters'
    if shutter and s!=1:
        n=max(4,round(w/.267))
        for i in range(n):
            t=y+w*((i+.5)/n-.5)
            bit=m.rng.choice(['Oak','Deck','Timber','Timber'])
            m.box(bit,(x+.012+u(-.01,.008),t,l+h/2),(.088,w/n-.009,h))
        for i in [.131,.619,.881]:
            m.box('Charred',(x+.093,y,l+h*i),(.084,w,.087))
        m.box('Oak',(x+.094,y,l+.422*h),(.106,.101,h*.677))
        m.ring('Brass',(x+.17,y-.095,l+1.24),.065,.011,12,X)
        m.rod('Brass',(x+.086,y-.095,l+1.312),(x+.211,y-.095,l+1.312),.02)
        if h>2.11:band(m,x+.156,y,cap-.351,w-.136,.353)
    else:
        leaves=2 if w>2.33 else 1
        for j in range(leaves):
            yy=y+w*((j+.5)/leaves-.5)
            # Retain a dark band of depth behind the lattice instead of a light on every bay.
            glow=(k in ('PaperShop','Jewel','Kite','Press') and s in (0,1) and j==0)
            lattice(m,x+.075,yy,l+.096,w/leaves-.024,h-.191,'Oak' if s!=2 else 'Timber',n+j,glow)
    m.box('Timber',(x+.143,y,l+.055),(.305,w,.111))
    m.box('Oak',(x+.127,y,cap-.029),(.257,w,.143))
    for side in [-1,1]:
        m.box('Charred',(x+.083,y+w*.5*side,l+h/2),(.163,.126,h))

def shop(k,d,w,details):
    m=Kit('Paper'+k)
    sill,gallery,z,rise,over,bays,chains=details
    # Make the wall follow the terrace, even behind the rising windows.
    front=d*.5
    w2=w*.5
    x=front-.204
    dye='Vermilion' if k in ('Press','PaperShop','Silk','Cord') else 'Timber'
    base=gallery if gallery else z
    u=m.rng.uniform
    m.part='Footings'
    m.box('Brick',(-.098,0,sill*.5-.041),(d-.214,w-.029,sill+.082))
    m.box('Stone',(-.063,0,sill-.131),(d-.127,w-.041,.26))
    m.box('Timber',(-.15,0,(sill+z)/2-.122),(d-.344,w-.13,z-sill+.183))
    grid=arc(-w2+.166,w2-.166,bays)
    for j,(a,b) in enumerate(each(grid)):
        W=b-a
        Y0=.5*(a+b)
        shoulder=0.
        if k in ('Dyer','Cord'):shoulder=(j if k=='Cord' else bays-1-j)*.86
        if k=='Silk':shoulder=(bays-1-j)*1.71
        if k=='Rear':shoulder=j*1.37
        h0=sill+shoulder
        if shoulder>0:
            m.box('Brick',(x,Y0,h0-.5*shoulder),(.291,W,shoulder))
            m.box('Stone',(x+.038,Y0,h0-.126),(.267,W,.23))
        top=base-.517
        if k=='PaperShop' and j==1:
            # The deep doorway is occupied by the shopkeeper's counter.
            m.box('Charred',(x-.039,Y0,(sill+top)*.5),(.031,W,top-sill))
            signet(m,x+.187,Y0,top-.584,.267,5)
        else:
            doors(m,k,h0,top-h0,x,Y0,W,j,j)
        if top-h0>1.9:
            band(m,x+.036,Y0,top+.145,W-.107,.309)
        if gallery:
            doors(m,k,gallery+.116,z-gallery-.718,x,Y0,W,(j+1)%3,2+j)
            band(m,x+.051,Y0,z-.392,W-.077,.295)
    m.part='Lintels'
    for zz in ([sill,gallery,z] if gallery else [sill,z]):
        m.box('Timber',(x+.047,0,zz-.212),(.277,w,.255))
        m.box('Oak',(x+.174,0,zz-.261),(.082,w+.116,.086))
    for j,y in enumerate(grid):
        post(m,x+.251,y,sill,z-sill-.214,dye)
        brackets(m,x+.233,y,z-.544,1,.84)
    if gallery:
        m.part='Gallery'
        reach=.632 if k in ('Cord','Dyer') else .812
        m.box('Timber',(front+reach*.5-.06,0,gallery-.107),(reach+.211,w-.082,.194))
        for yi in arc(-w2,w2,max(2,round(w/.399))):
            m.beam('Oak',(front-.11,yi,gallery-.198),(front+reach+.228,yi,gallery-.198),.137,.154)
        for yi in grid:
            m.beam('Timber',(front-.026,yi,gallery-.677),(front+reach*.785,yi,gallery-.17),.172,.17)
        rail(m,front+reach-.088,-w2+.091,w2-.091,gallery+.028)
        m.box('Vermilion',(front+reach,0,gallery-.112),(.141,w+.154,.143))
        if k in ('Jewel','PaperShop'):
            porch(m,front+.662,w+.126,gallery-.266,.913,'Tile',True)
        for j,y in enumerate(grid):
            m.post(dye,front+reach-.097,y,gallery,z-gallery-.166,.074,10)
        for j,(a,b) in enumerate(each(grid)):
            if (j+(k=='Jewel'))%2:
                curtain(m,'Madder' if k in ('Jewel','Dyer','Cord') else 'Woad',
                      (front+reach+.026,(a+b)/2,z-.47),b-a-.051,u(.22,.684),
                      u(.212,.454),.043,0.,j%2==0,24,u(.083,.183))
    m.part='LampChains'
    for i,(percent,n) in enumerate(chains):
        y=percent*w
        x0=front+over+.131
        m.rod('Bamboo',(front-.04,y,z-.453),(x0+.305,y,z-.399),.044,8,.031)
        m.cord('Cord',(front+.093,y,z-.165),(x0,y,z-.389),.021,.008,7)
        hang_chain(m,x0,y,z-.454,n,.699 if k in ('Dyer','Silk','Cord') else .614,
                   'WickRed' if k not in ('Kite','Rear') else 'Amber',.215)
    # The end walls are visible from the turning galleries and water stairs.
    for sg in (-1,1):
        Y0=sg*(w2-.05)
        m.part='FireWall'
        for a,b in each([sill,gallery or z,z] if gallery else [sill,z]):
            exposed=(k=='Cord' and sg<0) or (k=='Dyer' and sg>0)
            upper=exposed and a>5
            finish='Charred' if upper and k=='Cord' else ('Haze' if exposed else 'Lime')
            m.box(finish,(-.09,Y0,(a+b)/2), (d-.222,.086,b-a-.096))
            if upper and k=='Cord':
                # Partly repaired cladding on the return wall above the lower roof.
                for j,t in enumerate(arc(-.463,.447,30)):
                    timber=m.rng.choice(['Timber','Oak','Timber','Deck','Timber','Deck'])
                    m.box(timber,(d*t,Y0+sg*.05,(a+b)/2),(d*.0299,.036,b-a-.136))
                for h in (.31,1.206,1.625):
                    m.box('Charred',(-.081,Y0+sg*.094,a+h),(d-.069,.115,.096))
            m.box('Timber',(-.08,Y0+sg*.023,b-.199),(d-.02,.131,.23))
            for t in arc(-.48,.48,3):
                m.box('Timber',(d*t,Y0+sg*.027,(a+b)*.5),(.171,.154,b-a))
            for t in [-.312,.312]:
                m.box('Charred',(d*t,Y0+sg*.05,b-1.378),(d*.181,.107,1.273))
                for q in arc(-.082,.082,7):
                    m.box('Oak',(d*(t+q),Y0+sg*.105,b-1.378),(.046,.062,1.343))
            m.box('Timber',(-d*.5+.021,0,b-.304),(.221,w,.174))
        # A view from the gate sees the drying poles before it sees either doorway.
        if k=='Dyer' and sg==1:
            m.part='Indigo frames'
            top=z-.603
            for t in (-.429,-.167,.136,.414):
                m.rod('Bamboo',(t*d,Y0,top-.142),(t*d,Y0+.823,top),.048,8,.034)
                m.rod('Timber',(t*d,Y0,top-.731),(t*d,Y0+.633,top-.056),.046,6)
            m.rod('Bamboo',(-.46*d,Y0+.728,top),(.47*d,Y0+.728,top),.051,8,.04)
            for n,(p0,length,width) in enumerate([(-.331,2.624,1.063),(-.124,2.183,.777),(.038,2.476,1.133),(.336,1.989,1.178)]):
                curtain(m,['Woad','Hemp','Indigo','Woad'][n],(p0*d,Y0+.734,top),width,length,.092,.047,pi*.5,False,21,.116)
        if k=='Cord' and sg==-1:
            m.part='Cord loft'
            for h in (gallery+.192,gallery+1.301):
                m.box('Timber',(0,Y0-.302,h),(d+.19,.162,.169))
            for t in arc(-.469,.469,20):
                m.box('Charred',(t*d,Y0-.302,gallery+.673),(.074,.071,1.231))
            for t in (-.431,-.166,.161,.424):
                m.rod('Timber',(t*d,Y0-.082,gallery+.146),(t*d,Y0-.328,z-.139),.095,8)
                m.cord('Cord',(t*d,Y0-.355,z-.456),((t+.176)*d,Y0-.424,z-.542),.219,.018,16)
            for t in (-.342,-.209,.268,.372):
                for n in range(4):
                    m.ring('Hemp',(t*d,Y0-.431-.028*n,z-1.17+.041*n),.453-.041*n,.023,18,Y)
                m.rod('Bamboo',(t*d,Y0-.101,z-.794),(t*d,Y0-.603,z-.794),.041,6)
    roof(m,z,w+(.839 if k in ('Jewel','Cord') else .431),d+over*2,rise,.28 if k in ('Jewel','Press','PaperShop') else 0,rich=True)
    return m

def walk():
    """Roof, trusses and lacquered open bays over the central stair."""
    m=Kit('CrossGallery')
    z=p.BROW
    for x in [-1.187,1.187]:
        s=int(x>0)*2-1
        for y in [-3.245,-1.63,1.64,3.23]:
            post(m,x,y,z,2.819,'Vermilion')
            brackets(m,x,y,9.573,s,.659)
            for r in [-1,1]:
                m.beam('Oak',(x,y,9.111),(x,y+r*.484,9.575),.116,.108)
            if y in (-1.63,1.64):
                m.beam('Timber',(x,y,9.736),(-x,y,9.736),.195,.199)
                m.beam('Oak',(x,y,7.013),(x,y,6.733),.201,.19)
        m.box('Timber',(x,0,9.814),(.276,6.892,.232))
        m.box('Oak',(x+s*.111,0,9.592),(.151,6.832,.076))
        for a,b in each([-3.245,-1.63,1.64,3.23]):
            band(m,x,(a+b)*.5,9.341,b-a-.08,.352)
            if b-a<2:
                for y in arc(a+.151,b-.151,8):m.post('Timber',x,y,z+.912,1.227,.021,6)
                m.box('Timber',(x,(a+b)/2,z+2.094),(.105,b-a+.184,.094))
        if s>0:
            for y,n in [(-2.674,3),(2.55,2)]:
                m.rod('Timber',(x,y,9.716),(x+.741,y,9.716),.053,8)
                hang_chain(m,x+.688,y,9.711,n,.523,'WickRed')
        m.box('Vermilion',(x,0,z-.264),(.187,6.892,.403))
        m.box('Oak',(x+s*.094,0,z-.396),(.078,6.87,.079))
        for y in (-2.22,-.866,1.428,2.795):
            m.beam('Timber',(x-.483,y,z-.338),(x+.483,y,z-.338),.18,.221)
        for sg in (-1,1):
            m.beam('Oak',(x,3.311*sg,z-1.34),(x,2.41*sg,z-.337),.204,.199)
    # Thin ribs under the bridge silhouette the pale stairs above.
    for y in (-2.671,2.841):lamp(m,.033,y,z-.851,.61,'WickRed',True,.34)
    roof(m,10.033,7.35,3.762,1.026,.218)
    return m

def author():
    result=[walk()]
    for k,c,a,d,w,style in p.building_specs():result.append(shop(k,d,w,style))
    return result
