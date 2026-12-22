"""Blender scene for the 99% reel. usage: bscene.py OUT PCT SPP t0 t1 step | ... at T [T ...]"""
import sys, os
HERE0 = os.path.dirname(os.path.abspath(__file__)); DOMD = next(p for p in (HERE0 + '/../dom', HERE0 + '/../dominoes') if os.path.isdir(p)); sys.path.insert(0, DOMD)
_s = open(DOMD + '/scene.py').read(); exec(_s[:_s.index('ME_PACK = mesh(')]); exec(_s[_s.index('def pen_profile'):_s.index('DOM = []')]); exec(_s[_s.index('def area('):_s.index('FLO = ')]); exec(_s[_s.index('def setup('):_s.index('def key(')])
import bsim as S
PEN = bpy.data.collections.new('pen'); sc.collection.children.link(PEN); SET = bpy.data.collections.new('set'); sc.collection.children.link(SET)
pen = bpy.data.objects.new('pen', ME_PEN); PEN.objects.link(pen)
# ---- glowing tube: object colour carries (fill, wave, brightness)
m, nt, b = nodes('tube'); A_ = nt.nodes.new; L_ = nt.links.new
def mth(op, *a, clamp=False):
    q = A_('ShaderNodeMath'); q.operation = op; q.use_clamp = clamp
    for k, v_ in enumerate(a):
        if hasattr(v_, 'links'): L_(v_, q.inputs[k])
        else: q.inputs[k].default_value = v_
    return q.outputs[0]
oi = A_('ShaderNodeObjectInfo'); sp = A_('ShaderNodeSeparateColor'); L_(oi.outputs['Color'], sp.inputs[0]); tc = A_('ShaderNodeTexCoord'); xyz = A_('ShaderNodeSeparateXYZ'); L_(tc.outputs['Object'], xyz.inputs[0]); z = mth('DIVIDE', xyz.outputs[2], S.PH)
lvl = mth('SUBTRACT', mth('MULTIPLY', sp.outputs[0], 1.03), z); on = mth('MULTIPLY', lvl, 60., clamp=True); edge = mth('MULTIPLY', mth('SUBTRACT', 1., mth('MULTIPLY', mth('ABSOLUTE', mth('SUBTRACT', lvl, .012)), 45.), clamp=True), mth('LESS_THAN', sp.outputs[0], .995))
lw = A_('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; core = mth('ADD', .30, mth('MULTIPLY', mth('POWER', mth('SUBTRACT', 1., lw.outputs['Facing']), 1.6), .95))
def ramp(els):
    r = A_('ShaderNodeValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = els[0][0], (*els[0][1], 1); r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = els[-1][0], (*els[-1][1], 1)
    for p, c in els[1:-1]: r.color_ramp.elements.new(p).color = (*c, 1)
    L_(z, r.inputs[0]); return r.outputs[0]
cool = ramp([(0, (.02, .16, 1.)), (1, (.10, .62, 1.))]); hot = ramp([(0, (1., .15, .008)), (.45, (1., .24, .03)), (.72, (1., .55, .25)), (1, (1., .80, .60))])
mx = A_('ShaderNodeMix'); mx.data_type = 'RGBA'; L_(sp.outputs[1], mx.inputs['Factor']); L_(cool, mx.inputs['A']); L_(hot, mx.inputs['B']); L_(mx.outputs['Result'], b.inputs['Emission Color'])
L_(mth('MULTIPLY', mth('ADD', mth('MULTIPLY', on, core), mth('MULTIPLY', edge, 2.2)), mth('MULTIPLY', sp.outputs[2], 1.25)), b.inputs['Emission Strength']); b.inputs['Base Color'].default_value = (.018, .022, .035, 1); b.inputs['Roughness'].default_value = .16; b.inputs['Coat Weight'].default_value = .5; MT = m
ME_T = ME_PEN.copy(); ME_T.materials.clear(); ME_T.materials.append(MT); TU = []
for i in range(S.NR - 1): o = bpy.data.objects.new(f't{i}', ME_T); SET.objects.link(o); o.location = (S.XS[i] + S.R, 0, S.SEAT); TU.append(o)
# ---- rack
def box(name, w, d, h, r, rz, loc, mat): o = bpy.data.objects.new(name, mesh(name, *rbox(w, d, h, r, rz, 0, 0, 9, 6), mats=[mat])); SET.objects.link(o); o.location = loc; return o
M_BK = simple('rack', (.12, .125, .15), .30, .4); M_ST = simple('steel', (.70, .71, .75), .24); M_ST.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.; M_IN = simple('in', (.015, .015, .018), .6)
box('base', 25.2, 3.6, 1.5, 1.2, .22, (0, 0, -1.55), M_BK); box('trim', 25.36, 3.76, .16, 1.28, .04, (0, 0, -.62), M_ST); box('foot', 24.2, 3.0, .5, 1.0, .05, (0, 0, -2.0), M_IN)
def ring(r0, r1, h, mat, x, z0): p = [(r1, 0, 1, 0), (r1, h - .04, 1, 0), (r1 - .04, h, .6, .8), (r0 + .03, h, -.4, .9), (r0, h - .03, -1, 0), (r0, -.3, -1, 0)]; V, Fc, Nn = lathe(p, 0, 56); o = bpy.data.objects.new('ring', mesh('ring', V, Fc[:-2], Nn, mats=[mat])); SET.objects.link(o); o.location = (x, 0, z0); return o
for x in S.XS: ring(.74, .90, .20, M_ST, x, -.05)
o = bpy.data.objects.new('hole', mesh('hole', *lathe([(.73, 0, 1, 0), (.73, .015, 1, 0)], 0, 48), mats=[M_IN])); SET.objects.link(o); o.location = (S.PXX, 0, -.045)
ms, nt2, b2 = nodes('slot'); b2.inputs['Base Color'].default_value = (.01, .01, .01, 1); b2.inputs['Emission Color'].default_value = (1., .035, .012, 1); SL = b2.inputs['Emission Strength']; SR = ring(.915, 1.02, .13, ms, S.PXX, -.05)
bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, -2.05)); FL = bpy.context.object; mf = simple('floor', (.10, .10, .12), .17, 0, .6); mf.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.012, .012, .016, 1); FL.data.materials.append(mf); [c.objects.unlink(FL) for c in list(FL.users_collection)]; FLO = bpy.data.collections.new('flo'); sc.collection.children.link(FLO); FLO.objects.link(FL)
def ln(o, col): o.light_linking.receiver_collection = col; return o
top = ln(area('top', (0, 10, 34), (0, 0, 4), 34, 8, 5200, (.62, .74, 1.)), SET); key_ = ln(area('key', (-24, -30, 26), (0, 0, 4), 14, 20, 3600, (.85, .92, 1.)), SET)
pk = ln(area('pk', (S.PXX - 16, -30, 26), (S.PXX, 0, 7), 7, 22, 4200, (1., .97, .93)), PEN); pr = ln(area('pr', (S.PXX + 14, 12, 12), (S.PXX, 0, 7), 4, 20, 5200, (.75, .84, 1.)), PEN); haze = ln(area('haze', (0, 70, 40), (0, 16, 0), 120, 40, 7000, (.16, .26, 1.), floor=True), FLO)
pool = ln(area('pool', (S.PXX, -1, 30), (S.PXX, -1, 0), 2, 2, 1, (1., .33, .05), floor=True, spread=30), FLO); pool.visible_glossy = False
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(CAM); sc.camera = CAM; cd = CAM.data; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_end = 2000; cd.dof.use_dof = True
def pose(t, shot):
    for i, o in enumerate(TU): f, w, br = S.tube(i, t); o.color = (f, w, br, 1)
    SL.default_value = 5. * S.slot(t); z = S.pen(t); pen.location = (S.PXX + S.R, 0, z if z is not None else 300); w = S.warm(t); pool.data.energy = 15000 * w + 1; pk.data.energy = 14000 - 1500 * w; haze.data.energy = 7000 * (1 - .5 * w)
    c = S.camera(t, shot); d = Vector(c['aim']) - Vector(c['pos']); CAM.location = c['pos']; CAM.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cd.lens = 18 / math.tan(math.radians(c['vfov']) / 2); cd.dof.focus_distance = (Vector(c['focus']) - Vector(c['pos'])).dot(d.normalized()); cd.dof.aperture_fstop = c['fstop']
if __name__ == '__main__':
    out, pct, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True); setup(pct, spp, 4)
    fr = [round(float(x) * FPS) for x in sys.argv[5:]] if sys.argv[4] == 'at' else list(range(round(float(sys.argv[4]) * FPS), round(float(sys.argv[5]) * FPS), int(sys.argv[6])))
    for f in fr:
        fn = f'{out}/{f:05d}.png'
        if os.path.exists(fn) and os.path.getsize(fn) > 1000 and 'FORCE' not in os.environ: continue
        t0 = time.time(); shot = 1 if f / FPS < S.T1 - 1e-6 else 2
        for o in (pen, CAM): o.animation_data_clear()
        for g in (-.5, .5, 0):
            pose((f + g) / FPS, shot)
            for o in (pen, CAM): o.keyframe_insert('location', frame=f + g); o.keyframe_insert('rotation_euler', frame=f + g)
        sc.frame_set(f); sc.render.filepath = fn; bpy.ops.render.render(write_still=True); print(f'RES {f} {f / FPS:.2f}s: {time.time() - t0:.1f}s', flush=True)
