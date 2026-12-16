"""Finite, world-aligned bedrock channels: exposed bedding, recessed joints, mineral value.
No repeated UV cells. Each joint is drawn in metres in a unique summit-area field.
"""
import numpy as np
from math import pi,cos,sin
N=3072
SIZE=144.
def smooth(a):
    a=np.clip(a,0.,1.);return a*a*(3.-2.*a)
def field():
    rng=np.random.default_rng(402169)
    def value(s,t):
        x=(np.arange(N,dtype='f')+.5)*(SIZE/N/s)
        y=(np.arange(N,dtype='f')+.5)*(SIZE/N/t)
        v=rng.uniform(-1,1,(int(y[-1])+2,int(x[-1])+2)).astype('f')
        i=x.astype(int);j=y.astype(int)
        h=smooth(x-i.astype('f'))
        k=smooth(y-j.astype('f'))[:,None]
        a=v[:,i]*(1-h)+v[:,i+1]*h
        return a[j,:]*(1-k)+a[j+1,:]*k
    broad=value(7.12,4.31)
    weather=value(2.4,2.9)
    slab=.67*broad+.44*weather+.25*value(1.24,.43)+.14*value(.42,.27)
    small=value(.24,.16)
    grit=value(.071,.078)
    cut=np.zeros((N,N),'f')
    lip=cut.copy()
    # Fractures stop, change strike or fork where the host rock changes.
    def segment(x,y,u,v,width,amount):
        k=N/SIZE
        x,y,u,v,width=[q*k for q in (x,y,u,v,width)]
        w=width*3+1
        a,b=max(0,int(min(x,u)-w)),min(N,1+int(max(x,u)+w))
        c,d=max(0,int(min(y,v)-w)),min(N,1+int(max(y,v)+w))
        if b<=a or d<=c:return
        dx=np.arange(a,b,dtype='f')[None,:]+.5-x
        dy=np.arange(c,d,dtype='f')[:,None]+.5-y
        t=np.clip((dx*(u-x)+dy*(v-y))/((u-x)**2+(v-y)**2),0,1)
        dist=np.hypot(dx-t*(u-x),dy-t*(v-y))
        q=dist/width
        f=cut[c:d,a:b];g=lip[c:d,a:b]
        np.maximum(f,amount*(.77*smooth((1.16-q)/1.03)+.23*smooth((2.9-q)/2.67)),out=f)
        np.maximum(g,amount*smooth(1.16-abs(q-1.46)*.85),out=g)
    def joint(x,y,tilt,span,radius,opacity,parent):
        n=max(2,round(span/rng.uniform(.38,1.07)))
        for j in range(n):
            a=tilt+rng.normal(0.,.24)
            length=rng.uniform(.75,1.24)*span/n
            u=x+length*cos(a);v=y+length*sin(a)
            m=(j+.5)/n
            scale=(.55+.45*sin(pi*m))*rng.uniform(.74,1.24)
            segment(x,y,u,v,scale*radius,opacity*(.6+.4*sin(pi*m)))
            if parent and j>0 and rng.random()<.163:
                joint(x,y,a+rng.choice([-1,1])*rng.uniform(.78,1.66),rng.uniform(.47,2.76),radius*.51,.81*opacity,False)
            x,y=u,v
    for _ in range(1110):
        x,y=rng.uniform(0,SIZE,2)
        a=rng.choice([.43,-.96,1.15],p=[.60,.27,.13])+rng.normal(0,.18)
        joint(x,y,a,1.2+8.2*rng.random()**1.6,rng.uniform(.046,.126),rng.uniform(.64,1.),True)
    wear=smooth(.59+.64*weather+.25*small+.25*grit)
    lines=cut*(.43+.57*wear)
    # Broken bedding contours. Distinct areas of loose silt between exposures.
    edges=smooth(1-abs(slab+.029*grit-.12)/.123)*smooth(weather+.24*small+.22)
    patch=smooth((slab+.14*small+.097*grit+.016)*2.29)
    fissure=np.clip(1.25*lines+.51*edges,0,1)
    value_=.52+.209*slab+.11*small+.095*grit+.13*lip*wear-.21*fissure
    channels=np.empty((N,N,4),'f')
    channels[:,:,0]=patch
    channels[:,:,1]=fissure
    channels[:,:,2]=np.clip(value_,0.,1.)
    channels[:,:,3]=1.
    return np.rint(channels*255).astype('uint8')
