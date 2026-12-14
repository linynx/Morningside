import unreal as u
import time, os, json, traceback
D = os.path.dirname(os.path.abspath(__file__))
def note(*args):
    line=" ".join(map(str,args))
    u.log("MVP "+line)
    with open(os.path.join(D,"character.log"),"a") as f: f.write(line+'\n')
def prop(obj,k):
    try: return obj.get_editor_property(k)
    except: return getattr(obj,k,None)
def words(obj):
    return [e for e in dir(obj) if not e.startswith('_') and not hasattr(u.Object,e)]
e=u.EditorAssetLibrary
mh=u.get_editor_subsystem(u.MetaHumanCharacterEditorSubsystem)
note('methods',[s for s in words(mh) if 'blend' in s or 'face' in s or 'body' in s or 'skin' in s or 'portrait' in s])
for name in ['Bo','Mateo','Aera','Aoi']:
    original=e.load_asset('/MetaHumanCharacter/Optional/Presets/'+name)
    if not original:continue
    p=e.duplicate_asset('/MetaHumanCharacter/Optional/Presets/'+name,'/Game/Test/'+name)
    if not p:continue
    if not mh.try_add_object_to_edit(p):continue
    try:
        c=list(mh.get_face_model_coefficients(p))
        ls=mh.get_face_landmarks(p)
        body=mh.get_body_constraints(p)
        note(name,len(c),len(ls),str(p.skin_settings.skin)[:315])
        data=dict(name=name,face=c,landmarks=[[float(v.x),float(v.y),float(v.z)] for v in ls],body=[str(v) for v in body],skin=str(p.skin_settings),eyes=str(p.eyes_settings),head=str(p.head_model_settings),slots=str(p.internal_collection.default_instance.get_slot_selection_data()))
        with open(os.path.join(D,name+'.json'),'w') as f:json.dump(data,f)
    finally:
        mh.remove_object_to_edit(p)
note('Measurements complete')
