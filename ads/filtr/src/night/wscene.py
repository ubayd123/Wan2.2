"""Blender scene for the 3am reel. usage: wscene.py OUT PCT SPP t0 t1 step | ... at T [T ...]"""
import sys, os
HERE0 = os.path.dirname(os.path.abspath(__file__)); DOMD = next(p for p in (HERE0 + '/../dom', HERE0 + '/../dominoes') if os.path.isdir(p)); sys.path[:0] = [DOMD, HERE0 + '/../casefile', HERE0 + '/../filtr']
_s = open(DOMD + '/scene.py').read(); exec(_s[:_s.index('def pen_profile')]); exec(_s[_s.index('def pen_profile'):_s.index('DOM = []')]); exec(_s[_s.index('def area('):_s.index('FLO = ')]); exec(_s[_s.index('def setup('):_s.index('def key(')])
import wsim as S
from PIL import Image as PI, ImageDraw as PD, ImageFilter as PF
rg = np.random.default_rng(21); COL = [bpy.data.collections.new(f's{i}') for i in range(5)]; [sc.collection.children.link(c) for c in COL]
def put_(me, s, loc=(0, 0, 0), rot=(0, 0, 0), name='o'): o = bpy.data.objects.new(name, me); COL[s].objects.link(o); o.location = loc; o.rotation_euler = rot; return o
def box(s, w, d, h, r, rz, loc, mat, rot=(0, 0, 0), n=6): return put_(mesh('b', *rbox(w, d, h, r, rz, 0, 0, n, 5), mats=[mat]), s, loc, rot)
def cyl(s, r, h, loc, mat, rot=(0, 0, 0), n=32): return put_(mesh('c', *lathe([(.001, 0, 0, -1), (r - .04, 0, 0, -1), (r, .04, 1, 0), (r, h - .04, 1, 0), (r - .04, h, 0, 1), (.001, h, 0, 1)], 0, n), mats=[mat]), s, loc, rot)
def texmat(name, base, rough, scale, amt, bump, wood=False, var=.25):
    m = simple(name, base, rough); nt = m.node_tree; b = nt.nodes['Principled BSDF']; A = nt.nodes.new; L = nt.links.new; tc = A('ShaderNodeTexCoord'); mp = A('ShaderNodeMapping'); L(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = (scale * (.12 if wood else 1), scale, scale * (1.4 if wood else 1)); n = A('ShaderNodeTexNoise'); n.inputs['Detail'].default_value = 5; n.inputs['Roughness'].default_value = .6; L(mp.outputs[0], n.inputs['Vector'])
    c = lin(base); mx = A('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (*[x * (1 - var * 1.6) for x in c], 1); mx.inputs['B'].default_value = (*[min(1, x * (1 + var * 1.6)) for x in c], 1); L(n.outputs[0], mx.inputs['Factor']); L(mx.outputs['Result'], b.inputs['Base Color']); bp = A('ShaderNodeBump'); bp.inputs['Strength'].default_value = amt; bp.inputs['Distance'].default_value = bump; L(n.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m
M_WD = texmat('wood', (.42, .26, .16), .42, .9, .25, .05, True); M_WI = texmat('woodin', (.55, .42, .30), .6, .8, .2, .04, True); M_FAB = texmat('fabric', (.40, .47, .40), .95, 5., .7, .12); M_FB2 = texmat('fabric2', (.33, .39, .34), .95, 5., .7, .12); M_WALL = texmat('wall', (.40, .41, .44), .9, .5, .15, .1, False, .06); M_PAP = texmat('paper', (.86, .85, .81), .85, .35, .3, .2, False, .05); M_LINT = texmat('lint', (.45, .43, .40), 1., 3, .8, .2)
M_ST = simple('steel', (.76, .77, .80), .22); M_ST.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.; M_GD = simple('gold', (.86, .68, .34), .28); M_GD.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.; M_BL = simple('blk', (.05, .05, .055), .35, .4); M_RD = simple('red', (.80, .10, .08), .25, .6); M_BU = simple('blue', (.10, .30, .80), .3, .5); M_WH = simple('wht', (.86, .86, .88), .4, .3); M_GR = simple('grn', (.12, .50, .26), .3, .5)
# ---- 0 + 4: bedside table, clock, drawer
def seg7(txt):
    im = PI.new('L', (760, 300), 0); d = PD.Draw(im); SG = {'0': 'abcdef', '3': 'abgcd', '7': 'abc'}; x = 40
    for ch in txt:
        if ch == ':': d.ellipse((x + 10, 95, x + 38, 123), fill=255); d.ellipse((x + 10, 180, x + 38, 208), fill=255); x += 62; continue
        w, h, q = 125, 220, 24; y = 40; P_ = {'a': ((0, 0), (w, 0)), 'b': ((w, 0), (w, h / 2)), 'c': ((w, h / 2), (w, h)), 'd': ((0, h), (w, h)), 'e': ((0, h / 2), (0, h)), 'f': ((0, 0), (0, h / 2)), 'g': ((0, h / 2), (w, h / 2))}
        for s_, ((x0, y0), (x1, y1)) in P_.items(): hz = y0 == y1; g = 9; a = (x + x0 + g * hz, y + y0 + g * (not hz), x + x1 - g * hz, y + y1 - g * (not hz)); d.line(a, fill=255 if s_ in SG[ch] else 12, width=q)
        x += w + 42
    im.save(HERE0 + '/clock.png')
seg7('03:07')
def nightstand(s, open_):
    box(s, 48, 36, 2.2, 1.0, .3, (0, 0, -2.2), M_WD)
    for x in (-22.6, 22.6): box(s, 1.8, 34, 48, .2, .1, (x, 0, -50.2), M_WD)
    box(s, 44, 1.2, 48, .2, .1, (0, 16.5, -50.2), M_WD); box(s, 44, 34, 1.4, .2, .1, (0, 0, -21.4), M_WD); box(s, 44, 1.4, 27, .3, .1, (0, -15.4, -48.6), M_WD)
    c = bpy.data.objects.new('dr', None); COL[s].objects.link(c); P_ = [box(s, 43, 1.8, 16.5, .3, .25, (0, -17.0, -19.6), M_WD), box(s, 40, 32, .8, .1, .05, (0, 0, -18.6), M_WI), box(s, 1.2, 32, 12, .1, .05, (-19.8, 0, -18), M_WI), box(s, 1.2, 32, 12, .1, .05, (19.8, 0, -18), M_WI), box(s, 40, 1.2, 12, .1, .05, (0, 15.6, -18), M_WI), cyl(s, 1.5, 2.6, (0, -17.8, -11.2), M_ST, (math.pi / 2, 0, 0))]
    for o in P_: o.parent = c
    q = box(s, 17, 6, 8, 1.2, .8, (-5.5 if s else 0, 3, 0), M_BL); m, nt, b = nodes('led'); ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(HERE0 + '/clock.png'); ti.image.colorspace_settings.name = 'Non-Color'; nt.links.new(ti.outputs[0], b.inputs['Emission Strength']); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 3.2; nt.links.new(ti.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (1., .035, .015, 1); b.inputs['Base Color'].default_value = (.01, .004, .004, 1); b.inputs['Roughness'].default_value = .15
    me = bpy.data.meshes.new('led'); me.from_pydata([(-7.2, 0, 0), (7.2, 0, 0), (7.2, 0, 5.7), (-7.2, 0, 5.7)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', v_) for i, v_ in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); lo = put_(me, s, (-5.5 if s else 0, -.03, 1.15))
    if s: q.scale = lo.scale = (.72,) * 3; lo.location.z = 1.15 * .72; q.location.y = -.03 + 3 * .72 + .02
    box(s, 400, 2, 300, .1, .05, (0, 34, -140), M_WALL); return c
DR = nightstand(0, True); nightstand(4, False)
Zf = -17.75; items = []
def add(o): o.parent = DR; items.append(o); return o
for k in range(9): add(cyl(0, rg.choice([1.0, 1.15, 1.3]), .18, (rg.uniform(-17, 17), rg.uniform(-14, 13), Zf + .02 + .19 * (k % 2)), [M_GD, M_ST][k % 2], (rg.uniform(-.05, .05), 0, 0)))
for k, (x, y, a) in enumerate(((-13, -9, .5), (-10.6, -7.4, .9), (12, 4, 2.2))): add(cyl(0, .72, 4.6, (x, y, Zf + .74), M_BL if k % 2 else M_GD, (math.pi / 2, 0, a)))
for (x, y, a, m_) in ((3, -10, 1.2, M_BU), (6, -5, 1.45, M_BL), (-4, 9, 2.0, M_RD)): add(cyl(0, .42, 14, (x, y, Zf + .44), m_, (math.pi / 2, 0, a)))
add(box(0, 2.4, 1.2, 6.2, .5, .1, (13, -11, Zf + .65), M_GR, (math.pi / 2, 0, .7))); add(box(0, 2.3, 1.1, 1.5, .4, .1, (9.0, -7.6, Zf + .65), M_ST, (math.pi / 2, 0, .7)))
for (x, y, z, a) in ((-7, 3, 0, .3), (8, 8, .15, -.5), (-14, 6, .1, 1.1)): add(box(0, 11, 8, .12, .1, .03, (x, y, Zf + z), M_PAP, (0, .015, a)))
cu = bpy.data.curves.new('cable', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .22; cu.bevel_resolution = 3; sp = cu.splines.new('NURBS'); pts = [(-2 + 5.5 * math.cos(a * 1.0) * (1 - .02 * a) + a * .25, -1 + 4 * math.sin(a), Zf + .3 + .14 * a / 2) for a in np.linspace(0, 15, 60)]; sp.points.add(len(pts) - 1); [setattr(p_, 'co', (*q_, 1)) for p_, q_ in zip(sp.points, pts)]; cu.materials.append(M_WH); add(put_(cu, 0))
# ---- 1: sofa
def pillow(s, w, d, h, r, loc, mat, rot=(0, 0, 0)): o = box(s, w, d, h, r, min(h * .46, r * .92), loc, mat, rot, 12); return o
pillow(1, 190, 74, 26, 6, (0, 0, -26), M_FB2); pillow(1, 66, 24, 46, 9, (-34, 40, 2), M_FAB); pillow(1, 66, 24, 46, 9, (34, 40, 2), M_FAB); pillow(1, 62, 66, 15, 7, (-63, -4, 0), M_FAB); pillow(1, 62, 66, 15, 7, (63, -4, 0), M_FAB); box(1, 600, 2, 300, .1, .05, (0, 70, -100), M_WALL)
HG = bpy.data.objects.new('hinge', None); COL[1].objects.link(HG); HG.location = (0, 28, 1); pc = pillow(1, 64, 64, 15, 7, (0, -32, 0), M_FAB); pc.parent = HG
for k in range(150): r_ = rg.uniform(.10, .42) ** 1.2; o = put_(mesh('cr', *lathe([(.001, -r_, 0, -1), (r_ * .8, -r_ * .5, .8, -.5), (r_, 0, 1, 0), (r_ * .7, r_ * .6, .7, .6), (.001, r_ * .8, 0, 1)], 0, 7), mats=[[M_GD, M_LINT, M_WI][k % 3]]), 1, (rg.normal(0, 15), rg.normal(-2, 13), .1 + r_ * .5), tuple(rg.uniform(0, 3, 3)))
for (x, y, m_, rr) in ((-14, -6, M_GD, 1.3), (-9, 3, M_ST, 1.15), (15, -10, M_GD, 1.0), (18, 4, M_ST, 1.3)): cyl(1, rr, .2, (x, y, .15), m_, (.1, .05, 0))
box(1, 4.6, 15, 1.7, 1.2, .5, (9, -3, .1), M_BL, (0, 0, .5)); [cyl(1, .38, .12, (9 + (-(j - 4) * 1.35) * math.sin(.5) * -1 * -1 + i_ * 1.15 * math.cos(.5), -3 + (j - 4) * 1.35 * math.cos(.5) + i_ * 1.15 * math.sin(.5), 1.76), M_RD if j == 8 and i_ == 0 else M_LINT) for i_ in (-1, 0, 1) for j in range(9)]
box(1, 4.8, 2.0, 1.0, .3, .2, (-18, 6, .1), M_WH, (0, .1, 1.)); cyl(1, .42, 13, (-2, -12, .5), M_BU, (math.pi / 2, 0, .9))
# ---- 2: bin full of dead vapes and paper
BX, BR, BZ, BH = 7.1, 6.6, -5.5, 12.; M_BN = simple('binm', (.30, .31, .34), .42, .2); pf = [(BR - 1.05, BZ - BH, 1, 0), (BR, BZ - .5, 1, -.05), (BR + .02, BZ - .02, .8, .5), (BR - .10, BZ, -.3, 1), (BR - .14, BZ - .5, -1, 0), (BR - 1.2, BZ - BH + .25, -1, .2), (.05, BZ - BH + .25, 0, 1)]; V, Fc, Nn = lathe(pf, 0, 120); put_(mesh('bin', V, Fc[:-2], Nn, mats=[M_BN]), 2, (BX, 0, 0)); tr = [(BR + .02 + .17 * math.cos(a), BZ + .02 + .17 * math.sin(a), math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)]; V, Fc, Nn = lathe(tr, 0, 120); put_(mesh('rim', V, Fc[:-2], Nn, mats=[M_ST]), 2, (BX, 0, 0)); M_FLR = texmat('floor', (.30, .24, .20), .4, .6, .2, .05, True); box(2, 300, 300, 1, .1, .05, (0, 0, BZ - BH - 1.05), M_FLR)
vi = 0
for k, w_ in zip(np.load(HERE0 + '/kinds.npy'), np.load(HERE0 + '/fall.npy')[0][:-1]):
    e = bpy.data.objects.new('j', None); COL[2].objects.link(e); e.rotation_mode = 'QUATERNION'; e.location = w_[:3]; e.rotation_quaternion = w_[3:]; PK = [(ME_PACK, (p['t'] / 2, 0, -p['h'] / 2))] if k == 'P' else [(x, (v['t'] / 2, 0, -4.5)) for x in (ME_V[(vi * 2 + 1) % 6], ME_MOUTH, ME_RING)]; vi += k != 'P'
    for me, l_ in PK: o = put_(me, 2, l_); o.parent = e
def ball(r, seed):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1); o = bpy.context.object; me = o.data; co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); q = np.random.default_rng(seed); d = np.zeros(len(co))
    for f_, a_ in ((1.6, .30), (3.2, .18), (6.5, .09)): N_ = q.normal(size=(9, 3)); N_ /= np.linalg.norm(N_, axis=1, keepdims=True); d += a_ * (np.abs(np.sin((co @ N_.T) * f_ + q.uniform(0, 6, 9))).min(1) * 2 - .5)
    me.vertices.foreach_set('co', (co * (r * (1 + d))[:, None]).astype(np.float32).ravel()); me.materials.append(M_PAP); [c.objects.unlink(o) for c in list(o.users_collection)]; COL[2].objects.link(o); return o
BL0 = [np.array(x) for x in ((BX - 2.6, -1.6, -4.4), (BX + 2.7, -1.2, -4.6), (BX + .2, 2.7, -4.3))]; BLV = [np.array(x) for x in ((-17, -5, 6), (18, -4, 6), (3, 21, 8))]; BALL = [ball(3.0, 1), ball(2.8, 2), ball(2.9, 3)]
# ---- 3: bathroom mirror with you in it (the figure is only seen in the reflection)
box(3, 500, 2, 400, .1, .05, (0, 2.6, -200), M_WALL); mm = simple('mirror', (.93, .95, .96), .012); mm.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.; box(3, 52, .8, 74, .5, .1, (0, .9, -31), mm); fr = M_BL; [box(3, w, 1.8, h, .3, .3, (x, .8, z), fr) for w, h, x, z in ((55, 1.6, 0, -32.4), (55, 1.6, 0, 42.8), (1.6, 76, -26.8, -32), (1.6, 76, 26.8, -32))]; box(3, 90, 40, 8, 6, 2, (0, -16, -58), M_WH); box(3, 500, 2, 400, .1, .05, (0, -190, -200), M_WALL); cyl(3, 1.3, 12, (0, -4, -50), M_ST); box(3, 2.2, 13, 1.8, .6, .5, (0, -9, -39.5), M_ST)
def ell(c, r, rot=(0, 0, 0)): bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=c, rotation=rot); o = bpy.context.object; o.scale = r; return o
parts = [ell((0, 0, 3), (10.2, 12, 14.5)), ell((0, 3, -11), (9, 9, 9)), ell((0, 3, -24), (20, 11.5, 12)), ell((-17, 3, -30), (9, 10, 14), (0, .35, 0)), ell((17, 3, -30), (9, 10, 14), (0, -.35, 0)), ell((0, 3, -52), (21, 13, 32)), ell((19, 10, -36), (6.2, 14, 6.5), (-.5, 0, .2)), ell((14.5, 23, -24), (4.6, 15, 4.8), (.85, 0, .30)), ell((-23, 2, -52), (6.5, 7.5, 22), (0, .08, 0))]
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); fig = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); rm = fig.modifiers.new('r', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = .7; rm.use_smooth_shade = True; sm = fig.modifiers.new('s', 'SMOOTH'); sm.iterations = 22; sm.factor = .6; tx = bpy.data.textures.new('fold', 'CLOUDS'); tx.noise_scale = 9; dm = fig.modifiers.new('d', 'DISPLACE'); dm.texture = tx; dm.strength = 2.2; M_HD = texmat('hood', (.15, .16, .19), .95, 3., .5, .15); fig.data.materials.clear(); fig.data.materials.append(M_HD)
face = ell((0, 8.4, 3), (6.6, 5.0, 9.2)); face.data.materials.append(simple('void', (.02, .018, .018), .9)); hnd = ell((11, 31, -13.5), (3.6, 2.4, 4.8)); hnd.data.materials.append(simple('skin', (.62, .44, .35), .6)); ph = box(3, 7.4, .9, 15.5, .9, .3, (8.5, 33.2, -15.5), M_BL); led = cyl(3, .75, .12, (6.1, 33.75, -2.4), M_WH, (-math.pi / 2, 0, 0)); ml, nl, bl = nodes('ledon'); bl.inputs['Emission Color'].default_value = (.92, .96, 1., 1); bl.inputs['Emission Strength'].default_value = 260.; led.data.materials[0] = ml
FIG = bpy.data.objects.new('fig', None); COL[3].objects.link(FIG)
for o in (fig, face, hnd): [c.objects.unlink(o) for c in list(o.users_collection)]; COL[3].objects.link(o)
for o in (fig, face, hnd, ph, led): o.parent = FIG; o.visible_camera = False
# ---- 4: filttr by the clock, lamp glow
pen = put_(ME_PEN, 4, (4.6, -4.5, 0), name='pen')
# ---- lights
sl = bpy.data.lights.new('torch', 'SPOT'); sl.color = (.90, .95, 1.); sl.spot_size = math.radians(50); sl.spot_blend = .95; sl.shadow_soft_size = .8; TO_ = bpy.data.objects.new('torch', sl); sc.collection.objects.link(TO_)
moon = area('moon', (-90, -60, 90), (0, 0, 0), 60, 60, 1, (.30, .45, 1.)); LAMP = area('lamp', (-30, -8, 40), (3, 0, 3), 16, 16, 1, (1., .62, .30)); LK = area('lk', (24, -46, 30), (5, 0, 7), 10, 26, 1, (1., .93, .84)); BK = area('bk', (60, -150, 60), (0, -60, 0), 60, 60, 1, (.35, .5, 1.)); [setattr(o, 'visible_glossy', False) for o in (LAMP, BK, moon)]; [setattr(o, 'visible_camera', False) for o in (LAMP, LK, BK, moon)]
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(CAM); sc.camera = CAM; cd = CAM.data; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .5; cd.clip_end = 3000; [setattr(o, 'rotation_mode', 'QUATERNION') for o in (CAM, TO_)]; _l = {}
def aim(o, p_, a_):
    q = (Vector(a_) - Vector(p_)).to_track_quat('-Z', 'Y'); q = -q if o.name in _l and _l[o.name].dot(q) < 0 else q; _l[o.name] = q; o.location = p_; o.rotation_quaternion = q
POW = [150000, 620000, 72000, 190000, 0]
def pose(t, s):
    c = S.camera(t, s); p_ = c['pos']; aim(CAM, p_, c['aim']); cd.lens = 18 / math.tan(math.radians(c['vfov']) / 2); right = np.array([1., 0, 0]); aim(TO_, p_ + (np.array([7., 0, -3]) if s != 3 else np.array([6.1, 1.5, -2.4])) * (.35 if s == 2 else 1), c['light'])
    DR.location.y = -S.drawer(t); HG.rotation_euler.x = -math.radians(S.cushion(t)); [setattr(o, 'location', tuple(b0 + v_ * u + np.array([0, 0, 9 * u * (1 - u)]))) or setattr(o, 'rotation_euler', (u * 3, u * 2 + k, k)) for k, (o, b0, v_, u) in enumerate(zip(BALL, BL0, BLV, S.dig(t)))]; FIG.location = (p_[0], p_[1] - 33.7, p_[2] - .5) if s == 3 else (0, -500, 0)
    sl.energy = POW[s] * S.torch(t) + .01; w = S.lamp(t) if s == 4 else 0; LAMP.data.energy = 52000 * w + .01; LK.data.energy = 21000 * w + .01; moon.data.energy = (2600, 9000, 500, 10, 1500)[s]; BK.data.energy = 150000 if s == 3 else .01
if __name__ == '__main__':
    out, pct, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True); setup(pct, spp, 4); MV = [CAM, TO_, DR, HG, FIG] + BALL
    fr = [round(float(x) * FPS) for x in sys.argv[5:]] if sys.argv[4] == 'at' else list(range(round(float(sys.argv[4]) * FPS), round(float(sys.argv[5]) * FPS), int(sys.argv[6])))
    for f in fr:
        fn = f'{out}/{f:05d}.png'
        if os.path.exists(fn) and os.path.getsize(fn) > 1000 and 'FORCE' not in os.environ: continue
        t0 = time.time(); s = S.shot(f / FPS); _l.clear(); [setattr(c, 'hide_render', i != s) for i, c in enumerate(COL)]; [o.animation_data_clear() for o in MV]
        for g in (-.5, .5, 0):
            pose((f + g) / FPS, s)
            for o in MV: o.keyframe_insert('location', frame=f + g); o.keyframe_insert('rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=f + g)
        sc.frame_set(f); sc.render.filepath = fn; bpy.ops.render.render(write_still=True); print(f'RES {f} {f / FPS:.2f}s: {time.time() - t0:.1f}s', flush=True)
