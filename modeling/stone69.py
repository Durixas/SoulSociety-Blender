"""T69. Bedding breaks and a shallow weathered skin. Keep the actual contact sheet."""
import numpy as np, hashlib, bpy
from patina68 import coords,ease,attr,node,setv,current,tint,mathop,palette,bump,HILL
from field69 import N,SIZE,field
IMAGE='T69 · Summit bedding • 144m'
RIM='T69 · Breaking lip'
BREAK='T69 · Fresh cleavages'
def locked(v):
    h=hashlib.sha256()
    for part in (v[:80*1440],v[420*1440:],v[:,2]):
        h.update(np.ascontiguousarray(part).tobytes())
    return h.hexdigest()
def shaping(o):
    m=o.data
    v=coords(m)
    o['T69 locked']=locked(v)
    a=v[:-2].reshape(547,1440,3)
    p=a[80:420].astype('d')
    x=p[:,:,0]+25;y=p[:,:,1]-357;z=p[:,:,2]
    r=np.hypot(x,y)
    row=np.arange(80,420)[:,None]
    q=np.arange(1440)[None,:]
    w=(93*x-71*y)/np.hypot(71,93)
    u=-(71*x+93*y)/np.hypot(71,93)
    mask=ease((row-89)/79)*ease((420-row)/4)*(1-ease((u-18)/7)*ease((17-abs(w))/6)*ease((row-298)/32))
    # Large asymmetrical strike faces: unequal lengths and offsets in each dipping bed.
    # Cut the crown's repeated flutes back to a few coherent, flatter rock planes.
    rng=np.random.default_rng(164069)
    streak=z+.207*x-.154*y+.17*np.sin(.61*x+.31*y+.14*z)
    moved=np.zeros_like(z);scar=np.zeros_like(z)
    bands=[-50,32.,45.7,50.4,64.9,72.4,83.2,87.3,102.4,119.5,166.]
    for j,(b,h) in enumerate(zip(bands,bands[1:])):
        weight=ease((streak-b+.31)/.62)*ease((h+.31-streak)/.62)
        if not np.any(weight):continue
        pts=np.cumsum(np.r_[0,rng.integers(28,83,60)])
        pts=np.r_[pts[pts<1418],1440]
        phase=rng.integers(1440)
        local=(q-phase)%1440
        idx=np.searchsorted(pts,local,side='right')-1
        l,rt=pts[idx],pts[idx+1]
        def tip(i):
            # Mean out the old axial grooves before defining the new shoulder.
            k=(i+phase)%1440
            radius=sum(np.take(r,(k+dk)%1440,axis=1)[:,0] for dk in (-8,-4,0,4,8))*.2
            return x[:,k[0]]/r[:,k[0]]*radius,y[:,k[0]]/r[:,k[0]]*radius
        ax,ay=tip(l);bx,by=tip(rt)
        chord=r*(ax*by-ay*bx)/np.maximum(1.e-6,x*(by-ay)-y*(bx-ax))
        crack=ease((2.9-np.minimum(local-l,rt-local))/2.7)
        depth=rng.uniform(-.35,.21,len(pts))[idx]
        corner=ease((1.50-abs(streak-b-.58))/1.27)
        opening=ease((.89-abs(streak-b-.16))/.65)
        erosion=ease(.59+.63*np.sin(.15*y+.28*x+.61*j)+.17*np.sin(.61*x-.37*y))
        target=(chord-r)*.88+depth-.29*crack-.63*erosion*corner-.53*opening
        moved+=weight*target
        scar+=weight*(.52*opening+.29*corner*erosion+.42*crack)
    # Replace the round bevel immediately under the crest with unequal stepped lips.
    lip=ease(.59+.62*np.sin(x*.61+y*.82)+.34*np.sin(x*1.56-y*.48))
    ledge=ease((row-395)/16)*ease((420-row)/3)
    moved=moved*(1-ledge*.32)-ledge*(.13+.71*lip)
    dr=mask*1.90*np.tanh(moved/1.90)
    a[80:420,:,0]+=dr*x/r;a[80:420,:,1]+=dr*y/r
    assert locked(v)==o['T69 locked'] and np.isfinite(v).all()
    m.vertices.foreach_set('co',v.ravel())
    value=np.zeros(len(v),'f')
    value[80*1440:420*1440]=np.clip(mask*(scar+ledge*lip*.48),0,1).ravel()
    attr(m,BREAK,value)
    rel=np.linalg.norm(a[398:443,:,:2]-a[420:421,:,:2],axis=2)
    x,y=np.moveaxis(a[420:421,:,:2],2,0)
    depth=1.27+.88*np.sin(.74*x-.51*y)+.38*np.sin(x*2.15+.84*y)+.31*np.sin(2.7*y)
    value.fill(0)
    value[398*1440:443*1440]=(ease((np.maximum(.43,depth)+.26-rel)/.65)*ease((np.arange(398,443)[:,None]-398)/12)).ravel()
    attr(m,RIM,value)
    m.update();m.set_sharp_from_angle(angle=.59)
    return dict(affected_over_10cm=int((abs(dr)>.10).sum()),max_radial_m=float(abs(dr).max()),rms_radial_m=float(np.mean(dr*dr)**.5))
def skin(o):
    m=o.data.materials[0];t=m.node_tree;bs=t.nodes['Principled BSDF']
    old=set(t.nodes)
    rock=next(n for n in t.nodes if n.type=='MIX_RGB' and abs(n.location.x-2360)<1 and abs(n.location.y-2170)<1)
    wall=rock.inputs[1].links[0].from_socket
    assert not bpy.data.images.get(IMAGE)
    im=bpy.data.images.new(IMAGE,N,N,alpha=False,float_buffer=False)
    im.colorspace_settings.name='Non-Color'
    data=field()
    im.pixels.foreach_set((data.astype('f')/255).ravel());im.update()
    im.pack()
    assert im.packed_file
    o['channels']=hashlib.sha256(data.tobytes()).hexdigest()
    p=node(t,'NewGeometry',5070,4810).outputs['Position']
    add=node(t,'VectorMath',5290,4810);add.operation='ADD'
    setv(t,add.inputs[0],p);setv(t,add.inputs[1],(100,-264,0))
    sc=node(t,'VectorMath',5490,4810);sc.operation='SCALE'
    setv(t,sc.inputs[0],add.outputs[0]);setv(t,sc.inputs['Scale'],1./SIZE)
    tex=node(t,'TexImage',5690,4810);tex.image=im;tex.extension='EXTEND';tex.interpolation='Linear'
    setv(t,tex.inputs[0],sc.outputs[0])
    c=node(t,'SeparateColor',6000,4810);setv(t,c.inputs[0],tex.outputs[0])
    outcrop,joints,mineral=c.outputs[:3]
    def read(k,y):
        a=node(t,'Attribute',5700,y);a.attribute_name=k;return a.outputs['Fac']
    top=read('Crest',4140);rim=read(RIM,3860);broken=read(BREAK,3520)
    # The same sandstone that shows on the vertical face, diluted with eroded fines.
    def mul(a,b,x,y):return mathop(t,'MULTIPLY',a,b,x,y)
    exposed=mathop(t,'ADD',mul(outcrop,.36,6160,4550),.085,6350,4550)
    amount=mul(top,exposed,6540,4450)
    f=mathop(t,'MAXIMUM',amount,mul(rim,.81,6320,4100),6740,4250)
    chroma=tint(t,f,current(bs,'Base Color'),wall,6930,4310,'MIX')
    oxide=palette(t,mineral,[(.13,(.41,.35,.28)),(.37,(.75,.69,.61)),(.53,(.98,.95,.91)),(.72,(1.21,1.19,1.15)),(.91,(1.32,1.31,1.26))],6260,5110)
    ang=tint(t,top,chroma,oxide,7170,4320)
    lines=mul(top,joints,6680,4770)
    groove=mathop(t,'MAXIMUM',lines,broken,7220,3870)
    pigment=tint(t,groove,ang,(.265,.227,.19,1.),7410,4270)
    dark=tint(t,rim,pigment,(.79,.735,.69,1.),7630,4250)
    setv(t,bs.inputs['Base Color'],dark)
    dry=palette(t,mineral,[(.08,(.41,)*3),(.48,(.62,)*3),(.82,(.84,)*3)],6570,3280)
    rough=tint(t,f,current(bs,'Roughness'),dry,6970,3210,'MIX')
    setv(t,bs.inputs['Roughness'],tint(t,lines,rough,(.32,.32,.32,1.),7210,3150,'MIX'))
    oldcoat=current(bs,'Coat Weight')
    coat=tint(t,f,oldcoat,(.12,.12,.12,1.),6950,2820,'MIX')
    setv(t,bs.inputs['Coat Weight'],mathop(t,'MAXIMUM',coat,mul(lines,.49,7010,2480),7310,2750))
    height=mathop(t,'SUBTRACT',mul(mineral,.62,6680,5360),mul(joints,.5,6680,5540),6890,5390)
    relief=mul(top,height,7170,5310)
    bump(t,bs,relief,.068,.68,7640,4860)
    bs.location=(7910,4110);t.nodes['Material Output'].location=(8280,4110)
    for n in set(t.nodes)-old:n.label=n.label.replace('T68','T69')
    return dict(exposed_percent=float(np.mean(data[:,:,0]>127)*100),joint_percent=float(np.mean(data[:,:,1]>64)*100))
def pixels(o):
    im=bpy.data.images[IMAGE]
    assert im.packed_file and im.colorspace_settings.name=='Non-Color' and list(im.size)==[N,N]
    raw=np.empty(N*N*4,'f');im.pixels.foreach_get(raw)
    a=np.rint(raw*255.).astype('uint8').reshape(N,N,4)
    assert hashlib.sha256(a.tobytes()).hexdigest()==o['channels']
    return a
def verify(s):
    o=s.objects[HILL];v=coords(o.data)
    assert locked(v)==o['T69 locked'] and np.isfinite(v).all()
    assert all(o.data.attributes.get(k) for k in (RIM,BREAK,'Crest','T68 · Crest colluvium','T68 · Weathered joints'))
    a=pixels(o)
    assert np.ptp(a[:,:,1])>140
    return dict(packed_texture=N,cap_foot_and_z_unchanged=True,field_sha256=o['channels'])
def build(s):
    o=s.objects[HILL]
    metrics=shaping(o);metrics.update(skin(o))
    s.view_layers[0].update();metrics.update(verify(s))
    return metrics
