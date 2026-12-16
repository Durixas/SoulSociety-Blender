"""T68 on the summit. Freestanding sculptural prop on the summit.
World space mesh only. Nothing is composited over the camera."""
import bpy, bmesh, math, json
import numpy as np
from mathutils import Vector
from math import sin,cos,pi,tau
from hill67 import HILL,point,surface,local,at_r
from ground68 import R,W,FORE,CENTRE,NORMAL,LATERAL,AXIS_LENGTH,AZ,FRAME
OLD='双殛之丘   |   巨型薙刀 · 封印绳束与短链'
NAME='双殛之丘   |   巨型薙刀 · 封印绳束'
HEIGHT=28.92
SWATCH=[
 ('藍鉄',(0.047,0.074,0.135),.84,.31),
 ('青墨',(0.026,0.039,0.067),.77,.38),
 ('月白',(0.80,0.86,0.93),.83,.25),
 ('錆銀',(0.26,0.335,0.405),.83,.33),
 ('鉄紺',(0.089,0.138,0.216),.8,.29),
 ('古銅',(0.419,0.234,0.085),.83,.36),
 ('撚縄',(0.066,0.057,0.048),.10,.72),
 ('鼠縄',(0.108,0.098,0.085),.07,.68),
 ('礎石',(0.225,0.190,0.146),.015,.85)]
def enamel(label,tint,metal,rough):
    if "T67 · "+label in bpy.data.materials:return bpy.data.materials["T67 · "+label]
    mat=bpy.data.materials.new("T67 · "+label)
    mat.use_nodes=True
    mat.diffuse_color=(*tint,1.)
    prim=mat.node_tree.nodes.get("Principled BSDF")
    def new(t,x,y):
        ob=mat.node_tree.nodes.new("ShaderNode"+t)
        ob.location=(x,y);return ob
    join=mat.node_tree.links.new
    geo=new('NewGeometry',-1080,245)
    noise=new('TexNoise',-840,240)
    join(geo.outputs['Position'],noise.inputs['Vector'])
    noise.inputs['Scale'].default_value=5.3 if metal<.4 else 1.28
    noise.inputs['Detail'].default_value=5.5
    noise.inputs['Roughness'].default_value=.66
    ramp=new('ValToRGB',-520,240)
    for stop,x,k in zip(ramp.color_ramp.elements,[.24,.71],[.58,1.19]):
        stop.position=x
        stop.color=(*[min(1.,k*a) for a in tint],1.)
    join(noise.outputs['Fac'],ramp.inputs['Fac'])
    join(ramp.outputs['Color'],prim.inputs['Base Color'])
    prim.inputs['Metallic'].default_value=metal
    value=new("MapRange",-510,-45)
    value.inputs['To Min'].default_value=rough-.13
    value.inputs['To Max'].default_value=rough+.14
    join(noise.outputs['Fac'],value.inputs['Value'])
    join(value.outputs[0],prim.inputs['Roughness'])
    detail=new('TexNoise',-840,-220)
    join(geo.outputs['Position'],detail.inputs['Vector'])
    detail.inputs['Scale'].default_value=42 if metal<.4 else 92
    detail.inputs['Detail'].default_value=3
    bump=new('Bump',-290,-270)
    bump.inputs['Distance'].default_value=.008 if metal<.4 else .002
    bump.inputs['Strength'].default_value=.31 if metal<.4 else .085
    join(detail.outputs['Fac'],bump.inputs['Height'])
    join(bump.outputs['Normal'],prim.inputs['Normal'])
    return mat

class Model:
    def __init__(self):
        self.v=[];self.faces=[];self.material=[];self.smooth=[]
    def row(self,pts):
        i=len(self.v)
        self.v.extend(pts);return list(range(i,len(self.v)))
    def face(self,f,ma,smooth=False):
        self.faces.append(f);self.material.append(ma);self.smooth.append(smooth)
    def skin(self,rows,ma,loop=False,smooth=True):
        if not loop:
            self.face(rows[0][::-1],ma if type(ma)==int else ma[0])
        for a,b in zip(rows,rows[1:]+rows[:1] if loop else rows[1:]):
            for i in range(len(a)):
                j=(i+1)%len(a)
                self.face([a[i],a[j],b[j],b[i]],ma if type(ma)==int else ma[i],smooth)
        if not loop:self.face(rows[-1],ma if type(ma)==int else ma[-1])
    def drum(self,x,y,profile,ma,n=52,rock=False):
        rows=[]
        for z,r in profile:
            pts=[]
            for i in range(n):
                a=tau*i/n
                d=r*(1+.097*sin(3*a+x)+.061*cos(5*a+y)) if rock else r
                pts.append((x+d*cos(a),y+d*sin(a),z+(.014*sin(3*a+x) if rock else 0)))
            rows.append(self.row(pts))
        self.skin(rows,ma,smooth=not rock)
    def tube(self,pts,r,ma,n=10,loop=False):
        pts=list(map(Vector,pts));rows=[];u=None
        for i,q in enumerate(pts):
            deriv=(pts[(i+1)%len(pts) if loop else min(i+1,len(pts)-1)]-pts[i-1 if loop else max(i-1,0)]).normalized()
            if u is None:
                u=Vector((0,0,1)) if abs(deriv.z)<.85 else Vector((0,1,0))
            v=deriv.cross(u).normalized();u=v.cross(deriv)
            rows.append(self.row([tuple(q+r*(u*cos(j*tau/n)+v*sin(j*tau/n))) for j in range(n)]))
        self.skin(rows,ma,loop=loop)
    def link(self,o,u,v,a,b,r,ma):
        pts=[]
        for i in range(32):
            t=i*tau/32;sa=sin(t);ca=cos(t)
            pts.append(o+u*(a*ca)+v*(b*sa*(1+.25*ca*ca)))
        self.tube(pts,r,ma,10,True)
    def crown(self,base):
        # X/Z contour of the illustrated silhouette. Samples trace both curved borders.
        profile=np.array([(0,-.19,.19),(.18,-.33,.31),(.55,-.72,.64),(.86,-1.205,1.02),(.94,-1.215,1.02),(1.10,-1.105,.84),(1.36,-.938,.69),(1.95,-.64,.672),(2.38,-.535,.67),(2.77,-.56,.66),(3.11,-.635,.65),(3.23,-.67,.63),(3.39,-.74,.436),(3.7,-.875,.245),(4.06,-1.019,.181),(4.42,-1.114,.258),(4.71,-1.16,.499),(4.86,-1.169,.87),(4.94,-1.169,.922),(5.48,-1.086,.98),(6.1,-.848,1.058),(6.68,-.466,1.161),(7.10,.03,1.231),(7.43,.529,1.31),(7.66,1.006,1.377),(7.777,1.36,1.40)])
        zs,xl,xr=profile.T
        z=np.concatenate([np.linspace(a,b,5,endpoint=False) for a,b in zip(zs,zs[1:])]+[[zs[-1]]])
        def interp(p):
            k=np.searchsorted(zs,z,side='right').clip(1,len(zs)-1)-1
            dh=zs[k+1]-zs[k];t=(z-zs[k])/dh
            m=np.gradient(p,zs)
            return p[k]+(p[k+1]-p[k])*t*t*(3-2*t)+dh*t*(1-t)*(m[k]*(1-t)-m[k+1]*t)
        rows=[]
        for h,l,r in zip(z,interp(xl),interp(xr)):
            width=r-l;th=min(.167,.30*width)
            rim=min(.29,.2*width)
            q=base+h
            cross=[(l,-.096),(l+rim,-.654),(l+.446*width,-1),(l+.476*width,-1.024),(r-.092*width,-.508),(r,-.24)]
            rows.append(self.row([(x,th*y,q) for x,y in cross]+[(x,-th*y,q) for x,y in reversed(cross)]))
        self.skin(rows,[2,4,3,0,1,3,1,0,3,4,2,2])
        # Crest inset in the dark lower panel, visible from the flight and the reverse.
        for face in (-1,1):
            for scale,y,mat in [(1,.176,3),(.78,.193,1)]:
                a=[(-.23,.72),(0,.344),(.23,.72),(0,1.452)]
                def ring(h):return self.row([(-.04+x*scale,face*h,base+.8+(z-.8)*scale) for x,z in a])
                self.skin([ring(.115),ring(y)],mat,smooth=False)
    def create(self,s,origin,theta):
        mesh=bpy.data.meshes.new('T68 · 台顶封印')
        mesh.from_pydata(self.v,[],self.faces)
        for entry in SWATCH:mesh.materials.append(enamel(*entry))
        mesh.polygons.foreach_set('material_index',np.asarray(self.material,'i'))
        mesh.polygons.foreach_set('use_smooth',np.asarray(self.smooth,'?'))
        mesh.update()
        assert not mesh.validate()
        bm=bmesh.new();bm.from_mesh(mesh)
        assert all(e.is_manifold for e in bm.edges)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh);bm.free()
        obj=bpy.data.objects.new(NAME,mesh)
        s.objects[HILL].users_collection[0].objects.link(obj)
        obj.location=origin;obj.rotation_euler.z=theta
        s.view_layers[0].update()
        return obj

def build(scene):
    hill=scene.objects[HILL];px,py=point(R,W);pz=at_r(hill,R,W)
    assert 103.72<pz<103.95
    old=scene.objects[OLD]
    source_azimuth=float(old.rotation_euler.z)
    theta=AZ
    oldmesh=old.data
    before=old.location.copy()
    assert old['chain_links']==29 and len(oldmesh.vertices)==86744
    assert abs(math.dist(before[:2],point(18.,-65.))-AXIS_LENGTH)<.0001
    bpy.data.objects.remove(old,do_unlink=True)
    if oldmesh.users==0:bpy.data.meshes.remove(oldmesh)
    def world(x,y):
        return px+x*cos(theta)-y*sin(theta),py+x*sin(theta)+y*cos(theta)
    def level(x,y):return surface(hill,*world(x,y))-pz
    model=Model();drum=model.drum
    drum(0,0,[(-.57,.29),(.035,.29),(.18,.23),(.4,.224),(7.08,.207),(18.86,.19),(21.46,.217)],0,64)
    drum(0,0,[(-.38,.57),(.074,.565),(.129,.511),(.18,.316)],8,16,True)
    drum(0,0,[(.134,.34),(.17,.36),(.327,.324),(.395,.258)],1)
    drum(0,0,[(6.09,.21),(6.17,.29),(7.641,.29),(7.74,.214)],1)
    for i in range(9):
        z=6.21+i*.164
        drum(0,0,[(z,.278),(z+.025,.323),(z+.104,.323),(z+.137,.281)],1 if i%3 else 4,48)
    drum(0,0,[(19.78,.19),(19.837,.264),(21.27,.254),(21.38,.20)],4)
    for z,m in [(19.794,3),(19.90,0),(20.67,1),(20.79,5),(21.07,3),(21.247,0)]:
        drum(0,0,[(z,.247),(z+.024,.282),(z+.081,.28),(z+.096,.245)],m)
    model.crown(HEIGHT-7.777)
    # Fan of twelve dark seal cords. Trace the actual irregular plateau at each end.
    anchors=[];gap=[]
    for i in range(12):
        ang=tau*(i+.213)/12+.024*sin(i*2.65)
        dx,dy=cos(ang),sin(ang)
        radius=8.45+.46*sin(i*2.4)+.22*cos(i*1.76)
        while radius>4.8:
            x,y=dx*radius,dy*radius
            h=level(x,y)
            if abs(h)<2.9 and all(abs(level(x+.71*cos(a),y+.71*sin(a))-h)<.45 for a in np.arange(0,tau,.55)):break
            radius-=.15
        assert radius>4.8,(i,radius)
        drum(x,y,[(h-.42,.44),(h+.06,.43),(h+.163,.34),(h+.179,.22)],8,12,True)
        drum(x,y,[(h+.1,.225),(h+.17,.24),(h+.238,.19),(h+.342,.126)],1,24)
        e=Vector((dx,dy,0));z=Vector((0,0,1))
        model.link(Vector((x,y,h+.36)),z,e,.151,.11,.038,3)
        a=Vector((.249*dx,.249*dy,6.3+.46*(i%3)))
        b=Vector((x-dx*.044,y-dy*.044,h+.488))
        direction=(b-a).normalized()
        v=Vector((-dy,dx,0));normal=v.cross(direction)
        def rope(t):return a.lerp(b,t)-z*(4*t*(1-t)*(.188+.035*sin(i*2.71)))
        pts=[rope(t) for t in np.linspace(0,1,48)]
        model.tube(pts,.063,6,12)
        gap.extend(q.z-level(q.x,q.y)-.084 for q in pts)
        for k in range(3):
            def strand(t):
                phase=2*pi*(k/3.+t*31.)
                return rope(t)+.043*(normal*sin(phase)+v*cos(phase))
            model.tube([strand(t) for t in np.linspace(0.,1.,272)],.032,6 if k else 7,6)
        for t in (.032,.968):
            model.tube([rope(t-d) for d in (-.012,.012)],.084,1,12)
        anchors.append([*world(x,y),h+pz,radius])
    assert min(gap)>.23,min(gap)
    o=model.create(scene,(px,py,pz),theta)
    o['summit_contacts']=json.dumps(anchors)
    o['source']='03_双殛之丘/03_双殛本体.webp + 04_封印绳索.webp'
    o['T67 location']=list(before)
    o['T67 azimuth']=source_azimuth
    o['chain_links']=0;o['min_free_cord_clearance']=float(min(gap))
    return verify(scene)
def verify(s):
    ob=s.objects[NAME];hill=s.objects[HILL]
    anchors=json.loads(ob['summit_contacts'])
    assert len(anchors)==12 and ob['chain_links']==0 and OLD not in s.objects
    assert len(ob.data.vertices)==86744-29*32*10
    # Confirm the old suspended loops were removed from the actual geometry.
    assert max(abs(v.co.x) for v in ob.data.vertices if 15<v.co.z<21.0)<.33
    a=np.asarray(ob.matrix_world)
    f=np.asarray(s.objects[FRAME].matrix_world)
    toward=f[:2,3]-a[:2,3]
    axis=toward/np.linalg.norm(toward)
    # Adopt the measured summit axis instead of the earlier nominal quarter-turn.
    from ground68 import get_axis
    centre,n,_,_=get_axis(hill)
    normal_error=abs(float((a[:2,3]-centre)@np.array([-n[1],n[0]])))
    assert normal_error<.00008 and abs(ob.rotation_euler.z-AZ)<.000002
    assert abs(np.linalg.norm(toward)-AXIS_LENGTH)<.0001
    off=abs(float(toward@f[:2,1]))
    bearing=abs(float(toward@a[:2,1]))
    assert off<.00008 and bearing<.00008,(off,bearing)
    assert -axis@a[:2,0]>.99999 and -axis@f[:2,0]>.99999
    errors=[abs(surface(hill,x,y)-z) for x,y,z,r in anchors]
    assert max(errors)<.002 and ob['min_free_cord_clearance']>.23
    x,y,z=ob.location
    assert abs(surface(hill,x,y)-z)<.002 and math.dist(point(R,W),(x,y))<.0003
    assert abs(max(p.co.z for p in ob.data.vertices)-HEIGHT)<.003
    assert not ob.modifiers and not ob.animation_data
    assert all(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value==0. for m in ob.data.materials)
    return dict(origin_xyz=(x,y,z),axis_offset_mm=1000*normal_error,turn_clockwise_deg=round(math.degrees(ob["T67 azimuth"]-ob.rotation_euler.z),5),gap_m=AXIS_LENGTH,front_lateral_error_mm=off*1000.,centreline_miss_mm=bearing*1000.,prop_height_m=HEIGHT,vertices=len(ob.data.vertices),cords=len(anchors),chain_links=ob['chain_links'],anchor_max_vertical_error_m=max(errors),min_rope_gap_m=ob['min_free_cord_clearance'],anchors=anchors,blue_fx=False)
