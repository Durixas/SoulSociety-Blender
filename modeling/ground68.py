"""T68. Continuous flush summit, two aligned landmarks. Preserve T67's plan and palace."""
import bpy, math
from mathutils import Matrix, Vector
import numpy as np
import flight
from hill67 import FRAME,HILL,DECK,FEET,GRAVEL,ORIGIN,verts,ease,save,local,point,surface,at_r
import math,numpy as np
def principal(poly):
    # Green's theorem on the closed upper rim. No dependence on tessellation density.
    x,y=np.asarray(poly,dtype=float).T
    u,v=np.roll(poly,-1,axis=0).T
    c=x*v-y*u
    area=c.sum()/2
    centroid=np.array([((x+u)*c).sum(),((y+v)*c).sum()])/(6*area)
    poly=poly-centroid
    x,y=poly.T
    u,v=np.roll(poly,-1,axis=0).T
    c=x*v-y*u
    xx=((x*x+x*u+u*u)*c).sum()/12
    yy=((y*y+y*v+v*v)*c).sum()/12
    xy=((2*x*y+x*v+y*u+2*u*v)*c).sum()/24
    vals,basis=np.linalg.eigh(np.array([[xx,xy],[xy,yy]])/area)
    n=basis[:,-1]
    if n[1]<0.: n*=-1.
    return centroid,n,vals,area

def get_axis(hill):
    mat=np.asarray(hill.matrix_world)
    a=verts(hill.data)[420*1440:421*1440]@mat[:3,:3].T+mat[:3,3]
    return principal(a[:,:2])
# Constants from the T67 top silhouette; checked against the resulting T68 mesh below.
AZ=math.radians(63.949956672846426)
CENTRE=np.array([-51.20349552,294.93443055])
NORMAL=np.array([math.cos(AZ),math.sin(AZ)])
LATERAL=np.array([-NORMAL[1],NORMAL[0]])
AXIS_LENGTH=math.hypot(20.7,2.2)
FORE=CENTRE+NORMAL*AXIS_LENGTH
R,W=local(*FORE)
def seat(side):return CENTRE+LATERAL*5.19*side

def walk(r,w):
    # A small turn inside the rim leads around the edge of the fan of cords.
    # The trail arcs into the left turn, then splits from the seal cord area.
    side=np.hypot(np.maximum(37-r-8.17*ease((-w-48.)/17.),0),np.maximum(w+12,0))-12
    delta=side+.14*np.sin(.31*r-.37*w)+.17*np.sin(.51*r+.36*w)
    fade=ease((w+66)/10.)*ease((41.-r)/4.7)
    return ease((3.54-abs(delta)+.33*np.sin(.67*r+.85*w))/2.48)*fade
def newtop(r,w):
    wave=.43*np.sin(.497*w+.233*r)+.41*np.cos(.731*r-.174*w)+.16*np.sin(1.78*w-.54*r)
    low=np.abs(np.sin(.216*w-.181*r+.114*wave))
    mask=walk(r,w)
    micro=.048*wave*(1-.56*mask)-.015*mask-.029*ease((.19-low)/.19)+.016*np.sin(.265*w+.151*r)
    apron=ease((r-15.)/9.)*ease((24.-abs(w))/9.)
    return 103.857+(1-apron)*micro,mask,low

def shape(s):
    ob=s.objects[HILL];m=ob.data
    v=verts(m);a=v[:-2].reshape(-1,1440,3)
    assert a.shape==(547,1440,3)
    q=a[420:];x,y,z=q.transpose(2,0,1)
    mat=np.array(ob.matrix_world)
    xx=mat[0,0]*x+mat[0,1]*y+mat[0,3]
    yy=mat[1,0]*x+mat[1,1]*y+mat[1,3]
    r,w=local(xx,yy)
    level,mask,low=newtop(r,w)
    rim=a[420,:,2].copy()
    oldz=z.copy()
    # Continuous displacement within each vertical column, pinned below the treeline.
    band=a[:420,:,2]
    blend=ease((band-19.)/(rim[None,:]-19.))
    band[:]+=blend*(level[0]-rim)[None,:]
    z[:]=level
    assert np.min(np.diff(a[330:421,:,2],axis=0))>.01
    v[-1,2]=newtop(0,0)[0]
    attr=m.attributes['Processional'].data
    vals=np.empty(len(v),'f');attr.foreach_get('value',vals)
    wear=np.minimum(1.,mask*(.82+.18*np.sin(.38*w-.14*r))+.40*ease((.26-low)/.26))
    vals[:-2].reshape(-1,1440)[420:]=wear
    vals[-1]=float(np.mean(wear[-1]))
    attr.foreach_set('value',vals)
    save(m,v);m.set_sharp_from_angle(angle=.68)
    s.view_layers[0].update()
    return dict(old_top_min_max_m=[float(oldz.min()),float(oldz.max())],new_top_min_max_m=[float(z.min()),float(z.max())],unchanged_plan=True)

def arch(s):
    hill=s.objects[HILL];frame=s.objects[FRAME];base=s.objects[FEET]
    old=frame.matrix_world.copy()
    oldxy=np.array(frame.location[:2])
    c,n,_,_=get_axis(hill)
    assert abs((oldxy-CENTRE)@n)<.00007 and math.dist(CENTRE,c+n*((oldxy-c)@n))<.00008
    bef=list(frame['feet_z']);low=frame.location.z
    anchors=[surface(hill,*seat(i)) for i in (-1,1)]
    assert min(anchors)>103.7
    # Retain the original in-ground allowance of the two tenoned sockets.
    oldmat=np.array(old.inverted()@base.matrix_world)
    f=verts(base.data)@oldmat[:3,:3].T+oldmat[:3,3]
    for j,y in enumerate((-5.19,5.19)):
        d=(np.abs(f[:,1]-y)<1.5)&(f[:,2]<1.)
        assert d.sum()>20
        f[d,2]+=(anchors[j]-min(anchors))-(bef[j]-low)
    frame.rotation_euler.z=AZ;frame.location=(*CENTRE,min(anchors))
    frame['bridge_local_centre']=local(*CENTRE)
    frame['top_z']=min(anchors)+22.74
    frame['feet_z']=anchors
    s.view_layers[0].update()
    newmat=np.array(base.matrix_world.inverted()@frame.matrix_world)
    save(base.data,f@newmat[:3,:3].T+newmat[:3,3])
    s.view_layers[0].update()
    return dict(centre_xy=list(CENTRE),recenter_m=float(np.linalg.norm(oldxy-CENTRE)),axis_before_deg=math.degrees(old.to_euler().z),axis_after_deg=math.degrees(AZ),socket_heights_m=anchors)

def dress(s):
    hill=s.objects[HILL];ob=s.objects[GRAVEL]
    v=verts(ob.data).reshape(-1,18,3)
    assert len(v)==1654 and np.allclose(ob.matrix_world,np.eye(4))
    mid=v[:,6:12].mean(axis=1)
    rng=np.random.default_rng(202668)
    placed=0;clusters=0
    while placed<len(v):
        clusters+=1
        assert clusters<3000
        a=rng.uniform(-.2,6.0)
        rot=np.clip(a,0.,math.pi/2)
        d=12.+rng.choice([-1,1])*(2.7+19*rng.random()**1.56)
        w=-12.+d*math.cos(rot)-12*max(0.,a-math.pi/2)
        r=37.-d*math.sin(rot)-12*min(a,0.)-8.17*ease((-w-48.)/17.)
        if r>35:continue
        for _ in range(int(rng.integers(4,17))):
            if placed>=len(v):break
            u,b=r+rng.normal(0,1.19),w+rng.normal(0,1.03)
            if u>35 or walk(u,b)>.77 or math.hypot(u-R,b-W)<9.85:continue
            x,y=point(u,b)
            if min(math.dist((x,y),seat(side)) for side in (-1,1))<1.23:continue
            z=surface(hill,x,y)
            if not 103.7<z<103.96:continue
            p=v[placed];p-=mid[placed]
            p[:,2]*=rng.uniform(.78,.98)
            p+=np.array([x,y,z-np.ptp(p[:,2])*rng.uniform(.095,.21)])
            placed+=1
    save(ob.data,v);s.view_layers[0].update()
    return dict(spalls=placed,clusters=clusters)
def verify(s):
    hill=s.objects[HILL];frame=s.objects[FRAME];deck=s.objects[DECK]
    assert np.allclose(np.asarray(hill.matrix_world)[:3,:3],[[0,-1,0],[1,0,0],[0,0,1]],atol=.000002)
    h=deck['deck_z'];assert abs(h-103.86)<.0001
    assert abs(deck['deck_start']-37.8)<.001
    apron=np.asarray([[at_r(hill,r,w) for w in np.linspace(-11.,11.,45)] for r in np.linspace(25.,38.,35)])
    assert np.min(apron)>h-.0033 and np.max(apron)<h-.0027,(apron.min(),apron.max())
    deck_edge=[at_r(hill,r,w) for r in np.arange(37.8,49,.1) for w in (-2.25,0,2.25)]
    assert max(deck_edge)<h
    support=[surface(hill,*seat(i)) for i in (-1,1)]
    assert np.max(np.abs(np.array(support)-frame['feet_z']))<.0003
    assert abs(frame.rotation_euler.z-AZ)<.00002
    assert np.linalg.norm(np.array(frame.location)[:2]-CENTRE)<.0001
    cap=verts(hill.data)[420*1440:-2,2]
    assert cap.min()>h-.11 and cap.max()<h+.10
    centroid,n,variance,area=get_axis(hill)
    frame_axes=np.asarray(frame.matrix_world)
    beam=frame_axes[:2,1]
    normals=float(beam@n)
    offset=float((frame_axes[:2,3]-centroid)@np.array([-n[1],n[0]]))
    assert abs(normals)<1.e-6 and abs(offset)<.00008
    return dict(rim_vertices=1440,area_m2=area,area_centre_xy=centroid.tolist(),principal_axis_xy=n.tolist(),axis_azimuth=math.degrees(math.atan2(n[1],n[0])),axis_beam_angle_deg=math.degrees(math.acos(normals)),centre_offset_mm=abs(offset)*1000,axis_variances=variance.tolist(),landing_samples=apron.size,landing_z_m=[apron.min(),apron.max()],bridge_z_m=h,deck_transition_mm=np.round((h-apron.min())*1000,2),summit_elevation_m=[cap.min(),cap.max()],pillar_heights_m=support)
def build(s):
    result=shape(s);result.update(arch(s));result.update(dress(s));result.update(verify(s))
    return result
