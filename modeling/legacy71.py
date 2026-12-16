"""T71. Separate the gate-town footings from the actual paved carriageway.
Scope: Rukongai shops and western orchard, the four inner avenues and two
northeastern/northwestern diagonals, not the unpaved mountain footpaths.
"""
import numpy as np, bmesh
from city_core66 import Batch
WAY='Rain-wet flagstones • approach to Hakutomon'
EDGES='T71 · 門前町の縁石と砂利'
HALF=2.846
def verts(o):
    v=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',v.ravel())
    m=np.array(o.matrix_world)
    return v@m[:3,:3].T+m[:3,3]

def cutoff(s):
    # Reuse original chamfered stones and their sampled material slots.
    # Trim entire courses at the two shopfronts. Preserve the broad plaza.
    o=s.objects[WAY]
    me=o.data
    q=verts(o).reshape((-1,24,3))
    mid=q.mean(axis=1)
    starts=np.r_[0,np.where(np.diff(mid[:,0])<0)[0]+1,len(mid)]
    marked=[]
    for a,b in zip(starts,starts[1:]):
        if q[a:b,:,1].min()>-269.37:break
        top=q[a:b,:,1].max()
        ids=np.arange(a,b)
        inner=ids[np.abs(mid[a:b,0])<HALF]
        marked.extend(np.setdiff1d(ids,inner))
        x=q[inner,:,0]
        q[inner,:,0]=(x-x.min())*(2*HALF/(x.max()-x.min()))-HALF
    assert -269.38<top<-268.4
    q[:,:,1]+=240
    me.vertices.foreach_set('co',q.astype('f').ravel())
    bm=bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[24*i+j] for i in marked for j in range(24)],context='VERTS')
    bm.to_mesh(me);bm.free();me.update()
    y0=-280.65
    b=Batch()
    for sign in (-1,1):
        # Tapered curb joints / drain interruptions at the return.
        b.box((sign*(12.55+HALF)/2,(y0+top)/2,-.043),(12.55-HALF,top-y0,.146),'washed gravel')
        for i in range(16):
            d=(top-y0)/16
            b.box((sign*(HALF+.081),y0+d*(i+.5),.039),(.16,d-.009,.119),'granite' if i%5 else 'stone',bev=.012)
        for i in range(12):
            w=(12.55-HALF-.164)/12
            b.box((sign*(HALF+.164+(i+.5)*w),top-.083,.036),(w-.012,.163,.122),'stone',bev=.016)
    ob=b.flush(EDGES,'T71 · 門前の町')
    ob['top']=float(top)
    ob['removed']=len(marked)
    # Drop the fallen leaves on the actual newly separated gravel.
    ob=s.objects['Windfall • maple & cherry']
    v=verts(ob).reshape(-1,5,3)
    mask=(v[:,4,1]<top)&(v[:,4,1]>y0)&(np.abs(v[:,4,0])>HALF+.17)
    v[mask,:,2]-=.0098
    v[:,:,1]+=240
    ob.data.vertices.foreach_set('co',v.astype('f').ravel());ob.data.update()

def verify(s):
    edge=s.objects[EDGES]
    f=verts(s.objects[WAY])
    x=float(np.abs(f[f[:,1]<-269.5,0]).max())
    plaza=float(np.abs(f[:,0]).max())
    assert x<2.847 and plaza<12.52
    lower=[];garden=[];ax=[];diag=[]
    blocks=trees=checked=0
    for o in s.objects:
        name=o.name
        shops=(name[:2].isdigit() and name[2:].startswith('   /   ')) or name.startswith(('流魂街  /  瓦葺','流魂街  /  火の見'))
        grove=name.startswith(('Hanami ','West garden • island_tree'))
        tree=name.startswith(('T61 • broadleaf','T61 • flowering cherry','Enclosed gardens','T66 · 山桜','T66 · シイ','Flowering groves'))
        block=name.startswith(('Ward 0','内郭   |   北町'))
        if not (shops or grove or tree or block) or o.type!='MESH':continue
        u=verts(o)
        # Include buried footings, root flares and body up to headroom.
        p=u[(u[:,2]>=-.51)&(u[:,2]<2.35)]
        checked+=len(p)
        if shops or grove:
            assert len(p),name
            if shops:
                assert p[:,1].max()<-269.5
                lower.append(float(np.abs(p[:,0]).min()-x))
            else:
                # Gate town planting beside the shops is separated by the
                # return curb. Reject vertices that reach the wide forecourt.
                gap=np.maximum(np.abs(p[:,0])-plaza,edge['top']-p[:,1])
                garden.append(float(np.minimum(np.abs(p[:,0])-x,gap).min()))
            continue
        trees+=int(tree);blocks+=int(block)
        a=np.abs(p[:,0]);b=p[:,1]-340
        c=np.abs(b)
        mask=(np.maximum(a,c)>=98.99)&(np.maximum(a,c)<=333.05)
        if mask.any():ax.append(float(np.minimum(a,c)[mask].min()-7.702))
        mask=(b>0)&(a+b>=98.99*2**.5)&(a+b<=333.05*2**.5)
        if mask.any():diag.append(float(np.abs(a-b)[mask].min()/2**.5-4.17))
    print('T71 old road margins',lower,garden,min(ax),min(diag),blocks,trees,flush=True)
    assert min(lower+garden+ax+diag)>0 and len(lower)>=11 and len(garden)>=6 and blocks>=25
    return dict(shop_rows_recut_tiles=int(edge['removed']),gate_town_lane_width_m=2*x,
                shoulder_end_y_m=float(edge['top']),shops=len(lower),gate_trees=len(garden),
                four_avenues_halfwidth_m=7.702,two_diagonals_halfwidth_m=4.17,
                min_approach_clearance_m=min(lower),min_orchard_clearance_m=min(garden),
                avenue_setback_m=min(ax),diagonal_setback_m=min(diag),
                building_meshes=blocks,tree_meshes=trees,vertices_tested=checked,
                method='Root and building mesh vertex bands z=-0.51..2.35 m against road rectangles with sidewalks. Excludes canopies, roof overhangs and field paths.')

def build(s):
    assert EDGES not in s.objects
    cutoff(s)
    for ob in s.objects:
        if ob.name.startswith(('T61 • broadleaf','T61 • flowering cherry')):
            p=verts(ob)
            p=p[(p[:,2]<2.35)&(p[:,2]>-.51)]
            if len(p) and np.abs(p[:,0]).min()<7.91 and p[:,1].max()<240:
                ob.location.x+=np.sign(p[0,0])*(7.92-np.abs(p[:,0]).min())
    s.view_layers[0].update()
    return verify(s)
