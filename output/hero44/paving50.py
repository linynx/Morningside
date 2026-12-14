"""UE Python. Material for the Broadway roadbed, curb returns and concrete flags."""
import unreal as u

lib = u.EditorAssetLibrary
edit = u.MaterialEditingLibrary
folder = "/Game/Broadway50"
name = "M_Paving50"
lib.make_directory(folder)
mat = lib.load_asset(folder + "/" + name) if lib.does_asset_exist(folder + "/" + name) else (
    u.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, u.Material, u.MaterialFactoryNew()))
edit.delete_all_material_expressions(mat)
mat.set_editor_property("two_sided", True)
row = 0

def node(kind, **kwargs):
    global row
    n = edit.create_material_expression(mat, getattr(u, "MaterialExpression" + kind), -1470, row)
    row += 195
    for field, value in kwargs.items():
        n.set_editor_property(field, value)
    return n

def channel(prop, dim, body, **terms):
    pins = []
    for key in terms:
        pin = u.CustomInput()
        pin.set_editor_property("input_name", key)
        pins.append(pin)
    n = node("Custom", description="Broadway " + prop, inputs=pins, code=body,
             output_type=getattr(u.CustomMaterialOutputType, "CMOT_FLOAT" + str(dim)))
    n.set_editor_property("material_expression_editor_x", -650)
    for k, v in terms.items():
        assert edit.connect_material_expressions(v, "", n, k)
    assert edit.connect_material_property(n, "", getattr(u.MaterialProperty, "MP_" + prop))

def sample(name, normal=False):
    texture = lib.load_asset("/Game/Golden/Maps/" + name)
    assert texture
    return node("TextureSample", texture=texture,
                sampler_type=getattr(u.MaterialSamplerType, "SAMPLERTYPE_" + ("NORMAL" if normal else "COLOR")))

data = node("TextureCoordinate", coordinate_index=1)
color = node("VertexColor")
uv = node("TextureCoordinate")
channel("BASE_COLOR", 3, """
float k=round(f.x);
float2 m=t*2.08;
float2 tile=m/1.524;
float2 joint=min(frac(tile),1.-frac(tile))*152.4;
float sharp=1.-smoothstep(.19,2.8,length(fwidth(m))*100.);
float tone=frac(52.982*frac(dot(floor(tile),float2(.06711,.005835))));
float noise=saturate((stone.g-.285)*1.68+.55);
float grit=clamp(tar.g*8.,.26,1.9);
float broad=clamp(.74+grain.g, .61,1.33);
float3 rgb=c.rgb;
if(k==0.) {
    // Asphalt. Attenuate the road-polishing effect in distant pixels.
    float edge=1.-smoothstep(.02,1.2,f.y);
    float wheel=abs(abs(m.x+141.45+.0026*(m.y+490.))-9.16);
    float trail=1.-smoothstep(.15,.72,abs(wheel-1.56));
    rgb*=lerp(.86,1.1,noise)*lerp(1.,grit,.54)*broad*(1.-.15*trail-.29*edge);
} else if(k==1.) {
    float seam=1.-smoothstep(.21,.7,min(joint.x,joint.y));
    float edge=1.-smoothstep(.01,.27,f.y);
    rgb*=lerp(.67,1.23,noise)*(.92+.16*tone)*broad*(1.-.55*seam*sharp-.2*edge);
} else if(k==2.) {
    rgb*=lerp(.69,1.25,noise)*broad;
} else if(k==3.) {
    rgb*=lerp(.46,1.85,leaf.g*3.3)*broad;
} else if(k==4.||k==5.) {
    float tear=smoothstep(.19,.32,noise*.66+grit*.16);
    rgb*=lerp(.22,1.,lerp(.87,tear,sharp))*lerp(.81,1.12,noise);
} else if(k==6.) {
    float dome=length(frac(m/.051)-.5);
    rgb*=lerp(.92,1.16,noise)*(1.+.18*sharp*(1.-smoothstep(.15,.26,dome)));
}
return clamp(rgb,.005,.91);
""", t=uv, f=data, c=color, stone=sample("concrete_color"), tar=sample("asphalt_color"),
        grain=node("TextureSample", texture=lib.load_asset("/Game/Golden/Maps/concrete_color"),
                   const_coordinate=2), leaf=sample("grass_color"))
channel("ROUGHNESS", 1, "return saturate((f.x==0.?.84:.78)+(g.g-.3)*.18);", f=data, g=sample("concrete_color"))
channel("NORMAL", 3, """
float2 v=f.x<.5?road.xy*.77:stone.xy*.64;
if(round(f.x)==1.){
    float2 q=frac(t*2.08/1.524)-.5;
    v+=.22*sign(q)*(1.-smoothstep(.13,.83,(.5-abs(q))*152.4));
}
if(round(f.x)==6.){
    float2 b=frac(t*2.08/.051)-.5;
    v+=b*2.7*(1.-smoothstep(.17,.28,length(b)));
}
return normalize(float3(v,1.));
""", t=uv, f=data, road=sample("asphalt_normal",True), stone=sample("concrete_normal",True))
edit.recompile_material(mat)
assert lib.save_loaded_asset(mat, False)
u.log("Paving50 saved")
