"""Market pitches in town.Layout order. Dimensions are in trestle space.
x faces the street except on the two quay rows. y scales with the table.
The quay printer keeps its close-range work surface and separate camera.
"""
from typing import NamedTuple

class Pitch(NamedTuple):
    owner:int
    shade:int
    mesh:str
    # Top of an uncovered pot, one lit wick, and their particle scales.
    steam:tuple=()
    flame:tuple=()

PITCHES=(
    Pitch(4,3,'LotusRibbon'),
    Pitch(2,0,'GingerBroth',(.045,-.648,1.179,.464)),
    Pitch(6,1,'SesameCakes',(.007,.837,1.093,.297)),
    Pitch(9,2,'CutPears'),
    Pitch(10,4,'LanternMaker',flame=(.174,-.524,1.081,.219)),
    Pitch(16,0,'BeanCurds',(.023,.799,1.128,.538)),
    Pitch(24,1,'WillowBaskets'),
    Pitch(57,2,'AutumnPersimmons'),
    Pitch(52,3,'HandcutNoodles',(.035,.848,1.179,.557)),
    Pitch(53,4,'VinegarCrocks'),
    Pitch(37,5,'PearwoodShop'),
    Pitch(28,6,'IndigoCloth'),
    Pitch(40,0,'LetterWriter'),
    Pitch(27,1,'DyersSamples'),
    Pitch(32,2,'PrawnCatch'),
    Pitch(43,3,'DippedCandles',flame=(-.18,-.763,1.166,.245)),
    Pitch(33,4,'HoneyLocust'),
    Pitch(74,5,'PlumHairpins'),
    Pitch(75,6,'StonePigments'),
    Pitch(77,0,'CopperMirror'),
    Pitch(78,1,'PeachCombs'),
    Pitch(81,2,'SilkStringStage'),
    Pitch(82,3,'BathLinen',(-.03,-.875,1.15,.486)),
    Pitch(85,4,'SesameMill'),
    Pitch(86,5,'TwistedWicks',flame=(.2,-.789,1.082,.283)),
    Pitch(88,6,'EmptyJars'),
    Pitch(97,0,'PulseRest'),
    Pitch(98,1,'OrangePeel'),
    Pitch(99,2,'HoneyPlums'),
)

def check(index,row):
    q=PITCHES[index]
    assert (q.shade,row['w'])==(row['kind'],2.5 if index<5 else 3.1), (index,row)
    return q

def light(index):
    q=PITCHES[index]
    if q.owner==37:return (.302,-.951,1.991,115,2.61,2520)
    if q.flame:return (*q.flame[:3],78,2.58,1980)
    if q.owner==81:return (.308,-.85,1.883,149,2.71,2480)
    if q.shade in (0,2,5):return (-.424,-1.116,1.929,147,3.77,2290)
    return (.794,-1.327,1.954,146,3.76,2210)
