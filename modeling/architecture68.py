"""T68 weathered west entrance, terrace access and ring watch rooms.
All geometry in metres. No new animation, no external assets or modifiers.
Batch, box bevels and transforms below are from the project's city_core66.
"""
import bpy,math,numpy as np
from math import cos,sin,pi,tau,asin,atan2
from random import Random
from mathutils import Vector
import gate67
COL='T68 · 白道門と懺罪宮'
WEST='T68 · West weeps and stone curb'
UPPER='T68 · Terrace service doors and runoff'
RINGS='T68 · Watch shutters and ridge crests'
IRON='iron'
COPPER='Senzaikyu • patinated eaves'
LIGHT='Senzaikyu • cut ivory limestone'
TILE='Senzaikyu • smoked tile'
BACK='Inner throat • deep return'
R=(99.5,149.,196.,241.,291.)
A=atan2(-71,93)
RING='内郭   |   環城 %02d • 圓垣と望楼'
def mat(name):
    return bpy.data.materials[name] if isinstance(name,str) else name

def collection(name):
    if not isinstance(name,str):return name
    c=bpy.data.collections.get(name)
    if c is None:
        c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c)
    return c
unit=((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))
cube=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def beveled():
    v=[];f=[];idx={}
    for i,fc in enumerate(cube):
        ax=next(a for a in range(3) if len(set(unit[j][a] for j in fc))==1)
        face=[]
        for j in fc:
            idx[(i,j)]=len(v);face.append(len(v));v.append((unit[j],ax))
        f.append(face)
    for i,fc in enumerate(cube):
        for j,k in zip(fc,fc[1:]+fc[:1]):
            u=next(u for u,other in enumerate(cube) if u!=i and j in other and k in other)
            if u>i:f.append([idx[i,k],idx[i,j],idx[u,j],idx[u,k]])
    for j,s in enumerate(unit):
        fc=[idx[i,j] for i in range(6) if (i,j) in idx]
        xyz=[Vector(tuple(c if a==v[i][1] else 0 for a,c in enumerate(s))) for i in fc]
        if (xyz[1]-xyz[0]).cross(xyz[2]-xyz[0]).dot(Vector(s))<0:fc.reverse()
        f.append(fc)
    return v,f
bv,bf=beveled()
def local(d,bev):
    x,y,z=[abs(t)*.5 for t in d]
    if not bev:return [(x*i,y*j,z*k) for i,j,k in unit],cube
    b=min(bev,x*.85,y*.85,z*.85)
    return [((x-(a!=0)*b)*i,(y-(a!=1)*b)*j,(z-(a!=2)*b)*k) for (i,j,k),a in bv],bf
def axes(p,q):
    t=Vector(q)-Vector(p);l=t.length;t.normalize()
    w=t.cross(Vector((0,0,1)))
    if w.length<1e-6:w=Vector((1,0,0))
    else:w.normalize()
    return w,t.cross(w),t,l
class Batch:
    def __init__(self):
        self.v=[];self.f=[];self.m=[];self.s=[]
    def mesh(self,verts,faces,m,smooth=False):
        off=len(self.v);self.v.extend(verts);f=[tuple(off+i for i in fc) for fc in faces]
        self.f.extend(f);self.m.extend(m if isinstance(m,list) else [m]*len(f));self.s.extend([smooth]*len(f))
    def face(self,points,m,smooth=False):
        i=len(self.v);self.v.extend(points);self.f.append(tuple(range(i,len(self.v))));self.m.append(m);self.s.append(smooth)
    def box(self,p,dims,m,a=0,bev=0):
        x,y,z=p;c=cos(a);s=sin(a);v,f=local(dims,bev)
        self.mesh([(x+c*i-s*j,y+s*i+c*j,z+k) for i,j,k in v],f,m)
    def beam(self,p,q,w,d,m,bev=0):
        i,j,k,l=axes(p,q);c=(Vector(p)+Vector(q))*.5;v,f=local((w,d,l),bev)
        self.mesh([tuple(c+i*x+j*y+k*z) for x,y,z in v],f,m)
    def rod(self,p,q,r,m,n=8,r2=None):
        if r2 is None:r2=r
        i,j,k,l=axes(p,q)
        offsets=[i*cos(2*pi*a/n)+j*sin(2*pi*a/n) for a in range(n)]
        v=[tuple(Vector(c)+t*rho) for c,rho in ((p,r),(q,r2)) for t in offsets]
        f=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(a,(a+1)%n,(a+1)%n+n,a+n) for a in range(n)]
        self.mesh(v,f,m)
    def flush(self,name,coll='Details'):
        if not self.f:return None
        me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f)
        lookup={k:i for i,k in enumerate(dict.fromkeys(self.m))}
        for k in lookup:me.materials.append(mat(k))
        me.polygons.foreach_set('material_index',[lookup[k] for k in self.m])
        me.polygons.foreach_set('use_smooth',self.s)
        ob=bpy.data.objects.new(name,me);collection(coll).objects.link(ob);self.__init__();return ob

def wash(ma):
    """A moisture front on the wall, carried up in local space on the moving leaf."""
    t=ma.node_tree
    bs=t.nodes['Principled BSDF']
    def node(kind,x,y):
        q=t.nodes.new('ShaderNode'+kind);q.location=(x,y);return q
    def wire(q,*args):
        for socket,value in zip(q.inputs,args):
            if hasattr(value,'is_output'):t.links.new(value,socket)
            elif value is not None:socket.default_value=value
        return q.outputs[0]
    def op(k,x,y,*args):
        q=node('Math',x,y);q.operation=k
        return wire(q,*args)
    def noise(p,mul,y):
        q=node('VectorMath',-1850,y);q.operation='MULTIPLY'
        t.links.new(p,q.inputs[0]);q.inputs[1].default_value=mul
        n=node('TexNoise',-1590,y)
        t.links.new(q.outputs[0],n.inputs['Vector'])
        n.inputs['Scale'].default_value=1.
        n.inputs['Detail'].default_value=5.
        n.inputs['Roughness'].default_value=.64
        return n.outputs['Fac']
    pos=node('TexCoord',-2180,-5800).outputs['Object']
    z=node('SeparateXYZ',-1800,-6570)
    t.links.new(pos,z.inputs[0])
    streak=noise(pos,(7.3,6.4,.48),-5640)
    mottled=noise(pos,(1.18,1.18,1.75),-6100)
    c=op('MULTIPLY_ADD',-1240,-5700,streak,-1.55,z.outputs['Z'])
    m=op('MULTIPLY_ADD',-980,-5660,mottled,-1.22,c)
    q=node('MapRange',-780,-5710)
    wire(q,m,-.72,.66,0.,1.)
    q.interpolation_type='SMOOTHERSTEP'
    out=node('ValToRGB',-570,-5730)
    t.links.new(q.outputs[0],out.inputs[0])
    for k,color in [(.0,(.32,.31,.255)),(.27,(.544,.516,.436)),(.54,(.713,.705,.655)),(.97,(1.,1.,1.))]:
        ramp=out.color_ramp.elements
        el=ramp[0] if k==0 else ramp[-1] if k==.97 else ramp.new(k)
        el.position=k;el.color=(*color,1.)
    mx=node('MixRGB',-227,-5790)
    mx.blend_type='MULTIPLY'
    base=bs.inputs['Base Color']
    src=base.links[0].from_socket if base.is_linked else tuple(base.default_value)
    t.links.new(wire(mx,1.,src,out.outputs[0]),base)
    # Broad wet patches under runoff streaks, distinct from the original cedar relief.
    r=bs.inputs['Roughness']
    original=r.links[0].from_socket if r.is_linked else tuple([r.default_value]*3+[1.])
    gloss=node('MixRGB',-205,-6160)
    t.links.new(wire(gloss,q.outputs[0],(.23,.23,.23,1.),original),r)
    ma['T68 splash line']=True

def west(scene):
    door=scene.objects[gate67.LEAF]; wall=scene.objects[gate67.WALL]
    for m in [wall.data.materials[0]]+[m for m in door.data.materials if m.name.startswith(gate67.NEW)]:wash(m)
    b=Batch();rng=Random(83127)
    # The original lower plinth follows the actual chord of each stone slab.
    v=np.array([v.co[:] for v in wall.data.vertices]).reshape(2,14,4,24,3)
    scuppers=0
    for i,side in enumerate((-1,1)):
        for j in range(10):
            a=side*(asin(7.13/340)+(.16247-asin(7.13/340))*(j+.5)/14.)
            normal=np.array([sin(a),-cos(a)])
            tangent=np.array([cos(a),sin(a)])
            rad=float(np.max((v[i,j,2,:,:2]-[0,340])@normal))
            assert 343.97<rad<344.1,rad
            width=rad*(.16247-asin(7.13/340))/14.
            def B(u,d,z,w,l,h,m,f=.014):
                x,y=np.array([0,340])+(rad+d)*normal+u*tangent
                b.box((x,y,z),(w,l,h),m,a,f)
            # Footings bedded into the actual limestone. Recesses between
            # blocks on drain bays open into a dark throat behind bronze bars.
            hi=.478+rng.uniform(-.028,.025)
            hole=j%3==0 or j==1
            gap=.72 if hole else .02
            L=-width*.5+.011+(.657 if j==0 and side==1 else 0.)
            H=width*.5-.011-(.657 if j==0 and side==-1 else 0.)
            for l,r in [(L,-gap*.5),(.5*gap,H)]:
                B((r+l)/2,.061,hi*.5-.088,r-l,.285,hi+.176,'Senzaikyu • ashlar '+str(rng.choice([2,3,4,5])),.024)
            B((L+H)/2,.095,hi+.051,H-L,.346,.117,LIGHT,.017)
            B((L+H)/2,.051,hi+.136,H-L,.212,.072,'stone',.011)
            if not hole:continue
            scuppers+=1
            B(0,.015,.213,.74,.066,.527,BACK,.002)
            for k in range(-3,4):B(.09*k,.125,.247,.03,.075,.484,COPPER,.005)
            B(0,.18,.066,.708,.415,.097,'granite')
            B(0,.525,.012,.943,.563,.098,BACK)
            for k in (-1,1):
                B(k*.467,.551,.088,.086,.659,.082,'granite')
                B(0,.566+k*.29,.091,.868,.06,.086,'granite')
            for k in range(-5,6):B(.076*k,.56,.087,.031,.562,.058,IRON,.006)
        # Fixed glide surfaces show directional polishing and dark guide pockets.
        for sign in (-1,1):
            y=-3.06+sign*1.26
            for j in range(3):
                h=1.974-j*.089
                Bx=(6.506+.003*j)*side
                b.box((Bx,y+j*.036-.04,.164+h*.5),(.021,.019,h),'iron • 白道門 worn heads',0,.003)
            for j in range(4):
                b.box((side*6.66,y+sign*.094,.195+.595*j),(.284,.091,.115),IRON,0,.016)
        for k in (-1,1):
            y=-4.075 if k==-1 else 3.981
            x=side*7.353
            for lo,hi,r,matname in [(-.18,.112,.843,'granite'),(.113,.164,.804,IRON),(.165,.31,.761,'iron • 白道門 oxidised lap'),(.305,.338,.776,'iron • 白道門 worn heads')]:
                b.rod((x,y,lo),(x,y,hi),r,matname,64)
    ob=b.flush(WEST,COL);ob['outlets']=scuppers


def local_frame(b,x,y,a,z0):
    def p(u,d,z):return (x+u*cos(a)+d*sin(a),y+u*sin(a)-d*cos(a),z+z0)
    def box(u,d,z,w,l,h,m,f=.014):b.box(p(u,d,z),(w,l,h),m,a,f)
    return p,box

def terraces(scene):
    b=Batch()
    def face(u,v,s,z):
        return local_frame(b,68+u*cos(A)-v*sin(A),286+u*sin(A)+v*cos(A),A+s*pi/2,z)
    # Service doors lead onto existing set-backs, each clear of windows.
    # No threshold is positioned above an unoccupied vertical face.
    entries=[(7.44,-7.855,0,66.73),(-7.58,-7.855,0,75.90),
             (12.84,-7.275,0,66.73),(10.06,-4.59,1,74.96),
             (8.335,3.06,1,90.28),(-11.24,-4.1,0,92.12),
             (-16.2,1.54,3,75.89),(-5.55,7.32,2,93.03),
             (-1.45,9.775,2,66.73),(16.4,-6.61,1,60.1)]
    hall=scene.objects['懺罪宮  /  Terraced white precinct']
    contacts=[]
    for n,(u,v,s,z) in enumerate(entries):
        p,B=face(u,v,s,z)
        hit,sill,normal,idx=hall.ray_cast(p(0,.87,.45),(0.,0.,-1.),distance=.7)
        assert hit and abs(sill.z-z)<.096,(u,v,z,sill)
        contacts.append(abs(sill.z-z))
        B(0,.39,.048,1.92,1.04,.175,'granite',.021)
        B(0,.294,.178,1.757,.783,.103,LIGHT)
        B(0,.105,1.379,1.536,.241,2.32,BACK)
        for j in range(10):
            B((j-4.5)*.134,.228,1.362,.126,.079,2.213,'blackwood' if j in [4,5] else 'wood',.007)
        for sign in (-1,1):
            B(.78*sign,.141,1.379,.199,.49,2.467,'blackwood',.018)
            B(.78*sign,.176,.248,.296,.522,.467,'stone')
            B(.128*sign,.289,1.23,.103,.104,.278,COPPER)
            b.beam(p(.767*sign,.228,2.086),p(.767*sign,.796,2.66),.112,.134,'wood',.009)
        for h in (.432,1.509,2.208):B(0,.278,h,1.354,.053,.096,IRON,.005)
        B(0,.214,2.541,2.034,.575,.258,'blackwood')
        B(0,.468,2.725,2.276,1.067,.141,TILE)
        for i in range(-7,8):
            b.rod(p(.142*i,-.048,2.874),p(.142*i,1.034,2.78),.057,TILE,10)
        B(0,1.017,2.705,2.31,.11,.164,COPPER,.011)
    # Lip, rain head, stand-offs, elbow and spout on exposed setbacks.
    drains=[(-17.683,-11.96,0,63.42,47.16),(-6.16,-14.235,0,75.90,47.16),
            (-2.42,-14.50,0,68.86,47.16),(11.86,-12.365,0,63.3,47.16),
            (18.57,-11.38,0,60.1,47.16),(14.23,-7.275,0,74.96,66.73),
            (8.84,-7.845,0,85.38,63.30),(-11.048,-7.845,0,92.12,75.90),
            (-12.42,-4.10,0,102.83,92.12),(-4.282,-7.685,0,99.58,66.73),
            (10.614,-.39,0,90.28,74.96),(6.23,7.32,2,101.04,82.3)]
    for u,v,s,high,low in drains:
        p,B=face(u,v,s,high)
        B(0,.107,.057,.627,.815,.119,'stone')
        for sign in (-1,1):B(.291*sign,.124,.189,.061,.814,.173,LIGHT)
        B(0,.147,.127,.519,.81,.039,COPPER)
        B(0,.339,-.089,.663,.526,.411,COPPER)
        B(0,.622,-.049,.733,.066,.109,IRON)
        b.rod(p(0,.338,-.256),p(0,.338,-.682),.273,COPPER,14,.123)
        # Seat the shoe just above the first roof below the outlet.
        hit,base,_,_=hall.ray_cast(p(0,.5,-.7),(0.,0.,-1.),distance=high-low+2.)
        if hit and abs(base.z-low)<1.:
            low=base.z
        end=low-high+.369
        b.rod(p(0,.338,-.55),p(0,.338,end),.119,COPPER,16)
        b.rod(p(0,.338,end+.036),p(0,.659,end-.24),.131,COPPER,12)
        for k in np.arange(-.78,end,-2.60):
            B(0,.145,k,.128,.376,.094,IRON)
            b.rod(p(0,.338,k-.065),p(0,.338,k+.065),.155,IRON,16)
    o=b.flush(UPPER,COL)
    o['entries']=len(entries);o['drains']=len(drains);o['max_sill_delta']=max(contacts)

def towers(rank):
    r=R[rank]
    bound=[0,pi/2,.75*pi,pi,pi*1.25,1.5*pi,tau]
    for j,(a,b) in enumerate(zip(bound,bound[1:])):
        start=a+(13.6 if a==0 else 8.46 if j%2 or a==pi else 4.)/r
        end=b-(13.6 if b==tau else 8.46 if b in (pi*.5,pi,pi*1.5) else 4.)/r
        count=max(1,round((end-start)*r/(63+16*rank)))
        for i in range(count):
            t=start+(end-start)*(i+.48)/count
            if rank or t<=.57 or t>=1.29:yield t,i+j
        if j in (0,5):yield (start+3.22/r if not j else end-3.22/r),2*rank+j

def rings(scene):
    b=Batch();rng=Random(678434);count=0;peaks=[];shutters=0
    for rank,r in enumerate(R):
        ob=scene.objects[RING%(rank+1)]
        me=ob.data
        assert np.allclose(ob.matrix_world,np.eye(4))
        h=(17.6,13.7,11.4,8.9,6.15)[rank]
        w=(5.82,4.87,4.32,3.84,3.38)[rank]
        d=min(w,4.75)
        xyz=np.empty(len(me.vertices)*3,dtype='f')
        me.vertices.foreach_get('co',xyz);xyz=xyz.reshape(-1,3)
        seen=np.zeros(len(xyz),dtype=bool)
        for a,n in towers(rank):
            top=h*(1.39+.05*(n%3))+2.2
            x,y=r*sin(a),340-r*cos(a)
            dx=xyz[:,0]-x;dy=xyz[:,1]-y
            u=dx*cos(a)+dy*sin(a);v=-dx*sin(a)+dy*cos(a)
            mask=(np.abs(u)<w*.5+1.34)&(np.abs(v)<d*.5+1.18)&(xyz[:,2]>top-2.79)
            assert mask.sum()>210 and not (mask&seen).any(),(rank,a,int(mask.sum()))
            seen|=mask
            # Keep masonry embedded. Move its summit with the shutters, lower
            # moulding and roof. Vary the pitch above the roof apron.
            offset=rng.uniform(-.074,.089)*h
            pitch=rng.uniform(.77,1.32)
            xyz[mask,2]+=offset+np.maximum(0,xyz[mask,2]-top-.19)*(pitch-1)
            peaks.append(float(xyz[mask,2].max()));top+=offset
            count+=1
            p,B=local_frame(b,x,y,a,top)
            mode=rng.randrange(5)
            if mode in (0,2,4):
                B(0,0,-2.77,w+.27,d+.28,.146,'blackwood' if mode==2 else 'stone')
            for side in [-1,1]:
                if mode in (1,4):B(0,side*(d/2+.118),-.695,.844*w,.42,.164,TILE)
                for j in [-1,0,1]:
                    if mode==0 and j!=0:continue
                    if mode==1 and j==0:continue
                    mid=j*.3*w
                    shutters+=1
                    slot=.79 if j==0 else .63
                    finish='wood' if (n+j)%3 else 'blackwood'
                    B(mid,side*(d/2+.032),-1.75,slot,.126,1.522,BACK)
                    for s in (-1,1):
                        B(mid+slot*.487*s,side*(d/2+.064),-1.74,.087,.172,1.591,finish)
                    for level in [-2.494,-.957]:B(mid,side*(d/2+.074),level,slot+.273,.222,.122,finish)
                    if mode==2:
                        B(mid,side*(d/2+.119),-1.739,slot-.079,.09,1.42,'Senzaikyu • ashlar 4')
                        B(mid,side*(d/2+.17),-1.782,slot-.067,.064,.122,finish)
                    elif mode in (1,3):
                        for k in range(4):B(mid,side*(d/2+.131),-1.309-k*.253,slot-.054,.138,.087,finish)
            if mode in (0,3,4):
                apex=top+.19+(1.74+.257*w)*pitch
                L=max(.14*(w+1.9)*.5,(w+1.9)*.5-.87*(d+1.73)*.5)
                for s in (-1,1):
                    B(s*(L+.15),0,apex-top+.26,.321,.453,.409,TILE)
                    B(s*(L+.172),0,apex-top+.481,.217,.296,.135,'stone')
        me.vertices.foreach_set('co',xyz.ravel());me.update()
    assert count==65,count
    obj=b.flush(RINGS,COL)
    obj['towers']=count;obj['shutters']=shutters
    obj['ridge_range']=[min(peaks),max(peaks)]


def verify(scene):
    g=gate67.verify(scene)
    a,c,t=(scene.objects[n] for n in (WEST,UPPER,RINGS))
    assert not any(o.modifiers or o.animation_data or o.parent for o in (a,c,t))
    assert all(len(o.data.vertices)>2000 and len(o.data.materials)>1 for o in (a,c,t))
    assert g['rivet_heads']==110 and g['identical_base_color_graph']
    assert c['max_sill_delta']<.096 and t['towers']==65 and a['outlets']==10
    return dict(outlets=a['outlets'],terrace_entries=c['entries'],max_sill_step_m=c['max_sill_delta'],
                rainheads=c['drains'],ring_towers=t['towers'],shutters=t['shutters'],ridge_range=list(t['ridge_range']),
                added_vertices=sum(len(o.data.vertices) for o in (a,c,t)))
def build(scene):
    assert WEST not in scene.objects
    west(scene)
    terraces(scene)
    rings(scene)
    for n in WEST,UPPER,RINGS:
        assert not scene.objects[n].data.validate()
    scene.view_layers[0].update()
    return verify(scene)
