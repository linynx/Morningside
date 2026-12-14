"""Build the native Low Plaza surfaces in UE 5.8. Only writes /Game/Plaza46."""
import hashlib
from pathlib import Path
import unreal as u

root = "/Game/Plaza46"
art = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve().parents[1] / "plaza46"
assets, edit = u.EditorAssetLibrary, u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
assets.make_directory(root)


def scan(key, digest, compression, srgb):
    name = "T_Granite46_" + key
    path = root + "/" + name
    src = art / ("granite_" + key + ".jpg")
    if not assets.does_asset_exist(path):
        assert hashlib.sha256(src.read_bytes()).hexdigest() == digest, str(src)
        task = u.AssetImportTask()
        for k, v in dict(filename=str(src), destination_path=root, destination_name=name,
                         automated=True, replace_existing=False, save=True).items():
            task.set_editor_property(k, v)
        tools.import_asset_tasks([task])
        if not assets.does_asset_exist(path):
            sources = list(task.get_editor_property("imported_object_paths"))
            assert len(sources) == 1 and sources[0].startswith(root + "/")
            assert assets.rename_asset(sources[0].split(".")[0], path)
    texture = u.load_asset(path)
    assert texture
    texture.set_editor_property("compression_settings", getattr(u.TextureCompressionSettings, "TC_" + compression))
    texture.set_editor_property("srgb", srgb)
    texture.set_editor_property("never_stream", True)
    assert assets.save_loaded_asset(texture, False)
    return texture


# CC0 photo scan https://polyhaven.com/a/granite_tile_03 (2K, DirectX normals).
albedo = scan("diff", "afb8a91d3f8d9a091698285025b50dfa46e4dd27c4f55645ed458dbf68ac302c", "DEFAULT", True)
relief = scan("nor_dx", "be1caa102e2187549415ab71f7614751d082375b32b7b441eb2ddb895122c96a", "NORMALMAP", False)
grain = scan("rough", "a96689e55c4e08b8a610cd8181134e9f357cc1ac5db62c72d501545a25ef7622", "MASKS", False)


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
        u.log("Plaza46 saved " + self.m.get_name())


# UV0 is unwrapped grain space in metres. UV1 is aligned to a wall or plaza.
# UV2 stores finish and elevation. UV3 stores the individual slab bounds.
stone = Material("M_Mineral46")
uv, align, tag, edges = (stone.node("TextureCoordinate", coordinate_index=i) for i in range(4))
scan_uv = stone.custom("Reject the six tile borders", 2, """
float2 p = p0 * .834;
float2 f = abs(frac(p * float2(3,2)+.5)-.5);
// Hide the original mortar in a staggered second sample of the same slab.
return p + (min(f.x,f.y)<.031 ? float2(.487,.287) : float2(0.,0.));
""", p0=uv)
color = stone.sample(albedo, scan_uv)
normal = stone.sample(relief, scan_uv, "NORMAL")
rough = stone.sample(grain, scan_uv, "MASKS")
wide = stone.custom("Aggregate drift", 2, "return q*.236;", q=uv)
rock = stone.sample(u.load_asset("/Game/Golden/Maps/concrete_color"), wide)
stone.channel("BASE_COLOR", stone.custom("Dressed blocks, copings and drip edges", 3, """
float2 p = at.xy;
float z = meta.y;
float k = meta.x;
float3 base = dye.rgb;
float v = dot(fleck.rgb,float3(2.25,5.89,1.39));
float broad = clamp(silt.g*5.6-.82,-.47,.59);
float mat = 1.+clamp(v-1.,-.84,1.22)*.30 + broad*.095;
float occ = 1.;
if (k<1.5) {
    // Edge of a single stone, continuous around the real 8 x 9 mm bevel.
    float join = min(bounds.x, bounds.y-bounds.x);
    float heel = min(.128-p.y,.453+p.y);
    float margin = min(heel,join);
    float dirt = exp2(-max(margin,0.)*50.);
    float polish = exp2(-abs(p.y+.034)*16.);
    occ *= 1.-dirt*(.30-.16*broad);
    occ *= 1.-.34*exp2(-abs(.124-p.y)*40.);
    occ *= 1.-.15*exp2(-abs(p.y+.45)*36.)+.056*polish;
    occ *= 1.-.13*exp2(-abs(p.x)*.75)*step(4.25,z)*step(z,5.66);
    base *= lerp(float3(1.,.99,.97),float3(.978,.997,1.019),smoothstep(5.55,6.24,z));
} else if(k<2.5) {
    occ = .98;
} else if(k<3.5) {
    // Long horizontal granite courses. Stagger vertical joints and add
    // a little residual water staining immediately below the coping.
    float row = (z-.05)/.644;
    float2 cell = float2(p.x/1.84+floor(row)*.47,row);
    float2 d = abs(frac(cell+.5)-.5)*float2(1.84,.644);
    float seam = min(d.x,d.y);
    float pix = min(.008,max(.0005,fwidth(seam)*.47));
    occ *= .85+.15*smoothstep(.003-pix,.004+pix,seam);
    occ *= 1.-.15*exp2(-55.*seam);
    float2 block = floor(cell);
    float seed = frac(dot(frac(block*float2(.7313,.071)),block.yx+14.73));
    occ *= .916+seed*.131;
    occ *= 1.-(.18+.07*broad)*exp2(-abs(6.64-z)*5.);
} else if(k<4.5) {
    // Large, low-contrast Jura pavers with warm mineral inclusions.
    float2 joint = abs(frac((p-float2(0.,-30.))*float2(1./.91,1./.99)+.5)-.5);
    float d = min(joint.x,joint.y);
    float px = clamp(fwidth(d)*.50,.0004,.009);
    occ *= .70+.30*smoothstep(.001-px,.003+px,d);
    mat = .976+.078*broad+.049*(v-1.);
    if (abs(p.x)<1.42 && abs(p.y+34.95)<1.63) {
        // The McKim memorial is flush with the sloping plaza.
        float2 q = p+float2(0.,34.95);
        float bed = q.y+.134*q.x+.046*sin(q.x*4.6+q.y*2.31)+.014*broad;
        base = float3(.321,.242,.191);
        occ = 1.-.26*exp2(-abs(bed-.39)*15.)-.16*exp2(-abs(bed-1.26)*30.);
        float edge = min(1.42-abs(q.x),1.63-abs(q.y));
        mat = .969+.38*(v-1.)+.122*broad;
        if(edge<.013) {base=float3(.57,.48,.39); mat=1.;}
    }
} else if(k<5.5 || k>6.5) {
    // Rain and recessed corners under the portico. Preserve the clock's
    // actual direct shadows. No painted-on sunshine or specular highlights.
    float ledge = min(abs(z-19.76),min(abs(z-22.93),abs(z-25.95)));
    float band = min(abs(z-9.07),ledge);
    float trickle = .64+.18*sin(p.x*13.1)+.08*sin(p.x*28.68+z*.3)+.21*broad;
    occ *= 1.-(.33*trickle)*exp2(-band*3.8);
    occ *= 1.-.13*exp2(-abs(z-9.12)*1.7);
    mat = .949+.066*broad+.08*(v-1.);
    if(k<5.5) {
        float y=(z-9.02)/.538;
        float2 grid=float2(p.x/1.227+.5*floor(y),y);
        float2 d=abs(frac(grid+.5)-.5)*float2(1.227,.538);
        float seam=min(d.x,d.y);
        occ*=1.-.163*exp2(-seam*96.);
    }
} else {
    float vein=sin(12.*z+2.*sin(p.x*6.3)+broad*.91);
    base *= lerp(float3(1.,1.,1.),float3(1.,.87,.81),smoothstep(.4,.97,vein));
    mat = .95+.088*broad+.08*(v-1.);
}
return max(.003, base*mat*occ);
""", at=align, meta=tag, dye=stone.node("VertexColor"), bounds=edges, fleck=color, silt=rock))
stone.channel("NORMAL", stone.custom("Sanded aggregate", 3, """
float strength = meta.x>3.5 ? .17 : .46;
return normalize(float3(fine.xy*strength,1.));
""", fine=normal, meta=tag))
stone.channel("ROUGHNESS", stone.custom("Foot traffic", 1, """
float abrasion = meta.x<1.5 ? .143*exp2(-abs(at.y+.06)*9.) : 0.;
return clamp(.78+(rgh.r-.9)*1.47-abrasion,.48,.93);
""", meta=tag, at=align, rgh=rough))
stone.channel("SPECULAR", stone.node("Constant", r=.31))
stone.finish()
# The ten pairs of polygonal inlays in the export are the actual surface
# boundaries. Compute full, half and cut bricks continuously across their
# triangles. The 2026 CUFO photographs show diagonal bonds in the broad bands.
brick = Material("M_Pine46")
uv, tag = (brick.node("TextureCoordinate", coordinate_index=i) for i in (1, 2))
blade = brick.custom("Herringbone, perimeter closers and running bond", 4, """
float2 p = float2(plan.x,-plan.y);
float2 local = float2(p.x-9.1*round(p.x/9.1),abs(p.y-30.)-4.95);
float2 delta = abs(local)-float2(0.,.21);
bool north = delta.y > delta.x;
float rim = max(delta.x,delta.y);
bool grid = abs(p.x)<22.5 && tag.x<10.5;
bool old = abs(p.x)<2.31 && p.y>32.45 && p.y<37.46;
float2 map = grid ? (north ? local : local.yx) : p;
bool wide = grid && rim>2.5;
float inset = (wide ? 4.24 : 2.28)-rim;
bool chevron = wide && inset>.071 && inset<.789;
float scale = .071;
float2 q = (grid ? float2(map.x, inset) : map)/scale;
if (old) q *= 1.08;
if (chevron) q = float2(p.x+p.y,p.y-p.x)*(.70710678/scale);
float2 tile = floor(q);
float2 at = frac(q);
if (chevron) {
    float lane = tile.x+tile.y;
    lane -= 6.*floor(lane/6.);
    if(lane>=3.) {
        tile.y -= lane-3.;
        at = float2(at.y+lane-3.,at.x);
    } else {
        tile.x -= lane;
        at.x += lane;
    }
} else {
    float phase = frac(.5*tile.y)*1.5;
    tile.x=floor((q.x+phase)/3.)*3.-phase;
    at.x=q.x-tile.x;
}
float2 dist = min(at,float2(3.,1.)-at)*scale;
float d=min(dist.x, dist.y);
float3 hash=frac(tile.xyx*float3(.10313,.10301,.0973));
hash+=dot(hash,hash.yzx+33.33);
float2 rnd=frac((hash.xx+hash.yz)*hash.zy);
float pixel=clamp(max(length(ddx(p)),length(ddy(p))),.00015,.24);
float joint=1.-smoothstep(.0016-pixel*.49,.0027+pixel*.49,d);
float bevel=1.-smoothstep(.0014,.0054,d);
float wear = .86+(.19*rnd.y+.094*rnd.x);
float3 terracotta=lerp(float3(.173,.057,.039),float3(.275,.091,.062),rnd.x);
terracotta*=float3(.915+.17*rnd.y, .83+.29*rnd.y, .86+.29*rnd.y);
if(old)terracotta*=float3(.81,.789,.763);
float drift = clamp(detail.g*6.4-.91,-.62,.85);
terracotta *= wear*(.97+.178*drift+.095*clamp(fine.g*8.3-.78,-.8,1.4));
terracotta += (.003 + .017*max(0.,drift))*bevel;
float3 mortar = lerp(float3(.059,.038,.026),float3(.178,.129,.108),.625+.30*drift);
float lod = smoothstep(.012,.088,pixel);
float3 tint = lerp(terracotta,mortar,joint);
tint = lerp(tint, float3(.201,.072,.051)*(.98+.12*drift),lod*.81);
if(grid && !wide && !old && inset>.625) {
    // A narrower inside border leaves a light centre in each frame.
    tint=lerp(tint,float3(.413,.369,.301)*(.968+.064*drift),smoothstep(.625,.637,inset));
    bevel=0.;
}
return float4(tint, (1.-lod)*(bevel+.10*(1.-wear)));
""", plan=uv, tag=tag,
    detail=brick.sample(u.load_asset("/Game/Golden/Maps/concrete_color"), brick.custom("Kiln haze",2,"return q*.7;",q=uv)),
    fine=brick.sample(albedo, brick.custom("Fireclay grit",2,"return q*1.76;",q=uv)))
brick.channel("BASE_COLOR", brick.custom("Brick colour",3,"return pattern.rgb;",pattern=blade))
brick.channel("ROUGHNESS", brick.custom("Mortar",1,"return .676+.184*saturate(pattern.a);",pattern=blade))
brick.channel("NORMAL", brick.custom("Millimetre rounded arrises",3,"""
float2 a=ddx(plan), b=ddy(plan);
float2 h=float2(ddx(pattern.a),ddy(pattern.a));
float det=a.x*b.y-b.x*a.y;
float2 grad=(h.x*float2(b.y,-b.x)+h.y*float2(-a.y,a.x))*sign(det)/max(.000000002,abs(det));
return normalize(float3(clamp(grad*.00133,-.39,.39),1.));
""", pattern=blade,plan=uv))
brick.channel("SPECULAR",brick.node("Constant",r=.24))
brick.finish()
u.log("Plaza46 materials ready")
