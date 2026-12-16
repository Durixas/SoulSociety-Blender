"""Local runoff, shaded shutters, hinged wickets and worn thresholds."""
import math,numpy as np
import architecture68 as a, gate67 as g
from math import sin,cos,pi,atan2
from random import Random
NAME='T69 · 脇門と跳ね上げ格子'
WICKET='瀞霊廷  /  高札場と脇門 • side wickets and public notices'
ENTRIES=((1,9.335,25.667,3.488,3.72,68,31),(-1,9.685,48.86,5.085,4.63,27,54),
         (1,9.85,62.12,4.831,4.29,46,67))
def pigments(scene):
    return [scene.objects[g.WALL].data.materials[0]]+[m for m in scene.objects[g.LEAF].data.materials if m.name.startswith(g.NEW)]

def wet(ma,wall):
    t=ma.node_tree
    base=t.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node
    ramp=base.inputs[2].links[0].from_node
    level=ramp.inputs[0].links[0].from_node
    assert ma['T68 splash line'] and level.type=='MAP_RANGE'
    head=level.inputs[0].links[0].from_socket
    def node(kind,x,y):
        n=t.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
    def calc(k,x,y,*args):
        n=node('Math',x,y);n.operation=k
        for i,v in enumerate(args):
            if hasattr(v,'is_output'):t.links.new(v,n.inputs[i])
            else:n.inputs[i].default_value=v
        return n.outputs[0]
    xyz=node('SeparateXYZ',-2450,-7300)
    if wall:
        pos=node('NewGeometry',-2810,-7320).outputs['Position']
        for n in list(t.nodes):
            if n.type=='TEX_COORD':
                for l in list(n.outputs['Object'].links):t.links.new(pos,l.to_socket)
    else:pos=node('TexCoord',-2810,-7320).outputs['Object']
    t.links.new(pos,xyz.inputs[0])
    x=calc('ABSOLUTE',-2200,-7300,xyz.outputs[0])
    # Actual centres of paired scuppers on the curved west approach. The
    # narrow innermost source is the wet guide at either side of the leaf.
    step=(.16247-math.asin(7.13/340))/14
    spots=[(6.38,1.41,1.21)]+[(344*sin(math.asin(7.13/340)+step*(j+.5)),r,h)
        for j,r,h in [(0,1.54,1.08),(1,2.48,1.51),(3,1.88,1.25),(6,2.86,1.44),(9,2.28,1.02)]]
    profiles=[]
    for j,(px,width,height) in enumerate(spots):
        y=-6900-360*j
        off=calc('ABSOLUTE',-1780,y,calc('SUBTRACT',-1990,y,x,px))
        n=node('MapRange',-1550,y);n.interpolation_type='SMOOTHERSTEP';n.clamp=True
        t.links.new(off,n.inputs[0])
        for i,v in enumerate((.04,width,height,0.),1):n.inputs[i].default_value=v
        profiles.append(n.outputs[0])
    mask=profiles[0]
    for j,v in enumerate(profiles[1:]):mask=calc('MAXIMUM',-1230+194*j,-7100-260*j,mask,v)
    # Retain T68's porous edge and vertical grain; leave dry intervals
    # between the widely separated channels. Roughness shares this mask.
    out=calc('ADD',-446,-6620,head,calc('SUBTRACT',-213,-6950,1.41,mask))
    t.links.new(out,level.inputs[0])
    level.inputs[1].default_value=-.94
    ma['T69 outlets']=10

def entrances(scene,b):
    rng=Random(99021)
    # Several courses of raised stone, the central route worn into a
    # shallow trough. The dry shoulders are pale; the hollow takes a polish.
    for sign,x,y,w,h,one,two in ENTRIES:
        x*=sign
        for side,angle in ((-1,one),(1,two)):
            ang=math.radians(angle)
            ax=sign*sin(ang);ay=-side*cos(ang)
            az=atan2(ay,ax)
            length=w/2-.259
            high=h-.61
            def Q(u,v,z):
                return x+ax*u-sign*cos(ang)*v,y+side*(w/2-.245)+ay*u-side*sin(ang)*v,z
            def B(u,v,z,dx,dy,dz,m,be=.009):
                b.box(Q(u,v,z),(dx,dy,dz),m,az,be)
            for j in range(2):
                z=.51+j*(high-.44)
                b.rod((x,y+side*(w/2-.156),z),(x,y+side*(w/2-.156),z+.209),.076,'iron',12)
                B(.08,0,z+.09,.27,.244,.103,'iron')
            n=round(length/.168)
            for j in range(n):
                B(length*(j+.5)/n,0,.176+high*.5,length/n-.006,.087,high,'wood' if j%4 else 'cedar')
            for u in (.053,length-.053):B(u,0,.178+high*.5,.111,.149,high+.027,'blackwood')
            for z in (.291,1.19,high+.061):
                B(length/2,.037,z,length,.101,.162,'blackwood')
                for j in range(4):
                    u=length*(.11+.26*j)
                    b.rod(Q(u,.074,z),Q(u,.115,z),.024,'iron • 白道門 worn heads',10)
            B(length-.174,.087,1.395,.125,.071,.36,'iron')
            b.rod(Q(length-.174,.141,1.263),Q(length-.174,.141,1.531),.028,a.COPPER,10)
            for z in (1.28,1.514):
                b.rod(Q(length-.174,.084,z),Q(length-.174,.157,z),.03,a.COPPER,10)
            for j in range(8):
                B(length-rng.uniform(.112,.26),.045,rng.uniform(1.216,1.541),.009,.009,rng.uniform(.021,.131),'graywood',.002)
        for j in range(3):
            # Continuous topography across independently bedded pavers.
            n=9;span=w-.64
            for i in range(n):
                mid=(i+.5-n*.5)*span/n
                path=math.exp(-((mid-.18*sin(y+j*.49))/.586)**2)
                z=.15-.043*path+rng.uniform(-.003,.003)
                m='granite' if path>.3 else 'stone'
                b.box((x+sign*(j*.381-.614),y+mid,(z+.062)*.5),(.376,span/n-.009,z-.062),m,bev=.013)
    assert any(o.name.startswith(WICKET[:22]) for o in scene.objects)

def upper(scene,b):
    rng=Random(69136)
    hits=[]
    for ob in scene.objects:
        if not ob.name.startswith('Ward 0') or ob.type!='MESH':continue
        me=ob.data
        pts=np.empty((len(me.vertices),3),dtype='f')
        me.vertices.foreach_get('co',pts.ravel())
        # Full pane boxes of the T63 timber bay (0.081 m section).
        height=pts[4:,2]-pts[:-4,2]
        ids=np.flatnonzero(((abs(height-1.16)<.0001)|(abs(height-1.39)<.0001))&(pts[:-4,2]>3.83)&
                (np.abs(pts[:-4,0])<18.6)&(np.abs(pts[:-4,0])>10)&(pts[:-4,1]>12)&(pts[:-4,1]<76))
        for i in ids:
            p=pts[i:i+8]
            if len(p)!=8 or not np.allclose(p[:4,2],p[0,2],atol=.0001):continue
            v=p[1,:2]-p[0,:2];u=p[3,:2]-p[0,:2]
            if np.linalg.norm(v)<np.linalg.norm(u):v,u=u,v
            w=np.linalg.norm(v)
            if abs(np.linalg.norm(u)-(.081 if height[i]<1.25 else .11))>.0001 or abs(v[1])<.80*w or not 1.4<w<4.2:continue
            x,y,z=p.mean(axis=0)
            d=v/w;normal=np.array([d[1],-d[0]])
            if x*normal[0]>0:normal*=-1;d=-d
            # Reject the rear of a house by probing outward into the lane.
            test=np.array([x,y])+normal*3.1
            hit,point,_,_=ob.ray_cast((*test,z),(*-normal,0),distance=3.25)
            if not hit or math.hypot(x-point.x,y-point.y)>.34:continue
            if any(abs(y-r)<3.78 and x*s>0 for s,r in hits):continue
            hits.append((x,y))
            # An outward hinged timber lattice stands in front of a deep
            # shaded return and one partly slid shoji. Solid side returns
            # are visible at the travelling camera's oblique viewing angle.
            pt,B=a.local_frame(b,float(x),float(y),atan2(d[1],d[0]),float(z))
            B(0,.235,0,w,.041,1.158,a.BACK)
            B(0,.204,-.57,w+.134,.54,.098,'wood')
            B(0,.201,.579,w+.134,.521,.098,'blackwood')
            f=rng.uniform(.19,.52)
            B((f-1)*w/2,.268,0,w*f,.043,1.077,'paper')
            for j in range(4):B((j/3*f-.5)*w,.302,0,.038,.033,1.076,'graywood',.005)
            for dz in (-.18,.22):B((f-1)*w/2,.301,dz,w*f,.032,.031,'graywood',.005)
            ang=rng.uniform(.57,1.19)
            a0=.423;z0=.528
            def tip(u,l):return pt(u,a0+sin(ang)*l,z0-cos(ang)*l)
            for side in (-1,1):
                e=side*(w*.5-.028)
                B(e,.167,0,.099,.444,1.125,'blackwood')
                b.rod(pt(e,.35,.528),tip(e,0),.064,'iron',10)
                b.beam(pt(e,.34,-.461),tip(e,.91),.052,.055,'wood',.007)
            for k in range(9):
                u=w*(k/8-.5)
                b.beam(tip(u,0),tip(u,1.055),.058 if k%8 else .09,.073,'blackwood',.005)
            for length in (0,.53,1.055):
                b.beam(tip(-w/2,length),tip(w/2,length),.076,.082,'wood',.005)
    print('T69 upper',hits,flush=True)
    return len(hits)

def verify(scene):
    ob=scene.objects[NAME]
    assert not (ob.parent or ob.animation_data or ob.modifiers)
    assert all(m['T69 outlets']==10 for m in pigments(scene))
    gate=g.verify(scene)
    assert ob['casements']>=2
    return dict(windows=ob['casements'],side_wickets=3,hinged_leaves=6,threshold_blocks=81,wet_outlets=10,
                west_identical_panels=gate['west_panels'],vertices=len(ob.data.vertices))
def build(scene):
    assert NAME not in scene.objects
    for j,m in enumerate(pigments(scene)):wet(m,j==0)
    b=a.Batch()
    entrances(scene,b)
    cnt=upper(scene,b)
    ob=b.flush(NAME,'T69 · 西大路')
    ob['casements']=cnt
    assert not ob.data.validate()
    return verify(scene)
