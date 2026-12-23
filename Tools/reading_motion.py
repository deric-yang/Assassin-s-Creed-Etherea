"""Import only the five seated readers into their existing Flow libraries."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from booth_import import bring,ROOT
for name in json.loads((ROOT/'Design/Reading.json').read_text(encoding='utf-8')):
    bring(name,'StudySeat',False)
