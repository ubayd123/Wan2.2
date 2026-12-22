"""Blender scene for the money-drain reel. usage: mscene.py OUT PCT SPP t0 t1 step | ... at T [T ...]"""
import sys, os
HERE0 = os.path.dirname(os.path.abspath(__file__)); DOMD = next(p for p in (HERE0 + '/../dom', HERE0 + '/../dominoes') if os.path.isdir(p)); sys.path.insert(0, DOMD)
_s = open(DOMD + '/scene.py').read(); exec(_s[:_s.index('ME_PACK = mesh(')]); exec(_s[_s.index('def pen_profile'):_s.index('DOM = []')]); exec(_s[_s.index('def area('):_s.index('FLO = ')]); exec(_s[_s.index('def setup('):_s.index('def key(')])
import msim as S
def im2(fn, cs): i = bpy.data.images.load(f'{HERE0}/{fn}'); i.colorspace_settings.name = cs; return i
pen = bpy.data.objects.new('pen', ME_PEN); OBJ.objects.link(pen); pen.scale = (S.PS,) * 3; pen.rotation_euler = (0, 0, math.radians(4))
# ---- coin
def coin_mesh():
    R, h = S.CR, S.CT / 2; p = [(R - .05, -h, .3, -1), (R - .012, -h + .012, .7, -.7), (R, -h + .05, 1, 0), (R, h - .05, 1, 0), (R - .012, h - .012, .7, .7), (R - .05, h, .3, 1)]; V, Fc, Nn = lathe(p, 0, 72)
    Nn = [(0, 0, -1)] * 72 + Nn[72:-72] + [(0, 0, 1)] * 72; return V, Fc, Nn
def uvc(V, Nn): return np.c_[.5 + V[:, 0] / (2 * S.CR) * np.where(Nn[:, 2] < -.5, -1, 1), .5 + V[:, 1] / (2 * S.CR)]
MC, nt, b = nodes('coin'); t1 = nt.nodes.new('ShaderNodeTexImage'); t1.image = im2('coin_c.png', 'sRGB'); t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = im2('coin_h.png', 'Non-Color'); bp_ = nt.nodes.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value = .5; bp_.inputs['Distance'].default_value = .06
nt.links.new(t1.outputs[0], b.inputs['Base Color']); nt.links.new(t2.outputs[0], bp_.inputs['Height']); nt.links.new(bp_.outputs[0], b.inputs['Normal']); b.inputs['Metallic'].default_value = .82; b.inputs['Roughness'].default_value = .27
MEC = mesh('coin', *coin_mesh(), uv=uvc, mats=[MC]); COINS = []
for i in range(S.N): o = bpy.data.objects.new(f'c{i}', MEC); OBJ.objects.link(o); o.rotation_mode = 'QUATERNION'; COINS.append(o)
# ---- funnel
rs = np.concatenate([S.R0 + (S.RIM - S.R0) * np.linspace(1, 0, 110) ** 1.9]); prof = [(S.RIM + 1.6, -1.6, 1, 0), (S.RIM + 1.5, -.75, .8, .6), (S.RIM + 1.0, S.z_(S.RIM) + .32, .2, 1), (S.RIM + .4, S.z_(S.RIM) + .25, -.4, .9)]
for r in rs: sl = S.A_ / r ** 2; q = 1 / math.sqrt(1 + sl * sl); prof.append((r, S.z_(r), -sl * q, q))
for z in (.6, 1.6, 4, 9, 16): prof.append((S.R0 - .01, S.ZH - z, -1, 0))
V, N_, Fc = [], [], []; nn = 160
for r, z, a, c in prof:
    for i in range(nn): w = 2 * math.pi * i / nn; V.append((r * math.cos(w), r * math.sin(w), z)); L_ = math.hypot(a, c); N_.append((a / L_ * math.cos(w), a / L_ * math.sin(w), c / L_))
for k in range(len(prof) - 1):
    for i in range(nn): j = (i + 1) % nn; Fc.append((k * nn + i, k * nn + j, (k + 1) * nn + j, (k + 1) * nn + i))
MF, nt, b = nodes('funnel'); A_ = nt.nodes.new; L_ = nt.links.new; tc = A_('ShaderNodeTexCoord'); sp = A_('ShaderNodeSeparateXYZ'); L_(tc.outputs['Object'], sp.inputs[0])
def mth(op, a, c=None):
    m = A_('ShaderNodeMath'); m.operation = op
    for k, v_ in enumerate((a, c)):
        if v_ is None: continue
        if hasattr(v_, 'links'): L_(v_, m.inputs[k])
        else: m.inputs[k].default_value = v_
    return m.outputs[0]
rad = mth('SQRT', mth('ADD', mth('MULTIPLY', sp.outputs[0], sp.outputs[0]), mth('MULTIPLY', sp.outputs[1], sp.outputs[1]))); lg = mth('MULTIPLY', mth('LOGARITHM', rad, math.e), 4.6); fr_ = mth('ABSOLUTE', mth('SUBTRACT', mth('FRACT', lg), .5)); ring = mth('LESS_THAN', fr_, .022)
mx = A_('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (.010, .013, .030, 1); mx.inputs['B'].default_value = (.10, .14, .30, 1); L_(ring, mx.inputs['Factor']); L_(mx.outputs['Result'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .20; b.inputs['Coat Weight'].default_value = .4; b.inputs['Coat Roughness'].default_value = .05
FUN = bpy.data.objects.new('funnel', mesh('funnel', V, Fc, N_, mats=[MF])); FLO = bpy.data.collections.new('flo'); sc.collection.children.link(FLO); FLO.objects.link(FUN)
# ---- light
def ln(o, col): o.light_linking.receiver_collection = col; return o
key_ = area('key', (-26, -22, 44), (0, 0, -3), 20, 20, 21000, (1., .95, .88)); rim = area('rim', (16, 44, 30), (0, 0, -2), 40, 10, 20000, (.55, .68, 1.)); fill = area('fill', (34, -18, 20), (0, 0, 0), 10, 30, 6000, (1., .62, .34))
sheen = ln(area('sheen', (-6, 54, 34), (0, 0, -3), 46, 12, 9000, (.35, .50, 1.), floor=True), FLO); hero = area('hero', (-24, -44, 30), (0, 0, 6), 12, 30, 1, (1., .97, .93)); pool = ln(area('pool', (0, -6, 44), (0, 0, -4), 5, 5, 1, (1., .33, .05), floor=True, spread=60), FLO); pool.visible_glossy = False
pl = bpy.data.lights.new('hole', 'POINT'); pl.shadow_soft_size = .9; pl.color = (1., .16, .02); PL = bpy.data.objects.new('hole', pl); sc.collection.objects.link(PL); PL.location = (0, 0, S.ZH - 1.4); PL.visible_camera = False
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(CAM); sc.camera = CAM; cd = CAM.data; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_end = 2000; cd.dof.use_dof = True
_q = {}
def pose(t, shot):
    for i, o in enumerate(COINS):
        c = S.coin(i, t)
        if c is None: o.location = (0, 0, -300); continue
        p, ax, T, roll, r = c; z = Vector(ax).normalized(); x = Vector(T); x = (x - z * x.dot(z)).normalized(); y = z.cross(x); M = Matrix((x, y, z)).transposed() @ Matrix.Rotation(roll, 3, 'Z'); q = M.to_quaternion()
        if i in _q and _q[i].dot(q) < 0: q.negate()
        _q[i] = q; o.location = p; o.rotation_quaternion = q
    z = S.pen(t); pen.location = (S.PR, 0, z if z is not None else 200.); pen.location = (S.PR * math.cos(pen.rotation_euler[2]), S.PR * math.sin(pen.rotation_euler[2]), pen.location[2])
    w = S.warm(t); pl.energy = 5200 * (1 + .08 * math.sin(t * 9)) * (1 - S.ss((t - S.HIT) / .12)) + .1; hero.data.energy = 17000 * w + 1; pool.data.energy = 30000 * w + 1; key_.data.energy = 30000 * (1 - .6 * w); sheen.data.energy = 7000 * (1 - .85 * w); rim.data.energy = 17000 * (1 - .72 * w)
    c = S.camera(t, shot); d = Vector(c['aim']) - Vector(c['pos']); CAM.location = c['pos']; CAM.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cd.lens = 18 / math.tan(math.radians(c['vfov']) / 2); cd.dof.focus_distance = (Vector(c['focus']) - Vector(c['pos'])).dot(d.normalized()); cd.dof.aperture_fstop = c['fstop']
if __name__ == '__main__':
    out, pct, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True); setup(pct, spp, 4); MV = COINS + [pen, CAM]
    fr = [round(float(x) * FPS) for x in sys.argv[5:]] if sys.argv[4] == 'at' else list(range(round(float(sys.argv[4]) * FPS), round(float(sys.argv[5]) * FPS), int(sys.argv[6])))
    for f in fr:
        fn = f'{out}/{f:05d}.png'
        if os.path.exists(fn) and os.path.getsize(fn) > 1000 and 'FORCE' not in os.environ: continue
        t0 = time.time(); shot = 1 if f / FPS < S.T1 - 1e-6 else 2; _q.clear()
        for o in MV: o.animation_data_clear()
        for g in (-.5, -.25, 0, .25, .5):
            pose((f + g) / FPS, shot)
            for o in MV: o.keyframe_insert('location', frame=f + g); o.keyframe_insert('rotation_quaternion' if o in COINS else 'rotation_euler', frame=f + g)
        pose(f / FPS, shot); sc.frame_set(f); sc.render.filepath = fn; bpy.ops.render.render(write_still=True); print(f'RES {f} {f / FPS:.2f}s: {time.time() - t0:.1f}s', flush=True)
