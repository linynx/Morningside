"""Run with UE Python in Campus. All input textures already belong to the native project."""
import unreal as u

root = "/Game/Field47"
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
        u.log("Field47 saved " + self.m.get_name())


def image(k):
    item = u.load_asset("/Game/Golden/Maps/" + k)
    assert item
    return item


def matt(m, r):
    m.channel("ROUGHNESS", m.node("Constant", r=r))
    m.channel("SPECULAR", m.node("Constant", r=.216))


# Both sides of a thin blade scatter light towards the sky. UV0.y stores its
# real elevation in cm, allowing no hard cut as CPU-managed patches are reused.
b = Material("M_Blade47")
b.m.set_editor_property("two_sided", True)
bc = b.node("VertexColor")
b.channel("BASE_COLOR", bc)
b.channel("NORMAL", b.custom("Leaf plane", 3, "return float3(0.,0.,which);", which=b.node("TwoSidedSign")))
b.channel("WORLD_POSITION_OFFSET", b.custom("Breeze and projected density", 3, """
float2 p = pos.xy;
float height = max(0., blade.y);
float fade = smoothstep(465.,810.,length(eye.xyz-pos.xyz));
float wind = sin(dot(p,float2(.038,.021)) + now*2.36 + blade.x*.6) +
             .41*sin(dot(p,float2(-.026,.019))-now*1.42);
return float3(float2(.071,.032)*wind*height*(1.-fade),-fade*height);
""", blade=b.node("TextureCoordinate"), now=b.node("Time"), eye=b.node("CameraPositionWS"),
    pos=b.node("WorldPosition")))
matt(b, .92)
b.finish()

# Re-use the CC0 dry grass scan for microstructure and shade variations only.
# Two incommensurate UV transforms, then broad local wear and faint mower tracks.
g = Material("M_Lawn47")
uv = g.node("TextureCoordinate")
plan = g.custom("Short cut", 2, "return q*1.17;", q=uv)
coarse = g.custom("Turning cut", 2, "return float2(q.x*.413+q.y*.36,q.y*.413-q.x*.36);", q=uv)
drift = g.custom("Soil and irrigation", 2, "return q*.042;", q=uv)
g.channel("BASE_COLOR", g.custom("Lawn and worn margins", 3, """
float path = abs(p.x);
float center = 1.-step(5.,path);
float v = dot(fine.rgb,float3(.83,2.85,.82));
float tone = clamp(v*.72+.28*crossCut.g*4.22,.12,2.42);
float l = clamp(ground.g*6.06-.94,-.63,.88);
float crop = sin(1.85*p.x+.16*sin(p.y*.55)+.06*sin(p.x*3.));
float mow = lerp(.051,.027,center)*crop;
float border = lerp(min(abs(path-8.55),abs(path-43.05)),max(0.,min(4.10-path,min(-p.y-27.33,87.92+p.y))),center);
float worn = 1.-smoothstep(0.,.28,border);
float field = sin(p.y*.881+p.x*.919)*.036+sin(p.x*1.73+p.y*.067)*.023;
float3 grass = lerp(float3(.077,.131,.025),float3(.046,.103,.019),center);
grass += (l*.51+worn*.58+max(0.,field)*1.6)*float3(.054,.034,.012);
float shade = 1. + .71*(tone-1.) + mow + .19*l + field;
float falloff = 1.-.36*exp2(-max(0.,border)*12.);
return max(.005,grass*shade*falloff);
""",
    p=uv, fine=g.sample(image("grass_color"), plan), crossCut=g.sample(image("grass_color"), coarse),
    ground=g.sample(image("concrete_color"), drift)))
g.channel("NORMAL", g.custom("Compressed stems", 3, "return normalize(float3(n.xy*.66,1.));",
                              n=g.sample(image("grass_normal"), plan, "NORMAL")))
matt(g, .93)
g.finish()

# The black hexagonal setts flank Butler Lawn and continue on College Walk.
# Nearest hex in two rectangular sublattices. Compute in a continuous campus
# frame, avoiding the rotation at triangle seams in the generic projection.
h = Material("M_Hex47")
uv = h.node("TextureCoordinate")
scatter = h.custom("Exposed aggregate", 2, "return q*1.63;", q=uv)
silt = h.custom("Water stains", 2, "return q*.176;", q=uv)
pattern = h.custom("Grey hexagonal paving and joint recess", 4, """
float2 uv = p/.185;
float2 cell = float2(1.,1.73205081);
float2 a = (frac(uv/cell+.5)-.5)*cell, b = (frac(uv/cell)-.5)*cell;
float2 localP = dot(a,a)<dot(b,b)?a:b;
float2 tile = round(2.*(uv-localP)/cell);
float3 hash3 = frac(tile.xyx * float3(.1031,.103,.0973));
hash3 += dot(hash3,hash3.yzx+33.33);
float2 r = frac((hash3.xx+hash3.yz)*hash3.zy);
float2 k = abs(localP);
float edge = (.5 - max(k.x,dot(k,float2(.5,.8660254))))*.185;
float d = clamp(max(length(ddx(p)),length(ddy(p))),.0003,.25);
float micro = clamp((aggregate.g-.08)*18.,-.685,.945);
float stain = clamp((broad.g-.14)*5.,-.556,.8);
float cut = 1.-smoothstep(.0012-d*.41,.0025+d*.41,edge+.00037*micro);
float lip = (1.-smoothstep(.0013,.0055,edge));
float mult = .926 + .131*r.x+.048*r.y + micro*.28 + stain*.095;
float3 base = lerp(float3(.138,.141,.144),float3(.092,.096,.097),r.y)*mult;
float traffic=abs(abs(p.x)-6.);
float dark = step(p.y,-26.)*step(-87.9,p.y);
float soil = max(exp2(-abs(abs(p.x)-7.75)*4.5),exp2(-abs(abs(p.x)-4.25)*17.))*dark;
float bands = smoothstep(.008,.056,d);
float3 grit=lerp(base*(1.+.19*lip),float3(.025,.025,.022)*(1.+stain*.4),cut);
grit = lerp(grit,float3(.111,.115,.119)*(1.+micro*.18+stain*.10),bands*.895);
grit *= 1.+dark*.051*exp2(-traffic*2.)-.31*soil;
return float4(grit,(lip+.25*cut)*(1.-bands));
""", p=uv, aggregate=h.sample(image("asphalt_color"), scatter), broad=h.sample(image("concrete_color"), silt))
h.channel("BASE_COLOR", h.custom("Charcoal", 3, "return pat.rgb;", pat=pattern))
h.channel("NORMAL", h.custom("Bevel and aggregate", 3, """
float2 a=ddx(p), b=ddy(p);
float2 z=float2(ddx(pat.a),ddy(pat.a));
float det=a.x*b.y-b.x*a.y;
float2 slope=(z.x*float2(b.y,-b.x)+z.y*float2(-a.y,a.x))*sign(det)/max(.000000002,abs(det));
return normalize(float3(clamp(slope*.002,-.43,.43)+n.xy*.41,1.));
""", pat=pattern, p=uv, n=h.sample(image("asphalt_normal"), scatter, "NORMAL")))
matt(h, .79)
h.finish()
u.log("Field47 materials ready")
