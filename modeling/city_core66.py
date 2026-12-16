import bpy,math,random
from mathutils import Vector
from math import pi,sin,cos
_specs={
'wood':((.118,.054,.025),'wood'),'cedar':((.27,.126,.052),'wood'),'graywood':((.166,.134,.098),'wood'),'vermilion':((.335,.048,.017),'wood'),'blackwood':((.041,.026,.021),'wood'),
'plaster':((.652,.589,.48),'rock'),'white':((.69,.666,.61),'rock'),'stone':((.31,.285,.244),'rock'),'granite':((.118,.114,.109),'rock'),
'slate':((.049,.064,.076),'ceramic'),'tile':((.111,.128,.134),'ceramic'),'clay':((.277,.082,.039),'ceramic'),
'iron':((.058,.055,.051),'metal'),'brass':((.431,.239,.074),'metal'),'paper':((.732,.591,.391),'paper'),'glass':((.052,.066,.07),'glass'),'glow':((.86,.44,.137),'glow'),
'indigo':((.016,.038,.073),'cloth'),'flax':((.57,.46,.302),'cloth'),'red':((.46,.038,.012),'cloth'),'dirt':((.19,.132,.076),'rock'),'moss':((.076,.099,.032),'leaf')}
def col(c,k=1):
    return (*[max(.002,v*k) for v in c[:3]],1)
def link(nt,a,b):
    nt.links.new(a,b)
def node(nt,t,x=0,y=0):
    n=nt.nodes.new('ShaderNode'+t);n.location=(x,y);return n
def noise(nt,pos,scale,x,y,detail=4,roughness=.63,distortion=.08):
    n=node(nt,'TexNoise',x,y)
    for i,v in [('Scale',scale),('Detail',detail),('Roughness',roughness),('Distortion',distortion)]:n.inputs[i].default_value=v
    link(nt,pos,n.inputs['Vector']);return n.outputs[0]
def ramp(nt,out,stops,x,y):
    n=node(nt,'ValToRGB',x,y);r=n.color_ramp
    for i,(t,c) in enumerate(stops):
        el=r.elements[i] if i<2 else r.elements.new(t)
        el.position=t;el.color=c if len(c)==4 else (*c,1)
    link(nt,out,n.inputs[0]);return n.outputs[0]
def mix(nt,x,y,a,b,blend='MULTIPLY',f=1):
    n=node(nt,'MixRGB',x,y);n.blend_type=blend
    for i,v in enumerate((f,a,b)):
        if isinstance(v,(int,float,list,tuple)):n.inputs[i].default_value=v
        else:link(nt,v,n.inputs[i])
    return n.outputs[0]
def op(nt,x,y,op,*args):
    n=node(nt,'Math',x,y);n.operation=op
    for i,v in enumerate(args):
        if isinstance(v,(int,float)):n.inputs[i].default_value=v
        else:link(nt,v,n.inputs[i])
    return n.outputs[0]
def scale(nt,p,v,x,y):
    n=node(nt,'VectorMath',x,y);n.operation='MULTIPLY';n.inputs[1].default_value=v;link(nt,p,n.inputs[0]);return n.outputs[0]
def mat(name,rgb=None,kind=None):
    if not isinstance(name,str):return name
    if name in bpy.data.materials:return bpy.data.materials[name]
    k,_,axis=name.partition(':')
    if rgb is not None:_specs[k]=(rgb,kind or 'rock')
    rgb,typ=_specs[k]
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=col(rgb)
    nt=m.node_tree
    p=nt.nodes.get('Principled BSDF');p.location=(700,220);nt.nodes.get('Material Output').location=(1060,200)
    def val(k,v):p.inputs[k].default_value=v
    geo=node(nt,'NewGeometry',-1550,-180);pos=geo.outputs['Position']
    if typ=='wood':
        v=[6.5]*3;v['XYZ'.index(axis or 'Z')]=.32
        fpos=scale(nt,pos,v,-1300,530)
    elif typ=='cloth' or typ=='paper':
        fpos=node(nt,'TexCoord',-1530,570).outputs['Object']
    else:fpos=pos
    specs={'wood':(3.6,38,.36,.74,.004),'rock':(1.23,56,.52,.85,.012),'ceramic':(2.2,59,.22,.54,.0025),'cloth':(4.3,250,.65,.87,.00058),'metal':(3,76,.23,.61,.002),'leaf':(2,52,.34,.57,.001),'glass':(3.3,46,.045,.19,.00085),'paper':(2,199,.48,.71,.0006),'glow':(2,65,.52,.73,.00065)}
    freq,micro,rl,rh,amp=specs.get(typ,specs['rock'])
    base=noise(nt,fpos,freq,-1020,510,4.2,.64,.43 if typ=='wood' else .13)
    grain=noise(nt,fpos,micro,-1030,-475,2.6,.6,.19)
    if typ=='rock' and k in ['white','plaster']:
        amp=.004;shades=(.55,.94,1.12)
    elif typ=='wood':shades=(.16,.75,1.67)
    else:shades=(.32,.84,1.45)
    pigment=ramp(nt,base,[(.29,col(rgb,shades[0])),(.51,col(rgb,shades[1])),(.685,col(rgb,shades[2]))],-723,527)
    chips=ramp(nt,grain,[(.33,(.49,.45,.44)),(.62,(1.23,1.21,1.17))],-690,-197)
    pigment=mix(nt,-317,454,pigment,chips,f=.57)
    if typ in ('wood','rock','ceramic','metal'):
        streak=noise(nt,scale(nt,pos,(1.25,1.25,.195),-1287,31),2.7,-1020,32,4,.68,.65)
        dirtmask=ramp(nt,streak,[(.31,(.24,.19,.115)),(.49,(.84,.83,.77)),(.6,(1,1,1))],-699,129)
        pigment=mix(nt,-84,461,pigment,dirtmask,f=.67)
        z=node(nt,'SeparateXYZ',-1000,-850);link(nt,pos,z.inputs[0])
        height=op(nt,-665,-891,'MULTIPLY_ADD',base,-1.52,z.outputs[2])
        damp=ramp(nt,height,[(0,(.26,.265,.209)),(.86,(1,1,1))],-430,-842)
        # Clamp the ground tide mark to the foot of the wall.
        nt.nodes[height.node.name].inputs[1].default_value=-.61
        damp.node.color_ramp.elements[1].position=.39
        pigment=mix(nt,152,474,pigment,damp,f=.71)
    link(nt,pigment,p.inputs['Base Color'])
    rough=ramp(nt,base,[(.31,(rl,)*3),(.63,(rh,)*3)],44,150);link(nt,rough,p.inputs['Roughness'])
    bump=node(nt,'Bump',366,-249);bump.inputs['Strength'].default_value=.49;bump.inputs['Distance'].default_value=amp
    link(nt,mix(nt,-36,-230,base,grain,'MIX',.55 if typ!='wood' else .31),bump.inputs['Height']);link(nt,bump.outputs[0],p.inputs['Normal'])
    if typ=='metal':val('Metallic',.84)
    if typ=='glass':val('Metallic',.35);val('Transmission Weight',.32);val('IOR',1.47)
    if typ=='glow':val('Emission Color',col(rgb));val('Emission Strength',4.8)
    if typ=='ceramic':val('Coat Weight',.19);val('Coat Roughness',.24)
    if typ=='cloth':val('Sheen Weight',.23)
    if typ in ('leaf','paper'):
        trans=node(nt,'BsdfTranslucent',960,-472);link(nt,pigment,trans.inputs[0])
        combine=node(nt,'MixShader',1230,104);combine.inputs[0].default_value=.37
        link(nt,p.outputs[0],combine.inputs[1]);link(nt,trans.outputs[0],combine.inputs[2]);out=nt.nodes.get('Material Output');out.location=(1500,50);link(nt,combine.outputs[0],out.inputs[0])
    return m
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
