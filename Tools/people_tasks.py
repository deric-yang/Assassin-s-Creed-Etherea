"""Prepare original regional clothing studies. Generation requires explicit names, never on map load."""
from character_tasks import process, ROOT, save, read
import argparse, concurrent.futures, time, json
BODIES={
 'RiverElder':(165,'M','elderly male river pilot, weathered narrow wrinkled face, short white beard, grey topknot bound in a little grey cloth, thin build, faded dark grey cotton crossed collar tunic, jute rope belt, patched hems, straw sandals'),
 'ReedGirl':(161,'F','young adult woman tea gatherer, oval face and narrow chin, smooth black hair pinned in a neat low bun, curved brows, small yellow hair ribbon, light celadon cross collar jacket with cream trim, muted moss overskirt above knees, ankle wraps'),
 'Hauler':(177,'M','broad shouldered muscular male porter, large nose, stubbled jaw, deeply tanned, shaved temples and hair tied under a narrow head wrap, sleeveless ochre rough hemp waistcoat over charcoal undershirt, forearm cloth wraps, rope belt, heavy shoes'),
 'Hostess':(160,'F','stout middle aged woman innkeeper, cheerful strong cheekbones, wide round face, black hair in two tight coils secured with a red cord, russet narrow sleeved cross collar jacket, blue grey short linen apron, dark shoes'),
 'InkMaster':(177,'M','slender mature Chinese scholar, trimmed thin moustache and goatee, high cheekbones, small black folded cloth cap, muted cool grey round collar short robe with ivory embroidered border, neat brown fabric sash, fine black cloth boots'),
 'SilkDyer':(166,'F','young adult woman indigo dyer, lively freckled cheeks, braided hair in a coil under a blue and white narrow kerchief, dark blue linen coat with rolled sleeves, faded pale blue apron at waist, indigo stains at cuffs, grey slippers'),
 'Fisher':(170,'M','middle aged male fisherman, stocky build, sun darkened face, short full black beard and thick brow, short topknot, unbleached hemp wrap jacket with cuffs, coarse brown sash tucked into a knot, grey leggings, straw sandals'),
 'Matron':(157,'F','elderly woman vendor, thin oval kindly face, wrinkled cheeks, silver hair in a small high bun, old patched muted plum short silk jacket with moss green trim, layered short wraparound apron, grey shoes'),
 'Baker':(168,'M','chubby smiling young adult male baker, full round cheeks, clean shaven, white linen head wrap, flour dusted beige cross collar shirt with a tobacco brown cropped waist apron, blue cloth shoes'),
 'Traveller':(168,'F','tall adult female traveller, defined dark eyebrows, aquiline nose, high black hair bun with a short copper pin, dark jade short belted tunic with tawny neck and sleeve border, narrow belt with a small soft travel pouch, dark wrapped boots'),
 'GateClerk':(179,'M','middle aged male city clerk, squared jaw and subtle moustache, short black futou cloth cap, russet round neck belted official tunic short hem, stitched black trim, flat brass buckle on leather belt, tidy boots'),
 'Embroiderer':(163,'F','adult woman silk merchant, broad forehead, high round hair knot with gold filigree comb, muted vermilion fitted short jacket with small embroidered white plum blossoms and ivory trim, pale short knee length pleated overskirt, patterned slippers'),
 'Runner':(172,'M','young adult male market runner, lean and wiry, clean shaven angular face, dark hair tied up with a small green cord, short soft green robe, tan waistband, dark calf wraps and lightweight black shoes'),
 'Potter':(158,'F','middle aged woman potter, sturdy and warm, weathered cheeks, swept hair wrapped in an undyed cream scarf, cinnamon brown loose linen pullover with cuffs rolled, wet clay stains on a short grey apron, sturdy shoes'),
 'Merchant':(174,'M','prosperous older male spice dealer, well fed, dark grey moustache and rounded jaw, plain dark cap, expensive navy silk short damask robe embroidered with delicate repeating geometric patterns, dark red belt with a small jade clasp, clean boots'),
 'Musician':(164,'F','woman in her twenties, musician with calm expression and high cheekbones, dark hair in two tight braided buns with a small white blossom, pale rose and cream silk jacket with jade embroidered binding, muted lilac short layered hem, dark soft shoes'),
 'Woodworker':(181,'M','tall lanky middle aged male carpenter, large ears, wispy short black moustache, square cotton headcloth protecting a topknot, sand coloured knee length short riding jacket split at the hips, dark waist wrap and belt, pale stockings over trousers, brown cloth boots'),
 'Herbalist':(167,'F','middle aged woman apothecary, square face, firm eyes, black hair streaked with silver coiled at the back with a pale wood comb, layered pale sage green and white jacket with crossed neck, small tied pouch and olive waistband, ankle wraps')
}
ANIMALS={
 'Chestnut':(176,'Q','A single realistic small adult chestnut Chinese pack horse, bay brown hair, black mane and dark tail, short sturdy legs, white star on forehead, simple weathered dark padded pack saddle and faint woven saddle blanket, no reins, standing in neutral rigging pose on all four legs, hooves clearly separated, side facing, realistic anatomy.'),
 'Miller':(132,'Q','Single realistic adult grey Chinese donkey with long upright ears, gentle dark eyes and pale muzzle, black dorsal stripe, short upright mane, cropped tail hanging behind, dark hooves clearly separated. Small faded blue woven pack blanket strapped close to back. Neutral quadruped rigging pose standing on all four legs, realistic anatomy.')}
def request(name):
    h,sex,look=(BODIES|ANIMALS)[name]
    is_animal=sex=='Q'
    prompt=look+' Historical 11th century rural China, cinematic realistic video game asset, high quality physically based textures, full body, isolated figure, natural muted dyes, no ground.' if is_animal else (
        'One original full body Chinese '+look+'. Northern Song dynasty Kaifeng, everyday 11th century. Historic Chinese clothing, visible loose dark ankle length trousers, both legs individually visible. Natural adult anatomy and body proportions. Cinematic realist game asset, rich textile detail and nuanced weathered skin, hand dyed natural materials, muted earthy colors. Stand facing forward, symmetric T-pose with both bare hands extended empty, arms spread out, straight legs and feet apart on the same level. Entire person in frame, isolated on white.')
    negative='people, rider, horse cart, loose chains, loose reins, text, ground, plinth, props, background, scene, extra legs, cartoon' if is_animal else 'modern clothing, fantasy armor, hanbok, kimono, qipao, weapons, cape, wide sleeves, long robe, train, long skirt, dangling cloth, backpack, holding objects, text, base, ground, scene, multiple people, child, cartoon'
    return dict(prompt=prompt,negative_prompt=negative,model='v3.1-20260211',face_limit=21500 if is_animal else 20400,texture=True,pbr=True)
def prepare():
    roster={}
    for name,(h,sex,look) in (BODIES|ANIMALS).items():
        folder=ROOT/'SourceAssets/Characters'/name
        folder.mkdir(parents=True,exist_ok=True)
        file=folder/'model.request.json'
        if not file.exists():save(file,request(name))
        roster[name]={'height':h,'body':sex,'description':look}
    save(ROOT/'Design/people.json',roster)
def create(name):
    assert name in (BODIES|ANIMALS)
    try:
        process(name,'rig')
    except Exception as error:
        # Leave any uncertain submissions reserved for manual reconciliation.
        msg=str(error)[:120] if isinstance(error,(RuntimeError,ValueError)) else ''
        print(name,'INCOMPLETE',type(error).__name__,msg,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('task',choices=['prepare','make','report'])
    p.add_argument('names',nargs='*')
    args=p.parse_args()
    if args.task=='prepare':prepare()
    if args.task=='make':
        assert args.names
        with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(create,args.names))
    if args.task=='report':
        for name in (BODIES|ANIMALS):
            folder=ROOT/'SourceAssets/Characters'/name
            print(name,' '.join([p.stem for p in folder.glob('*.glb')]),' '.join([p.name for p in folder.glob('*.task.json') if read(p)['state']=='submission_started']))
