"""T69. Restore broken divides in the cyclic 3DEP mesh; populate western slopes."""
import bpy, numpy as np

HILL='3DEP • the mountain catchment'
PREFIX='T69 · 西の分水嶺 · '
SHAPE=(3360,610)
CLASSES=('地被','混交林','露頭')

def read(m):
    a=np.empty(3*len(m.vertices),'f')
    m.vertices.foreach_get('co',a)
    return a.reshape(-1,3)

def write(m,a):
    assert np.isfinite(a).all()
    m.vertices.foreach_set('co',np.ascontiguousarray(a,dtype='f').ravel())
    m.update()

def ease(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)

def box(a,ra,rr):
    # Periodic azimuth, reflected end rings.
    for axis,r,mode in [(0,ra,'wrap'),(1,rr,'reflect')]:
        b=np.moveaxis(a,axis,0)
        c=np.cumsum(np.pad(b,((r+1,r),(0,0)),mode=mode),axis=0,dtype='d')
        a=np.moveaxis(((c[2*r+1:]-c[:-2*r-1])/(2*r+1)).astype('f'),0,axis)
    return a

def restore(z):
    edge=np.maximum(abs(z-np.roll(z,1,0)),abs(z-np.roll(z,1,1)))
    high=(edge>35).astype('f')
    t=box(box(high,12,11),6,5)
    strength=ease(t*560.)
    shoulder=box(box(z,9,6),7,4)
    return strength*(shoulder-z),strength

def cast(h,x,y):
    hit,p,n,i=h.ray_cast((float(x),float(y),1200.),(0.,0.,-1.))
    return (p.z,n.x,n.y,n.z) if hit else (-100.,0.,0.,0.)

# Calibrated T71 frame 1080. This is in world space, with a 22 mm lens.
# Keep the reference fixed even when the camera path is edited.
REFERENCE_LENS = 22.0
REFERENCE_POSE = np.array([
    [-0.3695845604, 0.2450336814, 0.8963066936, -5.729678154],
    [0.929197073, 0.09746120125, 0.3565025628, 318.8119202],
    [0.0, 0.9646034241, -0.263704747, 106.7099991],
])

def project(h):
    a=REFERENCE_POSE
    # First contact along each column through the continuous mountain surface.
    heights=[]
    for x in range(390,437):
        lo,hi=690.,853.
        for _ in range(10):
            y=(lo+hi)*.5
            d=a[:,:3]@np.array([(x-960)*36/(1920*REFERENCE_LENS),(540-y)*36/(1920*REFERENCE_LENS),-1.])
            if h.ray_cast(a[:,3],d)[0]:hi=y
            else:lo=y
        heights.append(hi)
    assert min(heights)>691 and max(heights)<852
    return dict(max_vertical_step_px=float(np.max(abs(np.diff(heights)))),
                y_at_x_390_to_435_every_5px=[round(y,2) for y in heights[::5]])

def replant(s,h):
    adjusted=0
    total=0
    highest=-100.
    for o in s.objects:
        if 'stem_count' not in o or not o.name.startswith('Watershed • '):continue
        n=o['stem_count']
        assert np.allclose(o.matrix_world,np.eye(4))
        arr=read(o.data).reshape(n,-1,3)
        root=arr[:,:3].mean(axis=1)
        floor=np.array([cast(h,x,y) for x,y,_ in root])
        assert floor[:,0].min()>-99
        # Keep every original tree and its root depth unless its bed moved.
        delta=root[:,2]-floor[:,0]
        height=arr[:,3,2]-root[:,2]
        target=.39+.024*height+.87*(1.-abs(floor[:,3]))
        changed=(delta>-.36)|(delta< -target-.25)|(delta> -target+.25)
        if np.any(changed):
            arr[changed,:,2]-=(delta+target)[changed,None]
            adjusted+=int(changed.sum())
            write(o.data,arr)
        highest=max(highest,float(np.max(arr[:,:3,2].mean(axis=1)-floor[:,0])))
        total+=n
    assert total==h['stem_total']==401952 and highest<-.35
    return dict(original_trees=total,reseated=adjusted,max_existing_root_delta_m=highest)

def emit(coll,k,p,z,norm,rng):
    """Closed, irregular rings. The lowest pole is the buried anchor."""
    count=len(z)
    def u(lo,hi):return rng.uniform(lo,hi,(count,1))
    if k==0:
        H=u(1.35,4.4);W=u(.56,1.13)*H
        rings=[(.88,.13),(1.,.48),(.67,.81)]
        sides=6
    elif k==1:
        H=u(5.1,13.7);W=u(.16,.33)*H
        rings=[(.11,.08),(.133,.29),(.91,.34),(1.,.56),(.63,.75),(.39,.91)]
        sides=6
    else:
        H=u(2.,7.1);W=u(1.24,2.42)*H
        rings=[(.93,-.43),(1.,.25),(.83,.75),(.63,.91)]
        sides=5
    depth=u(.29,.71) if k==2 else u(.71,1.03)
    angle=u(0,6.283) if k!=2 else np.arctan2(norm[:,1:2],norm[:,:1])+1.57+u(-.42,.42)
    ct,st=np.cos(angle),np.sin(angle)
    phase=2*np.pi*np.arange(sides)/sides+u(-.2,.2)
    skew=u(-.3,.3)
    pieces=[np.column_stack((p,z-.47-.25*H[:,0]))[:,None,:]]
    for j,(w,t) in enumerate(rings):
        q=phase+rng.uniform(-.13,.13,(count,sides))+.12*j
        r=w*W*rng.uniform(.74,1.24,(count,sides))
        x=r*np.cos(q)+W*skew*t
        y=r*np.sin(q)*depth
        height=z[:,None]+H*(t+rng.uniform(-.074,.074,(count,sides)))
        if k==2:height+=x*skew*.5
        pieces.append(np.stack((p[:,0:1]+ct*x-st*y,p[:,1:2]+st*x+ct*y,height),axis=2))
    pieces.append(np.column_stack((p[:,0]+(ct*W*skew)[:,0],p[:,1]+(st*W*skew)[:,0],z+H[:,0]))[:,None,:])
    v=np.concatenate(pieces,axis=1)
    tri=[];wood=[]
    for i in range(sides):
        a=i+1;b=(i+1)%sides+1
        tri.append((0,b,a));wood.append(k==1)
        for j in range(len(rings)-1):
            tri.extend([(a,b,a+sides),(a+sides,b,b+sides)])
            wood.extend([k==1 and j==0]*2)
            a+=sides;b+=sides
        tri.append((a,b,v.shape[1]-1));wood.append(False)
    faces=(np.array(tri)[None,:,:]+np.arange(count)[:,None,None]*v.shape[1]).astype('i').reshape(-1,3)
    name=PREFIX+CLASSES[k]
    m=bpy.data.meshes.new(name)
    m.vertices.add(v.size//3);m.vertices.foreach_set('co',v.astype('f').ravel())
    m.loops.add(faces.size);m.loops.foreach_set('vertex_index',faces.ravel())
    m.polygons.add(len(faces));m.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype='i'))
    names=['Crest • stone '+str(i) for i in range(5)] if k==2 else ['Watershed foliage %02d'%i for i in range(6)]+['blackwood']
    for name0 in names:m.materials.append(bpy.data.materials[name0])
    mats=np.broadcast_to(rng.integers(0,5 if k==2 else 6,(count,1)),(count,len(tri))).copy()
    mats[:,wood]=len(names)-1
    m.polygons.foreach_set('material_index',mats.astype('i').ravel())
    if k!=2:m.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    m.update(calc_edges=True)
    o=bpy.data.objects.new(name,m);coll.objects.link(o)
    o['buried_centres']=count

def plant(s,h,v):
    coll=bpy.data.collections.new(PREFIX+'低木帯')
    s.collection.children.link(coll)
    rng=np.random.default_rng(693209)
    x,y,z=v.T
    r=np.hypot(x,y-340)
    # Western slopes, open crests, neighbouring gullies. No view clipping.
    w=ease((-x/r-.11)/.39)*ease((1980.-r)/540.)*ease((z-9.)/28.)
    ix=np.flatnonzero(rng.random(len(z))<w*.047)
    centres=v[ix,:2]
    for k in range(3):
        q=centres[rng.random(len(ix))<(.74,.4,.28)[k]]
        q=np.repeat(q,(9,7,6)[k],axis=0)
        offset=rng.normal(size=q.shape)*(11.,17.,9.)[k]
        offset[:,1]=offset[:,1]*.55+offset[:,0]*.37
        q=q+offset
        floor=np.array([cast(h,x,y) for x,y in q])
        keep=(floor[:,0]>12)&(floor[:,3]>(.54,.68,.3)[k])
        if k==2:keep&=floor[:,3]<.949
        emit(coll,k,q[keep],floor[keep,0],floor[keep,1:],rng)

def verify(scene):
    h=scene.objects[HILL]
    assert np.allclose(h.matrix_world,np.eye(4))
    info=project(h)
    assert info['max_vertical_step_px']<3.5,info
    counts={};high=-100.
    for key in CLASSES:
        o=scene.objects[PREFIX+key]
        n=o['buried_centres']
        assert n>50
        p=read(o.data).reshape(n,-1,3)[:,0]
        base=np.asarray([cast(h,x,y)[0] for x,y,_ in p])
        high=max(high,float((p[:,2]-base).max()))
        counts[key]=n
    assert high<-.45
    return dict(terrain_outline=info,patches=counts,max_new_root_delta_m=high)

def build(scene):
    h=scene.objects[HILL]
    v=read(h.data)
    z=v[:,2].reshape(SHAPE)
    before=project(h)
    d,w=restore(z)
    z+=d
    write(h.data,v)
    scene.view_layers[0].update()
    report=replant(scene,h)
    plant(scene,h,v)
    scene.view_layers[0].update()
    report.update(outline_before=before,regraded_vertices=int(np.count_nonzero(d)),**verify(scene))
    return report
