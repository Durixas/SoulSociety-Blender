"""Re-cut the exposed shoulder as broad, discontinuous rock faces, leaving
all surveyed contact points, cap, walkable surface and abutment undisturbed."""
import numpy as np
from stone69 import HILL, BREAK, locked
from patina68 import AGE, attr, coords, ease, node, noise, tint, palette, setv, current

WEIGHT='T71 · Weathered shoulder'
JOINT='T71 · Local cleavage'
P=(547,1440,3)
def average(a,r,axis):
    b=np.moveaxis(a,axis,0)
    c=np.cumsum(np.pad(b,((r+1,r),(0,0)),mode='wrap' if axis else 'reflect'),axis=0)
    return np.moveaxis((c[2*r+1:]-c[:-2*r-1])/(2*r+1),0,axis)

def profile(v):
    p=v[:-2].reshape(P)[120:396]
    r=np.hypot(p[:,:,0]+25,p[:,:,1]-357)
    return float(np.sqrt(np.mean(np.diff(r,2,axis=0)**2)))

def sculpt(o):
    m=o.data
    v=coords(m)
    before=profile(v)
    assert o['T69 locked']==locked(v)
    rings=v[:-2].reshape(P)
    a=rings[80:420]
    x,y,z=np.moveaxis(a.astype('d'),2,0)
    x+=25
    y-=357
    r=np.hypot(x,y)
    t=np.arange(80,420)[:,None]
    q=np.arange(1440)[None,:]
    u=-(71*x+93*y)/np.hypot(71,93)
    w=(93*x-71*y)/np.hypot(71,93)
    # Keep the entire bridge contact, including a generous side margin.
    stop=ease((u-14)/7)*ease((20-abs(w))/6)*ease((t-280)/25)
    mask=ease((t-85)/32)*ease((420-t)/8)*(1-stop)
    # Recover only the broad curving profile, rather than tracing the old
    # dark horizontal incisions into the rock again.
    smooth=average(average(average(average(r,10,0),6,0),7,1),4,1)
    core=smooth+.088*(r-smooth)
    # Long, slightly slipping vertical cleavage planes. Unequal width and
    # local erosional fronts allow each face to end at a different height.
    rng=np.random.default_rng(2171)
    result=np.zeros_like(r)
    joint=np.zeros_like(r)
    shear=np.zeros_like(r)
    for j,(start,end,tilt) in enumerate(((11.,62.,.26),(62.,117.,-.17))):
        sep=62.+4.1*np.sin(.086*x+.063*y)+3.6*np.sin(.151*y-.022*x)
        mix=ease((z-sep+9.)/18.)
        strength=1-mix if j==0 else mix
        edges=np.r_[0,np.cumsum(rng.integers(24,83,72))]
        edges=np.r_[edges[edges<1417],1440]
        shift=(289*j+22)+tilt*(t-280)*.33
        local=(q-shift)%1440
        k=np.searchsorted(edges,local,side='right')-1
        left,right=edges[k],edges[k+1]
        def anchor(i):
            offset=i+shift
            index=np.floor(offset).astype(int)
            f=offset-index
            rows=t-80
            def get(a):
                return a[rows,index%1440]*(1-f)+a[rows,(index+1)%1440]*f
            return get(x*smooth/r),get(y*smooth/r)
        ax,ay=anchor(left)
        bx,by=anchor(right)
        chord=r*(ax*by-ay*bx)/np.maximum(1.e-6,x*(by-ay)-y*(bx-ax))
        frac=(local-left)/(right-left)
        near=np.minimum(local-left,right-local)
        front=rng.uniform(start+2.,end-7.,len(edges))[k]
        dip=rng.uniform(-6.,4.,len(edges))[k]
        width=rng.uniform(4.,18.,len(edges))[k]
        length=rng.uniform(.24,.96,len(edges))[k]
        height=z-front+dip*frac
        fault=ease((height+.4)/.92)*ease((width-height)/4.5)
        cut=ease((1.2-abs(height-.21))/1.0)
        active=ease(near/3.1)
        split=ease((3.-near)/2.8)*ease(.37+.68*np.sin(.19*z+.072*x-.12*y))
        shear+=strength*active*(length*fault+.18*cut)
        result+=strength*((chord-smooth)*.85-.31*split+active*rng.uniform(-.3,.34,len(edges))[k])
        joint+=strength*(split*.61+cut*active*length*.62+fault*.11)
    # Isolated angular spalls below the arrow-shaped overhang; preserve its
    # simple top outline. Each notch is cut into contiguous bedrock.
    def wedge(c,wid,h,rise,tilt,depth):
        local=(q-c+720)%1440-720
        d=local/wid
        f=z-h+tilt*d
        cut=np.minimum.reduce([np.broadcast_to(1.-np.abs(d),z.shape),f/rise,1.25-f/rise])
        return np.clip(cut*2.55,0.,1.)*depth
    ablation=(wedge(530,64,89.,10.,-3.3,1.84)+wedge(596,43,78.,12.,1.7,2.02)+
              wedge(653,51,91.,10.,3.,2.8)+wedge(724,68,86.,14.,-3.7,3.09)+
              wedge(808,38,90.,11.,4.2,2.22)+wedge(873,52,80.,12.,1.1,1.51)+
              wedge(943,73,89.,13.,-2.5,1.86)+wedge(483,41,65.,8.,3.4,1.1))
    # Trim back the rounded underside, breaking it just below the cap.
    nose=ease((q-395.)/214.)*ease((1050.-q)/182.)
    step=ease((z-77.)/13.)*ease((100.8-z-.84*np.sin(.069*q))/3.8)
    dr=mask*(core-r+1.48*np.tanh(result/1.48)-shear-ablation-nose*step*1.56)
    dr=np.clip(dr,-6.,3.)
    a[:,:,0]+=x/r*dr
    a[:,:,1]+=y/r*dr
    assert locked(v)==o['T69 locked'] and np.isfinite(v).all()
    m.vertices.foreach_set('co',v.ravel())
    shade=np.zeros(len(v),'f')
    shade[80*1440:420*1440]=mask.ravel()
    attr(m,WEIGHT,shade)
    # Old continuous seams must no longer darken the new vertical faces.
    for name in (AGE,BREAK,'Major parting','Weather recess','Joint inset (m)','Joint dampness'):
        data=m.attributes[name].data
        buf=np.empty(len(v),'f')
        data.foreach_get('value',buf)
        buf*=1.-.978*shade
        data.foreach_set('value',buf)
    shade[80*1440:420*1440]=np.clip(mask*(joint+ablation*.095),0.,1.).ravel()
    attr(m,JOINT,shade)
    m.update()
    m.set_sharp_from_angle(angle=.54)
    after=profile(v)
    assert after<before
    return dict(radial_2nd_difference_rms_m=[before,after],max_radial_move_m=float(abs(dr).max()),
                changed_over_10cm=int(np.sum(abs(dr)>.10)))

def finish(m):
    t=m.materials[0].node_tree
    bs=t.nodes['Principled BSDF']
    old=set(t.nodes)
    weight=node(t,'Attribute',7980,5800);weight.attribute_name=WEIGHT
    joint=node(t,'Attribute',8460,5490);joint.attribute_name=JOINT
    p=node(t,'NewGeometry',7950,6610).outputs['Position']
    mineral=noise(t,p,(.31,.48,.065),8170,6610,.68)
    stain=palette(t,mineral,[(.21,(.51,.48,.46)),(.40,(.85,.84,.82)),(.67,(1.12,1.13,1.14)),(.82,(1.26,1.27,1.29))],8580,6530)
    oldbase=current(bs,'Base Color')
    stone=tint(t,.73,oldbase,stain,8870,6300)
    stone=tint(t,joint.outputs['Fac'],stone,(.395,.357,.324,1.),9120,6170)
    combined=tint(t,weight.outputs['Fac'],oldbase,stone,9370,6040,'MIX')
    setv(t,bs.inputs['Base Color'],combined)
    bs.location=(9650,5360)
    t.nodes['Material Output'].location=(10060,5320)
    for n in set(t.nodes)-old:n.label=n.label.replace('T68','T71')

def verify(s):
    o=s.objects[HILL]
    m=o.data
    v=coords(m)
    assert np.isfinite(v).all() and o['T69 locked']==locked(v)
    assert all(m.attributes.get(name) for name in (WEIGHT,JOINT))
    values=np.empty(len(v),'f')
    m.attributes[WEIGHT].data.foreach_get('value',values)
    assert not np.any(values[:80*1440]) and not np.any(values[420*1440:])
    assert np.isfinite(values).all() and values.max()==1.
    assert abs(o['T71 profile']-profile(v))<1e-6
    return dict(locked_foot_cap_and_heights=True,profile_rms_m=profile(v))

def build(s):
    o=s.objects[HILL]
    changed=sculpt(o)
    finish(o.data)
    o['T71 profile']=changed['radial_2nd_difference_rms_m'][1]
    s.view_layers[0].update()
    return dict(**changed,**verify(s))
