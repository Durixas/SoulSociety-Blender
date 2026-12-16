"""South approach. White plaster block corners define the route through three bends.
All dimensions are real metres. Local north stations are measured from the new wall.
"""
import math, random, json, bpy
import numpy as np
from math import sin,cos,pi,hypot,atan2
from mathutils import Vector
from city_core66 import Batch,collection,mat
from houses70 import City
from flight import D
COL='T70 • 西門内町'
WALL='T70 • 内町 / 白い築地塀'
ROAD='T70 • 内町 / 雨の石畳'
HOUSE='T70 • 内町 / 町家と門屋'
FRONT='T70 • 内町 / 石積と排水路'
YELLOW='Borough • 晒瓦'
HONEY='Borough • 麦藁色'
CLAY='Borough • 朱土'
BLACK='Borough • 燻瓦'
PATINA='Borough • 青磁'
TILES=[YELLOW,HONEY,CLAY,BLACK,YELLOW,HONEY,'Borough • 朽葉',PATINA]
LIME=['Yukishiro • 灰白','Yukishiro • 漆喰','Yukishiro • 陰白']
# x0, x1, south, north, height, side with an entrance (0 south 1 east 2 north 3 west)
LOTS=[
 (-2.8,16.7,23.5,34.65,2.43,1),
 (-34.1,-13.47,14.3,39.2,2.15,1),
 (19.7,40.85,12.3,37.5,2.25,3),
 (-38.4,-21.85,43.1,70.7,3.23,1),
 (-17.35,2.05,54.55,67.1,2.65,3),
 (13.7,31.3,47.54,71.6,2.34,3),
 (34.1,50.3,42.7,68.8,2.28,0),
 (-50.1,-37.4,11.95,39.0,2.1,1),
 (-32.9,-11.9,75.4,99.2,2.2,1),
 (-.28,21.7,86.25,103.6,2.24,1),
 (25.6,49.15,76.2,103.3,2.26,3),
 (-49.3,-36.7,76.,102.,2.73,0),
 (-50.55,-40.92,44.5,67.88,2.05,2)
]

def horizontal(b,x0,y0,x1,y1,z,w,h,finish,bevel=0):
    b.box(((x0+x1)*.5,(y0+y1)*.5-D,z),(hypot(x0-x1,y0-y1),w,h),finish,atan2(y1-y0,x1-x0),bevel)
def slight_wall(b,x0,y0,x1,y1,h,tile,shade):
    line=lambda z,w,t,m: horizontal(b,x0,y0,x1,y1,z,w,t,m)
    line(.18,.64,.42,'stone');line(h*.5,.465,h,shade)
    line(h-.224,.561,.084,'blackwood')
    line(h-.019,.847,.162,tile);line(h+.134,.322,.155,tile)
def corner(b,rng,x0,y0,x1,y1,h,tile,shade):
    # Full stone footings, variable-length caps and a two-pitch clay coping.
    L=hypot(x1-x0,y1-y0)
    a=atan2(y1-y0,x1-x0)
    def P(u,v,z):return (x0+u*cos(a)-v*sin(a),y0-D+u*sin(a)+v*cos(a),z)
    def B(u,v,z,w,d,t,m,bev=0):b.box(P(u,v,z),(w,d,t),m,a,bev)
    B(L*.5,0,.087,L+.045,.72,.252,'granite',.02)
    B(L*.5,0,h*.5+.223,L,.472,h-.426,shade,.017)
    B(L*.5,0,.33,L,.584,.332,'stone',.012)
    count=round(L/rng.uniform(.86,1.25))
    for j in range(count):
        side=rng.choice(('stone','stone','granite','Ward • foot-polished granite'))
        B((j+.5)*L/count,0,.316,L/count-.009,.622,.253+rng.uniform(-.009,.009),side,.012)
    B(L*.5,0,.512,L,.677,.118,'Ward • foot-polished granite',.014)
    B(L*.5,0,h-.108,L+.064,.537,.089,'blackwood',.014)
    B(L*.5,0,h-.006,L+.154,.789,.109,'wood:X' if abs(sin(a))<.1 else 'wood:Y',.008)
    for j in range(1,round(L/3.7)):
        B(j*L/round(L/3.7),0,h*.5+.224,.268,.56,h-.544,shade,.023)
    for s in (-1,1):
        b.beam(P(-.104,s*.266,h+.131),P(L+.104,s*.266,h+.131),.522,.105,tile)
        for j in range(round(L/.247)):
            u=j*L/round(L/.247)
            b.rod(P(u,0,h+.237),P(u,s*.495,h+.066),.057,tile,8,.069)
        B(L*.5,s*.433,h+.066,L+.141,.122,.11,tile,.018)
    for j in range(round(L/.64)):
        step=L/round(L/.64)
        b.rod(P(step*j-.008,0,h+.28),P(step*(j+1)+.008,0,h+.28),.113,tile,12,.125)
    # Foundation drain, sloped timber maintenance hatch and small joint scuppers.
    for j in range(int((L-2)/4.2)):
        u=min(L-1.,1.7+4.22*j+rng.uniform(-.38,.38))
        B(u,-.317,.242,.208,.028,.135,'blackwood')
        B(u,-.393,.161,.285,.21,.046,'stone',.011)
    for s in (-1,1):
        B(L*.5,s*.45,.046,L,.196,.018,'granite')
        B(L*.5,s*.58,.065,L,.091,.091,'stone',.007)
def covered_gate(city,P,a,span,tile):
    b=city.b
    def B(u,v,z,w,d,h,m,be=.009):b.box(P(u,v,z),(w,d,h),m,a,be)
    for side in (-1,1):
        u=side*(span*.5-.122)
        B(u,0,.237,.52,.59,.48,'granite',.021)
        B(u,0,1.69,.317,.353,2.67,'wood')
        B(u,-.10,2.855,.442,.883,.178,'blackwood')
        # The leaves sit partially open, pivoted at the jambs.
        angle=a-side*(.32 if side>0 else 1.04)
        for k in range(6):
            dist=.208+(k+.5)*(span/2-.24)/6
            point=P(u-side*dist*cos(angle-a),-side*dist*sin(angle-a),1.37)
            b.box(point,((span/2-.24)/6-.005,.093,2.463),'cedar',angle,.008)
        for z in (.45,2.33):
            b.beam(P(u-side*.21,0,z),P(u-side*(span*.5-.041)*cos(angle-a),-side*(span*.5-.041)*sin(angle-a),z),.135,.172,'blackwood')
    B(0,0,2.84,span+.348,.45,.334,'wood:X')
    B(0,0,.092,span,.953,.172,'stone',.031)
    for j in range(-5,6):B(j*span/11.,0,3.07,.095,1.54,.153,'wood:Y')
    city.roof(P,B,span+1.129,1.842,3.22,.657,tile,.64,True)
def plot(city,rect,id,rich):
    x0,x1,y0,y1,h,k=rect
    rng=city.rng
    tile=(YELLOW,BLACK,HONEY,HONEY,CLAY,BLACK,YELLOW,CLAY,BLACK,YELLOW,HONEY,PATINA)[id%12]
    shade=city.pick(LIME)
    if rich:shade=aged(shade,h)
    vertices=((x0,y0),(x1,y0),(x1,y1),(x0,y1))
    for j,((ax,ay),(bx,by)) in enumerate(zip(vertices,vertices[1:]+vertices[:1])):
        L=hypot(bx-ax,by-ay);a=atan2(by-ay,bx-ax)
        start=.068 if rich else .0
        pieces=[(start,L-start)]
        if j==k:
            u=L*.48
            d=min(3.39,L*.228)
            pieces=[(start,u-d/2),(u+d/2,L-start)]
            if rich:
                p,_=city.frame(a,ax+u*cos(a),ay-D+u*sin(a))
                covered_gate(city,p,a,d,tile)
            else:
                for sign in (-1,1):
                    at=u+sign*(d/2-.088)
                    city.b.box((ax+at*cos(a),ay-D+at*sin(a),1.59),(.259,.32,3.245),'blackwood',a)
                horizontal(city.b,ax+(u-d/2-.22)*cos(a),ay+(u-d/2-.22)*sin(a),ax+(u+d/2+.22)*cos(a),ay+(u+d/2+.22)*sin(a),3.2,1.44,.191,tile)
        for l,r in pieces:
            segment=(ax+l*cos(a),ay+l*sin(a),ax+r*cos(a),ay+r*sin(a),h,tile,shade)
            if rich:corner(city.b,rng,*segment)
            else:slight_wall(city.b,*segment)
        if rich:
            city.b.box((ax,ay-D,h*.5),(.586,.586,h+.078),shade,bev=.024)
            city.b.box((ax,ay-D,.29),(.81,.81,.58),'stone',bev=.028)
            city.b.box((ax,ay-D,h+.124),(.94,.94,.228),tile,bev=.071)
    w=x1-x0;d=y1-y0
    city.b.box(((x1+x0)*.5,(y1+y0)*.5-D,-.025),(w,d,.174),'washed gravel')
    if rich and id in (0,4,9):
        sections=[(.61 if id!=4 else .34,.59,.523,.54)]
    elif min(w,d)>15 and (max(w,d)>19 or not rich):
        if k in (0,2):sections=[(.29,.52,.362,.69),(.75,.62,.302,.54)]
        else: sections=[(.47,.26,.64,.307),(.51,.75,.69,.316)]
    else:sections=[(.485,.5,.62,.58)]
    if id==12:
        sections=[]
    elif id>=13 and w>19 and id%4==1:
        sections=[(.5,.75,.79,.302),(.226,.343,.235,.34),(.76,.307,.241,.29)]
    elif id>=13 and (id%3==0 or min(w,d)<12):
        sections=[(.51,.49,.74,.58)] if w>15 else [(.5,.47,.58,.727)]
    elif id>=13 and w>16 and id%2:
        sections=[(.265,.48,.269,.699),(.694,.732,.398,.284)]
    for i,(u,v,p,q) in enumerate(sections):
        strong=(id in (1,3,6,10,14,23,27,34) and i==0)
        roof=city.pick(TILES) if id not in (0,4,9) else (HONEY if id==0 else YELLOW)
        city.b,old=city.hosts,city.b
        start=len(city.b.v)
        city.house(x0+w*u,y0-D+d*v,0.,w*p,d*q,roof,3,strong)
        city.parts.append((id,start,len(city.b.v)))
        city.b=old
    if rich:
        city.b.box(((x1+x0)/2,y0-D+.896,.071),(w-.92,.576,.062),'stone',bev=.013)

def yard_grid():
    # Leave a winding market lane between two ranks of walled compounds.
    rows=[
      (110,132,[-50,-27,-11],[3,20,34,51]),
      (138,165,[-50,-35,-18,-3],[10,25,51]),
      (171,196,[-51,-32,-9],[5,35,51]),
      (202,220,[-50,-35,-20,-4],[9,25,50]),
      (225,244.5,[-50,-26,-7],[7,20,37,51])]
    out=[];rng=random.Random(71981)
    for bottom,top,west,east in rows:
        for cuts in (west,east):
            for j,(l,r) in enumerate(zip(cuts,cuts[1:])):
                out.append((l+(1.8 if j else 0),r-(1.7 if j<len(cuts)-2 else 0),
                    bottom+rng.uniform(.0,1.8),top-rng.uniform(.05,1.4),
                    rng.uniform(2.06,3.1),rng.choice([0,1,2,3])))
    return out
def extent():
    return LOTS+yard_grid()
def aged(finish,h):
    from city_core66 import node,noise,mix,op,link,ramp,scale
    name=finish+' · T71 '+str(round(h,3))
    if name in bpy.data.materials:return name
    m=mat(finish).copy();m.name=name
    nt=m.node_tree;p=next(t for t in nt.nodes if t.type=='BSDF_PRINCIPLED')
    c=p.inputs['Base Color'];old=c.links[0].from_socket
    pt=node(nt,'NewGeometry',-1500,-1450).outputs['Position']
    g=node(nt,'SeparateXYZ',-1240,-1400);link(nt,pt,g.inputs[0]);z=g.outputs[2]
    drops=noise(nt,scale(nt,pt,(6.,6.,.49),-1220,-1760),1.3,-980,-1730,3.3,.64,.27)
    field=noise(nt,pt,1.24,-950,-1420,3.35,.57,.13)
    zone=op(nt,-700,-1500,'MULTIPLY_ADD',field,.49,.63)
    line=op(nt,-530,-1520,'SUBTRACT',zone,z)
    foot=op(nt,-350,-1540,'MULTIPLY_ADD',line,2.8,.13);foot.node.use_clamp=True
    wind=op(nt,-540,-1800,'MULTIPLY_ADD',drops,1.54,-.535)
    d=op(nt,-380,-1880,'ADD',z,wind)
    lip=op(nt,-140,-1860,'SUBTRACT',d,h-.085)
    lip=op(nt,55,-1890,'MULTIPLY',lip,1.8);lip.node.use_clamp=True
    pigment=mix(nt,150,-890,old,(.51,.542,.474,1.),f=foot)
    pigment=mix(nt,385,-870,pigment,(.622,.581,.516,1.),f=lip)
    link(nt,pigment,c)
    return name

def lane_intervals(y0,y1,margin):
    # Subtract enlarged wall footprints BEFORE laying wet granite.
    lines=[(-51.97,51.97)]
    for l,r,a,b,*_ in extent():
        if y1<=a-margin or y0>=b+margin:continue
        left=l-margin;right=r+margin
        lines=[i for u,v in lines for i in [(u,min(v,left)),(max(u,right),v)] if i[1]-i[0]>.07]
    return lines

def street_floor():
    b=Batch();rng=random.Random(297004)
    b.box((0,128-D,-.065),(104,240,.158),'Ward • silt with wet sand')
    b.flush('T71 • 里坊地基',COL)
    stones=['Wet avenue • stone']*5+['Wet avenue • avenue ash']*2+['Wet avenue • granite']
    # Paved rows vary in length at each courtyard. Borders carry an independent stone drain.
    runs=[]
    for start,end,dy in [(8,108,.682),(108,248,1.03)]:
        n=round((end-start)/dy)
        for j in range(n):
            y=start+(end-start)*j/n;d=(end-start)/n
            for l,r in lane_intervals(y,y+d,.423):
                broad=abs((l+r)/2)>25 or y>107.
                size=3.24 if broad else 1.28
                seq=[rng.uniform(.5,1.28)]+[rng.uniform(.93,1.61) for _ in range(max(0,round((r-l)/size)-1))]
                x=l
                for frac in seq:
                    w=frac*(r-l)/sum(seq)
                    mid=x+w/2;q=y+d/2
                    z=.0468+.0045*sin(1.84*mid+.71*q)+rng.uniform(-.003,.003)
                    step=8 if broad else 24
                    if not runs or runs[-1][-1]!=step:runs.append([len(b.v),len(b.v),step])
                    b.box((mid,q-D,z-.056),(w-.012,d-.013,.112),rng.choice(stones),0.,.0084 if not broad else 0)
                    runs[-1][1]=len(b.v)
                    x+=w
    ground=b.flush(ROAD,COL);ground['edges']=json.dumps(runs)
    return ground
def landscape(s,city):
    sources=[next(o for o in s.objects if o.get('rural_source')=='island_tree_0'+str(k)) for k in (1,2,3)]
    rng=city.rng;planted=[]
    hs=s.objects[HOUSE];w=s.objects[WALL]
    for j,(a,b,c,d,h,k) in enumerate(extent()):
        if j in (12,18,21,28,32):continue
        # Allow no crowns to overhang the street, including irregular scan origins.
        src=sources[(j*2+j//4)%3];lo=np.array(src.bound_box).min(0);hi=np.array(src.bound_box).max(0)
        span=hi-lo
        beds=[(x,y) for x in np.arange(a+2.23,b-2.2,.68) for y in np.arange(c+2.3,d-2.28,.71)]
        rng.shuffle(beds)
        def test(x,y):
            if (k==0 or k==2) and abs(x-(a+b)/2)<2.28:return False
            if (k==1 or k==3) and abs(y-(c+d)/2)<2.33:return False
            for dx in (0,-1.21,1.21):
                for dy in (0,-1.18,1.18):
                    for o in [hs,w]:
                        if o.ray_cast((x+dx,y+dy-D,19.),(0.,0.,-1.),distance=18.79)[0]:return False
            return True
        best=next(((x,y) for x,y in sorted(beds,key=lambda t:-min(t[0]-a,b-t[0],t[1]-c,d-t[1])) if test(x,y)),None)
        if not best:continue
        x,y=best
        if j in (0,4,9) and min(x-a,b-x)<1.94:continue
        ang=rng.uniform(-pi,pi)
        circ=np.array(src.bound_box)[:,:2] @ np.array([[cos(ang),sin(ang)],[-sin(ang),cos(ang)]])
        size=rng.uniform(6.35,9.25)
        sc=min(size*.82/max(span[:2]),(x-a-.38)/-min(circ[:,0]),(b-.38-x)/max(circ[:,0]),(y-c-.38)/-min(circ[:,1]),(d-.38-y)/max(circ[:,1]))
        if sc*max(span[:2])<2.75:continue
        ob=bpy.data.objects.new('T71 · 庭木 %02d'%j,src.data)
        collection(COL).objects.link(ob)
        ob.rotation_euler.z=ang
        ob.scale=(sc,sc,min(size,sc*max(span[:2])*1.72)/span[2])
        ob.location=(x,y-D,.018-lo[2]*ob.scale.z)
        ob['T71 garden']=j
        city.b.box((x,y-D,.068),(1.9,1.715,.135),'Ward • silt with wet sand',bev=.058)
        for k in (-1,1):
            city.b.box((x+k*.974,y-D,.107),(.163,1.97,.22),'stone',bev=.022)
            city.b.box((x,y-D+k*.91,.105),(1.79,.125,.21),'stone',bev=.014)
        planted.append(j)
    print('INSIDE COURTS',planted,flush=True)
    return planted
def feature(city):
    # A grating at the actual stone drain, a wood rack behind the side gate,
    # wall-mounted rain leaders at the two most exposed corners.
    b=city.b
    for x,y in [(-12.77,18.5),(-5.9,35.32),(6.3,53.89),(13.03,62.1),(-11.22,79.9)]:
        b.box((x,y-D,.052),(1.14,.391,.023),'blackwood',bev=.008)
        for j in range(18):b.box((x-.524+j*.061,y-D,.067),(.025,.388,.02),'iron',bev=.003)
    for x,y,h in [(-2.30,23.5,2.43),(1.53,54.55,2.65),(.54,86.25,2.24)]:
        y-=D
        b.rod((x,y-.319,.31),(x,y-.319,h-.02),.057,'iron',12)
        b.rod((x,y-.319,.31),(x,y-.475,.235),.061,'iron',12)
        b.rod((x,y-.319,h-.19),(x,y-.319,h-.057),.073,'brass',14,.13)
        for z in (.49,h-.44):
            b.box((x,y-.301,z),(.152,.203,.043),'blackwood',bev=.01)
    for ix,(x,y,a) in enumerate([(-13.46,26.27,1),(13.69,60.05,-1)]):
        y-=D
        b.box((x+a*.336,y,2.72),(.66,.076,.086),'blackwood',bev=.008)
        b.rod((x+a*.62,y,2.73),(x+a*.62,y,2.485),.012,'iron')
        b.rod((x+a*.62,y,2.011),(x+a*.62,y,2.495),.157,'Ward • lantern washi 0' if not ix else 'Ward • lantern washi 2',20)
        for z in (2.,2.495):
            b.rod((x+a*.62,y,z-.035),(x+a*.62,y,z+.035),.17,'blackwood',20)

def tower(city):
    # Gate corner tower with a conventional tiled hip and open timber gallery.
    x,y=-45.7,53.8-D;p,B=city.frame(0.,x,y)
    B(0,0,6.4,4.8,4.8,12.9,LIME[0],.059)
    B(0,0,.631,5.16,5.16,1.45,'stone')
    for j in range(4):
        _,C=city.frame(j*pi/2,x,y)
        C(0,-2.42,11.3,3.46,.134,1.83,'blackwood')
        for t in range(-6,7):C(t*.269,-2.55,11.34,.09,.166,2.02,'wood')
        C(0,-2.52,10.33,4.14,.441,.163,'graywood')
    city.roof(p,B,6.74,6.74,12.98,2.43,HONEY,.86,True)
def verify(s):
    import flight
    w=s.objects[WALL]
    assert not w.modifiers and s.objects[ROAD].data.polygons and s.objects[HOUSE].data.polygons
    sides=[];clear=[];crossings=[]
    for j in (0,4,9):
        x0,x1,y0,y1,h,k=LOTS[j]
        origin=Vector((0,y0-D-1.,1.41))
        hit,p,n,fi=w.ray_cast(origin,(0,1,0),distance=1.58)
        assert hit and abs(p[1]+D-y0)<.415
        ts=np.arange(1,1081)
        path=np.array([flight.path((f-1)/24) for f in ts])
        x,y,z=path.T;y=y+D
        f=int(np.argmin(abs(y-y0)))
        side='left' if x[f]<x0 else 'right' if x[f]>x1 else 'above'
        cross=dict(station=y0,range_x=[x0,x1],frame=f+1,offset_x=float(x[f]),height=float(z[f]),side=side)
        if j!=9:
            assert z[f]<h and side==('left' if j==0 else 'right')
            m=(y>=y0)&(y<=y1)
            space=np.minimum(x[m]+(13.47 if j==0 else -2.05),(x0 if j==0 else 13.7)-x[m])
            assert min(space)>2.09,(j,cross,min(space))
            clear.append(float(min(space)))
            cross['lateral_margin_wall_centre']=clear[-1]
        sides.append(side);crossings.append(cross)
    trees=[o for o in s.objects if 'T71 garden' in o]
    assert len(trees)>=5
    survey=verify_bounds(s)
    # Trace the street portion and the whole view cone against the new yards.
    blockers=[o for o in s.objects if o.name in (FRONT,HOUSE,WALL,ROAD) or 'T71 garden' in o]
    raymins=[(999.,-1,""),(999.,-1,"")]
    mats=[]
    for o in blockers:
        m=o.matrix_world.copy(); inv=m.inverted()
        mats.append((o,m,inv,inv.to_3x3()))
    for frame in range(172,406):
        a,focus=flight.sample((frame-1)/24.)
        eye=Vector(a[:,3])
        for i in (-3,-2,-1,0,1,2,3):
            for j in (-2,0,2):
                d=Vector(a[:,:3]@np.array([i*6/22.,j*5.0625/22.,-1.])).normalized()
                central=int(i==0 and j==0)
                for o,m,inv,rot in mats:
                    p=inv@eye; u=rot@d
                    hit,h,_,_=o.ray_cast(p,u.normalized(),distance=min(raymins[central][0],50.)*u.length)
                    if hit:raymins[central]=min(raymins[central],((m@h-eye).length,frame,o.name))
    print('NEW LANE PROBES',raymins,flush=True)
    assert raymins[0][0]>2. and raymins[1][0]>12.,raymins
    return dict(road_survey=survey,raymins=raymins,sightline_stops=3,turns=crossings,trees=len(trees),wall_vertices=len(w.data.vertices),entry_wards=len(LOTS)+len(yard_grid()))
def verify_bounds(s):
    import inner70
    def verts(o):
        p=np.empty((len(o.data.vertices),3),'f')
        o.data.vertices.foreach_get('co',p.ravel())
        p[:,1]+=D
        return p
    assert inner70.NAME not in s.objects and all('T70 tree' not in o for o in s.objects)
    lots=extent()
    h=s.objects[HOUSE];p=verts(h)
    inside=[]
    i=0
    for j,a,b in json.loads(h['sections']):
        assert i==a and b>a
        i=b;left,right,lo,hi,*_=lots[j]
        x,y,z=p[a:b].T
        clearance=float(min(x.min()-left,right-x.max(),y.min()-lo,hi-y.max()))
        assert clearance>.35,(j,clearance)
        inside.append(clearance)
    assert i==len(p)
    trees=[]
    for o in s.objects:
        if 'T71 garden' not in o: continue
        j=o['T71 garden'];a,b,c,d,*_=lots[j]
        pts=np.asarray([o.matrix_world@Vector(x) for x in o.bound_box])
        x,y,z=pts.T;y=y+D
        clearance=float(min(x.min()-a,b-x.max(),y.min()-c,d-y.max()))
        assert clearance>.3 and -.03<z.min()<.07,(j,clearance,z.min())
        trees.append(clearance)
    # Each road tile is an axis-aligned rectangle. No house/lot may intersect its footprint.
    g=s.objects[ROAD];m=verts(g)
    data=np.array(json.loads(g['edges']))
    assert data[-1,1]==len(m)
    ranges=[]
    for (a,b,step) in data:
        boxes=m[a:b].reshape(-1,step,3)[:,:,:2]
        ranges.append(np.stack([boxes.min(1),boxes.max(1)],axis=1))
    tiles=np.concatenate(ranges)
    nearest=200
    for a,b,c,d,h,k in lots:
        sep=np.maximum.reduce([a-tiles[:,1,0],tiles[:,0,0]-b,c-tiles[:,1,1],tiles[:,0,1]-d])
        nearest=min(nearest,float(sep.min()))
    assert nearest>.42,nearest
    # Walk a continuous 3 m wide corridor beyond the camera's lift as well.
    way=[(0,8),(-7.89,21),(-7.89,37.5),(7.8,51.5),(7.8,70.3),(-5.65,83.25),(-5.65,105),
        (-3.85,109),(-3.85,132.8),(3.55,138),(3.55,166),(-2.17,170),(-2.17,197),(2.33,201),(2.33,221),(0,226),(0,248)]
    pts=np.concatenate([np.linspace(a,b,1+int(math.dist(a,b)*10)) for a,b in zip(way,way[1:])])
    x,y=pts.T
    gap=min(float(np.max(np.array([a-x,x-b,c-y,y-d]),axis=0).min()) for a,b,c,d,h,k in lots)
    assert gap>2.22,gap
    # Actual low-level sight lines across each station, covering visible frontage/eaves.
    n=0
    for x,y in pts[::4]:
        for u in (x-1.5,x,x+1.5):
            for o in (s.objects[WALL],s.objects[HOUSE],s.objects[FRONT]):
                hit,pt,_,_=o.ray_cast((u,y-D,20),(0,0,-1),distance=19.76)
                assert not hit,(u,y,pt,o.name)
                n+=1
    return dict(street_houses_removed=7,verified_roof_groups=len(inside),tree_envelopes=len(trees),road_slabs=len(tiles),
                paving_to_lot_min_m=nearest,house_inset_m=min(inside),tree_inset_m=min(trees),walkway_stations=len(pts),
                walk_axis_to_lots_m=gap,walkway_rays=n,road_intrusions=0,waypoints=list(map(list,way)))
def build(s):
    import inner70
    before=list(bpy.data.collections[COL].objects)+[s.objects[inner70.NAME]]
    assert len(before)==27 and sum('T70 tree' in o for o in before)==22
    for o in before:
        data=o.data
        bpy.data.objects.remove(o,do_unlink=True)
        if not data.users:bpy.data.meshes.remove(data)
    city=City(TILES,LIME,'Paving • blue-grey granite')
    city.rng.seed(701201);city.hosts=Batch();city.parts=[]
    ground=street_floor()
    for j,lot in enumerate(extent()):
        plot(city,lot,j,j in [0,1,2,4,5,8,9])
    walls=city.b.flush(WALL,COL)
    feature(city)
    city.b.flush(FRONT,COL)
    city.b=city.hosts;start=len(city.b.v)
    tower(city)
    city.parts.append((12,start,len(city.b.v)))
    hs=city.b.flush(HOUSE,COL);hs['sections']=json.dumps(city.parts)
    s.view_layers[0].update()
    landscape(s,city)
    city.b.flush('T71 • 町家 / 树池',COL)
    s.view_layers[0].update()
    info=verify(s)
    info.update(houses=city.report['houses'],roofs=city.report['roofs'],watchtowers=1)
    return info
