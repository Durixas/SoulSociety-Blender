"""T68. Local rock breaks, summit colluvium and aged joinery on a T67 derivative.
No change to the cap coordinates, contact rings or summit object placement.
"""
import hashlib,math
import numpy as np
HILL='双殛之丘   |   Upper table and swept west face'
FRAME='双殛之丘   |   双柱横架 · Summit frame'
GRAVEL='T66 · 雨に洗われた道肩'
AGE='T68 · Weathered joints'
SILT='T68 · Crest colluvium'
STAMP='T68 contact rings'

def coords(m):
    v=np.empty(len(m.vertices)*3,dtype='f')
    m.vertices.foreach_get('co',v);return v.reshape(-1,3)
def unchanged(v):
    h=hashlib.sha256()
    for x in (v[:80*1440],v[403*1440:],v[:,2]):
        h.update(np.ascontiguousarray(x).tobytes())
    return h.hexdigest()
def attr(mesh,name,data):
    assert not mesh.attributes.get(name)
    a=mesh.attributes.new(name,'FLOAT','POINT')
    a.data.foreach_set('value',np.asarray(data,dtype='f').ravel())
def ease(x):
    u=np.clip(x,0.,1.);return u*u*(3.-2.*u)
def cliff(obj):
    m=obj.data
    v=coords(m)
    obj[STAMP]=unchanged(v)
    a=v[:-2].reshape(547,1440,3)
    w=a[80:403].astype('d')
    x=w[:,:,0]+25;y=w[:,:,1]-357;z=w[:,:,2]
    r=np.hypot(x,y)
    t=np.arange(80,403)[:,None]
    q=np.arange(1440)[None,:]
    span=ease((t-80.)/47.)*ease((402.-t)/23.)
    # Retain the bridge bearings and their rock contacts in each local frame.
    vloc=(71*x+93*y)/math.hypot(93,71)
    uloc=(93*x-71*y)/math.hypot(93,71)
    span=span*(1.-ease((-vloc-20.)/8.)*ease((13.-abs(uloc))/6.)*ease((t-303.)/35.))
    dip=z+.098*x-.164*y+.27*np.sin(.38*x+.17*y+.047*z)+.103*np.sin(.81*x-.24*y)
    layers=[-20.,29.8,36.1,48.7,59.3,66.1,81.7,88.9,100.4,113.2,190.]
    rng=np.random.default_rng(7168)
    change=np.zeros_like(x);wash=np.zeros_like(x)
    rows=np.arange(len(x))[:,None]
    for i,(bottom,top) in enumerate(zip(layers,layers[1:])):
        band=ease((dip-bottom+.26)/.56)*ease((top-dip+.26)/.56)
        if not np.any(band):continue
        # Drift a system of longitudinal joints across each bed. Each interval
        # uses a chord of the existing rock outline, not a copy of a rock slab.
        b=np.r_[0,np.cumsum(rng.integers(18,62,60))]
        b=np.r_[b[b<1426],1440];n=len(b)-1
        off=rng.integers(0,1440)
        shift=np.rint((z.mean(axis=1,keepdims=True)-bottom)*rng.uniform(-1.5,1.5)).astype(int)
        qq=(q-off-shift)%1440
        k=np.searchsorted(b,qq,side='right')-1
        l=b[k];h=b[k+1];f=(qq-l)/(h-l)
        ia=(l+off+shift)%1440;ib=(h+off+shift)%1440
        ax=x[rows,ia];ay=y[rows,ia];bx=x[rows,ib];by=y[rows,ib]
        chord=r*(ax*by-ay*bx)/np.maximum(1.e-5,x*(by-ay)-y*(bx-ax))
        # Distinct weathered arrises separated by intermittent break planes.
        weight=rng.uniform(.39,.82,n)[k]
        sill=rng.uniform(-.31,.17,n)[k]
        sparse=ease((rng.uniform(-.16,1.14,n)[k]+.29*np.cos(.14*z+.247*y))/.75)
        seam=ease((.73-abs(dip-bottom-.15))/.62)*sparse
        blister=ease((dip-bottom)/.65)*ease((bottom+4.7-dip)/4.1)*sparse
        crack=ease((.099-np.minimum(f,1.-f))/.084)*ease((np.sin(q*.039269908+.284*z)*.5+.67)/.64)
        plan=1.55*np.tanh((chord-r)/1.55)
        change+=band*(weight*plan+sill-.38*blister-.41*seam-.154*crack)
        wash+=band*(.69*seam+.23*blister+.54*crack+.12*np.abs(plan))
    # Preserve the smaller-scale detail in the converging tip.
    change=(np.roll(change,1,axis=0)+np.roll(change,-1,axis=0)+2.*change)*.25*span
    dr=1.32*np.tanh(change/1.32)
    a[80:403,:,0]+=x/r*dr
    a[80:403,:,1]+=y/r*dr
    assert unchanged(v)==obj[STAMP] and np.isfinite(v).all()
    m.vertices.foreach_set('co',v.ravel())
    field=np.zeros(len(v),dtype='f')
    field[80*1440:403*1440]=np.clip(span*wash,0,1).ravel()
    attr(m,AGE,field)
    m.update()
    return dict(ring_range=[80,402],rms_m=float(np.mean(dr*dr)**.5),maximum_move_m=float(abs(dr).max()),changed_over_10cm=int(np.sum(abs(dr)>.1)))

def deposit(rock,gravel):
    m=rock.data
    def world(ob,pts):
        M=np.array(ob.matrix_world)
        return pts@M[:3,:3].T+M[:3,3]
    stones=world(gravel,coords(gravel.data)).reshape(-1,18,3)
    points=stones[:,6:12].mean(axis=1)
    radii=np.linalg.norm(stones[:,6:12,:2]-points[:,None,:2],axis=2).mean(axis=1)
    cap=world(rock,coords(m)[420*1440:-2])
    order=np.argsort(cap[:,0]);u=cap[order,0]
    wet=np.zeros(len(cap))
    # Broader muted fines under clusters, asymmetric runoff on the open side.
    for (x,y,z),r in zip(points,radii):
        w=.28+1.74*r
        lo,hi=np.searchsorted(u,[x-2*w,x+2*w])
        idx=order[lo:hi]
        idx=idx[abs(cap[idx,1]-y)<1.8*w]
        d=cap[idx]-[x,y,z]
        dist=np.sqrt((.82*d[:,0]-.28*d[:,1]-.21*w)**2+(.46*d[:,0]+1.01*d[:,1])**2+d[:,2]**2)
        wet[idx]+=(.37+min(.58,3.6*r))*ease((1.44*w-dist)/(1.27*w))
    field=np.zeros(len(m.vertices),dtype='f')
    field[420*1440:-2]=1.-np.exp(-wet*1.38)
    attr(m,SILT,field);m.update()
    return int((field>.12).sum())

def node(nt,typ,x,y):
    n=nt.nodes.new('ShaderNode'+typ);n.location=(x,y)
    n.label='T68 · '+typ
    return n
def setv(t,slot,value):
    if hasattr(value,'node'):t.links.new(value,slot)
    else:slot.default_value=value
def current(bs,k):
    s=bs.inputs[k]
    return s.links[0].from_socket if s.is_linked else s.default_value
def noise(t,p,d,x,y,rough=.59):
    m=node(t,'VectorMath',x,y);m.operation='MULTIPLY';setv(t,m.inputs[0],p)
    m.inputs[1].default_value=d
    n=node(t,'TexNoise',x+191,y)
    setv(t,n.inputs['Vector'],m.outputs[0])
    for k,v in [('Scale',1.),('Detail',4.7),('Roughness',rough),('Distortion',.28)]:n.inputs[k].default_value=v
    return n.outputs[0]
def palette(t,src,colors,x,y):
    n=node(t,'ValToRGB',x,y);setv(t,n.inputs[0],src)
    cr=n.color_ramp
    for i,(f,c) in enumerate(colors):
        el=cr.elements[i] if i<2 else cr.elements.new(f)
        el.position=f;el.color=(*c,1.)
    return n.outputs[0]
def tint(t,f,a,b,x,y,mode='MULTIPLY'):
    n=node(t,'MixRGB',x,y);n.blend_type=mode
    for k,v in enumerate((f,a,b)):setv(t,n.inputs[k],v)
    return n.outputs[0]
def mathop(t,op,a,b,x,y):
    n=node(t,'Math',x,y);n.operation=op
    setv(t,n.inputs[0],a);setv(t,n.inputs[1],b)
    return n.outputs[0]
def bump(t,bs,source,amount,strength,x,y):
    n=node(t,'Bump',x,y)
    setv(t,n.inputs['Height'],source)
    setv(t,n.inputs['Normal'],current(bs,'Normal'))
    n.inputs['Distance'].default_value=amount;n.inputs['Strength'].default_value=strength
    setv(t,bs.inputs['Normal'],n.outputs[0])

def surface(mat):
    t=mat.node_tree;bs=t.nodes.get('Principled BSDF')
    def field(name,h):
        n=node(t,'Attribute',4160,h);n.attribute_name=name;return n.outputs['Fac']
    age=field(AGE,2580);silt=field(SILT,2300);top=field('Crest',2020)
    p=node(t,'NewGeometry',3910,3500).outputs['Position']
    chipped=noise(t,p,(7.,7.,16.),4160,3550,.67)
    soil=noise(t,p,(2.4,3.7,5.),4160,3010,.65)
    grime=palette(t,soil,[(.27,(.59,.52,.42)),(.72,(.94,.88,.81))],4570,2970)
    pigment=palette(t,chipped,[(.23,(.35,.27,.19)),(.61,(.62,.49,.32)),(.89,(.87,.84,.78))],4570,3510)
    base=tint(t,age,current(bs,'Base Color'),(.46,.41,.34,1.),4840,3420)
    base=tint(t,top,base,grime,5080,3420)
    base=tint(t,silt,base,pigment,5310,3420)
    setv(t,bs.inputs['Base Color'],base)
    rou=tint(t,silt,current(bs,'Roughness'),(.44,.44,.44,1.),5100,2890,'MIX')
    setv(t,bs.inputs['Roughness'],rou)
    wet=mathop(t,'MAXIMUM',current(bs,'Coat Weight'),mathop(t,'MULTIPLY',silt,.49,4770,2320),5010,2320)
    setv(t,bs.inputs['Coat Weight'],wet)
    bump(t,bs,chipped,.016,.43,5320,2720)
    bs.location=(5700,3200);t.nodes['Material Output'].location=(6010,3200)

def joinery(mat,beam):
    t=mat.node_tree;bs=t.nodes['Principled BSDF']
    p=node(t,'TexCoord',975,1050).outputs['Object']
    # Rubbed, pale edge fibres alternate with dark narrow weather checks and
    # damp end-grain. Timber shifts in position never alter the local pattern.
    split=noise(t,p,(18.,.54,17.) if beam else (16.4,15.8,.41),1170,1040,.57)
    stain=noise(t,p,(2.7,.33,2.1) if beam else (2.15,2.49,.28),1170,495,.62)
    split_color=palette(t,split,[(.304,(.127,.082,.061)),(.409,(.906,.847,.714)),(.659,(1.07,1.023,.969))],1590,1080)
    stain_color=palette(t,stain,[(.252,(.31,.29,.24)),(.442,(.76,.731,.696)),(.61,(1.03,1.015,1.04))],1590,505)
    mask=palette(t,stain,[(.31,(.29,.29,.29)),(.67,(.73,.73,.73))],1590,80)
    c=tint(t,.73,current(bs,'Base Color'),stain_color,1880,484)
    c=tint(t,.74,c,split_color,2100,615)
    setv(t,bs.inputs['Base Color'],c);setv(t,bs.inputs['Roughness'],mask)
    bump(t,bs,split_color,.010,.53,2080,223)
    bs.location=(2400,720);t.nodes['Material Output'].location=(2690,720)

def fracture(mat):
    t=mat.node_tree;bs=t.nodes['Principled BSDF']
    # Reduce razor-bright edges on broad angular fragments. The original
    # packed topology and all real ground contacts stay intact.
    b=node(t,'Bevel',1020,505);b.samples=3
    b.inputs['Radius'].default_value=.0095
    setv(t,b.inputs['Normal'],current(bs,'Normal'))
    setv(t,bs.inputs['Normal'],b.outputs[0])
    c=tint(t,.76,current(bs,'Base Color'),(.67,.642,.615,1.),1050,777)
    setv(t,bs.inputs['Base Color'],c)
    bs.location=(1350,689);t.nodes['Material Output'].location=(1620,689)

def verify(scene):
    obj=scene.objects[HILL];m=obj.data
    v=coords(m)
    assert np.isfinite(v).all() and unchanged(v)==obj[STAMP]
    counts=[]
    for name in (AGE,SILT):
        a=m.attributes[name]
        v=np.empty(len(a.data),dtype='f');a.data.foreach_get('value',v)
        assert np.isfinite(v).all() and v.min()>=0. and v.max()<=1.
        counts.append(int((v>.12).sum()))
    assert min(counts)>200
    mats=[m.materials[0],*scene.objects[FRAME].data.materials,*scene.objects[GRAVEL].data.materials]
    for mat in mats:
        assert mat.use_nodes and any(n.label.startswith('T68 ·') for n in mat.node_tree.nodes)
        assert mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].is_linked
    return dict(cap_and_rings_unchanged=True,heights_unchanged=True,fretted_vertices=counts[0],silt_vertices=counts[1],registered_finishes=len(mats))
def build(scene):
    obj=scene.objects[HILL];chips=scene.objects[GRAVEL]
    assert STAMP not in obj
    stats=cliff(obj)
    deposit(obj,chips)
    surface(obj.data.materials[0])
    for i,m in enumerate(scene.objects[FRAME].data.materials):joinery(m,bool(i))
    for m in chips.data.materials:fracture(m)
    scene.view_layers[0].update()
    stats.update(verify(scene))
    print('T68 WEATHER',stats,flush=True)
    return stats
