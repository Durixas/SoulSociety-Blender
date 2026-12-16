"""T71: eight outer wards. Distinct occupations around parcel-specific yards.
Every house and tree, including crowns, ridges and eaves, must sit inside a
recorded, raised gravel parcel. Keep the stone paving for unbuilt public land.
"""
import bpy, json, numpy as np
from math import sqrt, sin, cos, tan, pi, asin
from random import Random
import precinct70 as old
from precinct70 import COL, PREFIX, GOLD, TILE, RI, RO, HALF, PAVE, point, origin
KINDS=('guild','market','storehouse','garden','residential')

class Outer(old.Outer):
    def __init__(self):
        super().__init__()
        rng=Random(87117)
        self.u,self.pick,self.r=rng.uniform,rng.choice,rng.random
        self.parcels=[]
        self.metrics.update(dict.fromkeys(KINDS+('lantern_roofs','individual_bearings'),0))
    def close(self):
        if not self.b.f:return
        name=PREFIX+'%02d'%self.n
        super().close()
        bpy.data.objects[name]['T71 parcels']=json.dumps(self.parcels,separators=(',',':'))
        self.parcels=[]

    def lot(self,a,position,w,d):
        if min(w,d)<13.3:return
        # Land register is local to the ward. Fit each tilted enclosure back
        # inside its allotted rectangle, rather than yawing into its neighbour.
        if self.r()<.52:w,d,a=d,w,a+pi/2
        if self.r()<.5:a+=pi
        skew=self.u(-.122,.122) if self.r()<.59 else 0.
        if skew and min(w,d)>17:
            c,s=cos(skew),abs(sin(skew))
            k=min(w/(w*c+d*s),d/(w*s+d*c))
            w*=k;d*=k;a+=skew
            self.metrics['individual_bearings']+=1
        P=origin(a,*position)
        W=w-4.64;D=d-4.68
        i=len(self.b.v)
        options=['residential','residential','market','garden']
        if min(W,D)>16.5:options+=['guild','guild','storehouse','storehouse']
        if self.sector in (1,5,7):options+=['market']
        kind=self.pick(options)
        self.metrics[kind]+=1
        self.box(P,a,0,0,-.085,w,d,.265,self.pick(('washed gravel','Ward • silt with wet sand','avenue ash')))
        h=self.u(2.02,3.13)+(1.34 if kind=='guild' else 0)
        tint=self.pick(GOLD[:3] if self.r()<.67 else TILE)
        for sign in (-1,1):self.wall(P,a+pi/2,sign*(w/2-.63),0,d-1.25,h)
        self.wall(P,a,0,d/2-.64,w-1.17,h)
        gx=self.u(-.195,.195)*w
        gap=min(self.u(5.3,8.1) if kind in ('market','storehouse') else self.u(2.93,5.),w*.41)
        for sign in (-1,1):
            u=sign*(w/2-.63);v=gx+sign*gap/2
            self.wall(P,a,(u+v)*.5,-d/2+.69,abs(u-v),h)
        if kind=='guild' or (kind=='residential' and self.r()<.38):
            for sign in (-1,1):
                self.box(P,a,gx+sign*gap/2,-d/2+.89,(h+.63)/2,.31,.397,h+.63,'cedar')
            self.box(P,a,gx,-d/2+.89,h+.619,gap+.89,.426,.31,'blackwood')
            self.roof(origin(a,*P(gx,-d/2+.89,0)),a,gap+1.58,1.54,h+.77,.51,tint)
        # All architecture following this index, including towers, stands
        # behind walls. Generate from nonintersecting cells within the lot.
        j=len(self.b.v)
        def house(x,y,s,t,height=None,material=None,grand=False,loft=False):
            if min(s,t)<3.5:return
            angle=a
            pos=P(x,y,0)
            assert abs(x)+s/2<=W/2+.01 and abs(y)+t/2<=D/2+.01,(x,y,s,t,W,D,kind)
            height=height or self.u(3.15,4.26)+(self.u(2.37,3.21) if self.r()<.2 else 0.)
            mat=material or self.pick(TILE)
            self.house(angle,pos,s,t,height,mat,grand)
            if loft:
                # Raised roof monitor above the workshop ridge. Full closed
                # timber cheeks extend into the roof; openings face both ways.
                if t>s:s,t,angle=t,s,a+pi/2
                Q=origin(angle,*pos)
                z=height+t*.325+1.36
                length=self.u(.43,.73)*s
                self.box(Q,angle,0,0,(z+height)/2,length,1.64,z-height,'cedar')
                count=max(3,round(length/1.21))
                for sign in (-1,1):
                    for n in range(count):
                        u=(n+.5-count*.5)*length/count
                        self.box(Q,angle,u,sign*.82,z-.51,.84*length/count,.1,.73,'blackwood')
                self.roof(Q,angle,length+.84,2.42,z,.59,mat)
                self.metrics['lantern_roofs']+=1
        def row(l,r,y,d,scale=(7.3,12.9),tiles=None):
            if r-l<4.35 or d<3.85:return
            count=max(1,round((r-l)/self.u(*scale)))
            spans=[self.u(.73,1.41) for _ in range(count)]
            pitch=(r-l)/sum(spans)
            for part in spans:
                width=pitch*part
                house(l+width/2,y+self.u(-.055,.055)*d,width-self.u(.74,1.23),d*self.u(.74,.885),
                      material=tiles or (tint if self.r()<.45 else self.pick(TILE)))
                l+=width
        def tree(x,y,r):
            if r<1.67:return
            h=min(self.u(5.1,8.92),r/.45)
            self.planting(P(x,y,0),h)
        def tower(x,y):
            self.tower(a,P(x,y,0),self.u(10.9,16.4))
        if kind=='guild':
            # Public assembly hall, two low side halls enclosing a forecourt;
            # a watch house replaces one wing in the wider compounds.
            T=min(12.7,D*self.u(.34,.48))
            L=min(27.,W*self.u(.72,.97))
            offset=self.u(-.45,.45)*(W-L)
            house(offset,(D-T)/2,L,T,self.u(6.4,9.1),tint,True)
            left=D-T
            for sign in [-1,1]:
                x=sign*(W/2-3.48)
                if sign<0 and left>10 and self.r()<.68:
                    tower(x,-D/2+4.06)
                    if left>16:tree(x,-D/2+left-3.4,2.9)
                else:
                    house(x,-T/2,5.9,left-1.75,self.u(3.45,5.0),tint)
            self.box(P,a,offset,(D/2-T)-.44,.106,min(6.5,W-14.),.83,.22,'stone')
        elif kind=='storehouse':
            # Long grain stores with different loading depths and clerestories.
            num=max(2,round(W/self.u(7.85,11.37)))
            bay=W/num
            T=min(D*.61,23.4)
            for n in range(num):
                t=self.u(.72,1)*T
                x=(n+.5-num*.5)*bay
                house(x,(D-t)/2,bay-1.06,t,self.u(4.7,6.68),tint,False,n==0)
                self.box(P,a,x,D/2-t-.6,.184,bay-1.45,1.03,.362,'stone')
            if D-T>10:
                row(-W/2,gx-2.4,-D/2+3.13,6.2)
                row(gx+2.4,W/2,-D/2+3.13,6.2)
        elif kind=='market':
            # Irregular shop frontage, open market shelters and rear workshop.
            T=min(10.6,D*self.u(.38,.55))
            size=min(W,self.u(12.54,24.34))
            house((size-W)/2,(D-T)/2,size,T,self.u(3.89,6.73),tint,False,T>6.2 and size>12)
            row(size-W/2+.72,W/2,(D-T)/2,T)
            left=D-T
            if left>10:
                x0=-W/2
                for x1 in [min(gx-gap/2,W/2),W/2]:
                    if x1-x0>4.5:
                        span=x1-x0-.6
                        y=-D/2+2.55
                        self.roof(origin(a,*P((x0+x1)/2,y,0)),a,span,4.51,3.21,1.06,self.pick(GOLD))
                        n=max(1,round((span-.84)/2.67))
                        for k in range(n+1):
                            x=x0+.72+(span-.84)*k/n
                            for sign in (-1,1):self.box(P,a,x,y+sign*1.69,1.6,.23,.23,3.36,'cedar')
                        self.box(P,a,(x0+x1)/2,y,.25,span-.21,4,.49,'wood')
                    x0=gx+gap/2
                if left>16:row(-W/2,W/2,(4.91-T)/2,left-7.1,(5.9,10.7))
        elif kind=='garden':
            # A high garden wall, one off-centre dwelling and a planted court.
            T=min(D*.56,10.77)
            size=W*self.u(.63,.99)
            house((W-size)/2,(D-T)/2,size,T,self.u(3.47,6.18),tint)
            left=D-T
            if W>16 and left>9:house(-W/2+3.2,-T/2,5.95,left-1.92)
            tree(W/2-min(3.98,W*.36),-T/2,min(3.51,W*.32,left*.46))
            if W>22:tree(W/2-11,-T/2,min(3.24,left*.45))
        else:
            T=min(9.82,D*self.u(.41,.63))
            row(-W/2,W/2,(D-T)/2,T)
            left=D-T
            if left>=9:
                row(-W/2,gx-1.82,-D/2+3.13,6.2)
                row(gx+1.82,W/2,-D/2+3.13,6.2)
                if left>14:
                    mid=(6.6-T)/2
                    if W>=18 and left>=16 and self.r()<.32:
                        tower(-W/2+3.58,mid)
                    else:house(-W/2+3,mid,5.6,left-8.1)
                    tree(W/2-3.67,mid,min(3.17,(left-7.4)/2))
            elif left>5.2:tree(0,-T/2,2.23)
        self.parcels.append((i,j,len(self.b.v),*position[:2],a,w,d))
        self.metrics['plots']+=1
    def sector_build(self,k):
        self.sector=k
        a=k*pi/4
        P=origin(a,0,340)
        # Annular paving ends before the separate close-up southern precinct.
        for side in (-1,1):
            def pt(r,t):
                start=asin(52.03/r) if k==0 else 0
                b=a+side*(start+(HALF-start)*t)
                return point(b,0,-r,.015)
            for i in range(54):
                t=i/54;u=(i+1)/54
                self.b.face([pt(RO,t),pt(RO,u),pt(RI,u),pt(RI,t)][::side],PAVE)
        # Long, broken transverse castle walls end at actual streets.
        a0=a+HALF
        Q=origin(a0,0,340)
        h=self.u(6.91,11.38)
        brk=self.u(410,454)
        brk2=self.u(494,531)
        for lo,hi in [(341,brk-5.6),(brk+5.6,brk2-4.4),(brk2+4.4,570)]:
            self.wall(Q,a0+pi/2,0,-(lo+hi)/2,hi-lo,h,True)

        for sign in [-1,1]:
            x=54.4 if k==0 else 9.87 if k%2==0 else 1.7
            while x<197:
                right=x+self.u(25.95,51.32)
                if right>193:right=206.45
                low=max(sqrt(RI*RI-x*x)+2.4,(right+5.88)/tan(HALF))
                high=sqrt(RO*RO-right*right)-2.6
                lane=self.u(2.8,5.35)
                center=(right+x)/2
                width=right-x
                boundary=self.u(410,467)
                if low+21<boundary<high-24 and self.r()<.72:
                    h=self.u(4.51,7.9)
                    length=width-self.u(4.94,7.47)
                    self.wall(P,a,sign*(x+length/2),-boundary,length,h,True)
                    spans=[(low,boundary-4.14),(boundary+4.14,high)]
                else:
                    spans=[(low,high)]
                for v0,v1 in spans:
                    rows=max(1,round((v1-v0)/self.u(24.78,44.41)))
                    slots=[self.u(.65,1.45) for _ in range(rows)]
                    scale=(v1-v0)/sum(slots)
                    here=v0
                    for part in slots:
                        step=part*scale
                        self.lot(a,P(sign*center,-(here+step*.5),0),width-lane,step-self.u(2.75,4.94))
                        here+=step
                # The triangular ends of the streets carry smaller courtyards.
                width2=width*.5
                cap=max(sqrt(RI*RI-x*x)+2.8,(x+width2+5.88)/tan(HALF))
                if low-cap>17 and width2>16.4:
                    self.lot(a,P(sign*(x+.5*width2),-(low+cap)*.5,0),width2-2.74,low-cap-2.88)
                x=right
                if len(self.b.v)>130000:self.close()
        self.close()


def verify(scene):
    totals=old.verify(scene)
    objs=[o for o in scene.objects if o.name.startswith(PREFIX)]
    for key in KINDS+('individual_bearings','lantern_roofs'):
        totals[key]=sum(int(o[key]) for o in objs)
    parcels,verts,intrusions=0,0,0
    register=[]
    inset,inner,outer=999.,999.,999.
    for ob in objs:
        assert np.allclose(np.asarray(ob.matrix_world),np.eye(4))
        v=np.empty(3*len(ob.data.vertices),'f')
        ob.data.vertices.foreach_get('co',v)
        v=v.reshape(-1,3)
        for i,j,k,x,y,a,w,d in json.loads(ob['T71 parcels']):
            # Signed distance to each side of the surveyed rectangle. The
            # rectangles are convex, so this covers triangle interiors too.
            p=(v[i:k,:2]-[x,y]) @ [[cos(a),-sin(a)],[sin(a),cos(a)]]
            b=[w/2,d/2]-np.abs(p)
            assert b[:8].max()<.0002 and b.min()>-.0002,(b.min(),x,y,w,d)
            register.append((x,y,a,w/2,d/2))
            intrusions+=int(np.count_nonzero((b[j-i:]<0).any(axis=1)))
            if k>j:
                inset=min(inset,float(b[j-i:].min()))
                verts+=k-j
                r=np.hypot(v[j:k,0],v[j:k,1]-340)
                inner=min(inner,float(r.min()-RI))
                outer=min(outer,float(RO-r.max()))
            parcels+=1
    # Separating-axis test between every pair of oriented parcel rectangles.
    # A positive projection gap is a conservative lower bound on actual width.
    table=np.array(register)
    p=table[:,:2]
    a=table[:,2]
    axes=np.stack([np.stack([np.cos(a),np.sin(a)],axis=1),
                   np.stack([-np.sin(a),np.cos(a)],axis=1)],axis=1)
    half=axes*table[:,3:,None]
    projected=np.einsum('jic,jkc->jik',axes,half)
    own=np.abs(projected).sum(axis=2)
    neighbour=np.abs(np.einsum('jic,lkc->jlik',axes,half)).sum(axis=3)
    separation=np.abs(np.einsum('jic,jlc->jli',axes,p[:,None,:]-p[None,:,:]))
    gap=np.max(separation-neighbour-own[:,None,:],axis=2)
    minimum=float(np.maximum(gap,gap.T)[np.triu_indices(parcels,1)].min())
    assert minimum>1. and not intrusions,(minimum,intrusions)
    assert parcels==totals['plots'] and inset>1.8 and min(inner,outer)>3.5
    totals.update(parcel_polygons=parcels,checked_vertices=verts,public_road_intrusions=intrusions,
                  parcel_spacing_lower_bound_m=minimum,
                  eaves_and_crown_setback_m=inset,inner_ring_margin_m=inner,outer_ring_margin_m=outer)
    print('T71 OUTER CHECK',totals,flush=True)
    return totals

def build(scene):
    targets=[o for o in scene.objects if o.name.startswith(PREFIX)]
    assert len(targets)==16 and all(o.data.users==1 and o.users_collection[0].name==COL and 'T71 parcels' not in o for o in targets)
    data=[o.data for o in targets]
    for o in targets:bpy.data.objects.remove(o,do_unlink=True)
    for m in data:
        assert not m.users
        bpy.data.meshes.remove(m)
    city=Outer()
    for i in range(8):city.sector_build(i)
    scene.view_layers[0].update()
    return verify(scene)
