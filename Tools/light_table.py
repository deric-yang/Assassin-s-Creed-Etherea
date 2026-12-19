"""Common sky phase for thin film reflections, low mist and directional light pools."""
from surface_lib import *

def collection():
    path='/Game/River/Surfaces/MPC_Weather'
    if E.does_asset_exist(path):
        a=u.load_asset(path)
    else:
        factory=next(getattr(u,x) for x in dir(u) if x in ['MaterialParameterCollectionFactoryNew','MaterialParameterCollectionFactory'])
        a=T.create_asset('MPC_Weather',BASE,u.MaterialParameterCollection,factory())
    params=a.get_editor_property('scalar_parameters')
    if not params:
        p=u.CollectionScalarParameter()
        p.set_editor_property('parameter_name','Hour')
        p.set_editor_property('default_value',0.)
        a.set_editor_property('scalar_parameters',[p])
        assert E.save_loaded_asset(a,False)
    params=a.get_editor_property('scalar_parameters')
    assert str(params[0].get_editor_property('parameter_name'))=='Hour'
    return a

def phase(g):
    return g.make('CollectionParameter',collection=collection(),parameter_name='Hour')
