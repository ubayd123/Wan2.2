"""Rigid bodies: fill the bin with old vapes and packs, then let the knocked vape drop on top. writes fall.npy"""
import bpy, sys, os, math, numpy as np
from mathutils import Quaternion, Vector
h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [h, h + '/../dom', h + '/../dominoes']
import rsim as S
rng = np.random.default_rng(4); KIND = [('V' if i % 3 else 'P') for i in range(17)]
def world(nf, g):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.substeps_per_frame = 20; w.solver_iterations = 30; w.point_cache.frame_start = 1; w.point_cache.frame_end = nf; sc.gravity = (0, 0, g)
    def rb(o, kind, m=1., shape='BOX', fr=.5, rest=.12): bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(); b = o.rigid_body; b.type = kind; b.collision_shape = shape; b.mass = m; b.friction = fr; b.restitution = rest; b.linear_damping = .05; b.angular_damping = .25; b.use_margin = True; b.collision_margin = .02; return b
    n = 48; rt, rb_ = S.BR - .12, S.BR - 1.2; V = []; F = []
    for r, z in ((rt + .3, S.BZ), (rt, S.BZ), (rb_, S.BZ - S.BH + .2), (.01, S.BZ - S.BH + .2)):
        for i in range(n): a = 2 * math.pi * i / n; V.append((S.BX + r * math.cos(a), r * math.sin(a), z))
    for k in range(3):
        for i in range(n): j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    me = bpy.data.meshes.new('bin'); me.from_pydata(V, [], F); o = bpy.data.objects.new('bin', me); sc.collection.objects.link(o); rb(o, 'PASSIVE', shape='MESH')
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-22, 0, -.8)); q = bpy.context.object; q.scale = (44, 60, 1.6); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); rb(q, 'PASSIVE')
    return sc, rb
def item(k, c=None):
    d = (2.2, 5.5, 8.7) if k == 'P' else (2.1, 4.0, 9.0); bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = d; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.rotation_mode = 'QUATERNION'; return o
def get(os_): dg = bpy.context.evaluated_depsgraph_get(); out = []; [out.append([*(m := o.evaluated_get(dg).matrix_world).translation, *m.to_quaternion()]) for o in os_]; return np.array(out)
NF = 190; sc, rb = world(NF, -300.); O = []
for i, k in enumerate(KIND): o = item(k); a = rng.uniform(0, 6.28); o.location = (S.BX + 1.1 * math.cos(a), 1.1 * math.sin(a), S.BZ + 3 + i * 9.6); q = Quaternion(rng.normal(size=4)); q.normalize(); o.rotation_quaternion = q; rb(o, 'ACTIVE'); O.append(o)
for f in range(1, NF + 1): sc.frame_set(f)
a = get(O); inb = np.hypot(a[:, 0] - S.BX, a[:, 1]) < S.BR; a = a[inb & (a[:, 2] < S.BZ - .3)]; K = [k for k, u in zip(KIND, inb & (get(O)[:, 2] < S.BZ - .3)) if u]; print('in bin', len(a), 'highest centre', a[:, 2].max().round(1))
# ---- the drop
NF = 76; sc, rb = world(NF + 1, -200.); O = []
for v, k in zip(a, K): o = item(k); o.location = v[:3]; o.rotation_quaternion = v[3:]; rb(o, 'ACTIVE'); O.append(o)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=S.VR, depth=S.VL); vp = bpy.context.object; vp.rotation_mode = 'QUATERNION'; p, q = S.vape(S.HIT); b = rb(vp, 'ACTIVE', 1.2, 'CYLINDER'); th = 0.; om = 6.; x = 0.
KF = 9
for k in range(KF + 1):                                                                  # rolls over the edge: pivots about the corner, picking up speed
    tt = k / 30
    if k: 
        for _ in range(20): om += (200 / S.VR) * math.sin(max(0, th)) * .67 / 600; th += om / 600
    c = Vector((S.VR * math.sin(th) + S.XE * (1 - k / KF), .0, S.VR * math.cos(th))); vp.location = c; r = Quaternion((0, 1, 0), th) @ Quaternion(q); r = Quaternion((1, 0, 0), .12 * (k / KF) ** 2) @ r; vp.rotation_quaternion = r; vp.keyframe_insert('location', frame=1 + k); vp.keyframe_insert('rotation_quaternion', frame=1 + k)
    if th > 1.05: KF = k; break
b.kinematic = True; b.keyframe_insert('kinematic', frame=1); b.keyframe_insert('kinematic', frame=1 + KF); b.kinematic = False; b.keyframe_insert('kinematic', frame=2 + KF)
T = []
for f in range(1, NF + 1): sc.frame_set(f); T.append(get(O + [vp]))
T = np.array(T); np.save('fall.npy', T); np.save('kinds.npy', np.array(K)); v = T[:, -1]; print('released at frame', KF, 'path', [(i, v[i, :3].round(1).tolist()) for i in (0, 3, 6, 9, 12, 16, 20, 25, 30, 40, 55, 75)]); print('ends in bin', bool(np.hypot(v[-1, 0] - S.BX, v[-1, 1]) < S.BR and v[-1, 2] < S.BZ + 2), 'final speed', np.abs(np.diff(T[-3:], axis=0)).max().round(3), 'junk moved', np.abs(T[-1, :-1, :3] - T[0, :-1, :3]).max().round(2), 'axis tilt', np.round(v[-1, 3:], 2))
