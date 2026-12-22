"""Blender scene for the planet reel. usage: nscene.py OUT PCT SPP t0 t1 step | ... at T [T ...]"""
import sys, os
HERE0 = os.path.dirname(os.path.abspath(__file__)); DOMD = next(p for p in (HERE0 + '/../dom', HERE0 + '/../dominoes') if os.path.isdir(p)); sys.path.insert(0, DOMD)
_s = open(DOMD + '/scene.py').read(); exec(_s[:_s.index('ME_PACK = mesh(')]); exec(_s[_s.index('def pen_profile'):_s.index('DOM = []')]); exec(_s[_s.index('def area('):_s.index('FLO = ')]); exec(_s[_s.index('def setup('):_s.index('def key(')])
import nsim as S
from scipy.ndimage import map_coordinates
SET = bpy.data.collections.new('set'); sc.collection.children.link(SET); PEN = bpy.data.collections.new('penc'); sc.collection.children.link(PEN)
def put_(name, me, col, loc=(0, 0, 0)): o = bpy.data.objects.new(name, me); col.objects.link(o); o.location = loc; return o
# ---- the ember: a lumpy dome, real geometry for the big shapes, shader for the cracks
G_ = np.random.default_rng(8); TAB = [G_.uniform(-1, 1, (32, 32, 32)) for _ in range(7)]
def nz3(p, f, k): return map_coordinates(TAB[k], (p * f + 11.3 * k).T, order=1, mode='grid-wrap') if f > 6 else map_coordinates(TAB[k], (p * f + 11.3 * k).T, order=3, mode='grid-wrap')
nu, nv = 1100, 620; v = np.linspace(0, 1, nv) ** 1.5; ph = np.linspace(0, 2 * np.pi, nu, endpoint=False); th = v * np.pi / 2; TH, PHI = np.meshgrid(th, ph, indexing='ij')
E = np.stack([S.RC * .97 * np.sin(TH) * np.cos(PHI), S.RC * .97 * np.sin(TH) * np.sin(PHI), S.HC * (np.cos(TH) - 1)], -1).reshape(-1, 3); N0 = np.stack([E[:, 0] / S.RC ** 2, E[:, 1] / S.RC ** 2, (E[:, 2] + S.HC) / S.HC ** 2], -1); N0 /= np.linalg.norm(N0, axis=1, keepdims=True)
q = E + .5 * np.stack([nz3(E, .45, k) for k in (4, 5, 6)], -1); D = .62 * nz3(q, .32, 0) + .34 * (1 - 2 * np.abs(nz3(q, .7, 1))) + .17 * (1 - 2 * np.abs(nz3(q, 1.6, 2))) + .07 * nz3(q, 3.6, 3) + .035 * nz3(q, 8., 1)
fade = np.clip((1 - TH.reshape(-1) / (np.pi / 2)) / .06, 0, 1); near = np.exp(-(np.hypot(E[:, 0], E[:, 1]) / 1.6) ** 2); V = E + N0 * (D * (.35 + .65 * fade) - .30 * near)[:, None]
i, j = np.meshgrid(np.arange(nv - 1), np.arange(nu), indexing='ij'); j2 = (j + 1) % nu; Fc = np.stack([i * nu + j, (i + 1) * nu + j, (i + 1) * nu + j2, i * nu + j2], -1).reshape(-1, 4)
me = bpy.data.meshes.new('ember'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(Fc.size); me.loops.foreach_set('vertex_index', Fc.astype(np.int32).ravel()); me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(0, Fc.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(Fc), bool)); me.update(calc_edges=True)
m, nt, b = nodes('ember'); A_ = nt.nodes.new; L_ = nt.links.new
def mth(op, *a, clamp=False):
    n_ = A_('ShaderNodeMath'); n_.operation = op; n_.use_clamp = clamp
    for k, v_ in enumerate(a):
        if hasattr(v_, 'links'): L_(v_, n_.inputs[k])
        else: n_.inputs[k].default_value = v_
    return n_.outputs[0]
tc = A_('ShaderNodeTexCoord').outputs['Object']
def noise(sc_, det, rough=.55, vec=None, col=False): n_ = A_('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value = sc_; n_.inputs['Detail'].default_value = det; n_.inputs['Roughness'].default_value = rough; L_(vec or tc, n_.inputs['Vector']); return n_.outputs['Color' if col else 0]
def warp(amt, src): a = A_('ShaderNodeVectorMath'); a.operation = 'SUBTRACT'; L_(src, a.inputs[0]); a.inputs[1].default_value = (.5, .5, .5); s_ = A_('ShaderNodeVectorMath'); s_.operation = 'SCALE'; L_(a.outputs[0], s_.inputs[0]); s_.inputs['Scale'].default_value = amt; d = A_('ShaderNodeVectorMath'); d.operation = 'ADD'; L_(tc, d.inputs[0]); L_(s_.outputs[0], d.inputs[1]); return d.outputs[0]
def crack(sc_, vec): n_ = A_('ShaderNodeTexVoronoi'); n_.feature = 'DISTANCE_TO_EDGE'; n_.inputs['Scale'].default_value = sc_; L_(vec, n_.inputs['Vector']); return n_.outputs[0]
def ramp01(x, lo, hi): r = A_('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value = lo; r.inputs['From Max'].default_value = hi; L_(x, r.inputs['Value']); return r.outputs[0]
wv = warp(1.5, noise(1.1, 3, col=True)); c1, c2 = crack(.55, wv), crack(2.1, wv); big_ = noise(.28, 2); fine = noise(9., 4, .68); mid = noise(2.2, 3, .6)
k1 = mth('SUBTRACT', 1., ramp01(c1, .0, .16)); k2 = mth('MULTIPLY', mth('SUBTRACT', 1., ramp01(c2, .0, .11)), .55); hot = mth('MAXIMUM', k1, k2); zone = ramp01(big_, .36, .62); pool_ = mth('MULTIPLY', ramp01(mid, .56, .72), zone)
HEAT = A_('ShaderNodeValue'); H_ = HEAT.outputs[0]; T_ = mth('MULTIPLY', mth('MULTIPLY', mth('MAXIMUM', hot, mth('MULTIPLY', pool_, .85)), mth('ADD', .30, mth('MULTIPLY', zone, .75))), mth('ADD', .55, mth('MULTIPLY', fine, .9))); T_ = mth('ADD', mth('MULTIPLY', T_, H_), mth('MULTIPLY', mth('MULTIPLY', zone, H_), .10))
cr = A_('ShaderNodeValToRGB'); e_ = cr.color_ramp.elements; e_[0].position = 0; e_[0].color = (0, 0, 0, 1); e_[1].position = 1; e_[1].color = (1., .72, .30, 1)
for p_, c_ in ((.10, (.05, .002, .0)), (.30, (.55, .035, .003)), (.55, (1., .16, .012)), (.80, (1., .40, .07))): e_.new(p_).color = (*c_, 1)
L_(T_, cr.inputs[0]); L_(cr.outputs[0], b.inputs['Emission Color']); L_(mth('ADD', .0, mth('MULTIPLY', mth('POWER', T_, 1.4), 5.5)), b.inputs['Emission Strength'])
mc = A_('ShaderNodeMix'); mc.data_type = 'RGBA'; mc.inputs['A'].default_value = (.022, .019, .018, 1); mc.inputs['B'].default_value = (.30, .285, .27, 1); L_(mth('MULTIPLY', ramp01(noise(1.3, 5, .65), .46, .66), mth('SUBTRACT', 1., mth('MULTIPLY', hot, .8))), mc.inputs['Factor']); L_(mc.outputs['Result'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92
bp_ = A_('ShaderNodeBump'); bp_.inputs['Strength'].default_value = .9; bp_.inputs['Distance'].default_value = .16; L_(mth('ADD', mth('MULTIPLY', fine, .6), mth('MULTIPLY', mid, 1.1)), bp_.inputs['Height']); L_(bp_.outputs[0], b.inputs['Normal']); m.cycles.emission_sampling = os.environ.get('ES', 'NONE'); me.materials.append(m); put_('ember', me, SET)
# ---- paper tube, burnt edge, filter
mp, n2, bp2 = nodes('paper'); nt = n2; A_ = nt.nodes.new; L_ = nt.links.new; tc = A_('ShaderNodeTexCoord').outputs['Object']; sx = A_('ShaderNodeSeparateXYZ'); L_(tc, sx.inputs[0]); zz = mth('ADD', sx.outputs[2], mth('MULTIPLY', noise(.45, 4), 5.)); rp = A_('ShaderNodeValToRGB'); mr = A_('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -20; mr.inputs['From Max'].default_value = -6; L_(zz, mr.inputs['Value']); L_(mr.outputs[0], rp.inputs[0]); e_ = rp.color_ramp.elements; e_[0].position = .28; e_[0].color = (.80, .78, .74, 1); e_[1].position = .66; e_[1].color = (.012, .010, .009, 1); e_.new(.40).color = (.42, .27, .13, 1); e_.new(.50).color = (.07, .035, .018, 1); L_(rp.outputs[0], bp2.inputs['Base Color']); bp2.inputs['Roughness'].default_value = .85
g_ = A_('ShaderNodeMath'); HE2 = A_('ShaderNodeValue'); rim_ = mth('MULTIPLY', ramp01(zz, -10., -7.4), HE2.outputs[0]); bp2.inputs['Emission Color'].default_value = (1., .13, .01, 1); mp.cycles.emission_sampling = 'NONE'; L_(mth('MULTIPLY', mth('MULTIPLY', rim_, ramp01(noise(.9, 5, .65), .42, .62)), 1.1), bp2.inputs['Emission Strength'])
wvv = A_('ShaderNodeTexWave'); wvv.bands_direction = 'Z'; wvv.inputs['Scale'].default_value = .5; L_(tc, wvv.inputs['Vector']); bb = A_('ShaderNodeBump'); bb.inputs['Strength'].default_value = .10; bb.inputs['Distance'].default_value = .1; L_(wvv.outputs[1], bb.inputs['Height']); L_(bb.outputs[0], bp2.inputs['Normal'])
Z0 = -S.HC - .9; put_('tube', mesh('tube', *lathe([(S.RC, -120, 1, 0), (S.RC, -60, 1, 0), (S.RC, -20, 1, 0), (S.RC, Z0 + 3.2, 1, 0), (S.RC - .35, Z0 + 3.4, -.3, 1), (S.RC - .8, Z0, -1, 0)], 0, 128), mats=[mp]), SET)
M_F = simple('filter', (.80, .50, .24), .7); M_G = simple('gold', (.86, .66, .30), .3); put_('filt', mesh('filt', *lathe([(S.RC + .1, -S.LC, 1, 0), (S.RC + .1, -120, 1, 0), (S.RC - .1, -119.8, 0, 1)], 0, 128), mats=[M_F]), SET); put_('band', mesh('band', *lathe([(S.RC + .16, -123, 1, 0), (S.RC + .16, -121.8, 1, 0)], 0, 128), mats=[M_G]), SET)
pen = put_('pen', ME_PEN, PEN, (S.PXP, 0, -S.LC)); pen.scale = (S.PS,) * 3; PR_ = .7 * S.PS; pen.location.x = S.PXP + PR_ - PR_
# ---- floating ash, like stars
rs = np.random.default_rng(5); me_a = bpy.data.meshes.new('ash'); VV = []; FF = []
for k in range(1100):
    d = rs.normal(size=3); d /= np.linalg.norm(d); d[2] = abs(d[2]) * .9 + .05; c = d * rs.uniform(9, 120) ** 1.; s_ = .0011 * np.linalg.norm(c) * rs.uniform(.5, 1.5); b0 = len(VV); VV += [tuple(c + np.array(o_) * s_) for o_ in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]; FF += [tuple(b0 + x for x in f_) for f_ in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
me_a.from_pydata(VV, [], FF); ma, na, ba = nodes('ashm'); ba.inputs['Base Color'].default_value = (.4, .4, .4, 1); ba.inputs['Emission Color'].default_value = (1., .80, .62, 1); AS = ba.inputs['Emission Strength']; ma.cycles.emission_sampling = 'NONE'; me_a.materials.append(ma); ash = put_('ash', me_a, SET)
bpy.ops.mesh.primitive_plane_add(size=9000, location=(0, 0, -S.LC - .05)); FL = bpy.context.object; mf = simple('floor', (.1, .1, .1), .22, 0, .6); mf.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.012, .012, .016, 1); FL.data.materials.append(mf); [c.objects.unlink(FL) for c in list(FL.users_collection)]; FLO = bpy.data.collections.new('flo'); sc.collection.children.link(FLO); FLO.objects.link(FL)
def ln(o, col): o.light_linking.receiver_collection = col; o.visible_glossy = False; o.visible_camera = False; return o
sun = ln(area('sun', (90, 70, 60), (0, 0, -4), 30, 30, 1, (.55, .70, 1.)), SET); key_ = ln(area('key', (-260, -330, 160), (0, 0, -70), 160, 260, 1, (1., .95, .88)), SET); rim = ln(area('rim', (240, 260, 60), (0, 0, -70), 60, 320, 1, (.50, .66, 1.)), SET)
pk = ln(area('pk', (-180, -520, 260), (S.PXP, 0, -30), 120, 420, 1, (1., .97, .93)), PEN); pr = ln(area('pr', (320, 260, 60), (S.PXP, 0, -30), 60, 420, 1, (.75, .84, 1.)), PEN); pool = ln(area('pool', (S.PXP, 0, 420), (S.PXP, 0, -168), 40, 40, 1, (1., .33, .05), spread=38), FLO)
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(CAM); sc.camera = CAM; cd = CAM.data; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .02; cd.clip_end = 20000; CAM.rotation_mode = 'QUATERNION'; _l = [None]
def pose(t, shot=1):
    pen.location.x = S.PXP if t > 12.4 else 90000
    h, w = S.heat(t), S.lit(t); HEAT.outputs[0].default_value = h * (.72 + .18 * S.ss((t - 4) / 3)); HE2.outputs[0].default_value = h; r_ = S.ss((t - 7.2) / 2.2); AS.default_value = 1.6 * (1 - .8 * r_) * (1 - S.ss((t - 8.2) / 1.2)); ash.rotation_euler = (0, 0, .012 * t)
    sun.data.energy = 26000 * (1 - .4 * r_); key_.data.energy = 1.5e6 * r_ * (1 - .72 * w) + 1; rim.data.energy = 1.3e6 * r_ * (1 - .55 * w) + 1; pk.data.energy = 5.6e6 * w + 1; pr.data.energy = 2.6e6 * w + 1; pool.data.energy = 5.0e6 * w + 1
    c = S.camera(t); d = Vector(c['aim']) - Vector(c['pos']); CAM.location = c['pos']; q_ = d.to_track_quat('-Z', 'Y'); q_ = -q_ if _l[0] is not None and _l[0].dot(q_) < 0 else q_; _l[0] = q_; CAM.rotation_quaternion = q_; cd.lens = 18 / math.tan(math.radians(c['vfov']) / 2)
if __name__ == '__main__':
    out, pct, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True); setup(pct, spp, 4)
    fr = [round(float(x) * FPS) for x in sys.argv[5:]] if sys.argv[4] == 'at' else list(range(round(float(sys.argv[4]) * FPS), round(float(sys.argv[5]) * FPS), int(sys.argv[6])))
    for f in fr:
        fn = f'{out}/{f:05d}.png'
        if os.path.exists(fn) and os.path.getsize(fn) > 1000 and 'FORCE' not in os.environ: continue
        t0 = time.time(); _l[0] = None; CAM.animation_data_clear(); ash.animation_data_clear()
        for g in (-.5, .5, 0): pose((f + g) / FPS); CAM.keyframe_insert('location', frame=f + g); CAM.keyframe_insert('rotation_quaternion', frame=f + g); ash.keyframe_insert('rotation_euler', frame=f + g)
        sc.frame_set(f); sc.render.filepath = fn; bpy.ops.render.render(write_still=True); print(f'RES {f} {f / FPS:.2f}s: {time.time() - t0:.1f}s', flush=True)
