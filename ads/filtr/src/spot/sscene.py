"""Blender scene for the spot-it reel. usage: sscene.py OUT PCT SPP t0 t1 step | ... at T [T ...]"""
import sys, os
HERE0 = os.path.dirname(os.path.abspath(__file__)); DOMD = next(p for p in (HERE0 + '/../dom', HERE0 + '/../dominoes') if os.path.isdir(p)); sys.path.insert(0, DOMD)
_s = open(DOMD + '/scene.py').read(); exec(_s[:_s.index('ME_PACK = mesh(')]); exec(_s[_s.index('def pen_profile'):_s.index('DOM = []')]); exec(_s[_s.index('def area('):_s.index('FLO = ')]); exec(_s[_s.index('def setup('):_s.index('def key(')])
import ssim as S
# ---- cigarette: paper, cork band, tobacco end, filter end (no brand)
def noisy(name, c0, c1, scale, rough, stretch=1.):
    m, nt, b = nodes(name); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, stretch); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 3; r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .42; r.color_ramp.elements[1].position = .60; r.color_ramp.elements[0].color = (*lin(c0), 1); r.color_ramp.elements[1].color = (*lin(c1), 1)
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs['Vector']); nt.links.new(nz.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; return m
MP = simple('paper', (.93, .925, .91), .62); MK = noisy('cork', (.86, .53, .24), (.95, .66, .36), 15., .45); MT = noisy('tob', (.25, .13, .05), (.62, .38, .17), 14., .9); ME_ = simple('fil', (.90, .86, .76), .9); ML = simple('line', (.80, .60, .30), .4)
def cig():
    r, h = S.CR, S.CL / 2; z = [-h, -h + .03, -h + 2.6, -h + 2.6, -h + 2.72, -h + 2.72, h - .02, h]; R_ = [r - .02, r, r, r, r, r - .004, r - .004, r - .02]; n = 40; V, Nn, Fc, mi = [], [], [], []
    for rr, q in zip(R_, z):
        for i in range(n): w = 2 * math.pi * i / n; V.append((rr * math.cos(w), rr * math.sin(w), q)); Nn.append((math.cos(w), math.sin(w), 0))
    for k, mt in ((0, 1), (1, 1), (3, 4), (5, 0), (6, 0)):
        for i in range(n): j = (i + 1) % n; Fc.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)); mi.append(mt)
    for s, rr, dz, mt in ((-1, r - .02, 0, 3), (1, r - .02, -.03, 2)):
        b = len(V)
        for i in range(n): w = 2 * math.pi * i / n; V.append((rr * math.cos(w), rr * math.sin(w), s * h + dz)); Nn.append((0, 0, s))
        Fc.append(tuple(range(b, b + n))[::s]); mi.append(mt)
    m = mesh('cig', V, Fc, Nn, mats=[MP, MK, MT, ME_, ML]); m.polygons.foreach_set('material_index', mi); m.update(); return m
CIG = bpy.data.collections.new('cigs'); sc.collection.children.link(CIG); MC = cig(); n = S.P.shape[1] - 1; CO = []
for i in range(n): o = bpy.data.objects.new(f'c{i}', MC); CIG.objects.link(o); o.rotation_mode = 'QUATERNION'; CO.append(o)
PV = bpy.data.objects.new('pv', None); sc.collection.objects.link(PV); PV.rotation_mode = 'QUATERNION'; pen = bpy.data.objects.new('pen', ME_PEN); OBJ.objects.link(pen); pen.parent = PV; pen.scale = (S.PS,) * 3; pen.location = (D.PEN['r'] * S.PS, 0, -D.PEN['h'] * S.PS / 2)
bpy.ops.mesh.primitive_plane_add(size=300); fl = bpy.context.object; fl.data.materials.append(simple('floor', (.10, .10, .12), .5)); [c.objects.unlink(fl) for c in list(fl.users_collection)]; CIG.objects.link(fl)
ALL = bpy.data.collections.new('all'); sc.collection.children.link(ALL); [ALL.children.link(c) for c in (CIG, OBJ)]
def ln(o, col): o.light_linking.receiver_collection = col; return o
key_ = ln(area('key', (-26, 16, 34), (0, 0, 2), 14, 26, 1, (1., .96, .90)), ALL); fill = ln(area('fill', (30, -22, 26), (0, 0, 2), 14, 26, 1, (.50, .64, 1.)), ALL); tor = ln(area('torch', (0, 0, 44), (0, 0, 2), 2.2, 2.2, 1, (1., .93, .80), spread=26), ALL)
hero = area('hero', (-20, -14, 62), (0, 3.6, 26), 10, 22, 1, (1., .97, .93)); rim = area('rim', (18, 22, 30), (0, 3.6, 26), 6, 26, 1, (.62, .74, 1.)); glow = ln(area('glow', (0, 3.6, 26), (0, 3.6, 0), 4, 9, 1, (1., .30, .04)), CIG); glow.visible_glossy = False
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(CAM); sc.camera = CAM; cd = CAM.data; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_end = 2000; cd.dof.use_dof = True; CAM.rotation_mode = 'QUATERNION'; _l = {}
def pose(t, shot):
    w = S.world(t)
    for o, v in zip(CO + [PV], w): o.location = v[:3]; o.rotation_quaternion = v[3:]
    L = S.lift(t); pk = .10 * S.ss((t - 9.45) / .4) * (t < S.HIT); key_.data.energy = 13500 * (1 - .93 * L) * (1 - 3 * pk); fill.data.energy = 7000 * (1 - .90 * L) * (1 - 3 * pk); hero.data.energy = 24000 * L + 1; rim.data.energy = 9000 * L + 1; glow.data.energy = 1500 * L + .1
    a = S.torch(t); tor.location = (a[0], a[1], 44); tor.rotation_euler = (0, 0, 0); tor.data.energy = (700 if t < S.T1 - 1e-6 else 0.1)
    c = S.camera(t, shot); d = Vector(c['aim']) - Vector(c['pos']); CAM.location = c['pos']; q = d.to_track_quat('-Z', 'Y')
    if 'c' in _l and _l['c'].dot(q) < 0: q.negate()
    _l['c'] = q; CAM.rotation_quaternion = q; cd.lens = 18 / math.tan(math.radians(c['vfov']) / 2); cd.dof.focus_distance = (Vector(c['focus']) - Vector(c['pos'])).dot(d.normalized()); cd.dof.aperture_fstop = c['fstop']
if __name__ == '__main__':
    out, pct, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True); setup(pct, spp, 4)
    fr = [round(float(x) * FPS) for x in sys.argv[5:]] if sys.argv[4] == 'at' else list(range(round(float(sys.argv[4]) * FPS), round(float(sys.argv[5]) * FPS), int(sys.argv[6])))
    for f in fr:
        fn = f'{out}/{f:05d}.png'
        if os.path.exists(fn) and os.path.getsize(fn) > 1000 and 'FORCE' not in os.environ: continue
        t0 = time.time(); shot = 1 if f / FPS < S.T1 - 1e-6 else 2; MV = [CAM] + (CO + [PV] if f / FPS > S.HIT - .05 else [])
        for o in CO + [PV, CAM]: o.animation_data_clear()
        for g in (-.5, .5, 0):
            pose((f + g) / FPS, shot)
            for o in MV: o.keyframe_insert('location', frame=f + g); o.keyframe_insert('rotation_quaternion', frame=f + g)
        sc.frame_set(f); sc.render.filepath = fn; bpy.ops.render.render(write_still=True); print(f'RES {f} {f / FPS:.2f}s: {time.time() - t0:.1f}s', flush=True)
