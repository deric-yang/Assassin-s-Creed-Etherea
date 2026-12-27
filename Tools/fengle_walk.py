"""Short and continuous Fengle routes. No manual character or camera placement
after the start of a continuous route. Fixed camera shots are labelled view.
Every visit uses the actual prompts, choices and purse in an isolated profile.
"""
from math import atan2, degrees
from pathlib import Path
from upper_cast import TROUPE,PARTS
from wine_lane import Y,level
from quarter_plan import real

def at(x,t,z):
    return f'{real(x)} {real(Y+t)} {real(z)}'

class Tour(list):
    def begin(self,n,x,t,a=0.,time=6.4):
        self.n=n
        self.extend([f'place - {at(x,t,level(n))} {a} -9',f'wait - {time}'])
    def walk(self,x,t,yaw=None,tag='-',radius=.21,speed='go',pitch=-11):
        row=f'{speed} {tag} {at(x,t,level(self.n))} {radius} .24 13 {pitch}'
        self.append(row+(f' {yaw}'if yaw is not None else ''))
    def still(self,key,x,t,h,u,v,k,angle=73.,length=1.33):
        z=level(self.n)
        self.append(f'view {key} {at(x,t,h+z)} {at(u,v,k+z)} {angle} {length}')
    def look(self,key,a,p=-8,time=1.49):
        self.append(f'look {key} {time} {a} {p}')
    def mark(self,key,put=False):
        r=PARTS[key]
        x,t=r.mark
        a=round(degrees(atan2(r.y-t,r.x-x)),2)
        self.role=r
        if put:self.begin(r.floor,x,t,a,7.21 if not self else 2.07)
        else:
            assert self.n==r.floor
            self.walk(x,t,a,radius=.151)
            self.look('-',a,time=.662)
    def line(self,n,choices,tag='-'):
        self.append(f'say {tag} Feast{self.role.clip} D{n} {choices}')
    def enter(self,n=None,choices=None,pic='-',seconds=1.572):
        if n is None:n=211+TROUPE.index(self.role)
        if choices is None:choices={211:2,215:3,216:2,217:2,222:3}.get(n,1)
        self.extend(['use -',f'wait {pic} {seconds}'])
        self.line(n,choices)
    def choice(self,c,n,choices=0,pic='-',seconds=.417):
        self.extend([['one -','two -','three -'][c-1],f'wait {pic} {seconds}'])
        self.line(n,choices)
    def end(self):
        self.extend(['use -','wait - 1.42','mode - 0'])
    def balance(self,n):
        self.append(f'wallet - {n}')

def witness(r,step=False):
    q=1 if r.dress=='stream' else 2 if r.dress else 0
    props=2 if r.clip=='SpringPulse' else int(r.clip in (
        'SpringSong','RougePear','RougeReader','RougeWine','MistPour','MistCloth'))
    return ('pose' if step else 'house')+f' - {r.clip} {q} {props}'

def players(live=1,reverse=0):
    tour=Tour()
    for n in (range(len(TROUPE)-1,-1,-1)if reverse else range(len(TROUPE))):
        r=TROUPE[n]
        tour.mark(r.clip,True)
        tour.enter(pic=r.clip)
        tour.append(witness(r)+(f' D{211+n}' if live else ''))
        tour.append(f'wait {r.clip}Later 2.168')
        tour.end()
    return tour

def roll(first=0,last=16):
    tour=Tour()
    for i in range(first,last):
        r=TROUPE[i]
        tour.mark(r.clip,True)
        tour.enter()
        tour.append(witness(r))
        tour.append(f'{witness(r,True)} {r.seconds+.53:.2f}')
        tour.end()
    return tour

def ledger():
    tour=questions()
    tour.append('loftbook - 63 0')
    return tour

def echo(first=1,last=8):
    """All eight sequences through the actual reply UI, no timeline seeking.
    Work in two visits if the starting purse cannot cover all choices."""
    tour=Tour()
    count=bills=0
    for kind,actor,speech,prefix,frames in [
       (1,'SpringBird',227,'Flock',(1.3,3.34,5.64,8.99,11.73,14.06,16.47)),
       (2,'SpringPulse',230,'Sticks',(1.3,2.81,4.98,7.19,8.68)),
       (3,'SpringSwift',231,'Trial',(1.3,4.49,7.08,9.87,13.15,16.48)),
       (4,'RougePeony',239,'Rose',(1.3,2.341,3.17,4.834,6.869,9.57,10.69,12.48)),
       (5,'RougePear',235,'Pear',(1.3,2.341,3.17,4.834,6.869,9.57,10.69,12.48)),
       (6,'MistKeeper',249,'Herb',(1.3,2.13,3.946,5.74,7.421,8.113,9.217,11.03,12.988)),
       (7,'MistKeeper',250,'Petal',(1.3,2.13,3.946,5.74,7.421,8.113,9.217,11.03,12.988)),
       (8,'MistPour',251,'Flume',(1.3,3.02,5.46,7.544)),
    ]:
        if not first<=kind<=last: continue
        tour.mark(actor,True)
        tour.enter(pic=prefix+'Start')
        paid=4<=kind<=7
        if paid:
            tour.choice(1,speech-1 if kind<=5 else 248,2 if kind<=5 else 3,prefix+'Confirm',1.16)
            bills+=1
        tour.choice(2 if kind==7 else 1,speech,pic=prefix+'Reply',seconds=1.33)
        for n,t in enumerate(frames):
            shade=int(t in (4.834,6.869,3.946))
            tour.append(f'showtime {prefix}{n+1} {kind} {t} {shade}')
        count+=1
        tour.append(f'showtime - 0 {count} {bills}')
        tour.append(f'wait {prefix}End 1.99')
        tour.line({2:261,4:241,5:237}.get(kind,speech),int(kind<=3))
        tour.end()
    return tour

def rhythm():
    tour=Tour()
    tour.mark('SpringPulse',True)
    tour.enter()
    tour.choice(1,230)
    for i,k in enumerate(('SpaceBar','LeftMouseButton','Enter','Gamepad_FaceButton_Top','SpaceBar')):
        mask=2**i-1
        tour.append(f'drum - {i-.062} {mask} {mask} {mask}')
        tour.append('key - '+k)
        mask+=2**i
        tour.append(f'drum OnTime{i} {i+.194} {mask} {mask} {mask}')
    tour.append('drum Result 4.742 31 31 31')
    tour.append('showtime - 0 1 0')
    tour.append('wait Verdict 1.05')
    tour.line(262,1)
    tour.choice(1,230)
    # A second press on the same accent cannot repair an early input.
    tour.extend(['drum - -.395 0 0 0','key - SpaceBar','drum Early -.065 1 0 0',
                 'key - SpaceBar','drum Second .89 1 0 0','key - LeftMouseButton',
                 'drum Again 2.218 3 2 2','key - Enter','drum Late 2.37 7 2 2',
                 'drum Final 4.774 7 2 2','showtime - 0 2 0','wait Mixed 1.11'])
    tour.line(265,1)
    tour.end()
    return tour

def faces():
    tour=Tour()
    for r in TROUPE:
        tour.mark(r.clip,True)
        tour.enter(pic=r.clip)
        tour.end()
    return tour

def questions():
    tour=Tour()
    for v in TROUPE:
        k=v.clip
        tour.mark(k,True)
        tour.enter()
        if k=='SpringBird':tour.choice(2,228,1)
        if k=='SpringSong':tour.choice(1,229)
        if k=='SpringPulse':tour.choice(1,230)
        if k=='SpringSwift':tour.choice(1,231)
        if k=='RougeHost':
            tour.choice(1,232,1);tour.choice(1,233)
            tour.end()
            tour.enter()
            tour.choice(2,233,1);tour.choice(1,232)
            tour.end()
            tour.enter()
            tour.choice(3,258)
        if k in ('RougePear','RougePeony'):
            b=0 if k=='RougePear' else 4
            tour.choice(2,236+b,1)
            tour.choice(1,234+b,2)
            tour.choice(2,255 if not b else 256)
            tour.balance(4)
        if k=='RougeLap':tour.choice(1,242)
        if k=='RougeVisitor':tour.choice(1,243)
        if k=='RougeReader':tour.choice(1,244)
        if k=='RougeWine':
            tour.choice(1,245)
            tour.end();tour.enter(245,0)
        if k=='MistKeeper':
            tour.choice(2,257)
            tour.end();tour.enter()
            tour.choice(1,248,3)
            tour.choice(3,257)
        if k=='MistFlower':tour.choice(1,254)
        if k=='MistPour':tour.choice(1,251)
        if k=='MistBask':tour.choice(1,252)
        if k=='MistCloth':tour.choice(1,253)
        tour.end()
    tour.balance(4)
    tour.mark('RougeReader',True);tour.enter(244,1)
    tour.choice(1,246);tour.end();tour.enter(260,0);tour.end()
    tour.mark('RougeWine',True);tour.enter(221,1)
    tour.choice(1,247);tour.balance(6);tour.end()
    tour.enter(259,0);tour.balance(6);tour.end()
    tour.mark('SpringSong',True);tour.enter(268,2)
    tour.choice(1,269);tour.end();tour.enter(268,2)
    tour.choice(2,229);tour.end()
    for k,i in [('RougePear',234),('RougePeony',238)]:
        tour.mark(k,True)
        tour.enter();tour.choice(1,i,2);tour.choice(1,i+1)
        tour.end();tour.enter(i+3,2);tour.end()
    tour.balance(2)
    tour.mark('MistKeeper',True)
    for i in [1,2]:
        tour.enter();tour.choice(1,248,3);tour.choice(i,248+i)
        tour.balance(2-i);tour.end()
    tour.enter();tour.choice(1,257);tour.end()
    tour.mark('RougePeony',True)
    tour.enter(241,2);tour.choice(1,238);tour.end()
    tour.balance(0)
    return tour

def authorship():
    # Hear the writer first. Progress before the byline is restored must
    # neither unlock the new prologue nor pay a reward.
    t=Tour()
    t.mark('RougeWine',True)
    t.enter()
    t.choice(1,245,pic='Request')
    t.end()
    t.enter(245,0)
    t.balance(4)
    t.end()
    t.mark('SpringSong',True)
    t.enter(212,1)
    t.end()
    t.mark('RougeReader',True)
    t.enter()
    t.choice(1,244,1,pic='Byline')
    t.choice(1,246,pic='Promise')
    t.end()
    t.enter(260,0)
    t.end()
    t.mark('SpringSong',True)
    t.enter(212,1)
    t.end()
    t.mark('RougeWine',True)
    t.enter(221,1)
    t.balance(4)
    t.choice(1,247,pic='PaidOnce')
    t.balance(6)
    t.end()
    t.enter(259,0)
    t.balance(6)
    t.end()
    t.mark('SpringSong',True)
    t.enter(268,2,pic='NewWords')
    t.choice(1,269)
    t.end()
    t.balance(6)
    t.append('loftbook - 15 6')
    return t

def poetry():
    # Hear the copyist before the writer and follow the disputed byline.
    # Prove both spoken prologues run while the screen shows the poem.
    t=Tour()
    def verse(n,key,count):
        t.choice(1,n,seconds=.676)
        for j,u in enumerate((1.348,3.203,6.143,9.542,12.068,15.732)):
            t.append(f'showtime {key}{j+1} 1 {u} 0')
            if j in (0,2,3):
                t.append(witness(t.role)+f' D{n}')
        t.append(f'showtime - 0 {count} 0')
        t.append('wait - .782')
        t.line(n,1)
        t.end()
    t.mark('SpringSong',True)
    t.enter()
    verse(229,'Feather',1)
    t.mark('RougeReader',True)
    t.enter()
    t.choice(1,244,pic='Claimed',seconds=1.32)
    t.end()
    t.mark('RougeWine',True)
    t.enter()
    t.choice(1,245,pic='Author',seconds=1.29)
    t.end()
    t.mark('RougeReader',True)
    t.enter(244,1)
    t.choice(1,246,pic='Agreed',seconds=1.36)
    t.end()
    t.mark('RougeWine',True)
    t.enter(221,1)
    t.choice(1,247,pic='Thanks',seconds=1.24)
    t.balance(6)
    t.end()
    t.mark('SpringSong',True)
    t.enter(268,2,pic='Encore')
    verse(269,'Afloat',2)
    t.balance(6)
    return t

def inspect_venue():
    """Fixed lenses for composition and lighting only. Route play is separate."""
    tour=Tour()
    for n,x,t,yaw,ships in [
     (1,86.6,-7.03,0.,[
        ('Landing',84.54,-10.09,1.61,90.97,-7.132,1.62,83),
        ('Entry',87.961,-7.374,1.66,97.4,-7.748,1.721,79),
        ('Silks',97.284,-1.538,2.311,97.1,-9.47,1.174,74),
        ('Seats',101.14,-5.713,2.26,95.76,-8.028,1.387,89),
        ('Silhouette',98.632,-8.742,1.631,96.76,-3.667,1.26,93),
        ('Dancing',97.49,-5.24,1.33,97.61,-9.31,1.533,89),
        ('Bells',101.877,-1.437,1.692,104.623,.163,1.462,81),
     ]),
     (1,68.576,-20.,180.,[
        ('Practice',69.014,-18.42,1.44,64.629,-20.399,1.366,79),
        ('Boxes',103.882,-18.688,1.639,111.221,-20.814,1.407,82),
     ]),
     (1,71.,19.563,180.,[
        ('Strings',62.844,18.984,2.022,66.6,20.111,1.341,87),
        ('Loft',70.731,18.608,1.638,65.897,20.17,1.267,82),
     ]),
     (2,91.459,7.03,0.,[
        ('Tea',91.16,6.42,1.71,94.915,9.59,1.12,73),
        ('Book',94.768,7.485,1.453,94.947,9.394,1.042,88),
        ('RedCarpet',103.913,4.987,1.68,104.172,15.324,1.654,71),
        ('West',89.419,-7.042,1.631,81.542,-9.542,1.436,77),
     ]),
     (2,104.12,17.779,0.,[
        ('House',103.839,11.594,1.531,104.243,15.493,1.722,88),
        ('Tally',103.379,16.138,1.572,105.712,17.971,1.296,80),
        ('Parlour',107.841,18.472,1.572,111.143,17.29,1.177,85),
        ('Couple',111.758,18.783,1.41,110.696,16.962,1.053,78),
        ('Behind',104.567,19.213,1.639,101.851,21.737,1.463,84),
        ('Invitation',106.697,19.743,1.624,110.367,21.151,1.567,85),
        ('Canopy',102.777,20.797,1.595,101.228,22.698,1.221,96),
        ('Petals',110.426,20.664,1.642,112.629,23.127,1.152,86),
        ('Linen',106.478,20.907,1.679,106.763,23.987,1.229,84),
     ]),
     (3,88.646,-7.007,0.,[
        ('Picker',86.717,-7.472,1.662,90.521,-8.387,1.417,81),
        ('Sign',89.667,-6.149,1.595,93.016,-7.408,1.739,88),
        ('Stoves',92.986,-7.048,1.533,98.028,-9.192,1.447,83),
        ('Rest',84.489,-6.827,1.465,79.948,-9.33,1.186,72),
     ]),
     (3,102.514,1.217,-90.,[
        ('Bather',102.547,3.626,1.424,104.662,.31,1.363,76),
        ('Long',103.104,6.214,2.129,104.312,-1.341,1.217,77),
        ('Faucet',103.527,-.387,1.296,105.066,-1.545,1.17,82),
        ('Pool',102.297,-4.411,2.054,104.313,1.269,.94,86),
        ('Walkside',102.479,-6.352,1.741,102.605,.994,1.555,81),
        ('PetalBath',100.812,6.726,1.577,98.589,9.46,1.269,89),
        ('Robe',96.818,6.135,1.623,99.044,9.861,1.33,84),
        ('Changing',89.291,6.551,1.634,82.187,9.415,1.557,73),
     ])]:
        tour.begin(n,x,t,yaw,16.21 if not tour else 4.114)
        for camera in ships:tour.still(*camera,length=2.277)
    return tour

def staircase(tour,s,up):
    from wine_lane import STAIRS,STAIR
    p,q=STAIRS[s]
    left=p+1.97*s
    right=q-1.76*s
    if not up:left,right=right,left
    tour.walk(left,s*7.03)
    tour.walk(left,s*STAIR)
    tour.n+=1 if up else -1
    tour.walk(right,s*STAIR)
    tour.walk(right,s*7.03)

def guest(tour,key,chat):
    tour.mark(key)
    if callable(chat):
        chat(tour,key)
    elif chat:
        tour.enter(pic=key)
        tour.end()

def basin(t):
    t.walk(104.143,6.582,-90.)
    t.look('FromStairs',-92.,-16.)
    t.append(f'slow StepIn {at(104.137,3.88,level(3)+1.)} .121 .192 8 -17 -90')
    t.walk(104.025,2.391,-90.,'Immersion',.164,'slow',-17)
    t.walk(103.987,-.778,-90.,'BathFloor',.167,'slow',-13)
    t.walk(104.013,2.311,90.,speed='slow')
    t.append(f'slow StepOut {at(104.036,3.917,level(3)+1.)} .154 .218 8 -12 90')
    t.walk(104.161,6.603,90.,'Dry',.199,'slow')
    t.walk(104.171,7.03)

def saloon(t,chat):
    t.walk(104.14,11.681,90.)
    t.look('InSight',91.,3.4)
    t.walk(104.137,16.484)
    guest(t,'RougeHost',chat)
    t.walk(104.126,19.366)
    t.walk(102.329,19.777)
    guest(t,'RougePear',chat)
    t.walk(102.289,19.633)
    t.walk(105.774,19.504)
    t.walk(107.961,19.532)
    t.walk(108.294,21.171)
    guest(t,'RougePeony',chat)
    t.walk(108.33,19.052)
    guest(t,'RougeVisitor',chat)
    t.walk(110.799,18.321)
    guest(t,'RougeLap',chat)
    t.walk(109.445,18.433)
    t.walk(108.388,19.108)
    t.walk(104.126,19.379)
    t.walk(104.126,16.101)
    t.walk(104.163,7.03)

def meander(stop=3,chat=1,enter=1):
    # A single continuous journey from the quay. Every crossing uses
    # body movement. Look only turns the camera. Chat checks all 16 prompts.
    tour=Tour()
    if enter:
        import wine_walk
        lead=wine_walk.path()
        tour.extend(lead[:next(i for i,x in enumerate(lead) if x.startswith('go Rise0'))+2])
    else:tour.begin(1,86.6,-7.03)
    tour.n=1
    return walk_halls(tour,stop,chat)

def walk_halls(tour,stop,chat,reprise=None):
    tour.look('TheatreWay',-4.,-5.)
    tour.walk(74.138,-7.03)
    tour.walk(74.138,-19.623)
    tour.walk(68.717,-19.956)
    tour.walk(67.201,-19.956)
    guest(tour,'SpringSwift',chat)
    tour.walk(70.521,-19.594)
    tour.walk(74.125,-19.548)
    tour.walk(74.132,-7.03)
    guest(tour,'SpringPulse',chat)
    tour.walk(97.588,-7.003)
    guest(tour,'SpringBird',chat)
    tour.walk(97.611,-7.052)
    guest(tour,'SpringSong',chat)
    tour.walk(102.604,-7.032)
    tour.walk(102.772,-4.068)
    tour.walk(102.879,5.219)
    tour.walk(104.131,7.03)
    tour.walk(104.138,19.544)
    tour.walk(74.137,19.542)
    tour.look('Reeds',176.,-6.)
    tour.walk(74.142,7.03)
    if stop==1:return tour
    staircase(tour,1,True)
    tour.look('InvitationWay',2.,-7.)
    guest(tour,'RougeWine',chat)
    guest(tour,'RougeReader',chat)
    tour.walk(96.318,7.018)
    tour.walk(104.134,7.03)
    saloon(tour,chat)
    tour.walk(104.138,-7.03)
    if stop==2:return tour
    staircase(tour,-1,True)
    tour.look('BathWay',-2.,-6.)
    guest(tour,'MistCloth',chat)
    tour.walk(80.027,-7.03)
    guest(tour,'MistKeeper',chat)
    tour.walk(90.021,-7.026)
    guest(tour,'MistPour',chat)
    tour.walk(102.451,-6.604,0.)
    tour.walk(102.536,-4.11,-8.)
    guest(tour,'MistBask',chat)
    tour.walk(102.547,6.934)
    basin(tour)
    guest(tour,'MistFlower',chat)
    tour.walk(91.418,7.025)
    tour.walk(78.408,7.03)
    tour.look('TakeCoat',66.,-9.)
    tour.walk(74.14,7.03)
    tour.walk(74.141,0.)
    tour.look('High',5.,-28.)
    tour.walk(74.147,7.033)
    staircase(tour,1,False)
    staircase(tour,1,False)
    if reprise:reprise(tour)
    staircase(tour,1,False)
    tour.walk(97.128,7.031)
    tour.walk(97.122,0.)
    tour.walk(75.168,0.)
    tour.look('Diners',-5.,-1.)
    return tour

def laundry():
    # Standing at the counter is the only placement. Return the first set,
    # borrow a second one at the pool steps and leave by the far stair.
    t=Tour()
    t.mark('MistKeeper',True)
    t.append('garment Keeper 0')
    t.enter()
    t.choice(3,266,pic='Loaned',seconds=1.55)
    t.end()
    t.append('garment InLinen 1')
    t.walk(88.714,-7.044,176.,'Along')
    t.look('Fitted',-5.,-8.)
    t.mark('MistKeeper')
    t.enter(pic='Receipt')
    t.choice(3,267,pic='GivenBack',seconds=1.38)
    t.end()
    t.append('garment AsBefore 0')
    t.walk(97.119,-7.036)
    t.walk(102.453,-6.619)
    t.walk(102.535,-4.111)
    t.walk(102.547,6.938)
    t.append('garment - 0')
    basin(t)
    t.append('garment InLoan 1')
    t.walk(91.418,7.025)
    staircase(t,1,False)
    t.look('Parting',-176.)
    t.append('garment BackInSilk 0')
    return t

def swim():
    t=Tour()
    t.begin(3,104.156,7.034,-90.)
    basin(t)
    return t

def rooms():
    t=Tour()
    t.begin(2,104.153,7.034,90.)
    saloon(t,1)
    return t

def ask_way(options,cancel=True):
    t=Tour()
    t.n=0
    t.extend(['wait - 1.14','escort Threshold 0 start'])
    t.walk(66.62,0.,18.,'ThisWay')
    t.walk(69.863684,2.19913,16.,radius=.136)
    t.look('AtTheDoor',16.,-6.)
    def hear(number,choices,shot,seconds=1.473):
        t.extend([f'wait {shot} {seconds}',f'say - FeastDoor D{number} {choices}'])
    for page,name,first,next_choice in options:
        t.append('use -')
        hear(155,3,'Welcome' if page==77 else '-',3.34 if page==77 else 1.381)
        t.append(('one','two','three')[first-1]+' -')
        if next_choice:
            hear(271,2,'Companion' if page==76 else '-')
            t.append(('one','two')[next_choice-1]+' -')
        hear({77:270,76:272,78:273,79:274}[page],0,name,2.4)
        t.end()
        t.append(f'escort Turn{name} {page}')
        if page==77 and cancel:
            t.extend(['map -','wait NoLookout 1.64','map -','wait - .94','escort Cancel 0'])
    t.walk(74.137,0.,-90.)
    staircase(t,-1,True)
    return t

def welcome():
    """Ask all four ways, close a map, then walk to the red lanterns."""
    t=ask_way(((77,'Stage',1,0),(79,'Water',3,0),(76,'Strings',2,1),(78,'Host',2,2)))
    t.append('escort Upstairs 78')
    t.walk(102.604,-7.032)
    t.walk(102.772,-4.068)
    t.walk(102.879,5.219)
    t.walk(104.131,7.03)
    staircase(t,1,True)
    t.append('escort OnThree 78')
    t.walk(99.608,7.023,1.)
    t.walk(104.134,7.03,91.)
    t.walk(104.137,11.686,90.)
    t.append('escort UnderLamp 78')
    t.walk(104.137,16.484)
    t.mark('RougeHost')
    t.append('escort WelcomeCourt 0')
    t.enter(pic='Courthouse',seconds=3.244)
    t.end()
    return t

def nightout():
    """One evening with the trial purse, no map reveals, placements or direct views."""
    t=ask_way(((77,'Stage',1,0),),cancel=False)
    t.balance(4)

    def visit(t,key):
        if key=='SpringBird':t.append('escort Found 0')
        t.enter(pic=key)
        if key=='SpringPulse':
            t.choice(1,230)
            for i in range(5):
                m=2**i-1
                t.extend([f'drum - {i-.062} {m} {m} {m}','key - SpaceBar'])
            t.extend(['drum Together 4.742 31 31 31','showtime - 0 1 0','wait - .92'])
            t.line(262,1)
        elif key=='SpringSong':
            t.choice(1,229)
            t.extend(['showtime FirstSong 1 6.143','showtime - 0 2 0','wait - .85'])
            t.line(229,1)
        elif key=='RougeWine':
            t.choice(1,245)
        elif key=='RougeReader':
            t.choice(1,244,1)
            t.choice(1,246)
            t.end()
            t.mark('RougeWine')
            t.enter(221,1)
            t.choice(1,247,pic='TwoCoins')
            t.balance(6)
            t.end()
            t.mark('RougeReader')
            t.enter(260,0)
        elif key=='RougeHost':
            t.choice(2,233,1)
        elif key=='RougePear':
            t.choice(1,234,2)
            t.choice(2,255)
            t.balance(6)
        elif key=='RougePeony':
            t.choice(1,238,2)
            t.choice(1,239)
            t.extend(['showtime Candle 4 2.34','showtime - 4 4.834 1',
                      'showtime Morning 4 10.69','showtime - 0 3 1','wait - .77'])
            t.line(241,0)
            t.balance(4)
        elif key=='MistKeeper':
            t.choice(3,266)
            t.end()
            t.append('garment Borrowed 1')
            t.enter()
            t.choice(1,248,3)
            t.choice(2,250)
            t.extend(['showtime SteamRises 7 2.13','showtime Flowers 7 7.421',
                      'showtime - 0 4 2','wait - .89'])
            t.line(250,0)
            t.balance(3)
        elif key=='MistPour':
            t.choice(1,251)
            t.extend(['showtime Copper 8 4.09','showtime - 0 5 2','wait - .76'])
            t.line(251,0)
        t.end()

    def reprise(t):
        t.append('garment Returned 0')
        t.walk(104.131,7.03)
        t.walk(102.879,5.219)
        t.walk(102.772,-4.068)
        t.walk(102.604,-7.032)
        t.mark('SpringSong')
        t.enter(268,2,pic='Dedication')
        t.choice(1,269)
        t.extend(['showtime LotusWord 1 6.143','showtime LastWord 1 15.732',
                  'showtime - 0 6 2','wait - .81'])
        t.line(269,1)
        t.end()
        t.walk(102.604,-7.032)
        t.walk(102.772,-4.068)
        t.walk(102.879,5.219)
        t.walk(104.131,7.03)

    walk_halls(t,3,visit,reprise)
    t.balance(3)
    t.append('escort BackDown 0')
    return t

def panorama():
    """Start with the actual title, ask for the stage and climb to the outer
    rail. The panorama must open the atlas itself and reveal the bath seal.
    No placements, fog grants or manual map open.
    """
    t=ask_way(((77,'Stage',1,0),),cancel=False)
    t.walk(97.59,-7.03,0.)
    t.walk(97.59,-6.02,-90.)
    t.look('Theatre',-90.,-3.)
    t.append('escort FoundStage 0')
    t.walk(97.59,-7.03,0.)
    t.walk(102.604,-7.032)
    t.walk(102.772,-4.068)
    t.walk(102.879,5.219)
    t.walk(104.131,7.03)
    staircase(t,1,True)
    t.walk(99.608,7.023,1.)
    t.walk(104.134,7.03,91.)
    t.walk(104.139,-7.03)
    staircase(t,-1,True)
    t.walk(74.141,-7.03)
    t.walk(74.141,0.)
    t.walk(73.377,0.,180.,radius=.15)
    t.look('AtTheRail',180.,-9.)
    t.extend(['use -','wait AboveTheRiver 2.24','wait Crossing 3.51','wait FromTheQuay 3.58',
              'wait Descending 3.07','wait BetweenStandards 2.39','wait LastLook .65',
              'wait TheScroll .4','wait Mist .4','wait Shifting .57','wait Surveyed 1.94',
              'folded - 79','wait BathPlan 1.51',
              'use -','wait MarkBath 1.327','map -','wait - .84','doorstep - 79 0 58'])
    t.walk(74.141,-7.03)
    t.walk(80.027,-7.03)
    t.mark('MistKeeper')
    t.extend(['wait - .56','doorstep AtBath 79 0 2'])
    t.enter(pic='Keeper')
    t.end()
    return t

def guided():
    """One guest follows the four floor plans in one session. Only the
    initial discovery is injected. Each lead uses the actual atlas bookmark.
    """
    t=Tour()
    t.begin(0,74.137,0.,-90.,11.26)
    def turn(page,shot,start,grant=False):
        t.extend(['map -','wait - 1.291',f'folded - {page}'+(' grant' if grant else ''),
                  f'wait Plan{shot} '+('3.51' if grant else '1.51'),'use -',f'wait Mark{shot} 1.327',
                  'map -','wait - .84',f'doorstep - {page} 0 {start}'])
    def atdoor(page,shot):
        t.extend(['wait - .59',f'doorstep {shot} {page} 0 2'])
    turn(77,'Stage',61,True)
    staircase(t,-1,True)
    t.look('StagePath',-3.,-4.)
    t.walk(97.59,-7.03,0.)
    t.walk(97.59,-6.02,-90.)
    t.look('-',-90.,-3.)
    atdoor(77,'Watch')
    turn(78,'Red',82)
    t.walk(97.59,-7.03,0.)
    t.walk(102.604,-7.032)
    t.walk(102.772,-4.068)
    t.walk(102.879,5.219)
    t.walk(104.131,7.03)
    staircase(t,1,True)
    t.look('Summons',2.,-7.)
    t.walk(99.608,7.023,1.)
    t.look('AtStair',41.,-8.)
    t.walk(104.134,7.03,91.)
    t.walk(104.137,11.686,90.)
    t.look('RedGate',91.,1.7)
    t.walk(104.137,16.484)
    t.mark('RougeHost')
    atdoor(78,'UnderRed')
    t.enter(pic='AskRed')
    t.choice(1,232,1,pic='BothRooms',seconds=1.635)
    t.end()
    turn(76,'Lute',77)
    t.walk(104.137,16.484)
    t.walk(104.134,7.03)
    t.walk(104.139,-7.03)
    t.walk(74.23,-7.03)
    t.walk(74.141,-17.4,-90.)
    t.look('-',-129.,-5.)
    atdoor(76,'Listen')
    turn(79,'Bath',53)
    t.walk(74.14,-13.1)
    t.n=3
    t.walk(86.61,-13.1)
    t.walk(86.6,-7.03)
    t.look('BathPath',.3,-7.)
    t.mark('MistKeeper')
    atdoor(79,'PayAtBath')
    t.enter(pic='Welcome')
    t.end()
    return t

def screens():
    tour=Tour()
    tour.begin(1,86.6,-7.03)
    tour.extend(['map -','wait Hidden 1.16','shutters - 0','folded - 77 grant','wait Stage 3.57','shutters - 1'])
    for page,name in [(78,'Courtyard'),(79,'Steam'),(76,'Lute'),(77,'Theatre')]:
        tour.extend([f'folded - {page}',f'wait {name} 1.38'])
    tour.extend(['use -','wait Route 1.154','map -','wait - .754','doorstep - 77 0 16'])
    tour.walk(97.59,-7.03,0.)
    tour.walk(97.59,-6.02,-90.)
    tour.append('doorstep Step 77 0 2')
    return tour

# Make route inputs reproducible on both an editor and a sealed trial.
# A Walk.txt is an ordered stream of controls and assertions, never a save.
ROUTES={
    'Welcome':welcome,'Guided':guided,'Meander':meander,'Ledger':ledger,'Screens':screens,'Poetry':poetry,
    'Panorama':panorama,'Nightout':nightout,'Authorship':authorship,'Players':players,'Reverse':lambda:players(1,1),'Roll':roll,
    'Rhythm':rhythm,'Laundry':laundry,'Inspectvenue':inspect_venue,
    'Rooms':rooms,'Swim':swim,'Chambers':lambda:echo(1,5),'Baths':lambda:echo(6,8)
}

def main():
    from argparse import ArgumentParser
    import json,re
    a=ArgumentParser(description=__doc__)
    a.add_argument('route',choices=[*ROUTES,'list'])
    a.add_argument('folder',type=Path,nargs='?')
    a.add_argument('--check',action='store_true',help='verify an existing run against the current route')
    a.add_argument('--timing',action='store_true',help='check a real-time Meander pass without screenshots')
    o=a.parse_args()
    if o.timing and (not o.check or o.route!='Meander'):a.error('Use --timing with Meander --check')
    if o.route=='list':
        print(*ROUTES,sep='\n')
        return
    r=ROUTES[o.route]()
    assert all(re.fullmatch(r'[a-zA-Z0-9. +_-]+',i) for i in r)
    if o.folder is None:
        if o.check:a.error('Missing evidence directory')
        print(*r,sep='\n')
        return
    f=o.folder/'Walk.txt'
    if not o.check:
        with f.open('x',encoding='ascii') as w:
            print(*r,file=w,sep='\n')
        return
    assert f.read_text(encoding='ascii').splitlines()==r,f
    p=json.loads((o.folder/'report.json').read_text(encoding='utf-8-sig'))
    counts={k:sum(x.split()[0]==k for x in r) for k in ('place','go','say')}
    assert p['case']==o.folder.name and p['fixed_time_step']==(not o.timing) and not p['null_rhi']
    assert p['pass'] and not p['blocked'] and not p['resets']
    assert p['completed']==p['marks']==len(r),(p['completed'],p['marks'],len(r))
    assert counts['place']==p.get('placements',0)
    if o.route in ('Welcome','Nightout','Panorama'):
        assert counts['place']==0 and p['on_foot']>=counts['go']
        assert p['escorts']==sum(row.startswith('escort ') for row in r)
    assert counts['say']==p.get('matched_lines',0)
    if o.route in ('Meander','Laundry','Guided'):
        assert counts['place']==1 and p['on_foot']>=counts['go']
    images=[x.split()[1] for x in r if x.split()[1]!='-']
    assert len(images)==len(set(images)),images
    if o.timing:
        assert p['timing_rows']>0 and p['timed_frames']>0
        images=[]
    saved=sorted(x.stem for x in o.folder.glob('*.png'))
    assert saved==sorted(images),(saved,images)
    assert p.get('png_saved',0)==len(images)
    if o.route=='Roll':
        from upper_check import check
        check(o.folder)
    print(o.folder.name,len(r),'steps',counts['say'],'replies',len(images),'images',round(p['metres'],2),'metres')

if __name__=='__main__':
    main()
