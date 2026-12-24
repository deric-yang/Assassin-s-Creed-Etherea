"""Run from level.py. Stage the same timber modules as the editable Blender source."""
from placement import Scheme,store,describe,EFFECTS
import math,functools,ward_roofs
plan=Scheme(town)
store(plan)
@functools.lru_cache(None)
def model(key):return load('/Game/River/Kit/SM_'+key)
@functools.lru_cache(None)
def surface(key):return load('/Game/River/Surfaces/M_'+key)
def setp(o,**opts):
    for key,val in opts.items():o.set_editor_property(key,val)
    return o
pitch=model('SlopeContact')
assert pitch.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
shape('WeatherSlope',(0,0,0),(1,1,1),None,mesh=pitch,block=True,folder='Physics',hidden=True)
summit=model('RidgeContact')
assert summit.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
shape('RidgeWalks',(0,0,0),(1,1,1),None,mesh=summit,block=True,folder='Physics',hidden=True)
fen=model('FenContact')
assert fen.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
shape('FenWalks',(0,0,0),(1,1,1),None,mesh=fen,block=True,folder='Physics',hidden=True)
def copse(group,key,rows,solid=False):
    # Static draw batches only. Quest meshes, moving pieces, climbable
    # triangles and breakable garden plots keep their original actors.
    p=rows[0]['p']
    a=actor(u.RiverCopse,p,rot(),key+' '+str(len(rows)),group)
    c=a.get_component_by_class(u.InstancedStaticMeshComponent)
    c.set_static_mesh(cube if solid else model(key))
    if solid:
        c.set_collision_profile_name('BlockAll')
        c.set_collision_enabled(u.CollisionEnabled.QUERY_AND_PHYSICS)
        a.set_actor_hidden_in_game(True)
        setp(c,visible=False,affect_distance_field_lighting=False,visible_in_ray_tracing=False)
        c.set_cast_shadow(False)
    elif key in ('Shale','Limestone','CloudSpur') or key.startswith('RidgeFoot'):
        assert c.get_editor_property('static_mesh').get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        c.set_collision_profile_name('BlockAll')
        c.set_collision_enabled(u.CollisionEnabled.QUERY_AND_PHYSICS)
    else:
        c.set_collision_profile_name('NoCollision')
        c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    transforms=[]
    for item in rows:
        q=u.Transform()
        q.set_editor_property('translation',v(item['p']))
        q.set_editor_property('rotation',rot(item['yaw'],item.get('pitch',0),item.get('roll',0)).quaternion())
        q.set_editor_property('scale3d',u.Vector(*item['size' if solid else 'scale']))
        transforms.append(q)
    c.add_instances(transforms,False,True,False)
    assert c.get_instance_count()==len(rows)
    return a,c

# Pre-group the new outer banks. The first row below assigns each group's
# ordinary material overrides and bounds, so both code paths stay in step.
batch={}
hulls={}
for row in plan.things:
    if row['folder'].startswith(('Scree/','Fen/Wood','Fen/Border','Fen/Lane','Fen/Fallow','Fen/Weeds','Fen/Rushes','Fen/Orchard','Fen/Ends','Fen/Rims')):
        k=(row['folder'],row['mesh'],row['cull'],row['shadow'],row['p'][1]<0)
        batch.setdefault(k,[]).append(row)
for row in plan.solids:
    if row['name'] in ('Copse_Trunk','Copse_Outcrop','Copse_Fence','Copse_Hedge','Copse_Hay'):
        hulls.setdefault((row['name'],row['p'][1]<0),[]).append(row)
u.log_warning('BIAN dykes %d in %d foliage groups and %d in %d barriers'%(sum(map(len,batch.values())),len(batch),sum(map(len,hulls.values())),len(hulls)))
for i,obj in enumerate(plan.things):
    key=obj['mesh']
    if key in ward_roofs.SETS.values() and obj['folder'] in ('Courts','Beyond the walls'):
        pitch_name='Pitch'+key
        cap=model(pitch_name)
        assert cap.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        shape(pitch_name+' '+str(i+1),obj['p'],obj['scale'],None,obj['yaw'],mesh=cap,block=True,folder='Physics/Courts',hidden=True)
    rows=batch.get((obj['folder'],key,obj['cull'],obj['shadow'],obj['p'][1]<0))
    if rows:
        if rows[0] is not obj:continue
        a,component=copse('River/'+obj['folder'],key,rows)
        if obj['cull']:
            distance=int(100*obj['cull'])
            component.set_cull_distances(int(.89*distance),distance)
    else:
        a=shape(key+' '+str(i+1),obj['p'],obj['scale'],None,obj['yaw'],obj['pitch'],obj['roll'],
                mesh=model(key),block=key=='FenInlet',folder='River/'+obj['folder'])
        component=a.static_mesh_component
    if obj['folder']=='Courtyard trees':
        a.set_editor_property('tags',['SharedBed'])
    elif obj['folder']=='Plantings/Shared':
        a.set_editor_property('tags',['InsideBed'])
    if key=='ShadowStand':
        a.set_editor_property('tags',['Garden_'+key])
    if key in ('CopperCarp','ReedCarp','FishHanger'):
        component.set_mobility(u.ComponentMobility.MOVABLE)
        a.set_editor_property('tags',['Garden_'+key])
    if key in ('CornWheel','Sill','GateTies','Hoist','Toll','ClothBoat'):
        component.set_mobility(u.ComponentMobility.MOVABLE)
        a.set_editor_property('tags',['Race_'+key])
    if key in ('DyeSlabs','Leat','LeatBridges'):
        for slot in range(component.get_num_materials()):
            if component.get_material(slot).get_name()=='M_Gritstone':
                component.set_material(slot,surface('RainStone'))
                u.log('BIAN rain cut '+key+' '+str(slot))
    tabs={}
    # Paved courts have no per-sett edge UVs. Use world space and the
    # full-height shelter atlas for these slabs and the mountain galleries.
    if key.startswith('Precinct') or key=='TerraceWays':
        tabs.update(M_Gritstone='PilgrimStone')
    # The lighter repairs and cut verges need the same scale of wear
    # as the blue paving. Avoid bright blank squares along the towpath.
    if key=='PuntWalk':tabs.update(M_Grey='PilgrimStone')
    if key in ('Headwaters','EasternEscarpment','WesternEscarpment','ScreeEast','ScreeWest'):
        for mat in ('Laurel','Moss','Brick','Haze'):
            tabs['M_'+mat]='RiverHills'
    if key in ('RidgeSoil','OrchardRidge'):
        for mat in ('Laurel','KilnMoss','Stone','Verdure','Ivy'):
            tabs['M_'+mat]='WesternFlank'
    if key in ('Leat','LeatBridges','WheelFrame','DyeSlabs','DyeMill','SedgeBank'):
        tabs.update(M_Stone='WaterMark',M_Grey='WaterSalt',M_Brick='WaterShadow')
    if key in ('BarleyWatch','HeronWatch','FenSteps','FenCottage','ReedBarn',
                'SilkBower','HollowReed','FeatherPitch','LarkRest'):
        tabs.update(M_Elm='WetElm',M_Timber='WetOak',M_Gritstone='PilgrimStone')
    if key in ('PeonyRill','FishBank','WheelFrame','CornWheel','Hoist','Sill','ClothBoat','WillowKnot'):
        tabs.update(M_Elm='WetElm',M_Timber='WetOak',M_Oak='WetElm')
    if key in ('SilkBower','HollowReed','FeatherPitch','LarkRest'):
        tabs.update(M_Oak='WetElm',M_Straw='RushMat')
    if key in ('FenCottage','ReedBarn'):
        tabs.update(M_Straw='RushMat',M_Bamboo='RushMat',M_Reed='RushMat')
    if obj['folder'].startswith('Fen/'):
        tabs['M_ClayField']='Furrow'
        if key in ('ReedFence','Sheaves','PassBeacon'):
            tabs.update(M_Elm='WetElm',M_Timber='WetOak',M_Oak='WetElm',M_Gritstone='PilgrimStone',M_Straw='RushMat')
        if key in ('Limestone','Shale'):
            tabs.update(M_Gritstone='WesternFlank',M_Stone='WesternFlank',M_KilnMoss='WesternFlank')
        if key=='SownGrain':tabs.update(M_Bud='FenCorn',M_Straw='FenHeads')
        if key=='ColeFlower':tabs.update(M_Green='FenOil',M_Kerria='FenFlower')
        if key=='MarshFlax':tabs.update(M_Willow='FenDeep',M_Cloud='FenFlax')
        if key=='FenGrass':
            tabs.update(M_Bud='FenMoss',M_Green='FenMoss',M_Cloud='FenPollen',M_Kerria='FenPollen')
        if key=='ReedPlumes':
            tabs.update(M_Reed='FenRush',M_Green='FenRush',M_Straw='FenRush',M_Cream='FenFluff',M_Cloud='FenFluff')
        if key=='ReedLip':tabs.update(M_Elm='WetElm',M_Timber='WetOak',M_Gritstone='PilgrimStone')
    if tabs:
        for slot in range(component.get_num_materials()):
            old=component.get_material(slot).get_name()
            if old in tabs:component.set_material(slot,surface(tabs[old]))
    if key=='MillLeat':component.set_material(0,surface('MillGlass'))
    if key in EFFECTS or key in ('Reach','MillLeat'):setp(component,disallow_nanite=True)
    if key in EFFECTS or not obj['shadow']:
        component.set_cast_shadow(False)
        setp(component,affect_distance_field_lighting=False,visible_in_ray_tracing=False)
    if obj['cull']>0 and not rows:setp(component,ld_max_draw_distance=obj['cull']*100)
    if key in ('LadleSpill','Cinders','Vapour','Drift','Ritual','Leaves') or key.startswith('Falls'):setp(component,bounds_scale=1.731)
for q in plan.solids:
    rows=hulls.get((q['name'],q['p'][1]<0))
    if rows:
        if q is rows[0]:copse('Physics/Outer trails',q['name'],rows,True)
        continue
    shape(q['name'],q['p'],q['size'],None,q['yaw'],block=True,folder='Physics/Details',hidden=True)
# A visible overcast dome is captured by the skylight. One source of cool, soft illumination.
cloud=shape('Rain cloud ceiling',(0,0,0),(8000,8000,8000),surface('Monsoon'),mesh=load('/Engine/BasicShapes/Sphere.Sphere'),block=False,folder='Light')
cloud.static_mesh_component.set_cast_shadow(False)
cloud.set_editor_property('tags',['RiverSky'])
cloud.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
f.set_mobility(u.ComponentMobility.MOVABLE)
setp(cloud.static_mesh_component,affect_distance_field_lighting=False,visible_in_ray_tracing=False,disallow_nanite=True)

sun.set_actor_rotation(rot(153,-31),True)
d=sun.light_component
setp(d,intensity=3.461,light_source_angle=11.4,atmosphere_sun_light=True,
     dynamic_shadow_distance_movable_light=6100.,dynamic_shadow_cascades=3,
     shadow_bias=.47,shadow_slope_bias=.39,shadow_sharpen=.064,
     contact_shadow_length=.046,volumetric_scattering_intensity=.46)
d.set_light_color(u.LinearColor(1.,.835,.634))
setp(sky.light_component,intensity=1.651,real_time_capture=True,lower_hemisphere_is_black=False)
sky.light_component.set_light_color(u.LinearColor(.749,.888,.954))
air=atmos.get_component_by_class(u.SkyAtmosphereComponent)
setp(air,mie_scattering_scale=.024,mie_anisotropy=.651,sky_luminance_factor=u.LinearColor(.737,.869,.956,1.))
setp(f,fog_density=.152,fog_height_falloff=.239,start_distance=373.,fog_max_opacity=.996,
     fog_inscattering_luminance=u.LinearColor(.421,.562,.605,1.),
     directional_inscattering_luminance=u.LinearColor(.133,.173,.191,1.),directional_inscattering_exponent=2.12,
     enable_volumetric_fog=True,volumetric_fog_scattering_distribution=.227,volumetric_fog_distance=7199,
     volumetric_fog_extinction_scale=1.432,volumetric_fog_albedo=u.Color(166,184,193,255))
post=actor(u.PostProcessVolume,(0,0,-6),name='Wet spring',folder='Light')
setp(post,unbound=True,priority=12.)
t=post.get_editor_property('settings')
def control(**values):
    for k,v in values.items():
        t.set_editor_property('override_'+k,True)
        t.set_editor_property(k,v)
control(auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,
        auto_exposure_apply_physical_camera_exposure=False,auto_exposure_bias=-.747,
        white_temp=6780.,white_tint=.002,
        color_saturation=u.Vector4(.897,.803,.853,.861),
        color_contrast=u.Vector4(.964,.967,.962,.954),
        color_gamma=u.Vector4(1.004,1.018,1.017,1.024),
        color_offset=u.Vector4(.00211,.00368,.00431,0.),
        vignette_intensity=.286,bloom_intensity=.397,bloom_threshold=1.06,
        scene_fringe_intensity=.079,lens_flare_intensity=0.,
        motion_blur_amount=.0,film_grain_intensity=.0,
        ambient_occlusion_intensity=1.16,ambient_occlusion_radius=146.,
        screen_space_reflection_quality=72.,screen_space_reflection_intensity=91.,screen_space_reflection_max_roughness=.612)
post.set_editor_property('settings',t)
for j,l in enumerate(plan.lights):
    a=actor(u.PointLight,l['p'],name='Lantern pool '+str(j+1),folder='Light/Lamps')
    c=a.light_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_cast_shadows(False)
    setp(c,intensity_units=u.LightUnits.LUMENS,intensity=float(l['lumens'])*.173,attenuation_radius=100*l['radius'],
         source_radius=21.,soft_source_radius=17.,use_temperature=True,temperature=l['temperature']+191.,
         volumetric_scattering_intensity=.18,max_draw_distance=4100.,max_distance_fade_range=1050.,
         specular_scale=.77,indirect_lighting_intensity=.36)
    if 'colour' in l:c.set_light_color(u.LinearColor(*l['colour']))
# Broad sources sit outside the three openings. No changes to global exposure.
def spill(name,p,yaw,pitch,w,h,reach,lm,colour,shadow=False):
    a=actor(u.RectLight,p,rot(yaw,pitch),name=name,folder='Light/Soft reflections')
    c=a.light_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_cast_shadows(shadow)
    setp(c,intensity_units=u.LightUnits.LUMENS,intensity=float(lm),attenuation_radius=100*reach,
         source_width=w,source_height=h,barn_door_angle=73.,barn_door_length=22.,
         volumetric_scattering_intensity=.23,max_draw_distance=3250.,max_distance_fade_range=1120.,
         specular_scale=.83,indirect_lighting_intensity=.356)
    c.set_light_color(u.LinearColor(*colour))
spill('Garden opening',(-24.69,15.318,2.82),-76,-24,326.,133.,6.41,163.,(.562,.816,1.),True)
spill('Rain opening',(-19.161,11.426,2.373),176,-18,154.,216.,5.73,68.,(.644,.807,.932))
spill('Silk screen bounce',(-24.617,10.575,2.423),43,-23,147.,96.,4.21,66.,(1.,.716,.529))
spill('Water reflection',(-25.341,16.491,4.132),58,-72,234.,192.,5.38,99.,(.703,.896,1.))
# Rain light reaches the book piles past the paper windows. Keep the
# candles local so the red lamp store and the food hall have dark corners.
spill('Bookroom dawn',(-65.135,-121.93,4.749),-118,-23,337.,147.,9.28,562.,(.582,.801,.914),True)
spill('Brush against paper',(-71.265,-133.987,5.214),123,-27,285.,131.,8.39,306.,(1.,.734,.473))
spill('Western desks',(-81.259,-125.238,4.218),-16,-23,244.,123.,6.974,411.,(.628,.814,.999))
spill('Drying leaves',(-52.332,-127.946,3.273),178.,-12,264.,174.,9.419,321.,(.522,.737,.923),True)
spill('Private copy',(-57.399,-122.094,2.923),144,-29,84.,116.,3.92,59.,(1.,.783,.531))
spill('Zither shadow',(-88.271,-126.311,4.36),-114,-32,266.,156.,7.871,344.,(.644,.804,.895))
spill('Southern couch',(-79.117,-92.76,3.14),-42,-29,137.,92.,5.67,124.,(1.,.649,.387))
spill('Flour on the table',(-154.166,-56.117,10.876),96,-24,186.,213.,8.218,325.,(.612,.785,.921))
spill('Lacquer cabinet',(-119.18,-126.44,19.721),-159,-39,163.,93.,5.06,174.,(.62,.839,1.))
spill('Cinnabar and gold',(-109.23,-128.775,20.72),-146,-28,283.,156.,8.235,338.,(.616,.801,.976))
spill('White daylight',(-116.427,-43.567,7.174),-116,-31,311.,168.,9.675,636.,(.628,.847,.994),True)
spill('Lotus shadow',(-116.791,-59.48,9.998),69,-17,344.,188.,9.831,501.,(.637,.793,.893))
spill('Nave doors',(-115.31,-84.33,13.648),-107,-33,399.,257.,10.221,636.,(.58,.816,.946))
spill('Lamp reflected on the beams',(-116.08,-91.343,13.54),-92,41,361.,188.,7.757,514.,(1.,.512,.186))
# Cool breaks between the eaves and a red reflection under the bridge.
spill('Overcast on the first stair',(-34.43,-33.16,9.461),7,-57,366.,403.,10.87,276.,(.575,.769,.831),True)
spill('High court opening',(-46.794,-34.448,10.52),15,-62,411.,295.,9.12,452.,(.607,.801,.867))
spill('Scarlet silk',(-40.36,-36.053,6.057),82,-17,123.,93.,4.36,68.,(1.,.098,.029))
spill('Lantern glass',(-40.75,-30.721,6.02),-73,-46,114.,87.,4.15,66.,(1.,.145,.052))
# Light spills through the skylight, off the vault water and along the open gallery.
spill('Gallery rain',(-47.349,10.834,6.094),72,-78,291.,167.,7.18,132.,(.587,.819,.956),True)
spill('North flag',(-47.274,4.837,2.949),77,-26,258.,116.,5.17,91.,(.646,.808,.889))
spill('Courtyard wash',(-47.526,18.831,3.566),-86,-40,267.,136.,6.12,106.,(.535,.804,.897))
spill('Wheel mist',(-55.566,21.642,3.528),7,-26,386.,174.,7.459,151.,(.419,.713,.856))
spill('Paddles',(-54.992,26.912,2.908),179,-46,157.,209.,5.01,188.,(.534,.793,.839))
spill('Wheel lamp',(-54.793,29.474,1.811),-141,-21,112.,181.,5.187,85.,(1.,.447,.218))
spill('Outlet',(-55.356,40.047,2.471),-116,-78,215.,165.,6.343,107.,(.535,.714,.793))
spill('Crimson bounce',(-50.981,7.053,2.529),-177,-33,99.,126.,3.13,29.,(1.,.129,.035))
spill('Ember paper',(-44.492,15.548,2.414),3,-36,91.,97.,3.31,26.,(1.,.123,.028))
spill('Cask reflection',(-52.201,15.543,2.729),-31,-15,152.,106.,4.52,49.,(.689,.842,.915))
spill('Wet wheel rim',(-43.108,13.252,2.584),148,-17,167.,106.,4.38,55.,(.682,.826,.865))
spill('Cloth reflection',(-43.53,27.279,2.701),133,-31,133.,82.,3.79,51.,(.689,.791,.89))
spill('Water through the arch',(-50.873,39.887,1.949),121,-62,283.,195.,5.193,119.,(.589,.794,.864))
# Under the Peony Shed, cool rain light meets hot lacquer and paper.
spill('Linen bounce',(35.478,-41.762,2.186),-90,-22,403.,151.,5.79,128.,(.978,.553,.221))
spill('Masks',(43.429,-41.524,2.392),90,-36,175.,87.,3.754,78.,(1.,.611,.451))
spill('Kettle',(26.712,-41.681,2.478),90,-31,177.,87.,3.66,89.,(1.,.754,.592))
spill('Festival key',(35.63,-73.472,4.836),-89,-26,441.,173.,8.306,769.,(.987,.801,.659),True)
spill('Silk rim',(31.339,-74.773,4.085),-59,-34,187.,136.,6.722,386.,(.894,.704,.532))
spill('Toss',(40.241,-74.212,3.793),-104,-27,178.,158.,5.432,312.,(.894,.753,.647))
spill('Crowd glint',(33.661,-73.616,3.713),114,-29,305.,163.,8.087,288.,(1.,.641,.393))
spill('Watchers',(40.172,-73.686,3.114),73,-18,216.,152.,7.143,199.,(.978,.688,.462))
spill('High line',(34.14,-70.26,9.302),-70,-47,367.,294.,9.48,472.,(.529,.767,.897),True)
spill('Awning rim',(35.78,-74.893,7.815),-91,-58,578.,227.,10.365,732.,(.973,.782,.587),True)
spill('Peony leaf',(35.79,-80.342,2.083),-91,57,187.,68.,6.868,72.,(1.,.29,.147))
spill('Drum',(29.283,-75.63,4.02),-46,-29,87.,109.,5.46,161.,(1.,.416,.175))
spill('Streamer',(42.722,-75.618,4.393),-151,-31,99.,117.,5.91,186.,(1.,.293,.144))
spill('Gathering',(35.87,-67.378,6.623),-91,-57,307.,143.,9.769,217.,(.461,.71,.884))
for side in (-1.,1.):
    spill('High wire '+str(int(side)),(35.8+side*8.471,-70.497,8.403),-90,-23,284.,212.,6.17,222.,(.847,.729,.554))
spill('Tally rack',(32.06,-55.728,3.836),-83,-43,287.,118.,5.877,214.,(.999,.671,.463))
spill('Red side',(26.87,-54.227,3.632),58,-29,216.,179.,6.83,145.,(.756,.878,.97))
spill('Blue side',(45.12,-54.227,3.632),58,-29,216.,179.,6.83,133.,(.756,.878,.97))
spill('Net',(33.221,-53.347,6.96),13,-26,256.,156.,9.2,297.,(.998,.836,.617))
spill('Loam',(46.194,-55.217,6.3),163,-36,411.,344.,13.27,476.,(.551,.734,.813))
u.log('BIAN dressed '+str(describe(plan)))
