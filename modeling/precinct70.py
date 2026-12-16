"""Outer residential belt from the day panorama. Dimensions in metres.

Each of eight bearings defines a local rectilinear land survey. Courts are
clipped against a circular inner and outer reserve and their diagonal bulwarks.
Lots are never instanced as groups. Keep the close gate precinct independent.
"""
import bpy,numpy as np
from math import sqrt,hypot,sin,cos,tan,pi,tau,asin
from random import Random
from city_core66 import Batch,cube
COL='T70 · 外町と八つの境垣'
PREFIX='T70 • 外町 '
LIME=['Yukishiro • 漆喰','Yukishiro • 灰白','Yukishiro • 陰白']
GOLD=['Borough • 麦藁色','Borough • 晒瓦','Borough T66 kiln rust . lime',
      'Borough T66 clay . lime','Borough T66 kiln rust','Borough T66 kiln rust . rain']
TILE=GOLD*3+['Borough • 朱土','Borough • 朽葉','Borough • 藍鼠','Borough • 燻瓦','Borough • 青磁','Borough • 栗皮']
PAVE='Paving • blue-grey granite'
RI=337.35;RO=573.5
HALF=pi/8
def point(a,x,y,z):
    return (x*cos(a)-y*sin(a),340+x*sin(a)+y*cos(a),z)
def origin(a,x,y,z=0):
    c,s=cos(a),sin(a)
    def p(u,v,h):return x+c*u-s*v,y+s*u+c*v,z+h
    return p

class Outer:
    def __init__(self):
        rng=Random(87031)
        self.u,self.pick,self.r=rng.uniform,rng.choice,rng.random
        self.b=Batch()
        self.metrics=dict(houses=0,plots=0,watchtowers=0,trees=0,wall_segments=0,partitions=0,tiles=0)
        self.n=0
    def close(self):
        if not self.b.f:return
        name=PREFIX+'%02d'%self.n
        obj=self.b.flush(name,COL)
        obj['district']=self.sector
        for k,v in self.metrics.items():obj[k]=v
        self.metrics=dict.fromkeys(self.metrics,0)
        self.n+=1
    def box(self,P,a,x,y,z,w,d,h,m):
        assert min(w,d,h)>0
        self.b.box(P(x,y,z),(w,d,h),m,a)
    def roof(self,P,a,w,d,z,h,material,palace=False):
        # A hip top on a pair of swept roof pitches with a complete soffit.
        half=w/2;end=d/2
        peak=max(.11,half-end*(self.u(.52,.96) if palace else self.pick((.15,.48,.83,.92))))
        def q(t,u,j):
            return P(u*(half-(half-peak)*t),j*end*(1-t),
                     z+h*t*(.77+.23*t)+.15*(1.-t)*u**4)
        for j in (-1,1):
            for lo,hi in [(-1,-.73),(-.73,.73),(.73,1)]:
                for l,r in [(0,.42),(.42,1)]:
                    self.b.face([q(l,lo,j),q(l,hi,j),q(r,hi,j),q(r,lo,j)][::-j],material)
                self.b.beam(q(0,lo,j),q(0,hi,j),.136,.185,'blackwood')
            self.b.face([q(0,j,-1),q(0,j,1),q(1,j,1)][::j],material)
            self.b.beam(q(0,j,-1),q(0,j,1),.137,.204,'blackwood')
            # Selected roofs include raised vertical courses at the foreground.
            if palace or (self.sector in [0,1,7] and self.r()<.58):
                ribs=max(2,round(w/self.u(.52,.74)))
                for i in range(1,ribs):
                    u=2*i/ribs-1.
                    for l,r in [(0,.42),(.42,1)]:
                        self.b.beam(q(l,u,j),q(r,u,j),.079,.085,material)
            for side in (-1,1):
                self.b.beam(q(0,j,side),q(1,j,side),.126,.157,material)
        self.box(P,a,0,0,z-.067,w-.08,d-.08,.17,'blackwood')
        self.box(P,a,0,0,z+h+.031,2*peak+.25,.26,.197,material)
        self.metrics['tiles']+=1
    def house(self,a,pos,w,d,h,finish,large):
        if d>w:w,d,a=d,w,a+pi/2
        if self.r()<.5:a+=pi
        P=origin(a,*pos)
        def B(*args):self.box(P,a,*args)
        W=w-1.23;D=d-1.33
        B(0,0,.25,W+.29,D+.24,.593,'stone')
        B(0,0,h/2+.15,W,D,h-.12,self.pick(LIME))
        B(0,0,.78,W+.075,D+.079,.551,'graywood')
        B(0,0,h-.114,W+.32,D+.32,.294,'blackwood')
        if h>5:
            B(0,0,3.12,W+.18,D+.2,.182,'wood')
            B(0,-D*.5-.211,3.18,W+.54,.64,.161,'slate')
        for sign in (-1,1):
            at=sign*(D*.5+.023)
            n=max(1,round(W/self.u(2.6,3.57)))
            width=W/n
            for i in range(n):
                x=(i-.5*n+.5)*width
                if i==0 and sign<0:
                    B(x,at,1.38,.73*width,.167,2.5,'blackwood')
                    B(x,at-.217,.214,width*.96,.65,.34,'stone')
                    B(x,at-.174,2.69,width*.95,.46,.154,'wood')
                    if h<5:continue
                B(x,at,h-1.31,width*.73,.111,1.28,'wood')
                B(x,at+.058*sign,h-1.31,width*.61,.06,.98,self.pick(('paper','blackwood','glass')))
                if large:B(x,at+.114*sign,h-1.31,.112,.099,1.27,'wood')
            for i in range(n+1):B(-W*.5+i*width,at,h/2,.144,.165,h,'cedar')
        self.roof(P,a,w,d,h+.12,self.u(.19,.326)*d,finish,large)
        self.metrics['houses']+=1
    def planting(self,pos,h):
        # Multiple forked masses, not facing cards. All crown lobes have a branch.
        P=origin(self.u(0,tau),*pos)
        self.b.rod(P(0,0,-.14),P(0,0,h*.92),.20,'Bark',6,.071)
        phase=self.u(0,tau)
        for i in range(8):
            ang=phase+2.4*i
            t=.42+i*.06
            rad=self.u(.143,.207)*h
            x,y=np.array([sin(ang),cos(ang)])*rad*(1-i*.114)
            self.b.rod(P(0,0,(t-.26)*h),P(x,y,t*h),.084,'Bark',5,.027)
            pts=[P(x,y,t*h-rad*.58)];faces=[]
            for j in range(2):
                for k in range(7):
                    a=ang+k*tau/7+.2*j
                    q=rad*self.u(.72,1.14)*(1-.25*j)
                    pts.append(P(x+q*cos(a),y+q*sin(a),t*h+rad*(j*.76+self.u(-.23,.23))))
            pts.append(P(x,y,t*h+1.18*rad))
            for k in range(7):
                l=k+1;r=(k+1)%7+1
                faces.extend([(0,r,l),(l,r,r+7,l+7),(l+7,r+7,15)])
            self.b.mesh(pts,faces,self.pick(('Tsuyu 0 2','Tsuyu 1 2','Tsuyu 1 0','Tsuyu 3 0')),True)
        self.metrics['trees']+=1
    def wall(self,P,a,x,y,length,h,major=False):
        w=.49 if not major else 1.29
        m=self.pick(LIME)
        thick=w+.132
        self.box(P,a,x,y,(h-.19)/2,length,w,h+.19,m)
        self.box(P,a,x,y,.306,length+.018,thick,.683,'stone')
        self.box(P,a,x,y,h-.134,length+.05,w+.127,.14,'wood')
        self.box(P,a,x,y,h+.037,length+.102,w+.446,.201,self.pick(GOLD if major else TILE))
        self.box(P,a,x,y,h+.163,length+.05,w*.73,.115,self.pick(GOLD if major else TILE))
        self.metrics['wall_segments']+=1
        if major:
            n=max(2,round(length/7.79))
            for i in range(1,n):
                dx=(i/n-.5)*length
                self.b.box(tuple(np.add(P(x,y,.5*h),(dx*cos(a),dx*sin(a),0))),(.47,w+.42,h),m,a)
            self.metrics['partitions']+=1
    def tower(self,a,pos,height):
        P=origin(a,*pos)
        def B(*args):self.box(P,a,*args)
        w=self.u(3.37,4.78);d=self.u(3.14,4.34)
        B(0,0,height/2-.11,w,d,height+.22,self.pick(LIME[:2]))
        B(0,0,.82,w+.33,d+.34,1.93,'stone')
        for s in (-1,1):
            for j in range(3):
                B((j-1)*w*.3,s*d*.5,height-1.69,.37,.122,1.37,'blackwood')
            B(s*w*.5,0,height-1.69,.139,.4,1.37,'blackwood')
        B(0,0,height-.31,w+.29,d+.39,.154,'wood')
        B(0,0,height,w+.43,d+.58,.186,'blackwood')
        self.roof(P,a,w+1.35,d+1.44,height+.16,self.u(2.02,2.78),self.pick(GOLD),True)
        self.metrics['watchtowers']+=1
    def lot(self,a,position,w,d):
        # Parcel boundary includes stone edging. All building footprints and
        # eaves are contained in non-overlapping rows around the central well.
        if min(w,d)<13:return
        if self.r()<.37:w,d,a=d,w,a+pi/2
        if self.r()<.5:a+=pi
        P=origin(a,*position)
        self.box(P,a,0,0,-.078,w,d,.228,self.pick(('washed gravel',PAVE,'avenue ash',PAVE)))
        h=self.u(1.93,3.09)
        tint=self.pick(TILE)
        for sign in (-1,1):
            self.wall(P,a+pi/2,sign*(w/2-.64),0,d-1.6,h)
        self.wall(P,a,0,d/2-.65,w-1.27,h)
        gx=self.u(-.213,.213)*w
        gap=self.u(2.63,4.02)
        for sign in (-1,1):
            u=sign*(w/2-.64);v=gx+sign*gap/2
            self.wall(P,a,(u+v)*.5,-d/2+.65,abs(u-v),h)
        if self.r()<.43:
            for sign in (-1,1):
                self.box(P,a,gx+sign*gap/2,-d/2+.65,(h+.63)/2,.291,.371,h+.63,'cedar')
            self.box(P,a,gx,-d/2+.65,h+.619,gap+.89,.421,.31,'blackwood')
            self.roof(origin(a,*P(gx,-d/2+.65,0)),a,gap+1.58,1.73,h+.77,.49,tint)
        W=w-4.18;D=d-4.86
        back=min(self.u(5.87,9.42),D*.45 if D>14 else D-.92)
        front=min(self.u(4.38,7.82),D*.34) if D>14 else 0
        def row(l,r,y,depth,grand):
            if r-l<5.1 or depth<3.9:return
            N=max(1,round((r-l)/self.u(8.87,15.47)))
            bins=[self.u(.81,1.27) for _ in range(N)]
            step=(r-l)/sum(bins)
            for i,part in enumerate(bins):
                k=step*part
                if k>=5.2:
                    large=grand and i==0 and k>9
                    self.house(a,P(l+k/2,y,0),k-self.u(.57,1.35),depth*self.u(.84,1),
                              self.u(3.28,4.08)+(self.u(2.49,3.3) if large or self.r()<.18 else 0),
                              tint if self.r()<.38 else self.pick(TILE),large)
                l+=k
        row(-W/2,W/2,(D-back)/2,back,self.r()<.39)
        if front:
            row(-W/2,gx-1.68,(front-D)/2,front,False)
            row(gx+1.68,W/2,(front-D)/2,front,False)
        corridor=D-back-front
        mid=(front-back)/2
        for sign in (-1,1):
            if corridor>7.4 and W>15 and self.r()<.78:
                width=min(6.85,W*.27)
                self.house(a,P(sign*(W-width)/2,mid,0),width,min(corridor-1.35,self.u(7,16.38)),self.u(3.1,4.31),self.pick(TILE),False)
        if corridor>6.3 and W>14 and self.r()<.61:
            q=self.u(-.11,.11)*W
            self.planting(P(q,mid,0),self.u(5.13,8.21))
            if W>24 and self.r()<.41:
                self.planting(P(q+(-2.2 if q>0 else 2.2),mid+.47,0),self.u(4.1,6.5))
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
            if hi-lo>52:
                self.tower(a0,Q(0,-self.u(lo+11,hi-12),0),h*self.u(1.47,1.94)+2)
        for sign in [-1,1]:
            x=54.4 if k==0 else 8.82 if k%2==0 else .42
            last=None
            while x<197:
                right=x+self.u(29.45,47.09)
                if right>193:right=206.45
                low=max(sqrt(RI*RI-x*x)+.4,(right+4.47)/tan(HALF))
                high=sqrt(RO*RO-right*right)-.7
                lane=self.u(2.8,5.35)
                center=(right+x)/2
                width=right-x
                boundary=self.u(410,467)
                if low+21<boundary<high-24:
                    h=self.u(4.51,7.9)
                    length=width-self.u(4.94,7.47)
                    self.wall(P,a,sign*(x+length/2),-boundary,length,h,True)
                    if last and abs(last-boundary)>4.1:
                        self.wall(P,a+pi/2,sign*x,-.5*(last+boundary),abs(last-boundary),h,True)
                    if self.r()<.32 and width>31:
                        self.tower(a,P(sign*(x+length-4.08),-boundary,0),h+self.u(5.62,11.34))
                    last=boundary
                    spans=[(low,boundary-4.14),(boundary+4.14,high)]
                else:
                    last=None
                    spans=[(low,high)]
                for v0,v1 in spans:
                    rows=max(1,round((v1-v0)/self.u(29.64,41.42)))
                    slots=[self.u(.81,1.24) for _ in range(rows)]
                    scale=(v1-v0)/sum(slots)
                    here=v0
                    for part in slots:
                        step=part*scale
                        self.lot(a,P(sign*center,-(here+step*.5),0),width-lane,step-self.u(2.75,4.94))
                        here+=step
                # The triangular ends of the streets carry smaller courtyards.
                width2=width*.5
                cap=max(sqrt(RI*RI-x*x)+.6,(x+width2+4.47)/tan(HALF))
                if low-cap>17 and width2>16.4:
                    self.lot(a,P(sign*(x+.5*width2),-(low+cap)*.5,0),width2-2.74,low-cap-2.88)
                x=right
                if len(self.b.v)>130000:self.close()
        self.close()

def verify(scene):
    objects=[o for o in scene.objects if o.name.startswith(PREFIX)]
    assert 8<=len(objects)<60
    totals={k:0 for k in ('houses','plots','watchtowers','trees','wall_segments','partitions','tiles')}
    mins=[];maxs=[];faces=0;reserved=0;axes=[]
    for o in objects:
        m=o.data
        v=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',v)
        x,y,z=v.reshape(-1,3).T
        assert np.isfinite(v).all()
        r=np.hypot(x,y-340)
        mins.append(float(r.min()));maxs.append(float(r.max()))
        reserved+=int(((np.abs(x)<52)&(y<10)).sum())
        block=(z>.05)&(y>340)&(np.abs(x)<7.5)
        block|=(z>.05)&(np.abs(y-340)<7.5)
        axes.append(int(block.sum()))
        faces+=len(m.loops)-2*len(m.polygons)
        for k in totals:totals[k]+=int(o[k])
    totals.update(meshes=len(objects),min_radius_m=min(mins),max_radius_m=max(maxs),triangles=faces,south_intrusions=reserved,axis_intrusions=sum(axes))
    print('T70 OUTER CHECK',totals,flush=True)
    assert min(mins)>337 and max(maxs)<574 and reserved==sum(axes)==0
    assert 800<totals['houses'] and faces<4500000
    return totals

def build(scene):
    assert not any(o.name.startswith(PREFIX) for o in scene.objects)
    city=Outer()
    for i in range(8):
        city.sector_build(i)
    scene.view_layers[0].update()
    return verify(scene)
