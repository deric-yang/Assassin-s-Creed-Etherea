"""Courier interactions on the wet wharf. Supplementary CC0 UAL clips only."""
from pathlib import Path
import weave_motion as wm
extra={'Kneel':'Fixing_Kneeling','Reverence':'Interact','Offer':'PickUp_Table','Lower':'Crouch_Idle_Loop',
       'Seat':'Sitting_Idle_Loop','Sit':'Sitting_Enter','Stand':'Sitting_Exit'}
if __name__=='__main__':
    wm.LIBRARY=wm.load_motion()
    wm.HERO.update(extra)
    wm.bake('FerryRunner',181,True,'Pier01',only=set(extra))
