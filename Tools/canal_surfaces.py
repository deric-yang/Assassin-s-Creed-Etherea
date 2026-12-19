"""Keep every live, wave-displaced material in phase on a single import."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import unreal as u
import current,leat_surface,lifted_water,tide_surface,swimmer_surface
import river_fields
river_fields.prepare('T_WaterAir')
current.water()
leat_surface.canal()
lifted_water.cut()
swimmer_surface.cut()
tide_surface.make()
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
