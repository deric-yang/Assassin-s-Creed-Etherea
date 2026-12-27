"""Counterpoint for the teatables, fan, hostess, patron and singer."""
from silk_score import *

def receive(m):
    t,a,z=m.t,m.a,m.zero
    welcome=pair(t,.227,1.107,1.519,2.379)
    left=pair(t,1.992,3.849,4.186,6.218)
    toward=pair(t,1.973,3.431,4.647,5.993)
    second=pair(t,5.447,6.372,6.415,7.313)
    hip=pt(.018*cos(a)+.021*left,.771+.008*cos(a*2)-.044*welcome,-.011-.024*welcome)
    m.stand(hip,.134*left)
    m.torso(.391*toward-.089*welcome,.128+.376*welcome,
        -.037*sin(a*2),.638*left-.17*cos(a),.102+.46*welcome+.176*second,.067*sin(a),across=.096)
    for s,sg in SIGN.items():
        if s=='l':
            mark=pt(.057+.386*left,.969+.109*left+.028*sin(2*a),.195+.072*left+.047*welcome)
            line=pt(-.887+1.587*left,-.26+.543*left,.401+.327*left)
            palm=pt(-.19-.541*left,-1.+1.83*left,.562-.72*left)
        else:
            mark=pt(-.042+.085*left,.89+.048*left+.017*sin(2*a),.229+.066*left+.014*welcome)
            line=pt(.904+z,-.131*sin(a),.328+z)
            palm=pt(.038+z,.871+z,-.644+z)
        m.grip(s,mark,line,palm)
    m.solve_feet()

def pour(m):
    wine=m.clip in ('SilkWine','RougeWine')
    a,u,z=m.a,m.u,m.zero
    carry=pair(u,.072,.297,.728,.939)
    easeIn=pair(u,.211,.381,.639,.813)
    spill=pair(u,.302,.441,.599,.727)
    glance=pair(u,.63,.796,.848,.977)+.48*pair(u,.019,.05,.117,.217)
    weight=pair(u,.159,.372,.679,.859)
    turn=(.236 if wine else -.187)*sin(a)
    reach=.076*weight
    m.stand(pt(-.02+.016*cos(a),.772-.029*weight+.003*cos(3*a),-.041+reach),.026*turn,split=.198)
    m.torso(-.042+turn*.603,.139+.199*weight,.042*cos(a),
            turn+.091*glance,.233+.496*easeIn-.118*glance+.037*sin(a*4),.063*sin(2*a),across=.142)
    cup=np.array(CUP['SilkWine' if wine else 'SilkTea'])
    # Feather the last drops. The stream only leaves after the liquid
    # level passes the high point of the spout.
    angle=(.791 if wine else .722)*spill+.127*easeIn+.031*sin(3*a)*carry
    q=arc3(.169*sin(a*2)*(1.-easeIn),angle,.021*cos(a))
    tip=q@np.array([0.,.106,.209])
    dest=cup+pt(z,.107+.016*cos(a*3),-.008)
    rest=pt(-.021+.016*sin(a),.948+.14*carry+.011*sin(a*3),.311+.056*carry+.016*cos(a))
    pot=lerp(rest,dest-tip,easeIn[:,None])
    m.prop('SilkEwer' if wine else 'SilkKettle',pot,q)
    m.jet=(pot+tip,cup,smooth(.62,.78,angle)*(.88+.071*cos(a*7.)))
    m.grip('r',pot+q@[-.023,.011,-.138],q@[.903,.05,.267],q@[.39,.062,-.924],
           where=(.055,.116),pole=[-.426,-.569,-.215])
    cap=pot+q@[.011,.142,-.002]
    m.grip('l',cap,q@[-.923,-.266,.274],q@[.219,-.939,-.117],where=(.076,.144),pole=[.593,-.671,-.071])
    m.solve_feet()

def folding(m):
    a,t,z=m.a,m.t,m.zero
    read=pair(t,.21,1.66,3.77,5.087)
    lift=pair(t,4.239,5.617,7.172,8.384)
    run=pair(t,1.13,1.9,3.198,4.02)
    smile=pair(t,6.776,7.468,7.571,8.292)
    m.seat()
    m.torso(-.173+.187*read,.183+.179*read,.031*cos(a),
            -.363+.28*read+.174*lift,.038+.413*read+.21*smile,-.091*cos(a),across=.087)
    # Let the face of the silk catch the window light, turn to read it,
    # then shade the cheek in three strokes before lowering her wrist.
    grip=pt(-.232+.144*read+.073*lift,.802+.083*read+.209*lift,.264+.102*read+.036*lift)
    f=.339*lift*cos(a*9.)
    q=arc3(-.39+.302*read+.149*lift,.62-.79*read-.34*lift+f,-.631+.283*read+.427*lift+.063*cos(a*3.))
    m.prop('SilkFan',grip,q)
    m.grip('r',grip,pt(.684+z,-.093+f*.42,.705+z),q@[.482,0.,-.66])
    idle=pt(.159+.033*cos(a),.747+.022*cos(a*2.),.198+z)
    above=grip+mm(q,pt(.038-.036*cos(a*2.),.226+.037*sin(a*3.),-.021))
    m.grip('l',lerp(idle,above,run[:,None]),pt(-.462-.261*run,-.297+.551*run,.836+z),
           pt(-.621+z,-.886+.644*run,-.471*run),where=(.097,.151))
    m.solve_feet()

def conversation(m):
    a,t,z=m.a,m.t,m.zero
    her=m.clip in ('SilkPearl','RougeLap')
    heSpoke=pair(t,.98,2.481,4.56,5.78)
    leans=pair(t,3.93,5.19,6.76,8.121)
    sheSpoke=pair(t,6.4,7.971,9.732,11.141)
    turns=pair(t,.506,1.815,5.57,7.086)+.673*pair(t,8.713,9.756,10.118,11.65)
    nod=pair(t,7.839,8.262,8.388,9.124)+.713*pair(t,8.973,9.297,9.441,10.0)
    laugh=leans*(.026*cos(a*13.)+.036*cos(a*7.))
    # All three contact marks are in the gentleman's seated frame.
    # No actor tracks another's head through a wall or leaves the bench.
    hand=pt(.319+.043*heSpoke-.017*sheSpoke,.889+.119*heSpoke+.075*sheSpoke,
            .263+.048*heSpoke+.043*sheSpoke)
    if not her:
        m.seat(.046*sin(a),lift=-.009,dz=.006,couch=True)
        m.torso(.156*heSpoke,.09+.075*leans-.059*sheSpoke,-.045*leans,
                .153+.144*heSpoke-.432*sheSpoke,-.003-.081*leans+.191*nod+.061*heSpoke*sin(a*6.),
                .018*cos(a)-.107*heSpoke,across=.055)
        m.grip('l',hand,pt(-.432-.106*sheSpoke,.237+.147*sin(a*3.),.81+z),
               pt(-.669+z,.443+.502*heSpoke,-.34+z))
        rest=pt(-.194+.021*sin(a),.929+laugh+.016*cos(2*a),.372+.037*leans)
        m.grip('r',rest,pt(.466+z,.199+.114*sin(a*2),.83+z),pt(.934+z,-.223+z,-.331+z))
        m.solve_feet()
        return
    # Her legs are draped to the near side. A small heel swing starts
    # after the laugh. The hip remains on the guest's supporting thighs.
    swing=.48*heSpoke*sin(a*4)+.97*leans*sin(a*5)+.49*sheSpoke*sin(a*3)
    m.hip=pt(z,.771+z,-.006+.007*sin(a))
    m.Q['pelvis']=arc3(.051+.04*turns,-.088+z,.019*cos(a))
    for s,sg in SIGN.items():
        ankle=pt(.122*sg-.036+.026*swing,.223+.024*swing**2+.018*sg,
                 .409+.041*sg+.07*swing)
        m.foot(s,ankle,-.219+.071*sin(a)+sg*.092,.361+.078*sg+.062*swing,.316,
               pole=pt(.162*sg+z,.873+z,.681+z))
    m.torso(.282+.407*turns,.171-.186*leans+laugh,-.052-.069*turns,
            .394+1.167*turns-.409*sheSpoke,.112+.216*turns+laugh+.109*sheSpoke*sin(4*a),
            .049*cos(a)+.105*leans,across=.09)
    aim=pt(-.087-.036*sin(a),.957+.233*leans+.091*sheSpoke,.239-.055*leans+.024*cos(2*a))
    m.grip('r',aim,pt(.735-.247*leans,.088+.767*leans,.491-.51*leans),pt(.281+z,-.611+.661*leans,-.668+z))
    # She briefly lays her hand on his sleeve while she answers.
    fore=turn(1,-np.deg2rad(78.))
    transfer=mm(fore,hand+pt(-.012,.028,-.051)-[LAP[0],0.,LAP[1]])
    own=pt(.153+.051*turns,.977+.032*sin(2*a),.231+.013*sin(a))
    m.grip('l',lerp(own,transfer,sheSpoke[:,None]),pt(-.417+.142*sheSpoke,-.334+z,.767+z),
           pt(-.671+.44*sheSpoke,-.672+z,-.174+z))

def score(clip):
    m=Score(clip)
    if clip=='SilkFold':folding(m)
    elif clip=='SilkWelcome':receive(m)
    elif clip in ('SilkWine','SilkTea'):pour(m)
    elif clip in ('SilkPearl','SilkPatron'):conversation(m)
    else:raise ValueError(clip)
    return m
