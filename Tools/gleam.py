"""World-space joins for the three bamboo poles and the brackets on each wall."""
COURT=((20.06,-39.28),(28.93,-31.50),(28.93,-39.16))
LION=(95.5,-13.61)
def arrange(plan):
    for j,loc in enumerate(COURT):
        plan.put('LustrePole',(*loc,0.),37*j,folder='Lanterns/Ball school')
        plan.block('School_pole',(*loc,2.28),(.144,.144,4.56))
    plan.put('SilkCrossing',(*COURT[0],4.29),folder='Lanterns/Ball school',shadow=False)
    plan.glow((23.14,-36.59,2.87),942,6.42,3030)
    plan.glow((27.48,-34.39,2.63),546,5.92,2560)
    for j,y in enumerate((-13.82,-9.43)):
        plan.put('TasselBridge',(LION[0],y,4.935-.26*j),180*j,folder='Lanterns/Brothers',shadow=False)
        plan.glow((LION[0]+(-1 if j else 1)*1.47,y+.21,3.216),760 if j else 534,6.17,2730)
    for x,d in ((91.931,1),(99.068,-1)):
        for j,y in enumerate((-14.378,-11.841,-9.416)):
            if d==1 and j==2:continue
            plan.put('LionEmbroidery' if (j==1)==(d==1) else 'ButterflySilk',
                    (x,y,3.021+.097*j),0 if d==1 else 180,.913 if j==1 else .862,folder='Lanterns/Brothers')
        plan.glow((x+d*.58,-11.19,2.149),293,3.14,2310)
