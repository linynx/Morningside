"""Run with UE Python in Campus. All input textures already belong to the native project."""
import unreal as u

root = "/Game/Station48"
assets, edit = u.EditorAssetLibrary, u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
assets.make_directory(root)

class Material:
    def __init__(self, name):
        path = root + "/" + name
        if assets.does_asset_exist(path):
            self.m = u.load_asset(path)
            edit.delete_all_material_expressions(self.m)
        else:
            self.m = tools.create_asset(name, root, u.Material, u.MaterialFactoryNew())
        self.y = -1100

    def node(self, cls, **props):
        n = edit.create_material_expression(self.m, getattr(u, "MaterialExpression" + cls), -1480, self.y)
        self.y += 196
        for k, v in props.items():
            n.set_editor_property(k, v)
        return n

    def channel(self, name, n):
        assert edit.connect_material_property(n, "", getattr(u.MaterialProperty, "MP_" + name)), name

    def custom(self, title, dim, body, **args):
        pins = []
        for key in args:
            pin = u.CustomInput()
            pin.set_editor_property("input_name", key)
            pins.append(pin)
        n = self.node("Custom", description=title, inputs=pins, code=body,
                      output_type=getattr(u.CustomMaterialOutputType, "CMOT_FLOAT" + str(dim)))
        n.set_editor_property("material_expression_editor_x", -680)
        for key, v in args.items():
            assert edit.connect_material_expressions(v, "", n, key), key
        return n

    def sample(self, texture, uv, kind="COLOR"):
        n = self.node("TextureSample", texture=texture,
                      sampler_type=getattr(u.MaterialSamplerType, "SAMPLERTYPE_" + kind))
        assert edit.connect_material_expressions(uv, "", n, "UVs")
        return n

    def finish(self):
        edit.recompile_material(self.m)
        assert assets.save_loaded_asset(self.m, False)
        u.log("Station48 saved " + self.m.get_name())


def image(k):
    item = u.load_asset("/Game/Golden/Maps/" + k)
    assert item
    return item

m = Material("M_Station48")
m.m.set_editor_property("two_sided", True)
uv = m.node("TextureCoordinate")
kind = m.node("TextureCoordinate", coordinate_index=1)
color = m.node("VertexColor")
grain = m.custom("Stone UV", 2, "return p/195.;", p=uv)
stone = m.sample(image("concrete_color"), grain)
surface = m.custom("Cast concrete, glazed brick and tactile edge", 3, """
float k=round(f.x);
float value=clamp((g.g-.31)*1.84,-.35,.44);
float3 rgb=c.rgb;
float lod=1.-smoothstep(.19,1.6,length(fwidth(p)));
if (k==7.) {
    float row=floor(p.y/7.62);
    float2 cell=float2(p.x+row*7.62,p.y)/float2(15.24,7.62);
    float2 edge=(.5-abs(frac(cell)-.5))*float2(15.24,7.62);
    float joint=smoothstep(.04,.28,min(edge.x,edge.y));
    float tone=frac(sin(dot(floor(cell),float2(27.21,82.38)))*7294.);
    rgb*=lerp(.95,lerp(.41,.96+.08*tone,joint),lod);
}
if (k==8.) {
    float d=length(frac(p/5.08333)-.5);
    rgb*=1.+lod*(.11*(1.-smoothstep(.17,.26,d))-.27*(1.-smoothstep(.0,.06,abs(d-.25))));
}
if (k==4.) {
    float2 cut=(.5-abs(frac(p/60.96)-.5))*60.96;
    rgb*=1.-.28*(1.-smoothstep(.09,.39,min(cut.x,cut.y)))*lod;
}
return rgb*(1.+value*((k==4.||k==5.)?.86:(k==3.||k==6.)?0.:.16));
""", p=uv, c=color, f=kind, g=stone)
m.channel("BASE_COLOR", surface)
m.channel("ROUGHNESS", m.custom("Fired glaze and worn steel", 1, """
float k=round(f.x);
return saturate((k==1.?.275:(k==2.||k==7.)?.235:k==4.?.52:.76)+.18*(g.g-.3));
""", f=kind, g=stone))
m.channel("METALLIC", m.custom("Rail steel", 1, "return round(f.x)==1.?.55:0.;", f=kind))
m.channel("NORMAL", m.custom("Tile bevel and raised dots", 3, """
float k=round(f.x);
float2 n=float2(ddx(g.g),ddy(g.g))*.045;
if (k==7.) {
    float row=floor(p.y/7.62);
    float2 cell=float2(p.x+row*7.62,p.y)/float2(15.24,7.62);
    float2 d=frac(cell)-.5;
    n+=.32*sign(d)*(1.-smoothstep(.08,.44,(.5-abs(d))*float2(15.24,7.62)));
}
if (k==8.) {
    float2 d=frac(p/5.08333)-.5;
    n+=d*2.85*(1.-smoothstep(.19,.28,length(d)));
}
return normalize(float3(n*(1.-smoothstep(.24,1.9,length(fwidth(p)))),1.));
""", f=kind, p=uv, g=stone))
m.channel("EMISSIVE_COLOR", m.custom("Tube lighting and station bounce", 3, """
float k=round(f.x);
return a.rgb*(k==3.?5.7:k==6.?1.1:.12*smoothstep(24.,310.,-pos.z));
""", a=surface, f=kind, pos=m.node("WorldPosition")))
m.finish()
