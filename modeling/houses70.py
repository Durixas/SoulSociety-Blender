"""Timber and hip roof construction retained from the T66 ward builder."""
from math import cos,sin,pi
from random import Random
from city_core66 import Batch
class City:
    def __init__(self,tiles,lime,lane):
        self.rng=Random(74299)
        self.u=self.rng.uniform;self.pick=self.rng.choice
        self.tiles=tiles;self.lime=lime;self.lane=lane
        self.b=Batch();self.report=dict(houses=0,groves=0,wards=0,wall_panels=0,watchtowers=0,roofs=0,
                                      batches=0,triangles=0,radial_lanes=0)
    def frame(self,a,x,y):
        c=cos(a);s=sin(a)
        def P(u,v,z):return (x+c*u-s*v,y+s*u+c*v,z)
        def box(u,v,z,w,d,h,m,be=0):
            assert min(w,d,h)>0,(u,v,z,w,d,h)
            self.b.box(P(u,v,z),(w,d,h),m,a,be)
        return P,box
    def roof(self,P,B,w,d,z,h,finish,hip=.53,rich=False):
        # Swept hips, turned-up verge, actual ridge and yaku-gawara courses.
        self.report['roofs']+=1
        W=w/2;D=d/2;L=max(.14*W,W-hip*D)
        def q(t,b,s):
            rise=h*(.76*t+.24*t*t)
            return P(b*(W-(W-L)*t),s*D*(1-t),z+rise+.145*abs(b)**4*(1-t))
        for s in (-1,1):
            for x0,x1 in ((-1,-.72),(-.72,.72),(.72,1)):
                for ta,tb in ((0,.35),(.35,1)):
                    face=[q(ta,x0,s),q(ta,x1,s),q(tb,x1,s),q(tb,x0,s)]
                    self.b.face(face[::(-s)],finish)
                self.b.beam(q(0,x0,s),q(0,x1,s),.19,.18,'blackwood')
            for j in (-1,1):
                self.b.beam(q(0,j,s),q(1,j,s),.14,.16,finish)
            # Ribbed pantiles on the more prominent roofs.
            if rich or w>7.5:
                n=round(w/(.42 if rich else .61))
                for j in range(1,n):
                    u=2*j/n-1
                    for ta,tb in ((0,.35),(.35,1)):
                        self.b.beam(q(ta,u,s),q(tb,u,s),.067,.076,finish)
        for j in (-1,1):
            self.b.face([q(0,j,-1),q(0,j,1),q(1,j,1)][::j],finish)
            self.b.beam(q(0,j,-1),q(0,j,1),.19,.18,'blackwood')
        B(0,0,z-.039,w-.13,d-.13,.172,'blackwood')
        B(0,0,z+h+.036,2*L+.4,.274,.243,finish)
        if rich:
            for j in (-1,1):
                B(j*(L+.17),0,z+h+.19,.27,.34,.39,'granite')
    def house(self,x,y,angle,w,d,finish,rank,important=False):
        # Roof footprint is the full parcel constraint including its overhang.
        if w<d:
            w,d=d,w
            angle+=pi/2
        p,B=self.frame(angle,x,y)
        bodyw=w-1.34;bodyd=d-1.25
        two=important or (self.u(0,1)<.39 and min(w,d)>5.3)
        ht=self.u(3.51,4.38)+two*self.u(2.63,3.11)+(1.88 if important else 0.)
        z=ht+.114
        B(0,0,.256,bodyw+.239,bodyd+.255,.625,'stone')
        B(0,0,ht*.5+.093,bodyw,bodyd,ht-.134,self.pick(self.lime))
        B(0,0,.791,bodyw+.041,bodyd+.041,.518,'wood')
        B(0,0,ht-.155,bodyw+.491,bodyd+.427,.254,'blackwood')
        if two:
            B(0,0,3.46,bodyw+.117,bodyd+.142,.226,'wood')
            # A narrow shed roof faces the service lane.
            B(0,-bodyd/2-.237,3.889,bodyw+.521,.751,.16,'slate')
        for side in (-1,1):
            # Different window widths and bay counts along the actual frontage.
            n=max(1,round(bodyw/self.u(2.55,4.29)))
            bay=bodyw/n
            line=side*(bodyd/2+.042)
            B(0,line,ht-1.157,bodyw*.91,.094,1.236,'blackwood')
            for j in range(n):
                u=bodyw*((j+.5)/n-.5)
                if j==0 and side<0:
                    B(u,line,1.503,min(2.47,bay*.88),.126,2.93,'blackwood')
                    B(u,line-.1,2.883,bay,.344,.203,'wood')
                if n<2 or j%2==0 or two:
                    B(u,line*1.017,ht-1.123,bay*.72,.139,.852,self.pick(('wood','graywood','paper','glass')))
                B(u-.41*bay,line*1.021,ht/2,.128,.186,ht,'blackwood')
            for j in (-1,1):
                B(j*bodyw/2,line,ht/2,.207,.156,ht,'wood')
            if important:
                B(0,line*1.01,ht-1.965,bodyw,.51,.147,'graywood')
                for j in range(n*4):
                    u=(j/(4*n-1)-.5)*bodyw
                    B(u,line*1.044,ht-1.177,.067,.12,1.23,'blackwood')
        # Stone stoop, landing and eave brackets. The stoop projects less than
        # the tiles, leaving the court alley clear even on the smallest plot.
        for j in range(2):
            B(-bodyw*.5+bay*.5,-bodyd*.5-.341+.095*j,.079+.12*j,
              min(bay*.8,2.42),.592-.152*j,.159,'stone')
        if important:
            for side in (-1,1):
                for j in range(n+1):
                    B(bodyw*(j/n-.5),side*(bodyd/2+.27),ht-.356,.22,.53,.164,'cedar')
        self.roof(p,B,w,d,z,self.u(.21,.322)*d,finish,self.pick((.16,.43,.78,.89,.92)),important)
        self.report['houses']+=1
