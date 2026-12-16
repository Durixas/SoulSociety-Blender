"""Roof walks on the ten existing setbacks and variation in northern courts."""
import math, numpy as np
from random import Random
import architecture68 as a
WALK='T69 · 懺罪宮 / roof walks'
HALL='懺罪宮  /  Terraced white precinct'
NORTH='内郭   |   北町 %02d • 蔵、長屋と中庭'
# door origin, facing, altitude, offsets along wall, depth, stair side.
# First two thresholds open onto a single continuous south-east gallery.
PLAN=[
(7.44,-7.855,0,66.73,-1.81,2.71,3.83,-1),
(12.84,-7.275,0,66.73,-2.69,2.01,4.41,1),
(-7.58,-7.855,0,75.90,-2.37,1.58,6.15,1),
(10.06,-4.59,1,74.96,-2.42,2.11,4.61,1),
(8.335,3.06,1,90.28,-1.52,2.44,3.18,-1),
(-11.24,-4.1,0,92.12,-1.54,1.81,3.53,1),
(-16.2,1.54,3,75.89,-2.62,1.73,3.13,1),
(-5.55,7.32,2,93.03,-2.44,1.87,2.08,-1),
(-1.45,9.775,2,66.73,-1.63,2.39,2.31,1),
(16.4,-6.61,1,60.1,-2.47,2.8,2.91,-1)]

def frame(batch,entry):
    x,y,s,z=entry[:4]
    c=math.cos(a.A);t=math.sin(a.A)
    return a.local_frame(batch,68+x*c-y*t,286+x*t+y*c,a.A+s*math.pi/2,z)

def walks(scene):
    b=a.Batch()
    for i,entry in enumerate(PLAN):
        p,B=frame(b,entry)
        lo,hi,d,exit=entry[4:]
        # Bedded stone with recessed joints. The low step at the side
        # turns onto the unraised perimeter, for routine roof inspections.
        l=.906
        w=hi-lo;x=(lo+hi)*.5
        B(x,(l+d)/2,.047,w-.008,d-l,.124,'granite')
        n=round((d-l)/.58)
        for k in range(n):
            m=3+k%2
            for j in range(m):
                B(lo+w*(j+.5)/m,l+(d-l)*(k+.5)/n,.133,w/m-.012,(d-l)/n-.012,.072,
                  a.LIGHT if (j+k+i)%4 else 'Senzaikyu • ashlar 4',.008)
        edge=hi if exit==1 else lo
        B(edge+.194*exit,1.48,.037,.399,1.18,.117,'stone')
        B(edge+.568*exit,1.48,.018,.367,1.18,.054,'granite')
        # Limestone shoes and bronze-capped timber uprights stand on a
        # continuous raised curb. Leave the lateral stair and walkway open.
        def guard(x0,y0,x1,y1,endposts=True):
            span=math.hypot(x1-x0,y1-y0)
            if span<.48:return
            count=math.ceil(span/1.72)
            def q(f,h):return p(x0+(x1-x0)*f,y0+(y1-y0)*f,h)
            for j in range(count+int(endposts)):
                x=x0+(x1-x0)*j/count;y=y0+(y1-y0)*j/count
                B(x,y,.305,.236,.236,.294,'stone')
                B(x,y,.815,.13,.13,.889,'blackwood')
                B(x,y,1.273,.179,.179,.087,a.COPPER)
            for h,width,depth,m in ((.237,.193,.156,a.LIGHT),(.704,.073,.084,'blackwood'),(1.143,.098,.12,'wood')):
                b.beam(q(0,h),q(1,h),width,depth,m,.013)
        guard(lo+.133,d-.13,hi-.133,d-.13)
        for side,edge in ((-1,lo+.133),(1,hi-.133)):
            if i<2 and side!=exit:continue
            guard(edge,2.17 if side==exit else 1.03,edge,d-.13,False)
    ob=b.flush(WALK,'T69 · 懺罪宮')
    assert not ob.data.validate()

def blocks(scene):
    rng=Random(69921)
    for rank in range(1,6):
        ob=scene.objects[NORTH%rank];me=ob.data
        pts=np.empty((len(me.vertices),3),dtype='f')
        me.vertices.foreach_get('co',pts.ravel())
        # In T66 each property starts with an eight-vertex bed, and each
        # building with a stone plinth. Delimit complete assemblies so tile
        # courses, eaves, wall openings and stoops always follow their house.
        def starts(z):
            inds=np.flatnonzero(abs(pts[:,2]-z)<1.e-5)
            return inds[::4]
        yards=starts(-.151);houses=starts(-.0565);green=starts(-.0355)
        bounds=np.sort(np.r_[yards,houses,green,len(pts)])
        assert len(yards)>0 and yards[0]==0
        mode=rng.choices(range(4),k=len(yards))
        turned=0;changed=0
        for t in houses:
            k=np.searchsorted(yards,t)-1
            assert k>=0
            end=bounds[np.searchsorted(bounds,t)+1]
            h=pts[t:end]
            assert len(h)>120 and np.allclose(h[4:8,2],.5685) and h[:,2].min()>-.057,(rank,t,len(h))
            if mode[k]==0 and rng.random()<.67:continue
            center=h[:4,:2].mean(axis=0)
            basis=h[[1,3],:2]-h[0,:2]
            basis/=np.linalg.norm(basis,axis=1)[:,None]
            local=(h[:,:2]-center)@basis.T
            half=np.abs(local).max(axis=0)
            # Keep the envelope inside the surveyed house rectangle. Short
            # service wings sit to one side and free space for a wider court.
            if half[1]>.82*half[0] and mode[k] in (1,2) and rng.random()<.59:
                local=local[:,::-1].copy();local[:,0]*=-1
                local*=np.array([.97,.97])*half/half[::-1]
                turned+=1
            elif mode[k] in (2,3):
                scale=np.array([rng.uniform(.71,.91),rng.uniform(.81,.98)])
                local*=scale
                local+=half*(1-scale)*np.array([rng.choice((-1,1))*.94,.87 if mode[k]==2 else -.87])
            assert np.all(np.abs(local)<=half+.0001)
            h[:,:2]=center+local@basis
            # Vary the occupied storey heights, preserving the stone plinth,
            # entrance openings and the thickness of the roof tile assembly.
            eave=h[12,2]
            rise=rng.uniform(*((.15,1.25),(-.29,.12),(-.38,.41),(.45,1.94))[mode[k]])
            h[:,2]+=rise*np.clip((h[:,2]-.86)/(eave-.86),0,1)
            changed+=1
        me.vertices.foreach_set('co',pts.ravel());me.update()
        ob['T69_layout']=[len(yards),len(houses),changed,turned]

def verify(scene):
    ob=scene.objects[WALK]
    hall=scene.objects[HALL]
    assert not (ob.modifiers or ob.animation_data or ob.parent)
    count=0
    for entry in PLAN:
        p,_=frame(None,entry)
        z=entry[3];lo,hi,d,side=entry[4:]
        for x in (lo+.19,0.,hi-.19):
            for y in (1.02,d-.22):
                hit,base,_,_=hall.ray_cast(p(x,y,.48),(0,0,-1),distance=.58)
                assert hit and abs(base.z-z)<.03,(entry,x,y,base)
                count+=1
        hit,top,_,_=ob.ray_cast(p(.183,1.141,1.),(0,0,-1),distance=.97)
        assert hit and abs(top.z-z-.169)<.009,(entry,top)
    yards,houses,changes,turns=map(int,np.sum([list(scene.objects[NORTH%j]['T69_layout']) for j in range(1,6)],axis=0))
    assert changes>150 and turns>0
    return dict(terrace_landings=len(PLAN),supports_checked=count,shared_gallery=1,walk_vertices=len(ob.data.vertices),
                north_courts=yards,north_houses=houses,adjusted_houses=changes,turned_houses=turns)
def build(scene):
    assert WALK not in scene.objects
    walks(scene);blocks(scene);scene.view_layers[0].update()
    return verify(scene)
