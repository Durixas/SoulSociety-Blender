"""Object-space weathering at the two summit posts, crossbeam and bases."""
from patina68 import FRAME, current, setv, tint, mathop, noise, palette, node

PREFIX = 'T69 timber · '

def finish(mat, role):
    t = mat.node_tree
    bs = t.nodes['Principled BSDF']
    orig = set(t.nodes)
    assert not any(n.label.startswith(PREFIX) for n in orig)
    p = node(t, 'TexCoord', 2460, 2400).outputs['Object']
    sep = node(t, 'SeparateXYZ', 2650, 2550)
    setv(t, sep.inputs[0], p)
    x,y,z = sep.outputs
    def op(kind, a, b, u, v):
        return mathop(t, kind, a,b, 2900+u*206,v)
    def ramp(src,a,b,v,u,h):
        n=node(t, 'MapRange', 2900+u*206,h)
        n.interpolation_type='SMOOTHSTEP'
        for k,f in enumerate((src,a,b,0.,v)):
            setv(t,n.inputs[k],f)
        return n.outputs[0]
    base=current(bs,'Base Color')
    rough=current(bs,'Roughness')
    if role in ('post','beam'):
        post=role=='post'
        grain=noise(t,p,(4.1,3.4,.154) if post else (4.3,.26,3.2),2620,1750,.52)
        broad=noise(t,p,(1.25,1.48,.24) if post else (1.1,.39,1.65),2620,1000,.58)
        wash=op('ADD',grain,broad,1,1410)
        gray=ramp(wash,.86,1.26,.50,2,1280)
        base=tint(t,gray,base,(.285,.265,.228,1.),3610,940,'MIX')
        if post:
            # Two independent wicking fronts, with soft breaks along fibres.
            head=op('ADD',op('MULTIPLY',y,.059,0,2950),
                     op('MULTIPLY',wash,2.24,2,2720),3,2870)
            wet=ramp(op('SUBTRACT',head,z,4,2870),.24,1.59,.83,5,2850)
            dist=op('ABSOLUTE',op('SUBTRACT',z,19.57,0,2310),0,1,2310)
            joint=ramp(op('SUBTRACT',broad,dist,2,2170),-.67,.31,.94,3,2170)
        else:
            tip=op('ABSOLUTE',y,0,0,2500)
            wet=ramp(op('ADD',tip,grain,1,2400),4.56,5.32,.66,2,2500)
            joint=ramp(op('SUBTRACT',broad,z,1,2100),-19.16,-18.53,.53,2,2100)
        base=tint(t,joint,base,(.31,.28,.26,1.),4030,1950)
        dark=(.24,.253,.25,1.)
    else:
        n=noise(t,p,(4.1,4.8,3.9),2680,1700,.63)
        if role in ('stone','cap'):
            # The stone seats are modelled with absolute z in metres.
            front=op('ADD',op('MULTIPLY',n,.30,1,1550),103.86,2,1670)
            wet=ramp(op('SUBTRACT',front,z,3,1900),-.085,.159,.93,4,1950)
            abrasion=ramp(n,.43,.68,.51,2,1000)
            base=tint(t,abrasion,base,(.33,.285,.218,1.),3770,1040,'MIX')
            dark=(.28,.279,.261,1.)
        else:
            wet=ramp(n,.26,.63,.81,2,1800)
            dark=(.344,.255,.193,1.) if role=='socket' else (.49,.46,.42,1.)
    aged=tint(t,wet,base,dark,4340,1650)
    damp=tint(t,wet,rough,(.295,.295,.295,1.),4340,1180,'MIX')
    setv(t,bs.inputs['Base Color'],aged)
    setv(t,bs.inputs['Roughness'],damp)
    for n in set(t.nodes)-orig:
        n.label=PREFIX+role
    bs.location=(4660,1660)
    t.nodes['Material Output'].location=(4980,1660)

FEET='T66 · 組み手と礎石'

def targets(scene):
    f=scene.objects[FRAME].data.materials
    b=scene.objects[FEET].data.materials
    assert len(f)==2 and len(b)==5 and f[0]==b[1]
    return dict(post=f[0],beam=f[1],socket=b[0],peg=b[2],stone=b[3],cap=b[4])

def verify(scene):
    mats=targets(scene)
    counts={}
    for role,m in mats.items():
        assert m.users==(2 if role=='post' else 1), (role,m.users)
        nt=m.node_tree
        bs=nt.nodes['Principled BSDF']
        counts[role]=sum(n.label==PREFIX+role for n in nt.nodes)
        assert counts[role]>=5
        for k in ('Base Color','Roughness'):
            assert current(bs,k).node.label==PREFIX+role
        if role in ('post','beam'):
            assert current(bs,'Normal').node.label.startswith('T68 ·')
    return dict(timber_nodes=counts,unique_finishes=len(mats),isolated_stones=2)

def build(scene):
    f=scene.objects[FRAME]
    b=scene.objects[FEET]
    assert f.data.users==b.data.users==1
    for i in (3,4):
        m=b.data.materials[i]
        assert m.users>1
        b.data.materials[i]=m.copy()
    for role,m in targets(scene).items():
        assert m.users==(2 if role=='post' else 1)
        finish(m,role)
    return verify(scene)
