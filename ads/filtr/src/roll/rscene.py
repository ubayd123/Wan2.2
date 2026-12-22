"""Blender scene for the roll-into-the-bin reel. usage: rscene.py OUT PCT SPP t0 t1 step | ... at T [T ...]"""
import sys, os
HERE0 = os.path.dirname(os.path.abspath(__file__)); DOMD = next(p for p in (HERE0 + '/../dom', HERE0 + '/../dominoes') if os.path.isdir(p)); sys.path.insert(0, DOMD)
_s = open(DOMD + '/scene.py').read(); exec(_s[:_s.index('def pen_profile')]); exec(_s[_s.index('def pen_profile'):_s.index('DOM = []')]); exec(_s[_s.index('def area('):_s.index('FLO = ')]); exec(_s[_s.index('def setup('):_s.index('def key(')])
import rsim as S
SET = bpy.data.collections.new('set'); sc.collection.children.link(SET); PEN = bpy.data.collections.new('penc'); sc.collection.children.link(PEN); JUNK = bpy.data.collections.new('junk'); sc.collection.children.link(JUNK)
def put_(name, me, col, loc=(0, 0, 0)): o = bpy.data.objects.new(name, me); col.objects.link(o); o.location = loc; return o
def holder(name): o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; return o
PV = holder('pv'); pen = put_('pen', ME_PEN, PEN, (S.PR, 0, -S.PH / 2)); pen.parent = PV
# ---- the tube vape
r, L = S.VR, S.VL; pr = [(r - .12, -L / 2, .3, -1), (r - .03, -L / 2 + .03, .7, -.7), (r, -L / 2 + .12, 1, 0), (r, L / 2 - 2.0, 1, 0)]
def uvt(V, Nn): a = np.arctan2(V[:, 1], V[:, 0]) / (2 * np.pi); a = np.where((a < 0), a + 1, a); return np.c_[(V[:, 2] + L / 2) / (L - 2.0), a]
mt, nt, b = nodes('tubev'); N_ = nt.nodes; L_ = nt.links; tc = N_.new('ShaderNodeTexCoord'); sp = N_.new('ShaderNodeSeparateXYZ'); L_.new(tc.outputs['Object'], sp.inputs[0]); mr = N_.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -L / 2; mr.inputs['From Max'].default_value = L / 2 - 2; L_.new(sp.outputs[2], mr.inputs['Value'])
rp = N_.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (*lin((.98, .16, .55)), 1); rp.color_ramp.elements[1].color = (*lin((.10, .62, .98)), 1); rp.color_ramp.elements.new(.5).color = (*lin((.50, .22, .98)), 1); L_.new(mr.outputs[0], rp.inputs[0])
at2 = N_.new('ShaderNodeMath'); at2.operation = 'ARCTAN2'; L_.new(sp.outputs[1], at2.inputs[0]); L_.new(sp.outputs[0], at2.inputs[1]); dv = N_.new('ShaderNodeMath'); dv.operation = 'MULTIPLY_ADD'; dv.inputs[1].default_value = -1 / (2 * math.pi); dv.inputs[2].default_value = .5; L_.new(at2.outputs[0], dv.inputs[0]); cx = N_.new('ShaderNodeCombineXYZ'); L_.new(mr.outputs[0], cx.inputs[0]); L_.new(dv.outputs[0], cx.inputs[1])
ti = N_.new('ShaderNodeTexImage'); i_ = bpy.data.images.load(HERE0 + '/tube_ink.png'); i_.colorspace_settings.name = 'Non-Color'; ti.image = i_; ti.interpolation = 'Cubic'; ti.extension = 'EXTEND'; L_.new(cx.outputs[0], ti.inputs[0]); mx = N_.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['B'].default_value = (.93, .93, .93, 1); L_.new(ti.outputs[0], mx.inputs['Factor']); L_.new(rp.outputs[0], mx.inputs['A']); L_.new(mx.outputs['Result'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .28; b.inputs['Coat Weight'].default_value = .7; b.inputs['Coat Roughness'].default_value = .05
VV = holder('vv'); q = put_('vbody', mesh('vbody', *lathe(pr, 0, 80), mats=[mt]), OBJ); q.parent = VV
zz = L / 2 - 2.0; q = put_('vring', mesh('vring', *lathe([(r - .02, zz, 1, 0), (r + .025, zz + .02, 1, 0), (r + .025, zz + .16, 1, 0), (r - .05, zz + .2, .5, .8)], 0, 80), mats=[M_RING]), OBJ); q.parent = VV
q = put_('vmouth', mesh('vmouth', *lathe([(r - .06, zz + .18, 1, 0), (r - .08, zz + .6, 1, .1), (r - .30, zz + 1.1, .8, .5), (r - .45, zz + 1.4, .97, .2), (r - .47, zz + 1.9, .9, .3), (r - .56, zz + 2., .2, 1)], 0, 80), mats=[M_BLACK]), OBJ); q.parent = VV
JO = []; vi = 0
for k in np.load(HERE0 + '/kinds.npy'):
    e = holder('j')
    if k == 'P': c = put_('p', ME_PACK, JUNK, (p['t'] / 2, 0, -p['h'] / 2)); c.parent = e
    else:
        for me in (ME_V[vi % 6], ME_MOUTH, ME_RING): c = put_('v', me, JUNK, (v['t'] / 2, 0, -4.5)); c.parent = e
        vi += 1
    JO.append(e)
# ---- table + bin
def box(name, w, d, hh, rr, rz, loc, mat): o = put_(name, mesh(name, *rbox(w, d, hh, rr, rz, 0, 0, 7, 6), mats=[mat]), SET, loc); return o
M_T = simple('table', (.17, .175, .20), .24, .35); M_W = simple('bin', (.34, .35, .38), .42, .2); M_S = simple('steel', (.74, .75, .78), .22); M_S.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.
box('table', 60, 70, 1.6, .5, .10, (-30, 8, -1.6), M_T)
R_, Z_, H_ = S.BR, S.BZ, S.BH; pf = [(R_ - 1.05, Z_ - H_, 1, 0), (R_, Z_ - .5, 1, -.05), (R_ + .02, Z_ - .02, .8, .5), (R_ - .10, Z_, -.3, 1), (R_ - .14, Z_ - .5, -1, 0), (R_ - 1.2, Z_ - H_ + .25, -1, .2), (.05, Z_ - H_ + .25, 0, 1)]; V, Fc, Nn = lathe(pf, 0, 120); put_('bin', mesh('bin', V, Fc[:-2], Nn, mats=[M_W]), SET, (S.BX, 0, 0))
tr = [(R_ + .02 + .17 * math.cos(a), Z_ + .02 + .17 * math.sin(a), math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)]; V, Fc, Nn = lathe(tr, 0, 120); put_('rim', mesh('rim', V, Fc[:-2], Nn, mats=[M_S]), SET, (S.BX, 0, 0))
bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, Z_ - H_ - .02)); FL = bpy.context.object; mf = simple('floor', (.1, .1, .1), .25, 0, .6); mf.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.018, .018, .024, 1); FL.data.materials.append(mf); [c.objects.unlink(FL) for c in list(FL.users_collection)]; SET.objects.link(FL)
ALL = bpy.data.collections.new('all'); sc.collection.children.link(ALL); [ALL.children.link(c) for c in (SET, OBJ, PEN, JUNK)]
def ln(o, col): o.light_linking.receiver_collection = col; return o
key_ = ln(area('key', (2, -40, 34), (2, 0, -3), 20, 16, 1, (1., .96, .90)), ALL); rim = ln(area('rim', (-20, 34, 26), (0, 0, -2), 34, 8, 1, (.48, .64, 1.)), ALL); inb = ln(area('inbin', (S.BX + 5, -4, 24), (S.BX, 0, -8), 5, 5, 1, (.72, .84, 1.), spread=40), ALL)
hero = ln(area('hero', (20, -14, 30), (-1, 0, .7), 6, 18, 1, (1., .97, .93)), PEN); pool = ln(area('pool', (-1, 0, 26), (-1, 0, 0), 2, 9, 1, (1., .33, .05), spread=36), SET); pool.visible_glossy = False
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(CAM); sc.camera = CAM; cd = CAM.data; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_end = 2000; cd.dof.use_dof = True; CAM.rotation_mode = 'QUATERNION'; _l = {}
def sq(o, q):
    q = q if hasattr(q, 'negate') else __import__('mathutils').Quaternion(q)
    if o.name in _l and _l[o.name].dot(q) < 0: q.negate()
    _l[o.name] = q; o.rotation_quaternion = q
def pose(t, shot):
    for o, v_ in zip(JO, S.junk(t)): o.location = v_[:3]; sq(o, v_[3:])
    for o, (p_, q_) in ((VV, S.vape(t)), (PV, S.pen(t))): o.location = p_; sq(o, q_)
    if t < S.HIT - .9: PV.location = (-200, 0, 0)
    w = S.warm(t); key_.data.energy = 25000 * (1 - .74 * w); rim.data.energy = 9000 * (1 - .5 * w); inb.data.energy = 2600; hero.data.energy = 17000 * w + 1; pool.data.energy = 5200 * w + .1
    c = S.camera(t, shot); d = Vector(c['aim']) - Vector(c['pos']); CAM.location = c['pos']; sq(CAM, d.to_track_quat('-Z', 'Y')); cd.lens = 18 / math.tan(math.radians(c['vfov']) / 2); cd.dof.focus_distance = (Vector(c['focus']) - Vector(c['pos'])).dot(d.normalized()); cd.dof.aperture_fstop = c['fstop']
if __name__ == '__main__':
    out, pct, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True); setup(pct, spp, 4); MV = JO + [VV, PV, CAM]
    fr = [round(float(x) * FPS) for x in sys.argv[5:]] if sys.argv[4] == 'at' else list(range(round(float(sys.argv[4]) * FPS), round(float(sys.argv[5]) * FPS), int(sys.argv[6])))
    for f in fr:
        fn = f'{out}/{f:05d}.png'
        if os.path.exists(fn) and os.path.getsize(fn) > 1000 and 'FORCE' not in os.environ: continue
        t0 = time.time(); shot = 1 if f / FPS < S.T1 - 1e-6 else 2; _l.clear()
        for o in MV: o.animation_data_clear()
        for g in (-.5, .5, 0):
            pose((f + g) / FPS, shot)
            for o in MV: o.keyframe_insert('location', frame=f + g); o.keyframe_insert('rotation_quaternion', frame=f + g)
        sc.frame_set(f); sc.render.filepath = fn; bpy.ops.render.render(write_still=True); print(f'RES {f} {f / FPS:.2f}s: {time.time() - t0:.1f}s', flush=True)
