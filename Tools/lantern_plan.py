"""Potters' row. The centre lane, stairs, bucket mouths and rear turn stay open."""
def arrange(at,go,actors,preferred):
    # A joiner comes down the long street, stops beside the receiving bowl
    # and returns the same way. Preserve the umbrella and all existing voice data.
    actors[108]['places'][0][0]=117.981
    actors[108]['places'][0][2:]=[9.36,'Nod',61.]
    actors[108]['places'][0][1]=37.113
    # The wheel hands stand one step back from the drive pincers.
    at(201,122.297,33.014,180,'Nod')
    at(202,122.297,38.986,180,'Rest')
    at(203,110.207,32.834,19.,'Point')
    at(204,117.621,34.673,-112.,'Talk')
    at(205,119.418,37.531,-153.,'Point')
    at(206,115.684,42.281,-52.,'Call')
    at(207,112.327,39.711,-29.,'Nod')
    at(208,111.687,33.411,24.,'Wave')
    at(209,115.247,37.548,35.,'Pick')
    go(210,[(124.093,32.517),(124.093,39.146)],'Nod','',False,True)
    at(211,115.468,29.416,107.,'Wave','Lantern')
    at(212,122.852,30.731,-164.,'Talk')
    preferred.update({201:'Woodworker',202:'SilkDyer',203:'Baker',204:'Embroiderer',205:'InkMaster',
        206:'Hostess',207:'Musician',208:'Hauler',209:'Potter',210:'Traveller',211:'GateClerk',212:'Merchant'})
    for i in [201,202,210,212]:
        actors[i]['grade']=dict(axis=1,knots=[[0.,4.92]])

def refine(actors):
    for j in (201,202):
        actors[j].update(width=1.,height=1.,timing=1.)
    actors[210].update(speed=.822,timing=.936)
