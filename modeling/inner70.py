"""T70 • seven integrated market courts. x points to existing ward, y into the court."""
import bpy, math
from random import Random
from math import pi,cos,sin
from city_core66 import Batch
NAME='T70 · 七曲り / 白塀、町家と鐘楼'
# Side, anchor Y, return direction, join with ward, exposed corner, total depth,
# building width on outer side, lintel height, bell or shop, tile.
PLAN=[
( 1,20.5, 1,12.01,-1.52,11.4,5.54,3.58,'tea','tile • ochre salts'),
(-1,55.5, 1,14.54,-1.11,13.5,5.36,3.94,'bell','clay'),
( 1,88.87,-1,9.68,-1.94,11.7,4.16,3.37,'store','umber tile'),
(-1,125.,-1,11.53,-1.72,16.4,5.20,4.20,'post','tile • rain-darkened gold'),
( 1,155., 1,14.43,-.98,9.8,5.56,3.54,'tea','kiln rust'),
(-1,179., 1,10.84,-1.85,10.2,5.29,3.87,'store','tile • ochre salts'),
( 1,230.,-1,12.08,-1.22,15.7,5.88,4.12,'bell','umber tile')]
def court(batch,j,params):
    s,Y,d,end,u,L,v,h,kind,tile=params
    r=Random(4082+j)
    def pt(x,y,z):return (s*x,Y+d*y,z)
    def box(x,y,z,w,t,a,m,b=.0):batch.box(pt(x,y,z),(w,t,a),m,0,b)
    def rod(p,q,size,m):batch.rod(pt(*p),pt(*q),size,m,8)
    def beam(p,q,w,t,m):batch.beam(pt(*p),pt(*q),w,t,m)
    def panel(points,m):
        if s*d<0:points=points[::-1]
        batch.face([pt(*p) for p in points],m)
    # Lime-plastered rubble walls, bonded stone foot, projecting paired eaves.
    def screen(x,y,x1,y1,top):
        assert x1>x or y1>y
        c=(x+x1)*.5;k=(y+y1)*.5
        axis=(x1>x);l=x1-x if axis else y1-y
        def band(z,w,t,m,over=0):
            box(c,k,z,l+over if axis else w,w if axis else l+over,t,m,.012)
        band(.168,.537,.484,'granite')
        band(.446,.466,.152,'stone')
        band((.5+top)*.5,.397,top-.5,'white' if j%3 else 'plaster')
        band(top-.025,.458,.097,'wood:X' if axis else 'wood:Y')
        band(top+.064,.74,.127,tile,.083)
        band(top+.159,.434,.103,tile,.109)
        band(top+.234,.182,.062,tile,.12)
        count=max(2,round(l/1.12))
        for n in range(count):
            a=(n+.5)/count
            box(x+a*(x1-x),y+a*(y1-y),.262,l/count-.014 if axis else .571,.571 if axis else l/count-.014,.252,r.choice(('stone','stone','granite')),.014)
        for n in range(1,round(l/.33)):
            a=n/round(l/.33)
            box(x+a*(x1-x),y+a*(y1-y),top+.138,.052 if axis else .72,.72 if axis else .052,.04,tile)
        for xx,yy in ((x,y),(x1,y1)):
            box(xx,yy,top*.5,.48,.48,top,'white',.012)
            box(xx,yy,.235,.57,.57,.56,'stone',.019)
    def roof(x,y,w,l,z,rise,m):
        # Hipped roof with a shortened ridge, fascia, hip rolls and raised tile seams.
        a=w/2;b=l/2;k=max(.18,b-.71*a)
        p=[(x-a,y-b,z),(x+a,y-b,z),(x+a,y+b,z),(x-a,y+b,z)]
        lo=(x,y-k,z+rise);hi=(x,y+k,z+rise)
        panel([p[0],p[1],lo],m);panel([p[1],p[2],hi,lo],m)
        panel([p[2],p[3],hi],m);panel([p[3],p[0],lo,hi],m)
        box(x,y,z-.086,w,l,.174,'blackwood',.018)
        for i,q in enumerate(p):
            q2=p[(i+1)%4]
            beam(q,q2,.123,.122,m)
            rod(q,lo if i<2 else hi,.103,m)
            A=lo if i<2 else hi;B=lo if ((i+1)%4)<2 else hi
            n=round((w if i%2==0 else l)/.365)
            def f(a,b,t):return tuple(xx+(yy-xx)*t for xx,yy in zip(a,b))
            for it in range(1,n):
                t=it/n;endp=f(A,B,t);start=f(q,q2,t)
                rod(start,f(start,endp,.89 if i%2 else .72),.027,m)
        box(x,y,z+rise+.058,.224,2*k+.516,.203,m,.035)
        for side in [-1,1]:
            box(x,y+side*(k+.17),z+rise+.169,.244,.153,.312,m,.013)
    # Offset service gate leading into the court, with a sheltered crossway.
    e=5.55 if j!=2 else 4.83
    width=2.82 if j!=2 else 2.6
    cap=2.12+.18*(j%3)
    screen(u,0,e,0,cap)
    screen(e+width,0,end+.05,0,cap+.045)
    screen(u,.246,u,min(4.42,L*.38),cap-.11)
    for x in (e+.22,e+width-.22):
        box(x,0,.203,.425,.51,.52,'granite',.024)
        box(x,0,1.63,.284,.319,2.52,'wood',.014)
    box(e+.5*width,0,2.71,width+.795,.37,.242,'blackwood:X',.016)
    for side in (-1,1):
        beam((e+.5*width,.89*side,2.84),(e+.5*width,0,3.21),width+1.04,.149,tile)
    box(e+.5*width,0,3.293,width+1.11,.193,.168,tile,.021)
    # Setts over the former paving and a small stone water trough beside the gate.
    a=u+.96
    lo=4.75 if L>11 else 3.96
    hi=L-.64
    w=v-a;l=hi-lo;cx=(v+a)/2;cy=(hi+lo)/2
    for n in range(6):
        k=(lo-.56)/6
        box((u+e+.15)/2,.36+(n+.5)*k,.09,e-u-.54,k-.015,.134,r.choice(('stone','granite','stone')),.011)
    box(u+1.19,1.17,.255,1.41,.705,.47,'granite',.036)
    box(u+1.19,1.17,.49,1.17,.465,.03,'glass',.01)
    for side in [-1,1]:box(u+1.19,1.17+side*.284,.53,1.4,.127,.18,'stone',.016)
    # Timber-fronted inn or store, separated by a recessed threshold and a short turn.
    tower=kind=='bell'
    if tower:
        lo=hi-min(l,5.48);l=hi-lo;cy=(hi+lo)/2
        screen(u+1.,4.61,u+1.,lo-.69,1.98)
    box(cx,cy,.14,w+.55,l+.49,.405,'granite',.034)
    box(cx,cy,.366,w+.404,l+.32,.173,'stone',.021)
    box(cx,cy,(h+.42)/2,w,l,h-.42,'white' if kind!='store' else 'plaster',.019)
    for yy in (lo,hi):
        box(cx,yy,1.31,w-.42,.23,1.933,'wood:X')
        for x in (a+.16,v-.16,cx):
            box(x,yy,1.62,.178,.287,2.61,'wood')
        box(cx,yy,2.48,w+.218,.25,.163,'blackwood:X')
    bays=max(2,round(l/1.95))
    for side in (a,v):
        outward=1 if side==v else -1
        for n in range(bays+1):
            box(side,lo+l*n/bays,(h+.3)*.5,.181,.183,h-.35,'wood')
        for k in range(bays):
            span=l/bays;mid=lo+span*(k+.5)
            door=k==0 and side==a
            up=.446 if door else 1.127
            box(side+outward*.022,mid,(up+2.43)*.5,.09,span-.12,2.43-up,'blackwood' if door else r.choice(('glass','paper','glass')))
            for n in range(1,8):
                box(side+outward*.091,mid+span*(n/8-.5),(up+2.43)*.5,.085,.054,2.43-up,'cedar')
            if door:
                box(side-.384,mid,.136,.773,span,.276,'stone',.016)
                if not tower:
                    for n in range(3):
                        box(side-.18,mid+span*(n-1)*.297,2.19,.043,span*.28,.81,'indigo' if j in (0,3) else 'red',.009)
        for h0 in (.58,2.46,h-.24):box(side,cy,h0,.312,l+.288,.184,'blackwood:Y')
    if not tower:
        roof(cx,cy,w+1.42,l+1.31,h,1.18+.18*(j%3),tile)
        # Lean-to roof of the vendor's bay.
        beam((a+.02,cy,h-.41),(a-1.36,cy,h-.89),l+.52,.121,tile)
        for yy in [lo+.025,hi-.025]:box(a-1.19,yy,(h-.83)*.5,.113,.113,h-.77,'cedar')
    else:
        roof(cx,cy,w+1.06,l+1.04,h,1.16,tile)
        box(cx,cy,h+.57,w-1.02,l-1.,1.73,'white',.012)
        level=h+1.45
        box(cx,cy,level,w-.1,l-.1,.28,'blackwood',.012)
        for i in (-1,1):
            for k in (-1,1):
                box(cx+i*(w*.5-.66),cy+k*(l*.5-.66),level+1.41,.306,.306,2.81,'wood',.013)
            for z0 in (.47,.963,2.63):
                box(cx+i*(w*.5-.66),cy,level+z0,.152,l-.96,.162,'wood:Y')
                box(cx,cy+i*(l*.5-.66),level+z0,w-.96,.152,.162,'wood:X')
        roof(cx,cy,w+.695,l+.8,level+2.98,1.42,'tile • wet hipped bank' if j==1 else 'kiln rust')
        box(cx,cy,level+2.721,w-.87,.279,.338,'wood:X')
        rod((cx,cy,level+2.772),(cx,cy,level+2.17),.102,'iron')
        batch.rod(pt(cx,cy,level+.931),pt(cx,cy,level+2.28),.688,'iron',20,.422)
        rod((cx,cy,level+.87),(cx,cy,level+1.04),.739,'brass')

def verify(scene):
    o=scene.objects[NAME];m=o.data
    assert not o.hide_render and len(m.vertices)>10000
    from mathutils import Vector
    # A traversable lane around every corner and a clear opening through each ward wicket.
    clear=0
    for j,(s,Y,d,end,u,L,v,h,kind,tile) in enumerate(PLAN):
        for q in range(-1,int(L)+2):
            for width in (-1.37,0,1.37):
                hit,*_=o.ray_cast(Vector((-s*(4.77+width),Y+d*q,12)),Vector((0,0,-1)),distance=12.3)
                assert not hit,(j,q,width)
                clear+=1
        x=(4.83+1.3 if j==2 else 5.55+1.41)*s
        for z in (.4,1.9):
            hit,*_=o.ray_cast(Vector((x,Y-d*1.44,z)),Vector((0,d,0)),distance=2.91)
            assert not hit,j
        assert o.ray_cast(Vector((0,Y-1.,1.3)),Vector((0,1,0)),distance=2.)[0]
    return dict(courts=len(PLAN),bell_towers=2,shopfronts=5,offset_lanes=clear,ward_gates=len(PLAN),central_sightline_breaks=len(PLAN),vertices=len(m.vertices),max_height=max(c[2] for c in o.bound_box))
def build(scene):
    assert NAME not in scene.objects
    b=Batch()
    for j,params in enumerate(PLAN):court(b,j,params)
    o=b.flush(NAME,'T70 · 内街')
    assert not o.data.validate()
    scene.view_layers[0].update()
    return verify(scene)
