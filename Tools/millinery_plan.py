"""Optional adornments for the Bian cast. The lists are hand-assigned by trade and activity.
The source hairstyles remain on every base. Give the focused roles clear silhouettes.
"""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
# The performers, aerialists, tea service and anyone with a handheld rain hat
# keep their original fittings. Broad brims are for work in the open.
ORDERS={
  'Sedge':[1,7,21,22,31,35,55,84,89,110,111,114,116,129,131,135,155,190,208],
  'Kerchief':[3,5,6,9,16,20,24,29,39,41,47,52,59,63,64,70,73,85,86,87,90,92,93,96,
              99,101,102,106,113,117,121,122,130,151,159,164,171,186,189,193,198,199,200,203,211,215],
  'Rind':[10,18,23,26,33,43,49,53,62,66,69,74,78,82,88,95,108,118,120,127,132,147,160,162,180,188,192],
  'Goldpin':[2,11,12,14,28,30,42,60,72,77,81,83,91,100,105,107,124,126,133,136,142,146,150,
             158,165,168,170,182,183,187,195,204,206,207,210,216],
  'Blossom':[4,13,17,25,27,34,36,37,38,45,48,54,56,57,58,65,67,71,75,79,80,97,98,104,119,
             134,144,145,148,152,153,154,156,157,161,163,166,167,169,181,184,185,191,194,196,197,205,209,212],
  'Twinwing':[15,40,44,61,137,149,179],
}
def roster():
    people=json.loads((ROOT/'Content/River/Data/Riverfolk.json').read_text())['residents']
    records={int(row['id'][1:]):row for row in people}
    orders={}
    for kind,ids in ORDERS.items():
        for i,key in enumerate(ids):
            role=records[key]
            assert key not in orders,(key,orders.get(key),kind)
            assert role['carry']!='Hat'
            assert kind!='Sedge' or role['carry']!='Umbrella'
            orders[key]=dict(id=role['id'],skin=role['skin'],trade=role['trade'],family=kind,order=i,mesh=kind+role['id'])
    return dict(sorted(orders.items()))
if __name__=='__main__':
    orders=roster()
    print(len(orders),'costumes')
    for name in ORDERS:
        print(name,len(ORDERS[name]),' '.join(sorted({o['skin'] for o in orders.values() if o['family']==name})))
