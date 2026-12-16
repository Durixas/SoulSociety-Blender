"""T71 continuous camera in metres. Times in seconds from Blender frame 1."""
import math
import numpy as np
from math import pi, sin, cos, radians
DURATION=45
FPS=24
N=DURATION*FPS
LENS=22
LAST=(N-1)/FPS
def at(t,u,v,z):
    return (t,-25+(93*u+71*v)/math.hypot(93,71),357+(-71*u+93*v)/math.hypot(93,71),z)

D=240.
GATE=-D-3.06
def corridor(t,x,y,z):
    return t,x,y-D,z
POINTS=[
corridor(0,-.34,-68.,1.69),corridor(1.7,-.42,-56.,1.76),corridor(3.32,.2,-39.43,1.84),
corridor(5.39,.19,-18.2,1.83),corridor(6.52,.16,-8.65,1.67),
corridor(7.25,-.18,-3.06,1.64),corridor(8.22,-1.74,4.38,1.81),
corridor(9.35,-5.48,15.46,1.98),corridor(10.35,-7.71,25.60,1.94),
corridor(11.14,-6.86,33.51,1.91),corridor(12.25,-.93,43.61,2.14),
corridor(13.49,6.79,55.8,2.1),corridor(14.22,7.27,63.51,2.24),
corridor(15.02,4.44,72.25,2.84),corridor(15.97,-.48,82.87,6.93),
corridor(17.22,-3.67,103.5,27.26),corridor(18.85,-1.64,140.5,77.2),
corridor(20.5,5.24,207.1,122.6),corridor(21.95,14.78,282.,146.42),
(23.51,29.2,124.8,151.7),(24.92,45.71,193.05,143.1),
at(26.19,135.62,-48.12,130.4),at(27.33,124.7,-22.10,122.76),
at(28.06,118.47,-10.60,118.86),at(28.75,112.64,-3.15,115.26),
at(29.50,105.50,-.114,110.96),
at(30.36,96.39,.126,106.94),at(31.58,84.77,.152,105.95),
at(33.55,67.,-.205,106.68),at(36.35,39.42,-.02,107.51),at(37.35,31.86,-.45,107.62),
at(38.65,27.92,-4.15,107.42),at(40.22,28.77,-10.04,107.16),
at(42.36,35.04,-16.2,106.92),at(LAST,38.49,-18.66,106.71)]
LOOK=[
(0,.84,4.05,16.2),(1.9,1.18,7.17,24.),(3.88,-.62,14.53,29.5),
(4.93,-1.,12.25,25.),(6.3,-2.74,2.26,15.4),(7.25,-9.34,2.02,15.8),
(8.66,-15.46,2.22,18.8),(9.84,-8.26,4.23,15.87),
(10.71,5.47,3.89,16.24),(11.97,26.31,2.73,18.73),(12.70,23.61,3.58,19.4),
(13.40,10.84,3.75,19.7),(14.25,-6.18,4.72,22.),(15.12,-18.79,6.62,24.2),(15.71,-16.91,7.55,28.4),
(16.89,-5.34,6.55,53.5),(18.22,1.28,-3.81,99.8),(19.8,.3,-11.54,244.),
(21.46,-1.91,-14.42,227.),(23.,-5.71,-15.11,155.),
(24.51,-15.31,-13.46,96.),(25.7,-27.36,-10.1,69.),(26.75,-39.44,-7.84,52.),
(28.52,-54.43,-5.31,34),(29.86,-60.36,-2.89,26),(31.38,-67.12,1.92,37),
(33,-73.05,5.40,51),(34.7,-82.32,8.25,57),(36.5,-96.21,11.2,57),
(38,-109.4,13.07,53),(40,-117.84,14.14,46),(42.5,-114.90,15.04,41.6),(LAST,-111.69,15.29,39.4)]
class Curve:
    def __init__(self,points,start,end):
        p=np.asarray(points,dtype=float)
        self.t=t=p[:,0]; self.x=x=p[:,1:]
        h=np.diff(t);sec=np.diff(x,axis=0)/h[:,None]
        n=len(t);a=np.eye(n);y=np.zeros_like(x)
        y[0]=start;y[-1]=end
        for i in range(1,n-1):
            u=h[i-1];v=h[i]
            a[i,i-1:i+2]=[v,2*(u+v),u]
            y[i]=3*(v*sec[i-1]+u*sec[i])
        self.d=np.linalg.solve(a,y)
    def __call__(self,t):
        i=min(len(self.t)-2,max(0,int(np.searchsorted(self.t,t)-1)))
        t0=self.t[i];h=self.t[i+1]-t0;u=(t-t0)/h
        if u<0:return self.x[0]+self.d[0]*t
        if u>1:return self.x[-1]+self.d[-1]*(t-self.t[-1])
        return self.x[i]+(self.x[i+1]-self.x[i])*u*u*(3-2*u)+h*u*(1-u)*(self.d[i]*(1-u)-self.d[i+1]*u)
path=Curve(POINTS,[-.081,4.88,.031],[0,0,0])
gaze=Curve(LOOK,[.11,.38,2.7],[0,0,0])
def sample(t):
    pos=path(t)
    yaw,pitch,dist=gaze(t)
    y,p=map(radians,(yaw,pitch))
    mat=np.array([[cos(y),-sin(y)*sin(p),-sin(y)*cos(p),pos[0]],
                  [-sin(y),-cos(y)*sin(p),-cos(y)*cos(p),pos[1]],
                  [0.,cos(p),-sin(p),pos[2]]])
    return mat,dist
def gate(t):
    u=max(0,min(1,(t-2.69)/4.1 if t<9.85 else (13.85-t)/4))
    return 4.8*u**3*(10-15*u+6*u*u)
if __name__=='__main__':
    cam=np.array([sample(i/FPS)[0] for i in range(N)])
    a=cam[:,:,:3];xyz=cam[:,:,3]
    speed=np.linalg.norm(np.diff(xyz,axis=0),axis=1)*FPS
    acc=np.linalg.norm(np.diff(xyz,axis=0,n=2),axis=1)*FPS**2
    omega=np.rad2deg(np.linalg.norm(np.diff(a[:,:,2],axis=0),axis=1))*FPS
    for label,v in [('speed',speed),('accel',acc),('omega',omega)]:print(label,round(v.max(),3),round(np.argmax(v)/FPS,2))
    print('metres',speed.sum()/FPS)
    print('sec    camera           speed  tower tip  arch top  foot  ornament  (% x,y on screen)')
    for i in list(range(0,N,48))+[N-1]:
        def screen(p):
            u,v,z=a[i].T @ (np.asarray(p)-xyz[i])
            if z>0:return '    ----'
            return '%4d,%3d'%(round(50-u/z*100*22/36),round(50+v/z*100*22/20.25))
        print('%4.1f %5.1f %6.1f %5.1f  %5.1f'%(i/FPS,*xyz[i],speed[min(i,len(speed)-1)]),screen([70.3,286.5,138.6]),screen(at(0,16.834687,-65.233054,126.6)[1:]),screen(at(0,16.834687,-65.233054,103.86)[1:]),screen(at(0,12.752356,-44.820691,132.78)[1:]))
