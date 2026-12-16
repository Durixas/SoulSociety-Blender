"""T71. The lower service gallery between the two stepped terraces.
All dimensions are in metres. The existing gate, steps, upper cell and
vermilion cornices stay in their original positions.
"""
from math import cos,sin,pi
from random import Random
import bpy
import architecture68 as a
import city69
import patina68 as pc
HALL=city69.HALL
WALK='T71 · 懺罪宮 / Lower gallery'
TRIM='T71 · 懺罪宮 / Lower masonry and rainwater'
COL='T71 · 懺罪宮'
LIME='Senzaikyu • ochre lime '
RED='Terrace • burnt lacquer T66'
DARK='blackwood • covered walk'
ASH='Senzaikyu • ashlar '
PORTALS=((-5.6,3.95,5.08),(9.35,1.87,2.86))
RAIN=(-16.7,14.6)
LEVEL=31.08
def frame(b,tier,side):
    r=(35 if side%2==0 else 45)*.5-1.5*tier
    return city69.frame(b,((0,r,0,-r)[side],(-r,0,r,0)[side],side,0))
def weather(hall,tier):
    # The weather fronts start under each overhang. Oxide wash collects
    # immediately behind the two projecting downpipes on the gate face.
    m=bpy.data.materials[LIME+str(tier)]
    assert m.name in hall.data.materials
    m=m.copy();m.name='T71 · Terrace runoff '+str(tier)
    t=m.node_tree;bs=t.nodes['Principled BSDF']
    pos=pc.node(t,'NewGeometry',1100,3010).outputs['Position']
    def dot(vec,y):
        q=pc.node(t,'VectorMath',1290,y);q.operation='DOT_PRODUCT'
        pc.setv(t,q.inputs[0],pos);q.inputs[1].default_value=vec
        return q.outputs['Value']
    def op(k,x,y,v,w=0.):return pc.mathop(t,k,v,w,x,y)
    co,si=cos(a.A),sin(a.A)
    u=dot((co,si,0),3160);v=dot((-si,co,0),2830);z=dot((0.,0.,1.),2490)
    def dist(x,y,w,target):
        return op('ABSOLUTE',x+180,y,op('SUBTRACT',x,y,w,target))
    def fade(x,y,w,lo,hi):
        n=pc.node(t,'MapRange',x,y);n.clamp=True
        for j,f in enumerate((w,lo,hi,1.,0.)):pc.setv(t,n.inputs[j],f)
        return n.outputs[0]
    x0=68*co+286*si;y0=-68*si+286*co
    r1,r2=(dist(1520,3390-i*235,u,x0+r) for i,r in enumerate(RAIN))
    run=op('MINIMUM',1910,3310,r1,r2)
    face=dist(1520,2890,v,y0-17.5+1.5*tier)
    pipe=op('MAXIMUM',2140,3190,run,face)
    noise=pc.noise(t,pos,(1.82,2.04,.163),1500,2290,.64)
    grime=pc.palette(t,noise,[(.28,(.35,.28,.19)),(.5,(.67,.63,.55)),(.73,(.98,.97,.91))],2010,2240)
    mask=fade(2370,3150,pipe,.17,1.32)
    top=dist(1510,2630,z,(27.9,44.39)[tier])
    foot=dist(1510,1900,z,(7.38,30.70)[tier])
    shade=fade(2210,2640,op('MINIMUM',1990,2600,top,foot),.08,3.5)
    q=op('MAXIMUM',2660,2670,mask,op('MULTIPLY',2490,2580,shade,.75))
    col=pc.tint(t,q,pc.current(bs,'Base Color'),grime,2890,2640)
    pc.setv(t,bs.inputs['Base Color'],col)
    slot=hall.data.materials.find(LIME+str(tier))
    hall.data.materials[slot]=m

def gallery(b):
    p,B=frame(b,1,0)
    # Set down a solid shelf on the tiles, scribe its underside to the
    # existing 0.669/2.132 fall and return a drip below the projecting edge.
    left,right=-9.16,11.86
    mid=(left+right)/2;w=right-left
    z=lambda d:30.747-(d-.76)*.669/2.132
    pts=[p(x,d,h(d)) for h in (z,lambda d:30.883)
         for x,d in ((left,2.83),(right,2.83),(right,.63),(left,.63))]
    b.mesh(pts,a.cube,'granite')
    B(mid,1.791,30.817,w,3.602,.193,'stone')
    B(mid,3.506,30.796,w+.212,.262,.327,a.LIGHT)
    for j in range(16):
        x=left+w*(j+.5)/16
        B(x,1.781,30.996,w/16-.016,3.579,.168,ASH+str(4+j%2))
    for j in range(8):
        x=left+.31+j*(w-.62)/7
        # Under-shelf corbels sit on the existing roof directly above its
        # main rafters. No change to either continuous red band.
        B(x,3.06,30.535,.364,1.02,.393,'stone')
        B(x,2.931,30.287,.314,.752,.217,DARK)
    def guard(x0,d0,x1,d1,n):
        def point(k,h):return p(x0+(x1-x0)*k/n,d0+(d1-d0)*k/n,LEVEL+h)
        for k in range(n+1):
            if x0==x1 and k==n:continue
            for h,side,height,mat in ((.128,.292,.265,'granite'),(.739,.169,1.042,DARK),
                                      (1.268,.234,.126,a.COPPER)):
                b.box(point(k,h),(side,side,height),mat,a.A,.017)
        for h,d,m in ((.125,.174,a.LIGHT),(.614,.104,DARK),(1.121,.159,DARK)):
            b.beam(point(0,h),point(n,h),d,d,m,.012)
    for x in (left+.17,right-.17):guard(x,.12,x,3.394,2)
    guard(left+.17,3.394,right-.17,3.394,12)
    # One formal doorway and a much smaller maintenance entrance, joined
    # by a walk with an uninterrupted 1.5 m clearance beyond the treads.
    for center,width,height in PORTALS:
        wide=width>3
        steps=3 if wide else 1
        floor=LEVEL+steps*.158
        for j in range(steps):
            far=.818+.351*j
            B(center,far*.5,LEVEL+(steps-j-.5)*.158,width+1.19+j*.167,far,.158,a.LIGHT)
            B(center,far+.029,LEVEL+(steps-j)*.158-.052,width+1.222+j*.167,.084,.106,'stone')
        B(center,.053,floor+height/2,width+.301,.141,height,a.BACK)
        n=16 if wide else 10
        for j in range(n):
            B(center+width*((j+.5)/n-.5),.158,floor+.494*height,width/n-.012,.095,
              .986*height,'blackwood',.009)
        for f in (.13,.46,.87):B(center,.218,floor+f*height,width,.061,.133,a.IRON)
        for side in (-1,1):
            x=center+(width*.5+.137)*side
            B(x,.306,floor+height/2,.344,.687,height+.14,RED if wide else DARK)
            B(x,.367,floor+.291,.486,.791,.588,'granite')
            B(x,.411,floor+height-.38,.439,.887,.346,DARK)
            B(center+.167*side,.281,floor+1.31,.138,.131,.33,a.COPPER)
            b.beam(p(x,.537,floor+height-1.116),p(x,1.461,floor+height-.017),.18,.21,DARK,.018)
        head=height+floor
        B(center,.591,head,width+1.39,1.28,.379,DARK)
        B(center,.761,head+.206,width+1.94,1.678,.21,RED if wide else DARK)
        B(center,1.049,head+.366,width+2.314,2.141,.195,a.TILE)
        B(center,2.108,head+.289,width+2.411,.122,.203,a.COPPER)
        for j in range(1+round((width+2.17)/.25)):
            x=center-(width+2.17)*.5+.25*j
            b.rod(p(x,-.015,head+.804),p(x,2.14,head+.458),.093,a.TILE,10)
        # Sloping sheathing under the rounded tile courses.
        b.beam(p(center,.006,head+.686),p(center,2.126,head+.354),width+2.263,.171,a.TILE)

def masonry(b):
    rng=Random(710627)
    for tier in (0,1):
        top=(30.73,47.20)[tier];low=(7.38,30.73)[tier]
        for side in range(4):
            p,B=frame(b,tier,side)
            span=(45,35)[side%2]-tier*3
            # A staggered stone lift under the clerestory, broken around
            # the projecting gallery entrances. Alternate the corner bond.
            lift=(17.71,39.60)[tier] + (.22 if side%2 else 0.)
            left=-span*.5+(.162 if side%2 else -.138)
            n=round(span/2.55)
            cuts=[left]+[span*((i+rng.uniform(-.23,.23))/n-.5) for i in range(1,n)]+[-left]
            for x,y in zip(cuts,cuts[1:]):
                B((x+y)*.5,.032,lift,y-x-.026,.264,.439,ASH+str(rng.choice((4,5,5))),.029)
            B(0,.079,lift+.259,-2*left,.276,.123,a.LIGHT)
            # Deep, louvred guard-room lights. The back of each return
            # lands on the existing blank wall between structural lifts.
            if side==0:
                lights=((-12.8,-10.1,-2.,0.,2.,10.66,13.36),(-12.83,1.73,4.12,8.74))[tier]
            else:
                lights=((-10.26,-7.53,1.67,9.35),(-8.4,-5.37,7.48))[tier]
            for x in lights:
                h=lift+(3.74 if not tier else 1.73)
                B(x,.031,h,1.136,.112,2.134,a.BACK)
                for k in (-1,1):
                    B(x+k*.628,.161,h,.204,.456,2.361,a.LIGHT)
                    B(x+k*.204,.243,h,.069,.109,2.111,'blackwood')
                B(x,.259,h-.22,1.068,.089,.12,a.IRON)
                B(x,.263,h-1.149,1.739,.721,.252,ASH+'4')
                B(x,.221,h+1.118,1.794,.582,.217,ASH+'5')
                B(x,.323,h+1.284,1.941,.768,.142,a.TILE)
            # Paired rainwater conductors on front and return elevations.
            if side not in (0,1):continue
            for x in (RAIN if not side else (-12.20,11.95)):
                z=top-.69
                end=31.46 if tier else (18.86 if side else .77)
                B(x,1.489,z,.884,.74,.503,a.COPPER)
                B(x,1.489,z+.257,.98,.824,.127,a.IRON)
                b.rod(p(x,1.51,z-.189),p(x,1.51,z-.711),.33,a.COPPER,14,.156)
                b.rod(p(x,1.51,z-.697),p(x,1.51,z-1.906),.153,a.COPPER,14)
                b.rod(p(x,1.51,z-1.887),p(x,.423,z-2.847),.161,a.COPPER,14)
                b.rod(p(x,.423,z-2.839),p(x,.423,end),.142,a.COPPER,14)
                b.rod(p(x,.423,end+.074),p(x,.841,end-.252),.153,a.COPPER,14)
                for j in range(1+int((z-end-3.41)/3.1)):
                    k=z-3.411-j*3.1
                    B(x,.182,k,.184,.482,.157,a.IRON)
                    b.rod(p(x,.423,k-.088),p(x,.423,k+.088),.184,a.IRON,14)
    # Faceted ashlar piers framing the original ground-level entrance.
    p,B=frame(b,0,0)
    for x in (-5.68,5.68):
        B(x,.387,1.076,2.012,1.394,2.221,'granite')
        for j in range(16):
            B(x,.297,2.67+j*.942,1.518-.028*j,.976-.025*j,.934,
              ASH+str(min(5,2+j//3)),.043)
        B(x,.351,17.429,1.771,1.061,.414,a.LIGHT)

def verify(scene):
    hall=scene.objects[HALL];walk=scene.objects[WALK];trim=scene.objects[TRIM]
    p,_=frame(None,1,0)
    checks=0;delta=0.
    for x in (-8.62,-5.6,-1.1,3.81,9.35,11.36):
        for d in (1.12,1.89,2.72):
            hit,q,n,_=hall.ray_cast(p(x,d,31.72),(0,0,-1),distance=2.)
            assert hit and n.z>.68,(q,n,x,d)
            mismatch=q.z-(30.747-(d-.76)*.669/2.132)
            assert -.006<mismatch<.137,mismatch
            delta=max(delta,abs(mismatch));checks+=1
    for x,w,h in PORTALS:
        for step in range(1+(3 if w>3 else 1)):
            d=.596+.351*step
            ok,q,_,_=walk.ray_cast(p(x+.08,d,32.36),(0,0,-1),distance=1.43)
            assert ok and abs(q.z-LEVEL-.158*((3 if w>3 else 1)-step))<.002,(q,x,d)
    p,_=frame(None,0,0)
    for x in (-5.68,5.68):
        ok,q,_,_=scene.objects['Subgrade'].ray_cast(p(x,.86,.5),(0,0,-1),distance=.62)
        assert ok and -.034<q.z<.03,q
    for i in range(2):assert 'T71 · Terrace runoff '+str(i) in hall.data.materials
    return dict(lower_portals=2,lower_stairs=4,gallery_floor_m=LEVEL,
                gallery_support_rays=checks,tile_bedding_max_m=delta,
                lower_masonry_piers=2,lower_rainheads=8,weathered_lifts=2,
                vertices=sum(len(o.data.vertices) for o in (trim,walk)))

def build(scene):
    assert WALK not in scene.objects
    for name,make in ((WALK,gallery),(TRIM,masonry)):
        b=a.Batch();make(b)
        o=b.flush(name,COL);assert not o.data.validate()
    for i in (0,1):weather(scene.objects[HALL],i)
    scene.view_layers[0].update()
    return verify(scene)
