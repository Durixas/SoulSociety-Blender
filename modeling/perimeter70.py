"""T70. Keep the west shot rigid and register the four portals to the new 580 m circuit."""
import numpy as np
from math import pi, sin, cos, hypot, asin, atan2
import gate67, nature68, architecture68, street69
from ridge69 import read,write
D=240.
R=580.
C=np.array((0.,340.))
FIELD=nature68.FIELD
HEDGE='T68 · 屋敷林の生垣'
LAND='T68 · 農家の畦道'
WALL=gate67.DISTANT
LEAF=gate67.LEAF
NEAR=gate67.WALL

def forecourt(s):
    # Door and curtain keys are local. No vertex or shape-key space is changed.
    prefix=('Passage of a cart','Shallow runoff','Rain-wet flagstones','Storm gutters','Raked gravel','Windfall •','Hanami ',
            'Sedges','Iris in earthenware','Orchard • leaf duff','West garden • ',NEAR,'West guides • ',LEAF,
            'Approach • chiseled','流魂街  /','石置板葺   /','茅葺   /','Yūzen   /','Doorstones •','炭炉と茶器',
            'T68 · West weeps','湯気','Cooking fire')+tuple('%02d   /   '%i for i in range(9))
    total=light=volume=0
    for o in s.objects:
        if o.name.startswith('Cooking fire.') and o.name!='Cooking fire.001':continue
        if o.type=='LIGHT' and o.data.type!='SUN' and abs(o.location.x)<15 and o.location.y<11:
            light+=1
        elif o.type=='MESH' and o.name.startswith(prefix):
            if o.display_type=='WIRE':volume+=1
            total+=1
        else:continue
        assert o.parent is None and 'T70 old Y' not in o
        o['T70 old Y']=o.location.y
        o.location.y-=D
    assert total==6+5+285+25+3+1+4 and volume==4 and light==54,(total,volume,light)
    # Two narrow gravel pads belong to the close shops. Extend the prepared
    # subgrade under the old and new wards, leaving adjacent top skins disjoint.
    ob=s.objects['Subgrade']
    q=read(ob.data).reshape(-1,8,3)
    assert len(q)==5
    q[1,:,1]=np.where(q[1,:,1]<50,7-D,1015.)
    q[2,:,1]=np.where(q[2,:,1]<-100,-440,-34-D)
    q[3:,:,1]-=D
    write(ob.data,q.reshape(-1,3))
    # Local dirt apron. This is distinct from the mountain forest objects.
    s.objects['Watershed'].location.y-=D
    return dict(moved_meshes=total,local_lights=light,steam_and_fire=volume,inner_plumes_unchanged=9)

def curtain(s):
    o=s.objects[WALL];v=read(o.data)
    # T66 west66.gate groups each buttressed wall bay as four bevelled solids.
    # The three remote gates have separate jambs, leaves, doorposts and bolts.
    q=v[:143*4*96].reshape(143,4,96,3)
    doors=v[143*4*96:].reshape(3,2088,3)
    for d,shift in zip(doors,((D,0),(0,D),(-D,0))):d[:,:2]+=shift
    for i in range(4):
        first=.16247 if i==0 else asin(7.13/340)
        last=.16247 if i==3 else asin(7.13/340)
        p=q[:,i,:,:2];u=p.astype(float)-C
        a=i*pi/2
        r=np.linalg.norm(u,axis=2)
        angle=(np.arctan2(u[:,:,0],-u[:,:,1])-a)%(2*pi)
        t=(angle-first)/(pi/2-first-last)
        assert t.min()>-.001 and t.max()<1.001
        # Preserve the full end profile against the rigid translated returns.
        def end(beta):
            return np.arctan2(r*np.sin(beta),D+r*np.cos(beta)),np.hypot(r*np.sin(beta),D+r*np.cos(beta))
        start,rad0=end(first);stop,rad1=end(last)
        angle=a+start+t*(pi/2-start-stop)
        def roll(x):
            z=np.clip(x*11.,0,1);return 1-z*z*(3.-2.*z)
        rn=r+D
        radius=rn+(rad0-rn)*roll(t)+(rad1-rn)*roll(1-t)
        p[:,:,0]=radius*np.sin(angle);p[:,:,1]=340.-radius*np.cos(angle)
    write(o.data,v)

def remap(xy):
    # Retain the inner four metres for the canal mouth. Narrow the outer
    # alluvial plain radially to fit under the unchanged 3DEP mountain skirt.
    u=xy-C
    r=np.linalg.norm(u,axis=-1)
    r2=r+D-.515*np.maximum(r-345.,0)
    return C+u*(r2/r)[...,None]

def avoid_hills(o,h,v,starts):
    # Test each footprint and its outbuildings against the unmodified
    # mountain surface. Keep dry parcels by shifting an affected house
    # along the foothills onto the nearest free alluvial terrace.
    slices=[v[a:b,:2] for a,b in zip(starts,np.r_[starts[1:],len(v)])]
    centres=np.array([(q.max(0)+q.min(0))*.5 for q in slices])
    half=np.array([(q.max(0)-q.min(0))*.5 for q in slices])
    radii=np.linalg.norm(half,axis=1)
    taps=np.array([(x,y) for x in [-1,0,1] for y in [-1,0,1]])
    def dry(point,extent):
        if np.linalg.norm(point-C)+np.linalg.norm(extent)<676.:return True
        for x,y in point+taps*extent:
            hit,p,n,i=h.ray_cast((float(x),float(y),200.),(0.,0.,-1))
            if hit and p.z>-.48:return False
        return True
    moves=0;max_move=0
    for i,(q,pt,d) in enumerate(zip(slices,centres,half)):
        if dry(pt,d):continue
        t=np.arange(3200)*2.39996323
        radial=pt-C;radial=radial/np.linalg.norm(radial)
        lateral=np.array([-radial[1],radial[0]])
        length=3.51*np.sqrt(1.+np.arange(3200))
        trials=pt+length[:,None]*(np.cos(t)[:,None]*lateral-np.abs(np.sin(t))[:,None]*radial)
        for p in trials:
            if np.linalg.norm(p-C)<593+radii[i] or abs(p[0])<111 and p[1]<0:continue
            if p[0]>0 and abs(p[1]-340)<53:continue
            if not dry(p,d):continue
            space=np.sum((centres-p)**2,axis=1)
            space[i]=1e9
            if np.any(space<(radii+radii[i]+.75)**2):continue
            delta=p-pt
            q+=delta
            max_move=max(max_move,float(np.linalg.norm(delta)))
            centres[i]=p;moves+=1
            break
        else:raise AssertionError(('no free terrace',i))
    assert all(dry(c,e) for c,e in zip(centres,half))
    return dict(homes_and_annexes=len(starts),cleared_footprints=moves,max_offset_m=max_move)

def homes(o,v,h):
    # Detect individual houses from their ground-storey footprints. Fit the
    # whole stock including annexes, balconies and yards by local orthogonal
    # axes rather than shearing the timber framing with the terrain mesh.
    p=v[:,:2].astype('d')
    i=np.flatnonzero((v[:-8,2]==0)&(v[4:-4,2]>2.35)&(v[3:-5,2]==0)&
                     (np.linalg.norm(p[:-8]-p[1:-7],axis=1)>2.5)&(np.linalg.norm(p[:-8]-p[3:-5],axis=1)>2.5))
    assert len(i)==o['homes']+o['outbuildings'] and i[0]==0
    limits=np.r_[i[1:],len(p)]
    for a,b in zip(i,limits):
        centre=p[a:a+4].mean(0)
        t=(centre-C)/np.linalg.norm(centre-C)
        point=remap(centre)
        u=p[a+1]-p[a];u/=np.linalg.norm(u)
        basis=np.stack([u,[-u[1],u[0]]])
        # Scale the two sides separately, retaining right angles and a gap
        # around each farmstead as the former radial interval narrows.
        dims=.487+.59*(1-np.abs(basis@t))**2
        v[a:b,:2]=point+(((p[a:b]-centre)@basis.T)*dims)@basis
    return avoid_hills(o,h,v,i)

def rural(s):
    groups=[o for o in s.objects if o.name.startswith('Outer valley • ') and not o.name.startswith('Outer valley • grove ')]
    assert len(groups)==7
    stats={}
    terrain=s.objects['3DEP • the mountain catchment']
    for o in groups+[s.objects[LAND]]:
        assert np.allclose(o.matrix_world,np.eye(4))
        v=read(o.data)
        if o.name==nature68.FARM:stats.update(homes(o,v,terrain))
        else:v[:,:2]=remap(v[:,:2])
        write(o.data,v)
    # A grouped hedge consists of 196 actual branch and foliage meshes. Translate
    # each shrub independently, preserving scale, species and branch directions.
    h=s.objects[HEDGE]
    q=read(h.data).reshape(h['stems'],-1,3)
    root=np.array([a[a[:,2]<a[:,2].min()+.12,:2].mean(0) for a in q])
    new=remap(root)
    q[:,:,:2]+=(new-root)[:,None,:]
    for a,(x,y) in zip(q,new):
        hit,co,n,idx=terrain.ray_cast((x,y,200.),(0.,0.,-1))
        if hit and co.z>0.:a[:,2]+=co.z
    write(h.data,q.reshape(-1,3))
    s.view_layers[0].update()
    f=s.objects[FIELD]
    trees=[o for o in s.objects if o.name.startswith('Outer valley • grove ') or o.get('T68_ground')==FIELD]
    missing=0
    for ob in trees:
        p=remap(np.array(ob.location[:2]))
        if ob.get('T68_ground')==FIELD:
            h=nature68.query(f,*p)[0]
            if h<-1:
                missing+=1
                hit,co,n,idx=f.closest_point_on_mesh((*p,.08))
                assert hit and hypot(co.x-p[0],co.y-p[1])<1
                p=np.asarray(co[:2])*.93+np.asarray(f.data.polygons[idx].center[:2])*.07
                h=nature68.query(f,*p)[0]
            assert h>-1.
            ob.location.z=h-.265
        if ob.get('T68_ground')!=FIELD:
            hit,co,n,idx=terrain.ray_cast((*p,200.),(0.,0.,-1))
            if hit and co.z>0.:ob.location.z+=co.z
        ob.location.x,ob.location.y=p
    stats.update(hedge_stems=len(root),survey_trees=len(trees),border_corrections=missing)
    return stats

def verify(s):
    for i in range(2,11):
        smoke=s.objects['Cooking fire.%03d'%i]
        assert abs(smoke.location.y)<.00001 and "T70 old Y" not in smoke
    for name in ("Cooking fire","Cooking fire.001","湯気","湯気.001"):
        assert abs(s.objects[name].location.y+D)<.00001
    g=s.objects[LEAF];assert g.animation_data and abs(g.location.y+D)<.0001
    flagged=[o for o in s.objects if 'T70 old Y' in o]
    assert all(abs(o.location.y-o['T70 old Y']+D)<.0001 for o in flagged)
    for n in [NEAR,'West guides • wrought iron',architecture68.WEST,'Watershed','Approach • chiseled stone tōrō']:
        assert abs(s.objects[n].location.y+D)<.0001
    v=read(s.objects[WALL].data)
    r=np.linalg.norm(v[:,:2]-C,axis=1)
    assert 573.8<r.min()<575.8 and 584<r.max()<585
    doors=v[143*4*96:].reshape(3,2088,3)
    for q,(x,y) in zip(doors,((580,340),(0,920),(-580,340))):
        assert np.max(np.abs(q[:,:2]-(x,y)))<8.5
    near=read(s.objects[NEAR].data)
    near[:,1]-=D
    gaps=[]
    for side in (-1,1):
        a=near[(near[:,0]*side>54)&(near[:,2]>22),:2]
        b=v[(v[:,0]*side>54)&(v[:,0]*side<56)&(v[:,1]<-230)&(v[:,2]>22),:2]
        gap=float(np.min(np.linalg.norm(a[:,None,:]-b[None,:,:],axis=2)))
        assert gap<.12,gap
        gaps.append(gap)
    fields=read(s.objects[FIELD].data)
    rf=np.linalg.norm(fields[:,:2]-C,axis=1)
    assert rf.min()>584.8 and rf.max()<805
    n=nature68.verify(s)
    return dict(radius_m=R,west_Y=-D-3.06,gate_count=4,rigidly_moved=len(flagged),minmax_radius_m=[float(r.min()),float(r.max())],near_return_closest_m=gaps,field_limits_m=[float(rf.min()),float(rf.max())],tree_contacts=n['instances_by_surface'],panels=gate67.verify(s)['west_panels'])

def build(s):
    report=forecourt(s);curtain(s)
    report.update(rural(s))
    s.view_layers[0].update()
    report.update(verify(s))
    return report
