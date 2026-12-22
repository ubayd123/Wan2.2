"""Rigid-body pile of loose cigarettes with one filttr in it; then filttr rises out. Saves every transform. usage: pile.py N SEED"""
import bpy, sys, math, numpy as np, time
from mathutils import Matrix, Quaternion, Vector, Euler
N, SEED = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(SEED); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30
PS = .74; PR, PH = .70 * PS, 13.2 * PS; CR, CL = .40, 8.4; F0 = 240; NF = 75; X, Y = 17., 25.
def cyl(name, r, l):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=r, depth=l); o = bpy.context.object; o.name = name; return o
def rb(o, kind, m=1., shape='CYLINDER'):
    bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(); b = o.rigid_body; b.type = kind; b.collision_shape = shape; b.mass = m; b.friction = .55; b.restitution = .02; b.linear_damping = .08; b.angular_damping = .35; b.use_margin = True; b.collision_margin = .01; return b
bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.substeps_per_frame = 14; w.solver_iterations = 24; w.point_cache.frame_start = 1; w.point_cache.frame_end = F0 + NF
sc.gravity = (0, 0, -120.)                                                               # units are cm; slowed so it stays stable and settles softly
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -2)); fl = bpy.context.object; fl.scale = (140, 140, 4); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); rb(fl, 'PASSIVE', shape='BOX')
for x, y, sx, sy in ((X + 2, 0, 4, 2 * Y + 8), (-X - 2, 0, 4, 2 * Y + 8), (0, Y + 2, 2 * X + 8, 4), (0, -Y - 2, 2 * X + 8, 4)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 30)); q = bpy.context.object; q.scale = (sx, sy, 60); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); rb(q, 'PASSIVE', shape='BOX')
O = []; PENK = int(N * .86); STEP = .50
def drop(o, k, xy=None, yaw=None):
    j = (k * 13) % 36; gx, gy = j % 4, j // 4; p = xy or (-X + 4.4 + gx * (2 * X - 8.8) / 3 + rng.uniform(-2.4, 2.4) * (0 < gx < 3) , -Y + 4.4 + gy * (2 * Y - 8.8) / 8 + rng.uniform(-1.5, 1.5) * (0 < gy < 8))
    o.location = (*p, 2 + k * STEP); o.rotation_euler = (math.pi / 2 + rng.uniform(-.1, .1), 0, yaw if yaw is not None else rng.uniform(0, 2 * math.pi))
for k in range(N): o = cyl(f'c{k}', CR, CL); drop(o, k + (6 if k >= PENK else 0)); rb(o, 'ACTIVE', 1.); O.append(o)
pen = cyl('pen', PR, PH); drop(pen, PENK + 3, (3.4, -3.6), math.radians(float(sys.argv[3]) if len(sys.argv) > 3 else 38)); rb(pen, 'ACTIVE', 2.2)
t = time.time(); dg = None
for f in range(1, F0 + 1): sc.frame_set(f)
g = lambda o: o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy()
def snap():
    out = []
    for o in O + [pen]: m = g(o); q = m.to_quaternion(); out.append([*m.translation, q.w, q.x, q.y, q.z])
    return out
a = np.array(snap()); esc = int(((np.abs(a[:-1, :2]) > (X + .5, Y + .5)).any(1) | (a[:-1, 2] < 0)).sum()); print('escaped', esc, 'pen rest', a[-1, :3].round(2)); np.save('rest.npy', a)
