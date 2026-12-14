"""Run in Campus with UE Python. Build only the north reading-room glazing."""
import unreal as u

assets = u.EditorAssetLibrary
edit = u.MaterialEditingLibrary
root = "/Game/Field47"
name = "M_Butler47"
assets.make_directory(root)
if assets.does_asset_exist(root + "/" + name):
    mat = u.load_asset(root + "/" + name)
    edit.delete_all_material_expressions(mat)
else:
    mat = u.AssetToolsHelpers.get_asset_tools().create_asset(name, root, u.Material, u.MaterialFactoryNew())
mat.set_editor_property("blend_mode", u.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property("two_sided", True)
mat.set_editor_property("shading_model", u.MaterialShadingModel.MSM_UNLIT)


def node(kind, x, y, **props):
    n = edit.create_material_expression(mat, getattr(u, "MaterialExpression" + kind), x, y)
    for key, value in props.items():
        n.set_editor_property(key, value)
    return n


def custom(x, y, label, dim, code, **args):
    pins = []
    for k in args:
        pin = u.CustomInput()
        pin.set_editor_property("input_name", k)
        pins.append(pin)
    n = node("Custom", x, y, description=label, inputs=pins, code=code,
             output_type=getattr(u.CustomMaterialOutputType, "CMOT_FLOAT" + str(dim)))
    for k, source in args.items():
        assert edit.connect_material_expressions(source, "", n, k)
    return n


# The export already contains three lights across each of the fifteen bays
# and real bronze latticework. Perturb reflection rays within the same cells.
# Light transmission is an artistic estimate. No painted or virtual interiors.
uv = node("TextureCoordinate", -1860, -120, coordinate_index=1)
eye = node("CameraVectorWS", -1860, 120)
night = node("ScalarParameter", -1490, 490, parameter_name="Night", default_value=0.0)
gain = node("ScalarParameter", -900, -250, parameter_name="Reflectance", default_value=0.21)
ray = custom(-1450, -145, "Slight bow between glazing bars", 3, """
float2 pane = floor(at.xy);
float2 local = frac(at.xy)-.5;
float2 salt = frac(pane * float2(.5337,.1061) + pane.yx * float2(.1731,.8472))-.5;
float3 n = normalize(float3(1., local*.011+salt*.024));
return reflect(-normalize(viewRay.xyz), n);
""", at=uv, viewRay=eye)
env = node("TextureSampleParameterCube", -1020, -570, parameter_name="Environment",
           texture=u.load_asset("/Engine/EngineResources/GrayTextureCube"),
           sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
assert edit.connect_material_expressions(ray, "", env, "UVs")
out = custom(-535, -285, "South Lawn reflected in the reading-room windows", 3, """
float edge = 1.-saturate(abs(viewRay.x));
float f = .38+.62*edge*edge*edge;
float outside = viewRay.x>0. ? 1. : .13;
return sky.rgb * float3(.90,.967,1.) * f * amount * outside;
""", sky=env, amount=gain, viewRay=eye)
alpha = custom(-580, 290, "Skylight contrast across the gallery", 1, """
float2 cell = abs(frac(at.xy)-.5);
float seal = smoothstep(.409,.495,max(cell.x,cell.y));
float glancing = 1.-saturate(abs(viewRay.x));
float base = viewRay.x>0. ? lerp(.764,.348,dusk) : .21;
return saturate(base + .108*seal + (1.-base)*glancing*glancing*glancing);
""", at=uv, viewRay=eye, dusk=night)
assert edit.connect_material_property(out, "", u.MaterialProperty.MP_EMISSIVE_COLOR)
assert edit.connect_material_property(alpha, "", u.MaterialProperty.MP_OPACITY)
edit.recompile_material(mat)
assert assets.save_loaded_asset(mat, False)
u.log("Field47 saved " + name)
