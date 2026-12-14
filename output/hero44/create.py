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
def start():
    e=u.EditorAssetLibrary
    path="/Game/Hero/MC_Lin"
    mh=u.get_editor_subsystem(u.MetaHumanCharacterEditorSubsystem)
    note('Starting',mh)
    if os.environ.get("MORNINGSIDE_EPIC_RIG") != "1":
        raise RuntimeError("This build sends the character to Epic. Set MORNINGSIDE_EPIC_RIG=1 only to opt in.")
    if e.does_asset_exist(path) or e.does_asset_exist("/Game/MetaHumans/MC_Lin/BP_MC_Lin"):
        raise RuntimeError("Existing character found. Use a fresh Studio for a new build.")
    p=e.duplicate_asset("/MetaHumanCharacter/Optional/Presets/Mateo",path)
    if not p: raise RuntimeError("Local MetaHuman preset was not found")
    note("Asset",p.get_name(),p.has_high_resolution_textures,words(p))
    col=p.internal_collection
    instance=col.default_instance
    slots=instance.get_slot_selection_data()
    note("Selected",slots)
    note("instance",words(instance))
    if 'Outfits' not in str(slots):
        item=e.load_asset("/MetaHumanCharacter/Optional/Clothing/WI_DefaultGarment")
        key=col.try_add_item_from_wardrobe_item("Outfits",item)
        note("Setting garment",instance.try_add_slot_selection(u.MetaHumanPipelineSlotSelection(slot_name="Outfits",selected_item=key)))
    # Use one student, with a short side fringe and no facial hair.
    for slot in ["Beard","Mustache"]:
        instance.set_single_slot_selection(slot,u.MetaHumanPaletteItemKey())
    hair=e.load_asset("/MetaHumanCharacter/Optional/Grooms/Bindings/Hair/WI_Hair_S_SideSweptFringe")
    hk=col.try_add_item_from_wardrobe_item("Hair",hair)
    if hk: instance.set_single_slot_selection("Hair",hk)
    brows=e.load_asset("/MetaHumanCharacter/Optional/Grooms/Bindings/Eyebrows/WI_Eyebrows_M_FlatThick")
    key=col.try_add_item_from_wardrobe_item("Eyebrows",brows)
    if key: instance.set_single_slot_selection("Eyebrows",key)
    if not mh.try_add_object_to_edit(p):raise RuntimeError("Cannot edit character")
    cons=list(mh.get_body_constraints(p))
    measurements={'Height':186.5,'Chest':97.5,'Waist':77.,'Hip':94.,'Neck':38.3,'Thigh':52.4,'Across Shoulder':36.,'Fat':-1.04,'Masculine/Feminine':-1.15,'Muscularity':-.32}
    for c in cons:
        c.is_active=str(c.name) in measurements
        if c.is_active:c.target_measurement=measurements[str(c.name)]
    mh.set_body_constraints(p,cons)
    mh.commit_body_state(p)
    note('Frame',[(str(c.name),round(c.target_measurement,1)) for c in mh.get_body_constraints(p)])
    basis=[]
    for key in ["Bo","Aoi","Aera","Mateo"]:
        with open(os.path.join(D,key+'.json')) as f:basis.append(json.load(f)['face'])
    coeff=list(mh.get_face_model_coefficients(p))
    assert len(coeff)==1397 and coeff[0]==22
    off=1
    for patch in range(22):
        count=int(coeff[off+8])
        assert all(int(row[off+8])==count for row in basis)
        mix=(.28,.30,.23,.19)
        if patch in (5,6,7,8):mix=(.30,.26,.33,.11)
        if patch in (4,13):mix=(.21,.28,.24,.27)
        if patch in (9,10,14,15,20,21):mix=(.12,.32,.31,.25)
        if patch in (16,17,18):mix=(.23,.30,.19,.28)
        # Each region has its own local frame. Normalize the quaternion after interpolation.
        for k in range(off,off+9+count):
            if k==off+8:continue
            coeff[k]=sum(w*row[k] for w,row in zip(mix,basis))
        norm=sum(x*x for x in coeff[off+1:off+5])**.5
        for k in range(off+1,off+5):coeff[k]/=norm
        if patch in (14,15,20,21):coeff[off+5]*=.976
        if patch==13:coeff[off+7]+=.115
        if patch in (17,18):coeff[off+6]-=.105
        off+=9+count
    assert off==len(coeff)
    mh.set_face_model_coefficients(p,coeff)
    marks=mh.get_face_landmarks(p)
    changes={}
    for left,right,dx,dy,dz in [(22,18,.095,.035,.07),(44,20,.035,.018,.105),
          (51,35,.04,.015,.08),(52,36,-.01,.02,.075),(53,37,.025,0.,-.025),
          (10,26,.04,.025,.055),(1,28,-.23,.035,0.),(2,29,-.165,.01,-.05),
          (48,32,.055,.025,.064),(63,43,-.105,.025,0.)]:
        if len(marks)>max(left,right) and abs(marks[left].x+marks[right].x)<.51 and abs(marks[left].z-marks[right].z)<.65:
            changes[left]=u.Vector(-dx,dy,dz)
            changes[right]=u.Vector(dx,dy,dz)
    if abs(marks[64].x)<.27 and marks[64].y>13.: changes[64]=u.Vector(0,.14,.035)
    mh.translate_face_landmarks(character=p,landmark_indices=list(changes),deltas=list(changes.values()))
    mh.commit_face_state(p)
    note("Edited landmarks",list(changes))
    reference=e.load_asset("/MetaHumanCharacter/Optional/Presets/Bo")
    mh.commit_eyes_settings(p,reference.eyes_settings)
    note('Regions',off,len(mh.get_face_landmarks(p)))
    skin=reference.skin_settings
    props=skin.skin
    props.u=.208
    props.v=.265
    props.roughness=1.035
    props.face_texture_index=23
    skin.skin=props
    mh.commit_skin_settings(p,skin)
    note("Save original model",e.save_loaded_asset(p,False))

    if not mh.can_build_meta_human(p):
        if not p.has_high_resolution_textures:
            request=u.MetaHumanCharacterAutoRiggingRequestParams()
            request.blocking=True
            request.report_progress=False
            request.rig_type=u.MetaHumanRigType.JOINTS_ONLY
            note("Starting Epic auto-rig for MC_Lin")
            mh.request_auto_rigging(character=p,params=request)
            note("Auto-rig request returned")
            e.save_loaded_asset(p,True)
            req=u.MetaHumanCharacterTextureRequestParams()
            req.blocking=True
            req.report_progress=False
            note("Request character textures")
            mh.request_texture_sources(character=p,params=req)
            note("Texture result",p.has_high_resolution_textures)
            if p.has_high_resolution_textures: e.save_loaded_asset(p,False)
    note("Game assembly available",mh.can_build_meta_human(p))
    note("Ready",mh.can_build_meta_human(p))
    if not mh.can_build_meta_human(p): raise RuntimeError('Rig not ready for assembly')
    settings=u.MetaHumanCharacterEditorBuildParameters()
    settings.pipeline_type=u.MetaHumanDefaultPipelineType.OPTIMIZED
    settings.pipeline_quality=u.MetaHumanQualityLevel.HIGH
    settings.absolute_build_path='/Game/MetaHumans'
    settings.common_folder_path='/Game/MetaHumans/Common'
    settings.enable_wardrobe_item_validation=True
    note("Game build",settings)
    try:
        mh.build_meta_human(character=p,params=settings)
    except RuntimeError as exc:
        # UE 5.8 raises VM warnings about two legacy rig reroutes at the
        # end of the assembly. Verify the result in the asset registry,
        # then recompile the runtime blueprint and check it in -game.
        if "Cannot break link" not in str(exc): raise
        note("Rig diagnostics",str(exc))
    note("Save generated assets", e.save_directory('/Game/MetaHumans',False,True))
    pending=[pkg for pkg in u.EditorLoadingAndSavingUtils.get_dirty_content_packages() if pkg.get_path_name().startswith('/Game/MetaHumans/')]
    note('Pending generated packages',len(pending))
    if pending: note("Saved packages",u.EditorLoadingAndSavingUtils.save_packages(pending,False))
    paths=e.list_assets('/Game/MetaHumans',True,False)
    bps=[s for s in paths if '/BP_' in s and not '/Common/' in s]
    note('Assets',len(paths),bps)
    e.save_directory('/Game/MetaHumans',True,True)
    bp=e.load_asset('/Game/MetaHumans/MC_Lin/BP_MC_Lin')
    if not bp: raise RuntimeError("Character Blueprint missing")
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    e.save_loaded_asset(bp,False)
    note("Runtime class",e.load_blueprint_class('/Game/MetaHumans/MC_Lin/BP_MC_Lin'))
    note("Build finished")
    mh.remove_object_to_edit(p)
start()
