"""Six parts for Two Kingfishers. Place only the spectators on land."""
def arrange(at,go,actors,preferred):
    for j in range(4):
        at(217+j,0.,0.,90,'Rest')
        actors[217+j].update(rhythm='crew',boat=15+(j%2))
    at(221,-10.083,46.58,32.,'Call','Basket')
    at(222,9.914,53.97,171.,'Point')
    for j in (221,222):actors[j]['grade']=dict(axis=0,knots=[[0.,-.36]])
    preferred.update({217:'Runner',218:'Traveller',219:'Woodworker',220:'Musician',221:'Matron',222:'Fisher'})
def refine(actors):
    for j in range(217,221):
        actors[j].update(height=1.,width=1.,timing=1.)
