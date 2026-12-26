"""Verify placed casts use only the common shader and the correct linear masks."""
from pathlib import Path
import sys, json, re
import unreal as u

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'Tools'))
from foundry_import import E, PATH, M


def check():
    keys = json.loads((ROOT/'Design/Foundry.json').read_text(encoding='utf8'))
    folders = sorted(p.name for p in (ROOT/'Content/River/Foundry').iterdir() if p.is_dir())
    material = E.load_asset(PATH+'M_Enamel')
    assert material
    checks = {}
    for key in folders:
        assert key in keys
        directory = PATH + key + '/'
        mesh = E.load_asset(directory+'SM_'+key)
        instance = E.load_asset(directory+'MI_'+key)
        assert mesh and len(mesh.static_materials) == 1 and instance and mesh.get_material(0) == instance, key
        assert instance.get_editor_property('parent') == material, key
        for param, kind in [('Patina','ORM'),('Pigment','Color'),('Relief','NormalGL')]:
            tex = M.get_material_instance_texture_parameter_value(instance, param)
            assert tex and tex.get_path_name().startswith(directory+kind+'_'), (key, param)
            if kind == 'ORM':
                assert not tex.get_editor_property('srgb')
                assert tex.get_editor_property('compression_settings') == u.TextureCompressionSettings.TC_MASKS
        retired = {}
        for path in E.list_assets(directory, False, False):
            obj = path.split('.')[0]
            if not re.fullmatch(re.escape(directory)+r'tripo_material_[0-9a-fA-F-]{36}', obj):
                continue
            used = [str(ref) for ref in E.find_package_referencers_for_asset(obj, True)]
            retired[obj] = used
        checks[key] = retired
    (ROOT/'QA/Eaves/Enamel.json').write_text(json.dumps(checks, indent=1), encoding='utf8')
    u.log_warning('BIAN ENAMEL checked %d mesh slots and their parent, ORM, normals and colour' % len(checks))


if __name__ == '__main__':
    check()
