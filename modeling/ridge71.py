"""Repair the seam at the west divide and measure its actual final-view horizon."""
import numpy as np
import ridge69 as old

MARK='T71 · Western divide'
def project(h):
    a=old.REFERENCE_POSE
    z=[]
    for x in range(302,355):
        lo,hi=738.,855.
        for _ in range(13):
            mid=(lo+hi)*.5
            d=a[:,:3]@np.array([(x-960)*36/(1920*old.REFERENCE_LENS),(540-mid)*36/(1920*old.REFERENCE_LENS),-1.])
            if h.ray_cast(a[:,3],d)[0]:hi=mid
            else:lo=mid
        z.append(hi)
    assert min(z)>739 and max(z)<854
    step=np.abs(np.diff(z))
    return dict(max_step_px=float(step.max()),peak_x=302+int(np.argmax(step)),
                y_every_4px_x302_to354=[round(v,2) for v in z[::4]])

def verify(s):
    h=s.objects[old.HILL]
    p=project(h)
    assert MARK in h and p['max_step_px']<1.7, p
    assert old.project(h)['max_vertical_step_px']<3.5
    return dict(f1080_reference_1920=p,edited_samples=int(h[MARK]))

def build(s):
    h=s.objects[old.HILL]
    first=project(h)
    v=old.read(h.data).reshape(*old.SHAPE,3)
    # A DEM tile boundary at spoke 3070 cuts the skyline by 26m.
    # Diffuse only across the discontinuity, tapering into the original saddle.
    p=v[3050:3090,365:454]
    z=p[:,:,2]
    a,b=np.ogrid[3050:3090,365:454]
    mask=old.ease((11.-abs(a-3070))/5.)*old.ease((39.-abs(b-406))/20.)
    smooth=old.box(old.box(z,3,1),2,1)
    d=mask*(smooth-z)
    z+=d
    h[MARK]=int(np.count_nonzero(d))
    old.write(h.data,v)
    s.view_layers[0].update()
    # Re-seat only trees within the edited terrain's physical extent.
    x0,y0=p[:,:,:2].min(axis=(0,1))-2.
    x1,y1=p[:,:,:2].max(axis=(0,1))+2.
    roots=0
    for item in s.objects:
        legacy=item.name.startswith('Watershed • ') and 'stem_count' in item
        added=item.name.startswith(old.PREFIX) and 'buried_centres' in item
        if not (legacy or added):continue
        n=item['stem_count' if legacy else 'buried_centres']
        a=old.read(item.data).reshape(n,-1,3)
        foot=a[:,:3].mean(axis=1) if legacy else a[:,0]
        x,y,base=foot.T
        hit=np.flatnonzero((x>x0)&(x<x1)&(y>y0)&(y<y1))
        if not len(hit):continue
        f=np.array([old.cast(h,x[i],y[i]) for i in hit])
        assert f[:,0].min()>-99
        clearance=.62+.024*(a[hit,3,2]-base[hit])+.87*(1.-abs(f[:,3])) if legacy else .68+.25*(a[hit,-1,2]-base[hit])
        a[hit,:,2]+=(f[:,0]-clearance-base[hit])[:,None]
        old.write(item.data,a)
        roots+=len(hit)
    s.view_layers[0].update()
    return dict(before=first,max_elevation_edit_m=float(abs(d).max()),reseated=roots,**verify(s))
