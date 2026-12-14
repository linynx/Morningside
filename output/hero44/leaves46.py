"""Run in the local Campus editor. Only the two leaf textures and materials are rebuilt."""
from pathlib import Path
import unreal as u


DEST = '/Game/Plaza46'
assets = u.EditorAssetLibrary
edit = u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
project = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
art = project.parents[1] / 'leaf-garden'
assets.make_directory(DEST)


def texture(name, source):
    # These locally drawn PNGs store *linear* premultiplied detail in R/B.
    # G is silhouette coverage. The PNG alpha is always one.
    path = DEST + '/' + name
    file = art / source
    assert file.is_file(), str(file)
    if not assets.does_asset_exist(path):
        task = u.AssetImportTask()
        for key, value in dict(filename=str(file), destination_path=DEST,
                               destination_name=name, automated=True,
                               replace_existing=False, save=True).items():
            task.set_editor_property(key, value)
        tools.import_asset_tasks([task])
        if not assets.does_asset_exist(path):
            # Some Interchange versions use the source stem as the asset name.
            made = list(task.get_editor_property('imported_object_paths'))
            assert len(made) == 1 and made[0].startswith(DEST + '/'), made
            assert assets.rename_asset(made[0].split('.')[0], path)
    t = assets.load_asset(path)
    assert t
    t.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_MASKS)
    t.set_editor_property('srgb', False)
    t.set_editor_property('never_stream', True)
    assert assets.save_loaded_asset(t, False)
    return t


broad = texture('T_Broad46', 'oak-fine.png')
cherry = texture('T_Cherry46', 'cherry.png')


def material(name, spray):
    path = DEST + '/' + name
    if assets.does_asset_exist(path):
        mat = assets.load_asset(path)
        edit.delete_all_material_expressions(mat)
    else:
        mat = tools.create_asset(name, DEST, u.Material, u.MaterialFactoryNew())
    assert mat
    mat.set_editor_property('two_sided', True)
    mat.set_editor_property('shading_model', u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    if spray:
        mat.set_editor_property('blend_mode', u.BlendMode.BLEND_MASKED)
        mat.set_editor_property('opacity_mask_clip_value', .465)
    y = -1200

    def node(cls, **props):
        nonlocal y
        n = edit.create_material_expression(mat, getattr(u, 'MaterialExpression' + cls), -1380, y)
        y += 208
        for prop, val in props.items():
            n.set_editor_property(prop, val)
        return n

    def wire(channel, n):
        assert edit.connect_material_property(n, '', getattr(u.MaterialProperty, 'MP_' + channel))

    def math_node(label, code, scalar=False, **inputs):
        pins = []
        for key in inputs:
            pin = u.CustomInput()
            pin.set_editor_property('input_name', key)
            pins.append(pin)
        n = node('Custom', description=label, inputs=pins, code=code,
                 output_type=u.CustomMaterialOutputType.CMOT_FLOAT1 if scalar
                 else u.CustomMaterialOutputType.CMOT_FLOAT3)
        n.set_editor_property('material_expression_editor_x', -620)
        for key, item in inputs.items():
            assert edit.connect_material_expressions(item, '', n, key)
        return n

    # Vertex paint is linear, including branch depth, species and tip exposure.
    pigment = node('VertexColor')
    uv = node('TextureCoordinate', coordinate_index=0)
    if spray:
        source = node('TextureObjectParameter', parameter_name='Sprig', texture=broad,
                      sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
        # The source is very detailed. At the default mip the projected blades
        # merged into solid lobes, especially under grazing light across Low.
        tex = math_node('Resolve individual leaves', """
return Texture2DSampleBias(stamp,stampSampler,st,-1.62).rgb;
""", stamp=source, st=uv)
        wire('OPACITY_MASK', math_node('Branch silhouette', """
float2 r = abs(st * 2. - 1.);
float edge = 1. - smoothstep(.91, .993, max(r.x,r.y));
float2 x = ddx(st), y = ddy(st);
float projection = 2.*abs(x.x*y.y-x.y*y.x) / max(1.e-10, dot(x,x)+dot(y,y));
return edge * blade.g * (.41 + .59*smoothstep(.09,.51,projection));
""", True, blade=tex, st=uv))
        pigment = math_node('Midrib and blade light', """
float2 detail = saturate(blade.rb / max(.08, blade.g));
float3 warm = lerp(float3(.86,.94,1.05),float3(1.18,1.04,.85),detail.y);
float3 leaf = dye.rgb * warm * (.22 + 1.22*detail.x);
return lerp(float3(.056,.038,.020), leaf, smoothstep(.15,.36,detail.x));
""", blade=tex, dye=pigment)
        # Subtle variation under the sky without mapping a grass normal onto leaves.
        wire('NORMAL', math_node('Fold', """
float2 d = saturate(blade.rb / max(.1, blade.g)) - float2(.62,.5);
return normalize(float3(d.y*1.08,d.x*1.03,1.));
""", blade=tex))
        wire('WORLD_POSITION_OFFSET', math_node('Sheltered branch flex', """
float p = dot(pos.xyz,float3(.0029,.0061,.0043)) + t*1.53;
float a = (.69*sin(p) + .21*sin(p*2.62+pos.z*.037) + .09*sin(p*4.67+pos.y*.053));
float reach = 1. - st.y;
return float3(.74,.92,-.21)*a*reach*reach;
""", st=uv, pos=node('WorldPosition'), t=node('Time')))
    wire('BASE_COLOR', pigment)
    wire('SUBSURFACE_COLOR', math_node('Filtered daylight',
        'return dye.rgb * float3(.63,.64,.39);', dye=pigment))
    wire('ROUGHNESS', node('Constant', r=.74 if spray else .68))
    wire('SPECULAR', node('Constant', r=.14 if spray else .19))
    edit.recompile_material(mat)
    assert assets.save_loaded_asset(mat, False)
    u.log('Garden46 saved ' + path)


material('M_Sprig46', True)
material('M_Leaf46', False)
u.log('Garden46 materials ready')
