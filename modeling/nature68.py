"""T68. Rooted island hardwoods and the farm belts below the viaduct."""
import bpy, random, math, numpy as np
from mathutils import Vector, Matrix
from math import hypot,cos,sin,tau
OLD='T66 · 双殛の丘の常緑樹'
BANK='西の林床'
FIELD='Outer valley • patch fields and ox tracks'
FARM='Outer valley • tiled farmsteads and earthen courts'
CRAG='双殛之丘   |   Upper table and swept west face'
GROVE='T68 · 斜面林と屋敷林'
def verts(me):
    a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a)
    return a.reshape(-1,3)
def query(o,x,y):
    hit,p,n,i=o.ray_cast((x,y,85),(0.,0.,-1.))
    return (p.z,n.z,i) if hit else (-99.,0.,-1)
def stock(s):
    return [next(o for o in s.objects if o.get('rural_source')=='island_tree_0'+str(k)) for k in (1,2,3)]
def verify(s):
    trees=[o for o in s.objects if o.get('T68_ground')]
    assert len(trees)==322 and OLD not in s.objects
    templates={o.data.name for o in stock(s)}
    heights=[];counts={};high=-99.
    for t in trees:
        assert t.data.name in templates
        name=t['T68_ground']
        x,y,z=t.location;h=query(s.objects[name],x,y)[0]
        assert h>-2. and -.97<z-h<-.09,(t.name,z,h)
        counts[name]=counts.get(name,0)+1
        heights.append(max((t.matrix_world@Vector(p)).z for p in t.bound_box)-h)
        high=max(high,z-h)
    hedges=s.objects['T68 · 屋敷林の生垣']
    assert hedges['stems']>85
    assert len(counts)==2 and len(templates)==3
    assert not s.objects[FIELD].hide_render
    return dict(retired_polygon_trees=318,stock='Poly Haven island_tree_01/02/03 (T67 packed meshes)',instances_by_surface=counts,
        max_root_minus_surface_m=high,crown_height_range=[min(heights),max(heights)],
        farm_copse_trees=hedges['stems'],road_sections=int(s.objects['T68 · 農家の畦道']['segments']))

def build(s):
    rng=random.Random(680755)
    R,U=rng.random,rng.uniform
    bank,field,farm,hill=[s.objects[n] for n in [BANK,FIELD,FARM,CRAG]]
    old=s.objects[OLD]
    assert np.allclose(old.matrix_world,np.eye(4))
    # Each old tree starts with two trunk heptagons. Keep its actual planting pit.
    trunk=verts(old.data).reshape(318,316,3)[:,:14].reshape(318,2,7,3).mean(axis=2)
    buds=[(float(q[0]),float(q[1]),float((p[2]-q[2]-.39)/.81)) for q,p in trunk]
    assert min(h for x,y,h in buds)>6
    source=stock(s)
    grove=bpy.data.collections.new(GROVE);s.collection.children.link(grove)
    info=[]
    for ob in source:
        a=verts(ob.data)
        info.append((ob,np.ptp(a[:,2]),max(np.ptp(a[:,0]),np.ptp(a[:,1]))))
    roots=[]
    def plant(x,y,h,ground):
        z,n,i=query(ground,x,y);assert i>=0
        kind=rng.choices((0,1,2),weights=(.51,.33,.16))[0]
        src,ht,wd=info[kind]
        tree=bpy.data.objects.new('T68 · '+('椎' if ground==bank else '里木')+' %03d'%len(roots),src.data)
        grove.objects.link(tree)
        tree['T68_ground']=ground.name;tree['T68_source']=src['rural_source']
        tree.rotation_euler.z=U(-math.pi,math.pi)
        h*=U(.98,1.09)
        dia=h*U(.61,.85)
        tree.scale=(dia/wd,dia*U(.87,1.14)/wd,h/ht)
        tree.location=(x,y,z-.18-.021*h-.18*(1.-abs(n)))
        roots.append((x,y))
    # Thin competing trunks, never put new roots inside the rock.
    inv=hill.matrix_world.inverted()
    def clear(x,y):
        ray=inv@Vector((x,y,-4.))
        hit,p,_,i=hill.ray_cast(ray,(0,0,1))
        return not hit or (hill.matrix_world@p).z>36.
    candidates=[]
    for x,y,h in buds:
        if not clear(x,y):continue
        candidates.append((x,y,h))
    candidates.sort(key=lambda q: q[1]+U(-32,32))
    for d in [3.91,3.16]:
        for x,y,h in candidates:
            if len(roots)>=235:break
            if any((x-i)**2+(y-j)**2<d*d for i,j in roots):continue
            plant(x,y,h,bank)
    assert 165<len(roots)<=235,len(roots)
    oldmats=list(old.data.materials)
    bpy.data.objects.remove(old,do_unlink=True)
    # The side view from the bridge crosses farms around (-510,145). Field
    # corners, hedges and lanes use the same land divisions as valley_lots.
    def corner(i,j):
        return (i*19.+6*sin(j*.6+i*.352)+9*sin(j*.165),j*16.+5*cos(i*.734-j*.41)+8*cos(i*.34)+340.)
    def space(x,y,padding):
        if query(farm,x,y)[0]>-.5:return False
        z,n,i=query(field,x,y)
        if i<0 or n<.75 or field.data.polygons[i].material_index>=6:return False
        for a in range(6):
            if query(farm,x+padding*cos(a*tau/6),y+padding*sin(a*tau/6))[0]>-.5:return False
        return True
    edges=[(corner(i,j),corner(i+int(vert),j+int(not vert))) for i in range(-37,-18) for j in range(-23,-5) for vert in (True,False)]
    rng.shuffle(edges)
    def priority(pair):
        (x,y),_=pair
        return hypot((x+499)*.54,y-143)+U(-75,75)
    edges.sort(key=priority)
    low=[]
    for (x,y),(a,b) in edges:
        if len(roots)>=322 and len(low)>195:break
        if not 365<hypot(x,y-340)<767:continue
        if R()<.37:continue
        for k in range(rng.randint(3,6)):
            t=(k+R())/6
            q=x+(a-x)*t+U(-1.16,1.16)
            w=y+(b-y)*t+U(-1.16,1.16)
            if any((q-i)**2+(w-j)**2<2.6**2 for i,j in roots+low):continue
            if not space(q,w,2.6):continue
            if len(roots)<322 and R()<.62 and not any((q-i)**2+(w-j)**2<5.3**2 for i,j in roots):
                plant(q,w,U(5.8,11.1),field)
            elif len(low)<200:low.append((q,w))
    assert len(roots)==322
    # A batched understorey uses the actual branch-and-leaf mesh of a local
    # flowering tree, with the floral clusters turned into new leaf growth.
    src=s.objects['T61 • flowering cherry'].data
    a=verts(src)
    p0=a[a[:,2]<a[:,2].min()+.31,:2].mean(axis=0)
    a[:,:2]-=p0;a[:,2]-=a[:,2].min()
    a/=np.ptp(a[:,2])
    def indices(items,key):
        ret=np.empty(len(items),np.int32);items.foreach_get(key,ret);return ret
    v=[]
    for x,y in low:
        f=U(2.4,5.7);t=U(0,tau);w=f*U(.78,1.15)
        v.append(a@np.array([[cos(t)*w,sin(t)*w,0],[-sin(t)*w,cos(t)*w,0],[0,0,f]],'f')+[x,y,query(field,x,y)[0]-.23])
    me=bpy.data.meshes.new('T68 · 屋敷林の生垣')
    me.vertices.add(len(a)*len(v));me.vertices.foreach_set('co',np.asarray(v,'f').ravel())
    for seq,prop,step in [('loops','vertex_index',len(a)),('polygons','loop_start',len(src.loops))]:
        orig=getattr(src,seq);new=getattr(me,seq)
        idx=indices(orig,prop)
        new.add(len(orig)*len(v))
        new.foreach_set(prop,(idx[None,:]+np.arange(len(v),dtype='i')[:,None]*step).ravel())
    for mat in oldmats:me.materials.append(mat)
    orig=indices(src.polygons,'material_index')
    colors=np.vstack([np.where(orig==0,0,1+(orig+rng.randrange(7))%7) for _ in v]).astype('i')
    me.polygons.foreach_set('material_index',colors.ravel())
    me.update(calc_edges=True)
    hedge=bpy.data.objects.new(me.name,me);grove.objects.link(hedge)
    hedge['stems']=len(low)
    # Give the existing loose-grid cart links raised, slightly banked earth
    # shoulders so that they survive oblique views across the flat valley.
    roads=[]
    m=field.data
    pos=verts(m)
    for face in m.polygons:
        if face.material_index not in (6,7) or face.normal.z<.9:continue
        p=pos[list(face.vertices)]
        c=p.mean(0)
        if c[0]>-355 or not -30<c[1]<330 or len(p)!=4:continue
        e=p[1]-p[0];d=p[2]-p[1]
        if np.linalg.norm(e)>np.linalg.norm(d):e,d=d,e
        if np.linalg.norm(e)<1.3:continue
        roads.append((c,e,d))
    v=[];faces=[];matidx=[]
    for c,e,d in roads:
        start=len(v);e=e*1.25;d=d*1.011
        for side in (-.5,.5):
            for f,h in [(-.58,-.18),(-.434,.039),(-.27,.071),(.27,.071),(.434,.039),(.58,-.18)]:
                v.append(tuple(c+side*d+e*f+[0,0,h]))
        for j,color in enumerate((2,0,1,0,2)):
            q=start+j;fc=(q,q+1,q+7,q+6)
            faces.append(fc if np.cross(e,d)[2]>0 else fc[::-1]);matidx.append(color)
    assert len(roads)>25,len(roads)
    me=bpy.data.meshes.new('T68 · 農家の畦道')
    me.from_pydata(v,[],faces)
    for i in [6,7,2]:me.materials.append(m.materials[i])
    me.polygons.foreach_set('material_index',np.array(matidx,'i'));me.update()
    road=bpy.data.objects.new(me.name,me);grove.objects.link(road)
    road['segments']=len(roads)
    s.view_layers[0].update()
    return verify(s)
