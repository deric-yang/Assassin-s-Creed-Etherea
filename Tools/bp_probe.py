"""Build a small stock Character Blueprint. Verify that the event graph runs without editor scripts."""
import unreal as u,sys,traceback,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
report=ROOT/'QA/Blueprint'
def save(name,obj):(report/name).write_text(json.dumps(obj,indent=1,ensure_ascii=False),encoding='utf8')
def api():
    names=['BlueprintGraphEditor','BlueprintEditorLibrary','BlueprintGraphPin','EdGraphPinType','K2Node','K2Node_Event',
           'K2Node_CallFunction','K2Node_IfThenElse','EdGraphNode','K2Node_VariableGet','K2Node_VariableSet','K2Node_CustomEvent',
           'KismetMathLibrary','MathLibrary','KismetStringLibrary','KismetSystemLibrary','SlateFontInfo','Canvas','AssetTools','Blueprint',
           'InputLibrary','PlayerController','BlueprintFunctionLibrary','Pawn','EngineBlueprintLibrary','UserWidget','LevelEditorSubsystem']
    info={}
    for name in names:
        obj=getattr(u,name,None)
        if obj:info[name]={k:(getattr(obj,k).__doc__ or '')[:2800] for k in dir(obj) if k[0]!='_'}
    info['types']=[k for k in dir(u) if 'BlueprintGraph' in k or 'WidgetBlueprint' in k]
    save('api.json',info)
api()
L=u.BlueprintEditorLibrary;B=u.BlueprintGraphEditor;E=u.EditorAssetLibrary
A=u.get_editor_subsystem(u.EditorActorSubsystem)
u.EditorLoadingAndSavingUtils.new_blank_map(False)
reference='/Game/Testing/BP_Proof'
i=0
while E.does_asset_exist(reference+str(i)):i+=1
reference+=str(i)
bp=L.create_blueprint_asset_with_parent(reference,u.Character)
assert bp
e=B.get_graph_editor(L.find_event_graph(bp))
assert e
e.add_member_variable('Steps',L.get_basic_type_by_name('int'),'0')
e.add_member_variable('Running',L.get_basic_type_by_name('bool'),'true')
e.add_member_variable('TimeAt',L.get_basic_type_by_name('real'),'0.0')
e.add_member_variable('Destination',L.get_struct_type(u.Vector.static_struct()))
e.add_member_variable('Observer',L.get_object_reference_type(u.CameraActor))
L.set_blueprint_variable_instance_editable(bp,'Steps',True)
L.compile_blueprint(bp)
data={}
def test(n,key):
    assert n,key
    data[key]={'name':n.get_name(),'title':L.get_node_title(n)}
    def pin(p):
        return str(p.get_pin_name()),str(p.get_pin_type_display_string()),str(p.get_pin_value())
    data[key].update(inputs=[pin(p) for p in L.list_input_pins(n)],outputs=[pin(p) for p in L.list_output_pins(n)])
    save('probe.json',data)
    return n
def call(s):return test(e.add_call_function_node('/Script/Engine.'+s),s)
tick=test(L.add_event_override(bp,'ReceiveTick',u.IntPoint(0,300)),'Tick')
begin=test(L.add_event_override(bp,'ReceiveBeginPlay',u.IntPoint(0,0)),'Begin')
move=call('Pawn.AddMovementInput')
fw=call('Actor.GetActorForwardVector')
msg=call('KismetSystemLibrary.PrintString')
get_step=test(e.add_get_member_variable_node('Steps'),'Get')
set_step=test(e.add_set_member_variable_node('Steps'),'Set')
plus=call('KismetMathLibrary.Add_IntInt')
def wire(a,b):
    assert a.is_valid() and b.is_valid(),(a,b)
    assert a.try_create_connection(b),(a,b)
wire(L.find_then_pin(tick),L.find_execute_pin(move))
wire(L.find_output_pin(fw,'ReturnValue'),L.find_input_pin(move,'WorldDirection'))
assert L.find_input_pin(move,'ScaleValue').set_pin_value('1.0')
assert L.find_input_pin(move,'bForce').set_pin_value('true')
wire(L.find_then_pin(move),L.find_execute_pin(set_step))
wire(L.find_output_pin(get_step,'Steps'),L.find_input_pin(plus,'A'))
assert L.find_input_pin(plus,'B').set_pin_value('1')
wire(L.find_output_pin(plus,'ReturnValue'),L.find_input_pin(set_step,'Steps'))
wire(L.find_then_pin(begin),L.find_execute_pin(msg))
assert L.find_input_pin(msg,'InString').set_pin_value('BIAN PROOF START')
for nd,x,y in [(begin,0,0),(tick,0,460),(msg,530,-40),(fw,0,722),(move,484,460),(get_step,748,772),(plus,1076,715),(set_step,1432,460)]:
    L.set_node_pos(nd,u.IntPoint(x,y))
testValue=call('KismetMathLibrary.EqualEqual_IntInt')
branch=test(e.add_branch_node(),'Branch')
here=call('Actor.K2_GetActorLocation')
describe=call('KismetStringLibrary.Conv_VectorToString')
display=call('KismetSystemLibrary.PrintString')
close=call('KismetSystemLibrary.QuitGame')
wire(L.find_output_pin(set_step,'Output_Get'),L.find_input_pin(testValue,'A'))
assert L.find_input_pin(testValue,'B').set_pin_value('127')
wire(L.find_output_pin(testValue,'ReturnValue'),L.find_condition_pin(branch))
wire(L.find_then_pin(set_step),L.find_execute_pin(branch))
wire(L.find_output_pin(here,'ReturnValue'),L.find_input_pin(describe,'InVec'))
wire(L.find_output_pin(describe,'ReturnValue'),L.find_input_pin(display,'InString'))
wire(L.find_then_pin(branch),L.find_execute_pin(display))
wire(L.find_then_pin(display),L.find_execute_pin(close))
for nd,x,y in [(testValue,1710,762),(branch,2022,455),(here,2037,1034),(describe,2390,995),(display,2690,422),(close,3247,452)]:
    L.set_node_pos(nd,u.IntPoint(x,y))
L.compile_blueprint(bp)
bad=e.list_nodes_with_errors()
warn=e.list_nodes_with_warnings()
assert not bad,bad
assert E.save_loaded_asset(bp,False)
cls=L.generated_class(bp)
a=A.spawn_actor_from_class(cls,u.Vector(-1200,0,105))
a.set_editor_property('auto_possess_player',u.AutoReceiveInput.PLAYER0)
a.get_editor_property('character_movement').set_editor_property('max_walk_speed',312.)
a.mesh.set_skeletal_mesh_asset(u.load_asset('/Game/River/People/FerryRunner/SK_FerryRunner'))
a.mesh.set_relative_location_and_rotation(u.Vector(0,0,-91),u.Rotator(yaw=-90),False,True)
a.mesh.override_animation_data(u.load_asset('/Game/River/People/FerryRunner/Moves/FerryRunnerJog'),True,True,0.,1.)
a.set_editor_property('Steps',0);a.set_actor_label('Courier')
floor=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,-50))
floor.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube.Cube'))
floor.set_actor_scale3d(u.Vector(240,120,1))
A.spawn_actor_from_class(u.PlayerStart,u.Vector(-1200,-660,108))
A.select_nothing()
W=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert u.EditorLoadingAndSavingUtils.save_map(W,'/Game/Testing/L_Proof')
data['status']=dict(errors=len(bad),warnings=len(warn),class_path=cls.get_path_name(),step=a.get_editor_property('Steps'))
save('probe.json',data)
u.log('BIAN PROOF '+str(data['status']))
