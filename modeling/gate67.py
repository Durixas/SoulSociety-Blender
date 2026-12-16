"""T67 west door. Match the adjacent wall's Cycles albedo, with cedar relief on top."""
import bpy,hashlib,json

WALL='West arc • full-height limestone slabs'
LEAF='白道門  /  Single rising gate'
DISTANT='Seireiheki • white curtain wall'
OLD='cedar • 白道門 柾目 '
NEW='T67 Hakutomon • '
CONTROL='West • cream mineral wash'

def _sig(socket):
    """Canonical shading subtree. Compare position in wall space against position on the moving slab."""
    if not socket.is_linked:
        if not hasattr(socket,'default_value'):return None
        a=socket.default_value
        return tuple(a) if hasattr(a,'__iter__') or hasattr(a,'__len__') and not isinstance(a,str) else a
    src=socket.links[0].from_socket
    n=src.node
    if (n.type,src.name) in [('NEW_GEOMETRY','Position'),('TEX_COORD','Object')]:
        assert n.type!='TEX_COORD' or n.object is None
        return 'local metres'
    settings={}
    for prop in ('operation','blend_type','projection','projection_blend','extension','interpolation',
                 'use_clamp','normalize','noise_dimensions','noise_type'):
        if hasattr(n,prop):settings[prop]=getattr(n,prop)
    if n.type=='TEX_IMAGE':settings['image']=n.image.name
    if n.type=='VALTORGB':
        r=n.color_ramp;settings['ramp']=[r.interpolation,[(e.position,tuple(e.color)) for e in r.elements]]
    return n.type,src.name,settings,[_sig(i) for i in n.inputs if i.enabled]

def _hash(m):
    v=_sig(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    return hashlib.sha256(json.dumps(v,sort_keys=True).encode()).hexdigest()

def _node(t,kind,x,y):
    n=t.nodes.new('ShaderNode'+kind);n.location=(x,y);return n

def _finish(wall,source,slot):
    # Clone all upstream pigment, packed plaster tone, run-off masks and the final tint directly.
    # Only the west slot receives the material; the other three doors use their old boards.
    m=wall.copy();m.name=NEW+('%02d'%slot)
    m['wash_source']=wall.name
    m['board_source']=source.name
    t=m.node_tree
    bs=t.nodes['Principled BSDF']
    xyz=_node(t,'TexCoord',-3350,-3920).outputs['Object']
    for n in list(t.nodes):
        if n.type=='NEW_GEOMETRY':
            for l in list(n.outputs['Position'].links):t.links.new(xyz,l.to_socket)
    # Retain the cedar displacement texture. Gate-local coordinates keep all relief and tide marks
    # attached to the leaf even as it lifts. The underlying wash owns the entire Base Color path.
    relief=next(n for n in source.node_tree.nodes if n.type=='TEX_IMAGE' and 'Displacement' in n.label and 'cedar' in n.label)
    seed=_node(t,'VectorMath',-2810,-4380);seed.operation='ADD'
    t.links.new(xyz,seed.inputs[0]);seed.inputs[1].default_value=(slot*1.713,0.,slot*.731)
    scale=_node(t,'VectorMath',-2590,-4380);scale.operation='MULTIPLY'
    t.links.new(seed.outputs[0],scale.inputs[0]);scale.inputs[1].default_value=(1./3.43,1./3.43,1./4.36)
    height=_node(t,'TexImage',-2320,-4380)
    height.image=relief.image;height.projection='BOX';height.projection_blend=.27
    height.label=relief.label;t.links.new(scale.outputs[0],height.inputs[0])
    uv=_node(t,'VectorMath',-2290,-4900);uv.operation='MULTIPLY'
    uv.inputs[1].default_value=(float(source.get('grain_width',5.3)),3.7,.16)
    t.links.new(seed.outputs[0],uv.inputs[0])
    grain=_node(t,'TexNoise',-1960,-4900)
    grain.inputs['Scale'].default_value=2.73;grain.inputs['Detail'].default_value=4.6
    grain.inputs['Roughness'].default_value=.62;grain.inputs['Distortion'].default_value=.195
    t.links.new(uv.outputs[0],grain.inputs[0])
    mix=_node(t,'MixRGB',-1610,-4380);mix.inputs[0].default_value=.43
    t.links.new(height.outputs[0],mix.inputs[1]);t.links.new(grain.outputs[0],mix.inputs[2])
    bump=_node(t,'Bump',-1260,-4190)
    bump.inputs['Distance'].default_value=.0053;bump.inputs['Strength'].default_value=.56
    t.links.new(mix.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],bs.inputs['Normal'])
    # Only a slight change in surface roughness relative to the limewashed wall.
    reflect=_node(t,'MixRGB',307,-848);reflect.inputs[0].default_value=.24
    finish=bs.inputs['Roughness']
    t.links.new(finish.links[0].from_socket,reflect.inputs[1])
    t.links.new(grain.outputs[0],reflect.inputs[2]);t.links.new(reflect.outputs[0],finish)
    bs.inputs['Coat Weight'].default_value=.033
    bs.inputs['Coat Roughness'].default_value=.459
    return m

def verify(scene):
    wall=scene.objects[WALL].data.materials[0]
    gate=scene.objects[LEAF]
    boards=[m for m in gate.data.materials if m.name.startswith(NEW)]
    rest=scene.objects[DISTANT]
    refs=[m for m in rest.data.materials if m.name.startswith(OLD)]
    assert wall.name==CONTROL and len(boards)==len(refs)==12
    assert {m.name for m in refs}=={m['board_source'] for m in boards}
    assert not any(m.name.startswith(NEW) for m in rest.data.materials)
    assert gate.animation_data and gate['rivet_heads']==110
    digest=_hash(wall)
    for m in boards:
        assert m['wash_source']==wall.name and tuple(m.diffuse_color)==tuple(wall.diffuse_color)
        assert _hash(m)==digest
        assert m.node_tree.nodes['Principled BSDF'].inputs['Normal'].is_linked
        assert not any(n.outputs['Position'].is_linked for n in m.node_tree.nodes if n.type=='NEW_GEOMETRY')
    report=dict(wall=wall.name,linear_viewport_RGBA=list(wall.diffuse_color),west_panels=len(boards),
                original_panels_retained_on_other_doors=len(refs),rivet_heads=gate['rivet_heads'],
                normalized_cycles_base_color_sha256=digest,identical_base_color_graph=True)
    print('T67 GATE VERIFIED',report,flush=True)
    return report

def build(scene):
    gate=scene.objects[LEAF]
    wall=scene.objects[WALL].data.materials[0]
    assert wall.name==CONTROL
    original=list(gate.data.materials)
    assert len([m for m in original if m.name.startswith(OLD)])==12
    for i,m in enumerate(original):
        if m.name.startswith(OLD):
            gate.data.materials[i]=_finish(wall,m,int(m.name[len(OLD):]))
    for i,m in enumerate(original):
        if not m.name.startswith(OLD):assert gate.data.materials[i]==m
    return verify(scene)
