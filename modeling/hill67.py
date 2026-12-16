"""T67. Plan rotation about the actual summit centre, with palace and deck fixed."""
import bpy,numpy as np,math
from mathutils import Vector, Matrix
import flight
FRAME='双殛之丘   |   双柱横架 · Summit frame'
HILL='双殛之丘   |   Upper table and swept west face'
DECK='双殛之丘   |   High walk and terrace bearings'
FEET='T66 · 組み手と礎石'
GRAVEL='T66 · 雨に洗われた道肩'
ORIGIN=(-25.,357.,0.)
AX=math.hypot(93.,71.)
def ease(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)
def path(r,w):
    # Straight bridge apron, then a quarter-circle, then a curving approach to the two pillars.
    bend=4*ease((-w-22.)/43.)
    side=np.hypot(np.maximum(36.-r,0.)+bend,np.maximum(w+22.,0.))-22.
    delta=side+.19*np.sin(.21*r-.37*w)+.128*np.sin(.52*r+.24*w)
    return ease((3.6-abs(delta)+.39*np.sin(.69*r+.82*w))/2.31)*ease((w+70.)/6.)*ease((40.-r)/4.)
def local(x,y):
    return ((x+25)*93-(y-357)*71)/AX,((x+25)*71+(y-357)*93)/AX
def point(r,w):return flight.at(0,r,w,0)[1:3]
def verts(m):
    a=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',a)
    return a.reshape(-1,3).astype('d')
def save(m,a):
    assert np.isfinite(a).all()
    m.vertices.foreach_set('co',a.ravel().astype('f'));m.update()
def surface(hill,x,y):
    o=hill.matrix_world.inverted()@Vector((x,y,172.))
    hit,p,n,_=hill.ray_cast(o,(0.,0.,-1.))
    return float((hill.matrix_world@p).z) if hit and n.z>.61 else -99.
def at_r(hill,r,w):return surface(hill,*point(r,w))
def pillar(y):
    angle=math.radians(8.)
    return point(18.-math.cos(angle)*y,-65.+math.sin(angle)*y)
def sculpt(hill):
    m=hill.data
    v=verts(m);a=v[:-2].reshape(-1,1440,3)
    assert a.shape==(547,1440,3)
    x,y,z=a.transpose(2,0,1)
    u,b=local(x,y)
    r,w=-b,u
    t=np.arange(547)[:,None]
    cap=1.-ease((421.-t)/4.)
    # Lift out the millimetric wear depression of the previous straight path.
    old_axis=-np.maximum(0.,35.-u)**1.26*.054
    margin=np.abs(b-old_axis-.24*np.sin(.27*u))
    old=cap*ease((4.15-margin+.39*np.sin(u*.69+b*.82))/2.31)*ease((u+70.)/5.)*ease((40.-u)/4.)
    wave=.42*np.sin(.597*u-.231*b)+.42*np.cos(.831*b+.124*u)+.16*np.sin(1.68*u+.54*b)
    tread=cap*path(r,w)
    z+=cap*ease((t-420)/7.)*(.053+.13604*wave)*(old-tread)*ease((w+62.)/4.)
    # Grade only the new side landing. Keep the outer rim welded to the cliff wall.
    key=ease((r-15.)/21.)*ease((16.-abs(w))/10.)
    dest=103.813+.006*np.sin(r*2.27+.41*w)
    moved=(z[420:]-dest[420:])*key[420:]
    z[420:]-=moved
    z[:420]-=moved[0][None,:]*ease((t[:420]-334.)/86.)
    pocket=np.abs(np.sin(.216*u+.181*b+.114*wave))
    wear=np.minimum(1.,tread*(.83+.17*np.sin(.38*w-.14*r))+.38*cap*ease((.26-pocket)/.26))
    m.attributes['Processional'].data.foreach_set('value',np.r_[wear.ravel(),0.,0.].astype('f'))
    v[-1,2]+=.052
    save(m,v)
    return dict(landing_changed_vertices=int((key[420:]>.0001).sum()),max_local_grade_change_m=float(moved.max()),unchanged_plan=True)
def dress(ob,hill):
    # Keep the original individual pieces, bank them along the new path on the actual triangulation.
    v=verts(ob.data).reshape(-1,18,3)
    assert len(v)==1654 and np.allclose(ob.matrix_world,np.eye(4))
    centre=v[:,6:12].mean(axis=1)
    rng=np.random.default_rng(46467)
    pegs=[pillar(i) for i in (-5.19,5.19)]
    placed=0;clearance=[]
    groups=[]
    while placed<len(v):
        param=rng.uniform(-.26,3.52)
        radius=rng.choice((-1.,1.))*(2.68+rng.random()**1.68*16.)
        theta=min(math.pi/2,max(0,param))
        r=36.-(22.+radius)*math.sin(theta)-22*min(0.,param)
        w=-22.+(22.+radius)*math.cos(theta)-22*max(0.,param-math.pi/2)
        r+=4*float(ease((-w-22.)/43.))
        if r>34:continue
        for j in range(int(rng.integers(3,17))):
            if placed>=len(v):break
            a=r+rng.normal(0.,.94);b=w+rng.normal(0.,.91)
            if a>35. or path(a,b)>.88:continue
            x,y=point(a,b)
            if min(math.hypot(x-px,y-py) for px,py in pegs)<1.57:continue
            z=surface(hill,x,y)
            if z<103:continue
            stones=v[placed];stones-=centre[placed]
            stones[:,2]*=rng.uniform(.77,1.12)
            # A little of every fragment lies below the support surface.
            stones+=np.array([x,y,z-.12*np.ptp(stones[:,2])])
            clearance.append(float(stones[:,2].min()-z))
            placed+=1
        groups.append((r,w))
        assert len(groups)<4500
    assert max(clearance)<0
    save(ob.data,v)
    return dict(grounded_spalls=placed,clusters=len(groups))
def verify(s):
    ob=s.objects[HILL];frame=s.objects[FRAME]
    mat=np.array(ob.matrix_world)
    assert np.allclose(mat[:3,:3],[[0,-1,0],[1,0,0],[0,0,1]],atol=2.e-6)
    assert np.linalg.norm((ob.matrix_world@Vector(ORIGIN))-Vector(ORIGIN))<.0002
    land=np.array([[at_r(ob,r,w) for w in np.linspace(-2.05,2.05,13)] for r in np.linspace(37.77,39.3,12)])
    level=s.objects[DECK]['deck_z']
    assert (level-.09<land).all() and (land<level).all(),(level,land.min(),land.max())
    assert np.linalg.norm(np.array(frame.location)[:2]-pillar(0.))<.001
    assert abs(s.objects[DECK]['deck_start']-37.8)<.001 and abs(level-103.86)<.001
    foot=[surface(ob,*pillar(y)) for y in (-5.19,5.19)]
    drift=max(abs(a-b) for a,b in zip(foot,frame['feet_z']))
    assert drift<.003,drift
    # No cliff projects above the walk or the two kerbs.
    overlap=[at_r(ob,r,w) for r in np.arange(37.8,48,.18) for w in (-2.22,-1.,0.,1.,2.22)]
    assert max(overlap)<level
    return dict(rotation_z_degrees=90,pivot=ORIGIN,frame_xy=tuple(frame.location[:2]),pier_top_z=float(level),landing_z_bounds_m=[land.min(),land.max()],deck_edge_height_difference_cm=[100*(level-land.max()),100*(level-land.min())],feet_z_m=foot,foot_contact_delta_m=drift)
def build(s):
    rock=s.objects[HILL];stela=s.objects[FRAME];deck=s.objects[DECK]
    fixed=deck.matrix_world.copy()
    old=[at_r(rock,0.,-a) for a in (37.8,38.5,39.)]
    before=list(stela.location)
    assert np.allclose(rock.matrix_world,np.eye(4)) and len(rock.data.vertices)==787682
    stats=sculpt(rock)
    pivot=Vector(ORIGIN)
    rotation=Matrix.Translation(pivot)@Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Translation(-pivot)
    parts=[o for o in s.objects if o.name in (HILL,FRAME,FEET) or o.name.startswith('Hill foot')]
    assert len(parts)==862
    for o in parts:
        assert o.parent is None
        o.matrix_world=rotation@o.matrix_world
    rock['local_frame']=(-25.,357.,math.atan2(-71.,93.)+math.pi/2)
    rock['T67 rotation degrees']=90.
    stela['bridge_local_centre']=(18.,-65.)
    s.view_layers[0].update()
    assert np.allclose(deck.matrix_world,fixed)
    stats.update(dress(s.objects[GRAVEL],rock));s.view_layers[0].update()
    stats.update(verify(s))
    stats.update(rotated_object_count=len(parts),old_frame_xyz=before,original_side_z=old)
    print('T67 HILL',stats,flush=True)
    return stats
