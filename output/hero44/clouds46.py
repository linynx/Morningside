"""Daylight sky in the native game, preserving the original night and sun model."""
from pathlib import Path
import hashlib
import unreal as u

root = "/Game/Plaza46"
project = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
e, m = u.EditorAssetLibrary, u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
e.make_directory(root)

# CC0 Kloofendal 48d Partly Cloudy (Pure Sky). The scan is lighting reference
# only. No geography or terrain from the capture location enters the scene.
if not e.does_asset_exist(root+"/Sky46"):
    path = project.parents[1]/"plaza46/Sky46.hdr"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == "3061c00a16ecae748e84fd6c44c04804f539c118bb66325db858bad87b11bf88"
    job = u.AssetImportTask()
    for k, v in dict(filename=str(path), destination_path=root, destination_name="Sky46",
                     automated=True, replace_existing=False, save=True).items():
        job.set_editor_property(k, v)
    tools.import_asset_tasks([job])
sky = e.load_asset(root+"/Sky46")
assert isinstance(sky, u.TextureCube), sky
sky.set_editor_property("max_texture_size", 1024)
assert e.save_loaded_asset(sky, False)
output = root+"/M_Air46"
if e.does_asset_exist(output):
    mat = e.load_asset(output)
else:
    mat = e.duplicate_asset("/Game/Dusk39/M_Horizon", output)
prop = u.MaterialProperty.MP_EMISSIVE_COLOR
source = m.get_material_property_input_node(mat, prop)
assert isinstance(source, u.MaterialExpressionCustom)
title = "Plaza daylight"
existing = source.get_editor_property("description") == title

# The top texel of the captured solar disk is at (2437,479) in a 4096 x 2048
# lat-long map. Register its heading to the scene instead of adding a second
# moving light to the sky. The source sun is attenuated before blending.
rotate = """
float3 d=-normalize(v.xyz);
float2 heading=normalize(sun.xy+float2(1.e-7,0.));
float2 local=float2(dot(d.xy,heading),dot(d.xy,float2(-heading.y,heading.x)));
float2 ref=float2(.562555,-.826760);
return float3(local.x*ref+local.y*float2(-ref.y,ref.x),max(.001,d.z));
"""
finish = """
float3 d=-normalize(v.xyz);
float h=sun.z;
float up=saturate(d.z);
float a=saturate(dot(d,normalize(sun.xyz)));
float3 rgb=max(float3(.001,.001,.001),sky.rgb);
float lum=dot(rgb,float3(.213,.715,.072));
float3 cloud=rgb*(1.76/(1.+.356*lum));
cloud=lerp(cloud,float3(.81,1.03,1.40),.18*exp2(-4.*up));
float natural=smoothstep(.082,.425,h)*smoothstep(.004,.18,up);
float disk=smoothstep(.971,.9999,a);
return lerp(previous.rgb,cloud,.927*natural*(1.-disk));
"""


def node(name, x, y, **kwargs):
    obj = m.create_material_expression(mat, getattr(u, "MaterialExpression"+name), x, y)
    for k, val in kwargs.items():
        obj.set_editor_property(k, val)
    return obj


def custom(name, body, y, **inputs):
    pins = []
    for key in inputs:
        pin = u.CustomInput()
        pin.set_editor_property("input_name", key)
        pins.append(pin)
    n = node("Custom", -561, y, code=body, description=name, inputs=pins,
             output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
    for key, obj in inputs.items():
        assert m.connect_material_expressions(obj, "", n, key)
    return n


if existing:
    source.set_editor_property("code", finish)
    tex = m.get_inputs_for_material_expression(mat, source)
    for item in tex:
        if isinstance(item, u.MaterialExpressionTextureSample):
            for vec in m.get_inputs_for_material_expression(mat, item):
                if isinstance(vec, u.MaterialExpressionCustom) and vec.get_editor_property("description") == "Register azimuth":
                    vec.set_editor_property("code", rotate)
else:
    vector = node("CameraVectorWS", -1860, 1650)
    solar = node("VectorParameter", -1860, 1880, parameter_name="SunAxis", default_value=u.LinearColor(1,1,1,1))
    aim = custom("Register azimuth", rotate, 1700, v=vector, sun=solar)
    cube = node("TextureSampleParameterCube", -1050, 2048, texture=sky, parameter_name="Cumulus",
                sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    assert m.connect_material_expressions(aim, "", cube, "UVs")
    final = custom(title, finish, 2210, previous=source, sky=cube, v=vector, sun=solar)
    assert m.connect_material_property(final, "", prop)
m.recompile_material(mat)
assert e.save_loaded_asset(mat, False)
u.log("Plaza46 saved " + output)
