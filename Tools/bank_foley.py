"""Reserve selected one-shots explicitly. Rebuilding WAVs does not place orders."""
import sys,json
from ambience import DIR,SCENES,request
PADS={
    'BankSoil':[
        'One distinct leather boot step on damp compacted clay, a dull earthy thud and tiny crunch of loose grit.',
        'A single firm heel-to-toe footstep on a dirt path strewn with a few damp leaves, a muted plod.',
        'One footfall of a leather boot on wet, gritty soil. Soft low impact, short damp gritty release.',
        'A single muffled step in a patch of loam, heavy cloth-soled shoe compressing moist dirt with a quiet rustle.'],
    'BankWet':[
        'One booted foot stepping into wet river mud. Soft, close dull thump with a small wet squelch.',
        'One short muddy footstep at the edge of a puddle, a very small shallow splat and a light suction.',
        'A single boot step on soft wet clay, a compact thwump with a few tiny splashes, no resonance.',
        'One isolated footfall in soft riverbank mud, short squishy damp impact, low and realistic.']}
def obtain(names):
    if not names:raise ValueError('Supply explicit take names')
    for key,variations in PADS.items():
        for i,text in enumerate(variations):
            SCENES[key+str(i+1)]=(.674,text+' Exactly one close dry studio foley hit starting immediately. No background, music, echoes or voices.',False)
    for key in names:
        assert key[:-1] in PADS and key in SCENES
        f=DIR/(key+'.json')
        dur,line,loop=SCENES[key]
        if not f.exists():
            f.write_text(json.dumps(dict(text=line,duration_seconds=dur,loop=loop,prompt_influence=.56,model_id='eleven_text_to_sound_v2'),indent=2))
    request(names)
if __name__=='__main__':obtain(sys.argv[1:])
