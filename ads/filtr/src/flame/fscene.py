"""Blender scene for the flame reel; meshes/materials/light helpers come from the domino scene. usage: fscene.py OUT PCT SPP t0 t1 step | ... at T [T ...]"""
import sys, os
HERE0 = os.path.dirname(os.path.abspath(__file__)); DOMD = next(p for p in (HERE0 + '/../dom', HERE0 + '/../dominoes') if os.path.isdir(p)); sys.path.insert(0, DOMD)
_s = open(DOMD + '/scene.py').read(); exec(_s[:_s.index('ME_PACK = mesh(')]); exec(_s[_s.index('def pen_profile'):_s.index('DOM = []')]); exec(_s[_s.index('def area('):_s.index('FLO = ')]); exec(_s[_s.index('def setup('):_s.index('def key(')])
import fsim as S
R, PH = D.PEN['r'], D.PEN['h']
pen = bpy.data.objects.new('pen', ME_PEN); OBJ.objects.link(pen)
PV = bpy.data.objects.new('pv', None); sc.collection.objects.link(PV); PV.location = S.PC; pen.parent = PV; pen.location = (R, 0, -PH / 2)
# ---- lighter: glossy body, steel hood, spark wheel, button
LIT = bpy.data.objects.new('lit', None); sc.collection.objects.link(LIT)
def add(name, geo, mat, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, mesh(name, *geo, mats=[mat])); OBJ.objects.link(o); o.parent = LIT; o.location = loc; o.rotation_euler = rot; return o
def rbx(tx, by, h, r, rz, x0, z0, n=9, nz=6): return rbox(tx, by, h, r, rz, x0, z0, n, nz)
M_BODY = simple('body', (.06, .20, .62), .22, .8); M_BTN = simple('btn', (.05, .05, .06), .35, .4); M_ST = simple('steel', (.72, .72, .75), .24); M_ST.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.
M_DK = simple('dark', (.10, .10, .11), .45); M_DK.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .8
add('body', rbx(2.45, 1.25, 6.2, .60, .14, .35, -7.35), M_BODY); add('collar', rbx(2.36, 1.17, .16, .56, .03, .35, -1.17), M_ST)
add('hood', rbx(1.25, 1.02, 1.12, .40, .07, -.08, -1.05), M_ST); add('noz', lathe([(.13, -.1, 1, 0), (.13, .13, 1, 0), (.10, .16, .5, .8)], 0, 32), M_DK)
wh = []                                                                                  # knurled spark wheel, axis along y
for r_, y_ in ((.30, -.33), (.40, -.30), (.40, .30), (.30, .33)): wh.append((r_, y_))
nW = 72; V, N_, Fc = [], [], []
for r_, y_ in wh:
    for i in range(nW): w = 2 * math.pi * i / nW; q = r_ + (.022 if i % 2 and r_ > .35 else 0); V.append((q * math.cos(w), y_, q * math.sin(w))); N_.append((math.cos(w), -.5 if y_ < -.32 else .5 if y_ > .32 else 0, math.sin(w)))
for k in range(3):
    for i in range(nW): j = (i + 1) % nW; Fc.append((k * nW + i, (k + 1) * nW + i, (k + 1) * nW + j, k * nW + j))
Fc.append(tuple(range(nW))); Fc.append(tuple(3 * nW + i for i in range(nW))[::-1]); W_ = add('wheel', (V, Fc, N_), M_DK, (.93, 0, -.62)); W_.data.polygons.foreach_set('use_smooth', [False] * len(W_.data.polygons))
add('btn', rbx(.62, .72, .20, .16, .06, 1.28, -.98), M_BTN, rot=(0, math.radians(8), 0))
for y_ in (-.45, .45): add('cheek', rbx(.72, .07, .62, .03, .02, .80, -1.05), M_ST, (0, y_, 0))
# ---- flame: nested shells that only add light, brighter where you look through more of them
def shell(name, ramp, power, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); A_ = nt.nodes.new; L_ = nt.links.new
    o = A_('ShaderNodeOutputMaterial'); ad = A_('ShaderNodeAddShader'); tr = A_('ShaderNodeBsdfTransparent'); em = A_('ShaderNodeEmission'); at = A_('ShaderNodeAttribute'); at.attribute_name = 'h'
    rp = A_('ShaderNodeValToRGB'); rp.color_ramp.elements.remove(rp.color_ramp.elements[0])
    for i, (p, c) in enumerate(ramp):
        e = rp.color_ramp.elements[0] if i == 0 else rp.color_ramp.elements.new(p); e.position = p; e.color = (*c, 1)
    lw = A_('ShaderNodeNewGeometry'); dt = A_('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; ab = A_('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; pw = A_('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = power; mu = A_('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = strength; mu.name = 'STR'
    L_(lw.outputs['Normal'], dt.inputs[0]); L_(lw.outputs['Incoming'], dt.inputs[1]); L_(dt.outputs['Value'], ab.inputs[0]); L_(ab.outputs[0], pw.inputs[0]); L_(pw.outputs[0], mu.inputs[0]); L_(at.outputs['Fac'], rp.inputs[0]); L_(rp.outputs[0], em.inputs[0]); L_(mu.outputs[0], em.inputs[1]); L_(em.outputs[0], ad.inputs[0]); L_(tr.outputs[0], ad.inputs[1]); L_(ad.outputs[0], o.inputs[0]); return m, mu.inputs[1]
NZ, NA = 56, 40; U = np.linspace(0, 1, NZ)
prof = np.interp(U, [0, .04, .12, .24, .38, .55, .72, .86, .95, 1], [.13, .21, .33, .43, .46, .40, .27, .14, .055, 0.]); prof = np.convolve(np.pad(prof, 3, 'edge'), np.ones(7) / 7, 'valid'); prof[-1] = .002
SH = [('outer', 1.00, 1.0, [(0, (.02, .10, .9)), (.10, (.05, .06, .35)), (.22, (.55, .14, .02)), (.55, (1., .30, .03)), (.85, (1., .20, .015)), (1, (.6, .06, 0))], 2.6, .62),
      ('mid', .80, .90, [(0, (.01, .04, .4)), (.14, (.10, .04, .03)), (.30, (.9, .38, .06)), (.60, (1., .50, .10)), (1, (1., .35, .04))], 2.4, .85),
      ('core', .56, .76, [(0, (0, 0, .04)), (.22, (.05, .02, .01)), (.42, (1., .62, .22)), (.70, (1., .72, .32)), (1, (1., .50, .12))], 2.0, 1.0)]
FL = []; w_ = np.linspace(0, 2 * math.pi, NA, endpoint=False)
for nm, rs, hs, ramp, pw_, st in SH:
    mt, sk = shell(nm, ramp, pw_, st); me = bpy.data.meshes.new(nm); fc = [(k * NA + i, k * NA + (i + 1) % NA, (k + 1) * NA + (i + 1) % NA, (k + 1) * NA + i) for k in range(NZ - 1) for i in range(NA)]
    me.from_pydata([(0, 0, 0)] * (NZ * NA), [], fc); me.polygons.foreach_set('use_smooth', [True] * len(fc)); at = me.attributes.new('h', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.repeat(U, NA).astype(np.float32)); me.materials.append(mt)
    o = bpy.data.objects.new(nm, me); sc.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; FL.append((o, me, rs, hs, sk, st))
def flame_mesh(t):
    h, lean, p = S.flame(t); noz = S.lighter(t)
    for o, me, rs, hs, sk, st in FL:
        zz = U * h * hs; sq = min(1.15, (h / S.FH) ** .45); r = prof * rs * sq
        q = U * hs; dx = lean * q ** 1.8 + .055 * q * np.sin(q * 5.2 - t * 17) + .03 * q * np.sin(q * 9 - t * 29); dy = .03 * q * np.sin(q * 6 - t * 21 + 2); rr = r * (1 + .05 * q * np.sin(q * 8 - t * 24))
        V = np.stack([(rr[:, None] * np.cos(w_) + dx[:, None]), rr[:, None] * np.sin(w_) * .9 + dy[:, None], np.repeat(zz[:, None], NA, 1)], -1).reshape(-1, 3); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.update(); o.location = noz + [0, 0, .12]; sk.default_value = st * min(1., p * 1.02) if p > .001 else 0.; o.hide_render = p <= .001
    return h, lean, p, noz
# ---- light
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 60, 0), rotation=(math.pi / 2, 0, 0)); WALL = bpy.context.object; WALL.data.materials.append(simple('wall', (.32, .32, .34), .9))
FLO = bpy.data.collections.new('flo'); sc.collection.children.link(FLO); FLO.objects.link(WALL); [c.objects.unlink(WALL) for c in list(WALL.users_collection) if c is not FLO]
def ln(o, col): o.light_linking.receiver_collection = col; return o
rim = area('rim', (-22, 24, 16), (1, 0, -1), 10, 30, 6500, (.45, .62, 1.)); rim2 = area('rim2', (26, 20, 6), (2, 0, 0), 8, 34, 5200, (.55, .68, 1.)); soft = area('soft', (-14, -34, 24), (2, 0, 1), 24, 24, 5200, (.80, .89, 1.)); card = area('card', (-9, -46, 2), (0, 0, -4), 9, 26, 2600, (.85, .92, 1.))
hero = area('hero', (-10, -30, 26), (4, 0, 2.5), 14, 22, 9500, (1., .96, .90)); hero2 = area('hero2', (24, -18, 2), (5, 0, 3), 6, 26, 2600, (1., .62, .34))
back = ln(area('back', (S.PC[0] + 2, 34, 6.5), (S.PC[0] + 2, 60, 6.5), 3, 3, 1, (1., .33, .05), floor=True, spread=75), FLO); blue = ln(area('blue', (-10, 20, 26), (-4, 60, 8), 20, 20, 5200, (.16, .30, 1.), floor=True), FLO)
pl = bpy.data.lights.new('fl', 'POINT'); pl.shadow_soft_size = .42; pl.color = (1., .50, .16); PL = bpy.data.objects.new('fl', pl); sc.collection.objects.link(PL); PL.visible_glossy = False; PL.visible_camera = False
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(CAM); sc.camera = CAM; cd = CAM.data; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_end = 2000; cd.dof.use_dof = True
def pose(t):
    h, lean, p, noz = flame_mesh(t); LIT.location = noz; PV.rotation_euler = (0, S.spin(t), 0); PL.location = noz + [lean * .25, 0, .12 + h * .55]; pl.energy = 640 * p; w = S.warm(t)
    hero.data.energy = 9500 * w + 1; hero2.data.energy = 2600 * w + 1; back.data.energy = 5200 * w + 1; soft.data.energy = 5200 * (.55 + .45 * w)
    c = S.camera(t, 1 if t < S.T1 - 1e-6 else 2); d = Vector(c['aim']) - Vector(c['pos']); CAM.location = c['pos']; CAM.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cd.lens = 18 / math.tan(math.radians(c['vfov']) / 2); cd.dof.focus_distance = (Vector(c['focus']) - Vector(c['pos'])).dot(d.normalized()); cd.dof.aperture_fstop = c['fstop']
if __name__ == '__main__':
    out, pct, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True); setup(pct, spp, 4); sc.cycles.transparent_max_bounces = 12; sc.render.use_persistent_data = False
    fr = [round(float(x) * FPS) for x in sys.argv[5:]] if sys.argv[4] == 'at' else list(range(round(float(sys.argv[4]) * FPS), round(float(sys.argv[5]) * FPS), int(sys.argv[6])))
    for f in fr:
        fn = f'{out}/{f:05d}.png'
        if os.path.exists(fn) and os.path.getsize(fn) > 1000 and 'FORCE' not in os.environ: continue
        t0 = time.time()
        for o in (PV, LIT, CAM): o.animation_data_clear()
        for g in (f - 1, f + 1, f):                                                       # object + camera motion blur; flame shape is per frame
            pose(g / FPS)
            for o in (PV, LIT, CAM): o.keyframe_insert('location', frame=g); o.keyframe_insert('rotation_euler', frame=g)
        sc.frame_set(f); sc.render.filepath = fn; bpy.ops.render.render(write_still=True); print(f'RES {f} {f / FPS:.2f}s: {time.time() - t0:.1f}s', flush=True)
