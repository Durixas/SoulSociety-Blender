"""T71 camera and rising gate. Run as a script for read-only checks.

To rebake only these animations on a working copy, explicitly call
bind(scene, replace_existing=True) inside Blender. No file is saved.
"""
from pathlib import Path
import math
import sys

import bpy
import numpy as np

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import flight

GATE_OBJECT = '白道門  /  Single rising gate'


def curve(owner,prop,index,points):
    # Let Blender allocate and bind the matching action slot before filling handles.
    owner.keyframe_insert(data_path=prop,index=-1 if prop=='dof.focus_distance' else index,frame=1)
    data=owner.animation_data
    data.action.name='T71 • '+owner.name
    assert data.action_slot is not None
    channels=data.action.layers[0].strips[0].channelbag(data.action_slot).fcurves
    f=next(c for c in channels if c.data_path==prop and c.array_index==index)
    f.keyframe_points.clear()
    times=[1.+p[0]*24 for p in points]
    f.keyframe_points.add(count=len(points))
    for j,(t,x,v) in enumerate(points):
        k=f.keyframe_points[j];k.co=(times[j],x);k.interpolation='BEZIER'
        k.handle_left_type=k.handle_right_type='FREE'
        dl=(times[j]-times[j-1])/3 if j else 1
        dr=(times[j+1]-times[j])/3 if j<len(points)-1 else 1
        k.handle_left=(times[j]-dl,x-dl*v/24)
        k.handle_right=(times[j]+dr,x+dr*v/24)
    f.extrapolation='LINEAR'
    f.update()
def keys(a,k,scale=1.,bias=0.):
    return [(t,v[k]*scale+bias,d[k]*scale) for t,v,d in zip(a.t,a.x,a.d)]

def bind(scene, *, replace_existing=False):
    """Replace the T71 camera, focus and gate animation on an in-memory copy."""
    if not replace_existing:
        raise ValueError("This replaces camera, focus and gate keyframes. Use a working copy.")
    if (scene.frame_start, scene.frame_end, scene.render.fps / scene.render.fps_base) != (1, flight.N, flight.FPS):
        raise ValueError("Expected the original T71 frame range and frame rate.")
    cam = scene.camera
    gate = scene.objects[GATE_OBJECT]
    d = cam.data
    cam.animation_data_clear()
    d.animation_data_clear()
    gate.animation_data_clear()
    for j in range(3):curve(cam,'location',j,keys(flight.path,j))
    curve(cam,'rotation_euler',0,keys(flight.gaze,1,math.pi/180,math.pi/2))
    curve(cam,'rotation_euler',2,keys(flight.gaze,0,-math.pi/180))
    curve(d,'dof.focus_distance',0,keys(flight.gaze,2))
    times=[2.69+4.1*j/48 for j in range(49)]+[9.85+4*j/48 for j in range(49)]
    def speed(t):
        u=(t-2.69)/4.1 if t<9.85 else (13.85-t)/4
        return 4.8*30*(u*(1-u))**2*(1/4.1 if t<9.85 else -1/4)
    curve(gate,'location',2,[(t,flight.gate(t),speed(t)) for t in times])

    scene.frame_set(scene.frame_current, subframe=scene.frame_subframe)


def verify(scene):
    """Compare baked poses to the analytic path and restore the playhead."""
    if (scene.frame_start, scene.frame_end, scene.render.fps / scene.render.fps_base) != (1, flight.N, flight.FPS):
        raise ValueError("Expected 1080 frames at 24 fps.")
    camera = scene.camera
    gate = scene.objects[GATE_OBJECT]
    frame, subframe = scene.frame_current, scene.frame_subframe
    try:
        for t in (0., 7.25, 8.75, 10., 13., 17., 23., 29.5, 36., 42.5, flight.LAST):
            n = round(t * flight.FPS) + 1
            scene.frame_set(n)
            expected, focus = flight.sample(t)
            diff = np.max(np.abs(np.array(camera.matrix_world)[:3, :] - expected))
            if (scene.camera != camera or abs(camera.data.lens - flight.LENS) > .0001
                    or diff > .00015 or abs(camera.data.dof.focus_distance - focus) > .0005
                    or abs(gate.location.z - flight.gate(t)) > .0001):
                raise ValueError(f"Camera or gate mismatch at frame {n}")
    finally:
        scene.frame_set(frame, subframe=subframe)


if __name__ == "__main__":
    verify(bpy.context.scene)
    print("T71 camera, focus and gate verified at 11 poses.")
