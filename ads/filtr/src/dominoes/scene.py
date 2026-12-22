"""Blender/Cycles scene for the domino reel. usage: scene.py OUT PCT SPP t0 t1 step   (times in seconds; step in frames)  |  scene.py OUT PCT SPP at T [T ...]"""
import bpy, sys, os, math, time, numpy as np
from mathutils import Vector, Matrix
import domsim as D
HERE = D.HERE; FPS = 30
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'

# ---------------------------------------------------------------- meshes
def mesh(name, V, Fc, Nn, uv=None, mats=()):
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in Fc]); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); m.update()
    m.normals_split_custom_set_from_vertices([tuple(n) for n in Nn])
    if uv is not None:
        l = m.uv_layers.new(name='UV'); vi = np.empty(len(m.loops), int); m.loops.foreach_get('vertex_index', vi); pn = np.empty(len(m.polygons) * 3); m.polygons.foreach_get('normal', pn); pn = pn.reshape(-1, 3)
        lp = np.concatenate([np.full(p.loop_total, i) for i, p in enumerate(m.polygons)]); l.data.foreach_set('uv', uv(np.array(V)[vi], pn[lp]).astype(np.float32).ravel())
    for q in mats: m.materials.append(q)
    return m
def rbox(t, b, h, r, rz, x0, z0, n=9, nz=6):
    """rounded box lofted in rings with exact normals; centre of the footprint at x0, base at z0."""
    p = D.profile(t, b, r, n); M = len(p); V, Nn, Fc = [], [], []
    rings = [(rz * (1 - math.sin(a)), rz * (1 - math.cos(a)), -math.sin(a)) for a in np.radians(np.linspace(90, 0, nz))]
    # bottom (z small, inset) -> side -> top
    lv = [(z, ins, nzv) for z, ins, nzv in [(rz * (1 - math.sin(a)), rz * (1 - math.cos(a)), -math.sin(a)) for a in np.radians(np.linspace(90, 0, nz))]] + [(h - rz * (1 - math.sin(a)), rz * (1 - math.cos(a)), math.sin(a)) for a in np.radians(np.linspace(0, 90, nz))]
    for z, ins, s in lv:
        c = math.sqrt(max(0, 1 - s * s))
        for x, y, nx, ny in p: V.append((x - nx * ins + x0, y - ny * ins, z + z0)); Nn.append((nx * c, ny * c, s))
    for k in range(len(lv) - 1):
        for i in range(M): j = (i + 1) % M; Fc.append((k * M + i, k * M + j, (k + 1) * M + j, (k + 1) * M + i))
    Fc.append(tuple(range(M))[::-1]); Fc.append(tuple((len(lv) - 1) * M + i for i in range(M))); return V, Fc, Nn
def lathe(prof, x0, n=96):
    """prof: [(r, z, nr, nz)] bottom -> top."""
    V, Nn, Fc = [], [], []
    for r, z, a, b in prof:
        for i in range(n): w = 2 * math.pi * i / n; V.append((r * math.cos(w) + x0, r * math.sin(w), z)); Nn.append((a * math.cos(w), a * math.sin(w), b))
    for k in range(len(prof) - 1):
        for i in range(n): j = (i + 1) % n; Fc.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    Fc.append(tuple(range(n))[::-1]); Fc.append(tuple((len(prof) - 1) * n + i for i in range(n))); return V, Fc, Nn

# ---------------------------------------------------------------- materials
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; return m, nt, nt.nodes['Principled BSDF']
def img(fn, cs='sRGB'): i = bpy.data.images.load(f'{HERE}/{fn}', check_existing=True); i.colorspace_settings.name = cs; return i
def lin(c): return tuple(((x / 12.92) if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c)
def simple(name, col, rough, coat=0., spec=.5):
    m, nt, b = nodes(name); b.inputs['Base Color'].default_value = (*lin(col), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .06; b.inputs['Specular IOR Level'].default_value = spec; return m
def textured(name, fn, rough, coat=0.):
    m, nt, b = nodes(name); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(fn); t.interpolation = 'Cubic'; t.extension = 'EXTEND'; nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08; return m
def vape_mat(name, c0, c1):
    m, nt, b = nodes(name); N_ = nt.nodes; L = nt.links; tc = N_.new('ShaderNodeTexCoord'); sp = N_.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
    mr = N_.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value = D.VAPE['h']; L.new(sp.outputs['Z'], mr.inputs['Value']); rp = N_.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'EASE'
    rp.color_ramp.elements[0].position = .12; rp.color_ramp.elements[0].color = (*lin(c0), 1); rp.color_ramp.elements[1].position = .9; rp.color_ramp.elements[1].color = (*lin(c1), 1); L.new(mr.outputs['Result'], rp.inputs[0])
    t = N_.new('ShaderNodeTexImage'); t.image = img('vape_tex.png', 'Non-Color'); t.extension = 'EXTEND'; t.interpolation = 'Cubic'; mx = N_.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['B'].default_value = (.92, .92, .92, 1)
    L.new(t.outputs['Color'], mx.inputs['Factor']); L.new(rp.outputs['Color'], mx.inputs['A']); L.new(mx.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .30; b.inputs['Coat Weight'].default_value = .7; b.inputs['Coat Roughness'].default_value = .05; return m
def atlas(b_, h_, t_, P=130):
    """front/back -> left block, sides -> right block, top/bottom -> plain corner."""
    TW, TH = int(b_ * P) + int(t_ * P), None
    def f(V, Nn, TH):
        ax = np.abs(Nn); uv = np.zeros((len(V), 2)); fr = (ax[:, 0] >= ax[:, 1]) & (ax[:, 0] >= ax[:, 2]); si = (ax[:, 1] > ax[:, 0]) & (ax[:, 1] >= ax[:, 2]); to = ~(fr | si)
        uv[fr, 0] = (V[fr, 1] * np.sign(Nn[fr, 0]) + b_ / 2) * P / TW; uv[si, 0] = (b_ + t_ / 2 - V[si, 0] * np.sign(Nn[si, 1])) * P / TW
        uv[:, 1] = 1 - (h_ - V[:, 2]) * P / TH; uv[to] = (.30, 1 - 60 / TH); return uv
    return f
PALETTE = [((.98, .16, .55), (.48, .20, .98)), ((.10, .85, .95), (.12, .35, .98)), ((.35, .92, .35), (.05, .72, .75)), ((.98, .20, .30), (.95, .25, .80)), ((.55, .28, .98), (.15, .75, .98)), ((.10, .90, .65), (.40, .95, .30))]
M_PACK = textured('pack', 'pack_tex.png', .52); M_PEN = textured('pen', 'pen_tex.png', .26, .45); M_BLACK = simple('mouth', (.10, .10, .11), .28, .5); M_RING = simple('ring', (.62, .62, .66), .22)
M_RING.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.
M_V = [vape_mat(f'v{i}', a, b) for i, (a, b) in enumerate(PALETTE)]
OBJ = bpy.data.collections.new('objs'); sc.collection.children.link(OBJ)
v, p = D.VAPE, D.PACK
uvv = atlas(v['b'], v['h'], v['t']); uvp = atlas(p['b'], p['h'], p['t'])
ME_PACK = mesh('pack', *rbox(p['t'], p['b'], p['h'], p['r'], p['rz'], -p['t'] / 2, 0, 5, 4), uv=lambda V, Nn: uvp(V + [p['t'] / 2, 0, 0], Nn, int(p['h'] * 130) + int(p['t'] * 130)), mats=[M_PACK])
VB = rbox(v['t'], v['b'], v['h'], v['r'], v['rz'], -v['t'] / 2, 0); ME_V = [mesh(f'vape{i}', *VB, uv=lambda V, Nn: uvv(V + [v['t'] / 2, 0, 0], Nn, int(v['h'] * 130)), mats=[m]) for i, m in enumerate(M_V)]
ME_MOUTH = mesh('mouth', *rbox(v['mt'], v['mb'], v['mh'], v['mr'], .34, -v['t'] / 2, v['h']), mats=[M_BLACK]); ME_RING = mesh('ring', *rbox(v['mt'] + .22, v['mb'] + .22, .12, v['mr'] + .11, .03, -v['t'] / 2, v['h'] - .03), mats=[M_RING])
def pen_profile():
    r, h = D.PEN['r'], D.PEN['h']; z = lambda px: h * (1 - px / 1227); out = [(r - .12 + .12 * math.cos(a), .12 + .12 * math.sin(a), math.cos(a), math.sin(a)) for a in np.radians(np.linspace(-90, 0, 7))]
    for px in (391, 375):                                                       # the two fine grooves of the cap ring
        c = z(px); out += [(r, c - .045, 1, 0), (r - .008, c - .035, .8, .6), (r - .03, c - .012, .9, .4), (r - .03, c + .012, .9, -.4), (r - .008, c + .035, .8, -.6), (r, c + .045, 1, 0)]
    return out + [(r - .2 + .2 * math.cos(a), h - .2 + .2 * math.sin(a), math.cos(a), math.sin(a)) for a in np.radians(np.linspace(0, 90, 9))]
def uv_pen(V, Nn):
    x = V[:, 0] + D.PEN['r']; u = .5 + x / (2 * D.PEN['r']); u = np.where((V[:, 1] > 1e-6) | (Nn[:, 1] > 0), .03, np.clip(u, .03, .97)); return np.c_[u, V[:, 2] / D.PEN['h']]     # decals face the camera (-y)
ME_PEN = mesh('pen', *lathe(pen_profile(), -D.PEN['r']), uv=uv_pen, mats=[M_PEN])
DOM = []; vi = 0
for k in range(D.N + 1):
    kind = D.KINDS[k]; me = ME_PEN if kind == 'F' else ME_PACK if kind == 'P' else ME_V[vi % len(ME_V)]; o = bpy.data.objects.new(f'd{k}', me); OBJ.objects.link(o); o.location = (*D.PIV[k], 0); o.rotation_euler = (0, 0, D.PSI[k])
    if kind == 'V':
        vi += 1
        for q in (ME_MOUTH, ME_RING): c = bpy.data.objects.new(f'd{k}_m', q); OBJ.objects.link(c); c.parent = o
    DOM.append(o)
bpy.ops.mesh.primitive_plane_add(size=900); FLOOR = bpy.context.object; m, nt, b = nodes('floor'); FLOOR.data.materials.append(m)
b.inputs['Base Color'].default_value = (.014, .014, .016, 1); b.inputs['Roughness'].default_value = .15; b.inputs['Specular IOR Level'].default_value = .62

# ---------------------------------------------------------------- light
def area(name, loc, aim, sx, sy, e, col=(1, 1, 1), floor=False, spread=180):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = sx, sy; l.energy = e; l.color = col; l.spread = math.radians(spread); o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
    if not floor: o.light_linking.receiver_collection = OBJ
    return o
FLO = bpy.data.collections.new('flo'); sc.collection.children.link(FLO); FLO.objects.link(FLOOR); sc.collection.objects.unlink(FLOOR) if FLOOR.name in sc.collection.objects else None
LIGHTS = dict(
    top=area('top', (-6, 50, 60), (-6, 28, 0), 70, 24, 44000, (.88, .94, 1.)),                       # overhead strip behind: rims + highlights on every top edge
    key=area('key', (-50, -36, 48), (-6, 20, 4), 34, 44, 40000, (1., .97, .93)),                      # big soft key, camera left
    fill=area('fill', (58, -10, 22), (0, 24, 4), 20, 44, 17000, (.66, .76, 1.)),                      # cool edge from the right
    hero=area('hero', (12, -28, 26), (0, 0, 7), 6, 18, 700, (1., .95, .88), spread=50),               # a touch more on the inhaler
    haze=area('haze', (-8, 120, 70), (-7, 38, 0), 160, 60, 15000, (.22, .36, 1.), floor=True),        # soft blue sheen on the far floor
    pool=area('pool', (0, 1, 30), (0, 0, 0), 2, 2, 17000, (1., .33, .05), floor=True, spread=26))     # orange pool the inhaler stands in (floor only)
LIGHTS['pool'].light_linking.receiver_collection = FLO; LIGHTS['pool'].visible_glossy = False
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)

# ---------------------------------------------------------------- render setup
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(CAM); sc.camera = CAM; cd = CAM.data; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_end = 2000; cd.dof.use_dof = True
def setup(pct, spp, threads=4):
    r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = float(os.environ.get('ATH', .02)); c.adaptive_min_samples = min(spp, int(os.environ.get('AMIN', 6))); c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = os.environ.get('PRE', 'ACCURATE'); c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    _B = [int(x) for x in os.environ.get('BNC', '4,2,3').split(',')]; c.max_bounces, c.diffuse_bounces, c.glossy_bounces = _B; c.transmission_bounces = 0; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 0; c.blur_glossy = .5
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, pct; r.threads_mode = 'FIXED'; r.threads = threads; r.use_persistent_data = True; r.use_motion_blur = True; r.motion_blur_shutter = .5; r.fps = FPS
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '16'; r.image_settings.compression = 5; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
def key(f0, f1):
    """linear keys on every whole frame (motion blur reads the sub-frame motion between them)."""
    for f in range(f0 - 1, f1 + 2):
        t = f / FPS; th = D.angles(t)
        for k, o in enumerate(DOM): o.rotation_euler[1] = th[k]; o.keyframe_insert('rotation_euler', index=1, frame=f)
        shot = 1 if f0 / FPS < D.T1 - 1e-6 and f <= round(D.T1 * FPS) - 1 or f1 <= round(D.T1 * FPS) - 1 else 2        # keys never mix the two shots
        c = D.camera(t, shot); d = Vector(c['aim']) - Vector(c['pos']); CAM.location = c['pos']; CAM.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cd.lens = 18 / math.tan(math.radians(c['vfov']) / 2); cd.dof.focus_distance = (Vector(c['focus']) - Vector(c['pos'])).dot(d.normalized()); cd.dof.aperture_fstop = c['fstop']
        for q, p_ in ((CAM, 'location'), (CAM, 'rotation_euler'), (cd, 'lens'), (cd.dof, 'focus_distance'), (cd.dof, 'aperture_fstop')): q.keyframe_insert(p_, frame=f)
def views(fn):
    if 'VIEWS' not in os.environ: return
    vs = sc.view_settings; old = (vs.view_transform, vs.look, vs.exposure)
    for n, (vt, lk, ex) in dict(agx=('AgX', 'None', 0), agxp=('AgX', 'AgX - Punchy', 0), agxh=('AgX', 'AgX - High Contrast', .3), film=('Filmic', 'Filmic - High Contrast', .3)).items():
        try: vs.view_transform = vt; vs.look = lk; vs.exposure = ex; bpy.data.images['Render Result'].save_render(fn[:-4] + f'_{n}.png', scene=sc)
        except Exception as e: print('RES view fail', n, e)
    vs.view_transform, vs.look, vs.exposure = old
if __name__ == '__main__':
    out, pct, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True); thr = int(os.environ.get('THR', 4)); setup(pct, spp, thr)
    if sys.argv[4] == 'at': fr = [round(float(x) * FPS) for x in sys.argv[5:]]
    else: fr = list(range(round(float(sys.argv[4]) * FPS), round(float(sys.argv[5]) * FPS), int(sys.argv[6])))
    cut = round(D.T1 * FPS)
    for grp in ([f for f in fr if f < cut], [f for f in fr if f >= cut]):
        if not grp: continue
        for o in DOM + [CAM, cd]: o.animation_data_clear()
        if len(grp) > 30 or grp[-1] - grp[0] == len(grp) - 1: key(grp[0], grp[-1])
        for f in grp:
            fn = f'{out}/{f:05d}.png'
            if os.path.exists(fn) and os.path.getsize(fn) > 1000 and 'FORCE' not in os.environ: continue
            if not (len(grp) > 30 or grp[-1] - grp[0] == len(grp) - 1):
                for o in DOM + [CAM, cd]: o.animation_data_clear()
                key(f, f)
            t = time.time(); sc.frame_set(f); sc.render.filepath = fn; bpy.ops.render.render(write_still=True); views(fn); print(f'RES {f} {f / FPS:.2f}s: {time.time() - t:.1f}s', flush=True)
