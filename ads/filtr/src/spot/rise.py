"""Second simulation: starts from the settled pile, filttr (keyframed) rises out and shoves the cigarettes off. usage: rise.py"""
import bpy, sys, math, numpy as np, time
from mathutils import Matrix, Quaternion, Vector, Euler
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30
PS = .74; PR, PH = .70 * PS, 13.2 * PS; CR, CL = .40, 8.4; F0 = 1; NF = 75; X, Y = 17., 25.
def cyl(name, r, l):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=r, depth=l); o = bpy.context.object; o.name = name; return o
def rb(o, kind, m=1., shape='CYLINDER'):
    bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(); b = o.rigid_body; b.type = kind; b.collision_shape = shape; b.mass = m; b.friction = .55; b.restitution = .02; b.linear_damping = .08; b.angular_damping = .35; b.use_margin = True; b.collision_margin = .01; return b
bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.substeps_per_frame = 20; w.solver_iterations = 24; w.point_cache.frame_start = 1; w.point_cache.frame_end = F0 + NF
sc.gravity = (0, 0, -120.)                                                               # units are cm; slowed so it stays stable and settles softly
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -2)); fl = bpy.context.object; fl.scale = (140, 140, 4); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); rb(fl, 'PASSIVE', shape='BOX')
for x, y, sx, sy in ((X + 2, 0, 4, 2 * Y + 8), (-X - 2, 0, 4, 2 * Y + 8), (0, Y + 2, 2 * X + 8, 4), (0, -Y - 2, 2 * X + 8, 4)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 30)); q = bpy.context.object; q.scale = (sx, sy, 60); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); rb(q, 'PASSIVE', shape='BOX')
a = np.load('rest.npy'); O = []
for v in a[:-1]: o = cyl('c', CR - .006, CL); o.rotation_mode = 'QUATERNION'; o.location = v[:3]; o.rotation_quaternion = v[3:]; rb(o, 'ACTIVE', 1.); O.append(o)
pen = cyl('pen', PR, PH); pen.rotation_mode = 'QUATERNION'; b = rb(pen, 'ACTIVE', 2.2); b.kinematic = True; p0 = Vector(a[-1][:3]); q0 = Quaternion(a[-1][3:]); q1 = Quaternion((0, 0, 1), math.radians(-9)) @ Euler((-math.pi / 2, 0, 0)).to_quaternion()
if q0.dot(q1) < 0: q1.negate()
s_ = lambda x: (lambda x: x ** 3 * (x * (6 * x - 15) + 10))(min(1., max(0., x)))
E = Vector((0., 3.2, 26.)); tgt = []
for k in range(0, NF + 1):
    u = min(1., k / 57); z = .13 * (1 - (1 - u) ** 3) + .87 * s_(u); h = s_((u - .06) / .90); loc = Vector((p0.x + (E.x - p0.x) * h, p0.y + (E.y - p0.y) * h, p0.z + (E.z - p0.z) * z)); q = q0.slerp(q1, s_((u - .10) / .88)); tgt.append([*loc, q.w, q.x, q.y, q.z])
    pen.location = loc; pen.rotation_quaternion = q; pen.keyframe_insert('location', frame=F0 + k); pen.keyframe_insert('rotation_quaternion', frame=F0 + k)
g = lambda o: o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy()
def snap():
    out = []
    for o in O + [pen]: m = g(o); q = m.to_quaternion(); out.append([*m.translation, q.w, q.x, q.y, q.z])
    return out
sc.frame_set(1); T_ = [a]
for k in range(1, NF + 1): sc.frame_set(F0 + k); T_.append(np.array(snap()))
T_ = np.array(T_); T_[:, -1] = np.array(tgt); mv = np.abs(np.diff(T_[:, :-1, :3], axis=0)).max((1, 2)); L = T_[-1, :-1]; print('escaped at end', int(((np.abs(L[:, :2]) > (X + .5, Y + .5)).any(1) | (L[:, 2] < 0)).sum()), 'fastest cm/frame', mv.max().round(2), 'first step', mv[0].round(3), 'moved >1cm', int((np.linalg.norm(L[:, :3] - a[:-1, :3], axis=1) > 1).sum()), 'highest', T_[:, :-1, 2].max().round(1)); np.save('pile.npy', T_)
