"""Import original front-facing service art for the ink interfaces."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from handscroll import load, root

assert load('T_Fisher',root/'SourceAssets'/'Handscroll'/'Fisher.png') == (1024,1536)
