"""Two people on the grain lighter. Two more on opposite parapets."""
HELMS=[(3.704,-.636,.895),(1.28,.814,.78)]
def arrange(at,go,actors,preferred):
    for i in [213,214]:
        at(i,0,0,90,'Rest')
        actors[i].update(rhythm='crew',boat=0)
    at(215,6.79,-3.78,-110,'Call','',True)
    at(216,1.934,3.743,69.,'Wave','',True)
    preferred.update({213:'Hauler',214:'SilkDyer',215:'ReedGirl',216:'Matron'})
def refine(actors):
    for i in [213,214]:actors[i].update(width=1.,height=1.,timing=1.)
