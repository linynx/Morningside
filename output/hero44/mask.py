"""Build an independent outfit-specific body material, with the original uncovered skin shading."""
import unreal as u

e=u.EditorAssetLibrary
m=u.MaterialEditingLibrary
root='/Game/Movement'
e.make_directory(root)
original=e.load_asset('/Game/MetaHumans/MC_Lin/Body/Materials/MI_Body_Baked')
source=original.get_editor_property('parent')
chain=[]
while isinstance(source,u.MaterialInstanceConstant):
    chain.append(source)
    source=source.get_editor_property('parent')
assert isinstance(source,u.Material),source
u.log('MVP Body parent '+source.get_path_name())
mat=e.duplicate_asset(source.get_path_name().split('.')[0],root+'/M_CampusSleeves')
assert mat
attrs=mat.get_editor_property('use_material_attributes')
u.log('MVP Body attributes '+str(attrs))
mat.set_editor_property("blend_mode",u.BlendMode.BLEND_MASKED)
mat.set_editor_property("opacity_mask_clip_value",.5)
def expr(kind,x,**props):
    n=m.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,1350)
    for k,v in props.items(): n.set_editor_property(k,v)
    return n
def link(a,b,name=''):
    if not m.connect_material_expressions(a,'',b,name):raise RuntimeError(str((a,b,name)))
# Interpolate bind height, independent of crouching and the driver's pose.
# The generated garment already removes the upper thigh. Keep hands in their bind pose.
pos=expr('PreSkinnedPosition',-2300)
height=expr('ComponentMask',-2100,r=False,g=False,b=True,a=False)
link(pos,height)
surface=expr('VertexInterpolator',-1880)
link(height,surface)
border=expr('Subtract',-1670,const_b=78.)
link(surface,border,'A')
if attrs:
    prop=u.MaterialProperty.MP_MATERIAL_ATTRIBUTES
    old=m.get_material_property_input_node(mat,prop)
    # Rebuild attribute pins without altering the shared head material.
    split=expr('BreakMaterialAttributes',-1100)
    link(old,split)
    commit=expr('MakeMaterialAttributes',-500)
    names=m.get_material_expression_input_names(commit)
    u.log('MVP Pins '+str(names))
    mask_ok=False
    for name in names:
        t=str(name)
        if t.replace(' ','').lower()=='opacitymask' or '不透明度蒙版' in t or '不透明度遮罩' in t:
            link(border,commit,t)
            mask_ok=True
        else:
            if not m.connect_material_expressions(split,t,commit,t):
                u.log('MVP Unknown material pin '+t)
    if not mask_ok:
        raise RuntimeError('Opacity mask pin unavailable')
    assert m.connect_material_property(commit,'',prop)
else:
    assert m.connect_material_property(border,'',u.MaterialProperty.MP_OPACITY_MASK)
m.recompile_material(mat)
assert e.save_loaded_asset(mat,False)
for i,template in enumerate(reversed(chain)):
    new_parent=e.duplicate_asset(template.get_path_name().split('.')[0],root+'/MI_CampusSkinParent'+str(i))
    m.set_material_instance_parent(new_parent,mat)
    m.update_material_instance(new_parent)
    e.save_loaded_asset(new_parent,False)
    mat=new_parent
inst=e.duplicate_asset(original.get_path_name().split('.')[0],root+'/MI_CampusSleeves')
m.set_material_instance_parent(inst,mat)
m.update_material_instance(inst)
e.save_loaded_asset(inst,False)
u.log('MVP Bound outfit mask '+str(inst.get_editor_property('parent')))
