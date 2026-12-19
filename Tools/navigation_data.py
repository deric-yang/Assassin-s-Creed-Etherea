"""Project wharf-aware light positions into runtime units."""
import json
from pathlib import Path
import canal
import passage
from town import Layout,slipways
import paper_walk

def export():
    path=Path(__file__).resolve().parents[1]/'Content/River/Data/RiverPath.json'
    data=dict(lanterns=[[round(100*x,3),round(100*y,3),round(t,6)] for x,y,t in canal.lamps(104)],morning_lights=42)
    data['passage']=passage.schedule()
    data['moored_hulls']=canal.WHARF_CRAFT
    data['moorings_cm']=[round(y*100,3) for y in canal.QUAYS]
    data['steps']=[[round(x*100,3),round(y*100,3),round(z*100,3),name] for x,y,z,name in slipways()]
    town=Layout()
    roofs=[]
    for row in town.shops:
        if row.get('replaced'):continue
        w,d=(row['d'],row['w']) if not round(row['yaw'])%180 else (row['w'],row['d'])
        roofs.append([round(x,2) for x in (row['x'],row['y'],w,d,row['levels'])])
    for name,l,r,a,b,h in paper_walk.MASSES:
        if name!='PressBase':roofs.append([round(x,2) for x in ((l+r)/2,(a+b)/2,r-l,b-a,2 if h>8 else 1)])
    data['roofs']=roofs
    path.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    return path

if __name__=='__main__':print(export())
