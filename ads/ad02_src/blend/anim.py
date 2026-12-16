"""Ad 02 'Almost 2027': kitchen worktop, late-December evening. Renders frames/fNNNNN.png."""
import bpy, math, sys, json, os, time, random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import chars3d as C
H='/tmp/claude-0/s/980674709195/scratchpad/hdri/'
TL=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','timeline.json')))
LN={L['id']:L for L in TL['lines']}; EV=TL['ev']; FPS=TL['fps']; DUR=TL['dur']
ST=lambda i: LN[i]['start']; EN=lambda i: LN[i]['start']+LN[i]['dur']
clamp=lambda x,a=0,b=1: max(a,min(b,x)); seg=lambda t,a,b: clamp((t-a)/(b-a)); lerp=lambda a,b,u: a+(b-a)*u
ease=lambda u: u*u*(3-2*u)
def env(ch,t):
    for L in TL['lines']:
        if L['ch']==ch and L['start']<=t<L['start']+L['dur']:
            e=L['env']; f=(t-L['start'])*FPS; i=int(f); a=e[min(i,len(e)-1)]; b=e[min(i+1,len(e)-1)]; return a+(b-a)*(f-i)
    return 0.

bpy.ops.wm.read_factory_settings(use_empty=True); C._M.clear()
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
sc.cycles.samples=int(os.environ.get('SAMPLES','24')); sc.cycles.use_adaptive_sampling=True; sc.cycles.use_denoising=True
sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=2; sc.cycles.transmission_bounces=2
sc.render.use_persistent_data=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=int(os.environ.get('PCT','50'))
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=-.1
# ---- world: real interior HDRI, dimmed for evening
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree
envt=nt.nodes.new('ShaderNodeTexEnvironment'); envt.image=bpy.data.images.load(H+'interior.hdr')
mp=nt.nodes.new('ShaderNodeMapping'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value=(0,0,math.radians(120))
nt.links.new(tc.outputs['Generated'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],envt.inputs['Vector']); nt.links.new(envt.outputs['Color'],nt.nodes['Background'].inputs['Color'])
nt.nodes['Background'].inputs['Strength'].default_value=.12
def pbr_wood(name,scale):
    M=bpy.data.materials.new(name); M.use_nodes=True; n=M.node_tree.nodes; b=n['Principled BSDF']; L=M.node_tree.links.new
    tc2=n.new('ShaderNodeTexCoord'); m2=n.new('ShaderNodeMapping'); m2.inputs['Scale'].default_value=(scale,scale,scale); L(tc2.outputs['UV'],m2.inputs['Vector'])
    def tex(f,cs='sRGB'):
        t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(H+f,check_existing=True); t.image.colorspace_settings.name=cs; L(m2.outputs['Vector'],t.inputs['Vector']); return t
    hsv=n.new('ShaderNodeHueSaturation'); hsv.inputs['Value'].default_value=1.05; hsv.inputs['Hue'].default_value=.5; hsv.inputs['Saturation'].default_value=.85
    L(tex('wood_diff.jpg').outputs['Color'],hsv.inputs['Color']); L(hsv.outputs['Color'],b.inputs['Base Color'])
    rr=n.new('ShaderNodeMath'); rr.operation='MULTIPLY_ADD'; rr.inputs[1].default_value=.8; rr.inputs[2].default_value=.15
    L(tex('wood_rough.jpg','Non-Color').outputs['Color'],rr.inputs[0]); L(rr.outputs[0],b.inputs['Roughness'])
    nm=n.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.7; L(tex('wood_nor_gl.jpg','Non-Color').outputs['Color'],nm.inputs['Color']); L(nm.outputs['Normal'],b.inputs['Normal'])
    return M
# ---- worktop (oiled oak)
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,4,0)); top=bpy.context.object; top.scale=(40,34,1)
bpy.ops.object.transform_apply(scale=True); top.data.materials.append(pbr_wood('oak',4.5))
# ---- back wall: subway tiles + paint
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,15,6),rotation=(math.radians(90),0,0)); wall=bpy.context.object; wall.scale=(40,12,1); bpy.ops.object.transform_apply(scale=True,rotation=True)
M=bpy.data.materials.new('tiles'); M.use_nodes=True; n=M.node_tree.nodes; L=M.node_tree.links.new; b=n['Principled BSDF']
br=n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1.0; br.inputs['Mortar Size'].default_value=.07; br.inputs['Brick Width'].default_value=4.4; br.inputs['Row Height'].default_value=2.2
br.inputs['Color1'].default_value=C.hexc('#e9e4da'); br.inputs['Color2'].default_value=C.hexc('#ded8cc'); br.inputs['Mortar'].default_value=C.hexc('#9c968b')
tcw=n.new('ShaderNodeTexCoord'); mpw=n.new('ShaderNodeMapping'); mpw.inputs['Rotation'].default_value=(math.radians(90),0,0); L(tcw.outputs['Object'],mpw.inputs['Vector']); L(mpw.outputs['Vector'],br.inputs['Vector'])
L(br.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.3; b.inputs['Coat Weight'].default_value=.2
bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.4; L(br.outputs['Fac'],bp.inputs['Height']); L(bp.outputs['Normal'],b.inputs['Normal'])
wall.data.materials.append(M)
# ---- dusk window (back left): deep blue evening sky with frame
skyM=bpy.data.materials.new('sky'); skyM.use_nodes=True; n=skyM.node_tree.nodes; L=skyM.node_tree.links.new
em=n.new('ShaderNodeEmission'); gr=n.new('ShaderNodeTexGradient'); tcs=n.new('ShaderNodeTexCoord'); mps=n.new('ShaderNodeMapping'); mps.inputs['Rotation'].default_value=(0,math.radians(90),0)
cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=C.hexc('#e08a4a'); cr.color_ramp.elements[1].color=C.hexc('#1d2a55'); cr.color_ramp.elements[0].position=.1; cr.color_ramp.elements[1].position=.6
L(tcs.outputs['Generated'],mps.inputs['Vector']); L(mps.outputs['Vector'],gr.inputs['Vector']); L(gr.outputs['Fac'],cr.inputs['Fac']); L(cr.outputs['Color'],em.inputs['Color']); em.inputs['Strength'].default_value=2.2
L(em.outputs['Emission'],n['Material Output'].inputs['Surface'])
bpy.ops.mesh.primitive_plane_add(size=1,location=(-9,14.95,8),rotation=(math.radians(90),0,0)); win_p=bpy.context.object; win_p.scale=(9,10,1); win_p.data.materials.append(skyM)
frm=C.mat('frame','#f1ede4',rough=.5)
for x in (-13.5,-9,-4.5):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,9.4,8)); o=bpy.context.object; o.location.y=14.9; o.scale=(.35,.3,10.4); o.data.materials.append(frm)
for z in (3,8,13):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(-9,9.4,z)); o=bpy.context.object; o.location.y=14.9; o.scale=(9.4,.3,.35); o.data.materials.append(frm)
# ---- wall cabinet underside + warm under-cabinet light strip
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,13,15)); cab=bpy.context.object; cab.scale=(40,4,2); cab.data.materials.append(C.mat('cab','#cfc6b8',rough=.5))
bpy.ops.object.light_add(type='AREA',location=(0,12,13.8)); uc=bpy.context.object; uc.data.shape='RECTANGLE'; uc.data.size=24; uc.data.size_y=.6
uc.data.energy=9000; uc.data.color=(1,.7,.42); uc.rotation_euler=(math.radians(-35),0,0)
# ---- key: warm practical lamp from front-right; cool dusk window from left
bpy.ops.object.light_add(type='AREA',location=(5,-4,5)); key=bpy.context.object; key.data.size=3.5; key.data.energy=1300; key.data.color=(1,.78,.55)
key.rotation_euler=(math.radians(55),0,math.radians(50))
bpy.ops.object.light_add(type='AREA',location=(-9,1.5,4)); win=bpy.context.object; win.data.size=6; win.data.energy=700; win.data.color=(.45,.58,1)
win.rotation_euler=(0,math.radians(-80),0)
# ---- fairy lights: warm emissive beads along the back wall (bokeh)
bead=C.mat('bead','#ffc874',emit=25); wire=C.mat('wire','#2a2a2a',rough=.6)
random.seed(4)
for k in range(70):
    x=-20+k*.6; z=5.2+.9*math.cos(k*.38)+.5*math.sin(k*.11)
    C.sph(.09,(x,14.6,z+1.5),None,bead,seg=10)
# ---- props at real-world scale (1 unit ~ 3.4 cm)
steel=C.worn('steel','#b9b8b2','#7d7c77','#e4e3dd'); steel.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1
C.cyl(2.3,6.5,(-4.6,6.0,3.25),None,steel,bevel=.4)                      # kettle body
bpy.ops.mesh.primitive_torus_add(major_radius=1.6,minor_radius=.25,location=(-4.6,7.9,5.0),rotation=(0,math.radians(90),0)); bpy.context.object.data.materials.append(C.mat('blk','#1b1b1d',rough=.4))
mugm=C.worn('mug','#2f4f6b','#1e3348','#5f7f9a')
C.cyl(1.25,3.1,(3.6,3.4,1.55),None,mugm,bevel=.15)
bpy.ops.mesh.primitive_torus_add(major_radius=.8,minor_radius=.18,location=(4.85,3.4,1.7),rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(mugm)
bowl=C.worn('bowl','#e7e0d2','#b9b2a3','#f5f1e8')
C.sph(3.2,(6.5,8,0),None,bowl,scale=(1,1,.55),keep='bottom').rotation_euler=(math.pi,0,0)
for x,y,z in ((5.6,7.6,1.2),(7.2,8.2,1.3),(6.3,8.9,1.6)): C.sph(1.2,(x,y,z),None,C.worn('orange','#e2731c','#b04e0c','#f39a4a'))
spoon=C.worn('spoon','#c8c7c1','#8f8e88','#ecebe6'); spoon.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1
s1=C.sph(.45,(2.0,-1.3,.06),None,spoon,scale=(.75,1.15,.12)); s2=C.cyl(.08,3.6,(2.25,.55,.05),None,spoon,bevel=0); s2.rotation_euler=(math.radians(90),0,math.radians(-8))
crumb=C.worn('crumb','#c9a26b','#8a6a3e','#e2c898')
for i in range(18): C.sph(random.uniform(.025,.06),(random.uniform(-2.6,2.8),random.uniform(-1.6,1.6),.02),None,crumb,scale=(1.2,1,.6),seg=10)
# ---- characters
B=C.Inhaler('energy',(-.5,0,0),math.radians(10)); S=C.Inhaler('calm',(.55,.1,0),math.radians(-10))
z0=B.z0; SH=z0+C.BH-.62
# ---- camera
bpy.ops.object.camera_add(); cam=bpy.context.object; sc.camera=cam
tgt=bpy.data.objects.new('tgt',None); bpy.context.collection.objects.link(tgt)
tr=cam.constraints.new('TRACK_TO'); tr.target=tgt
cam.data.dof.use_dof=True; cam.data.dof.focus_object=tgt

def blinkk(t,period,off):
    u=(t+off)%period; return math.sin(clamp(u/.16)*math.pi) if u<.16 else 0.
def walk(ch,t,t0,t1,x0,x1):
    u=ease(seg(t,t0,t1)); x=lerp(x0,x1,u); ch.root.location.x=x
    if t0<t<t1:
        ph=(t-t0)*9; a=.07*math.sin(ph); lift=max(0,math.sin(ph))*.05; lift2=max(0,-math.sin(ph))*.05
        ch.leg(0,(-.1,0,ch.z0/2+lift),(-.11,a)); ch.leg(1,(.1,0,ch.z0/2+lift2),(.11,-a))
        ch.shoes[0].location.z=lift; ch.shoes[1].location.z=lift2
    else:
        ch.leg(0,(-.1,0,ch.z0/2),(-.11,0),-.08); ch.leg(1,(.1,0,ch.z0/2),(.11,0),.08); ch.shoes[0].location.z=0; ch.shoes[1].location.z=0

def apply(t):
    # defaults: idle
    for ch,ph in ((B,0),(S,1.7)):
        ch.root.rotation_euler=(0,math.radians(1.2*math.sin(t*1.1+ph)),ch.root.rotation_euler[2])
        ch.product_mode(False); ch.root.location.z=0
    B.root.rotation_euler[2]=math.radians(10); S.root.rotation_euler[2]=math.radians(-10)
    a=SH
    # Buzz default arms: relaxed, one hand on hip
    B.arm(0,(-.32,-.02,a-.25),(-.36,-.04,a-.55),'relaxed',(0,0,-.15)); B.arm(1,(.42,-.02,a-.25),(.24,-.08,a-.42),'fist',(0,math.radians(90),0))
    S.arm(0,(-.3,-.02,a-.3),(-.36,-.07,a-.66),'relaxed',(0,0,-.1)); S.arm(1,(.42,0,a-.22),(.24,-.06,a-.42),'relaxed',(0,math.radians(90),0))
    B.leg(0,(-.12,0,z0/2),(-.15,-.02),-.2); B.leg(1,(.11,0,z0/2),(.14,-.02),.2)
    # Sage steps in at the start of s1
    walk(S,t,ST('s1')-.7,ST('s1')+.5,1.25,.55)
    if t<ST('s1')-.7: S.root.location.x=1.25
    # talking, blinking, brows
    B.talk(env('buzz',t)); S.talk(env('calm' if False else 'sage',t))
    B.blink(blinkk(t,3.3,.4)); S.blink(blinkk(t,4.6,2.1))
    B.brow(.012*env('buzz',t)+(.0 if t<EN('b1')-2 else -.01)); S.brow(.006*env('sage',t))
    # --- per-shot direction
    if t<ST('s1')-.35:                               # 1 HOOK: two-shot push-in, Buzz leans in
        lean=ease(seg(t,EN('b1')-2.2,EN('b1')-1.2))
        B.root.rotation_euler[0]=math.radians(9*lean)
        u=ease(seg(t,0,EN('b1')))
        cam.location=(lerp(0,-.35,lean),lerp(-6.3,-5.4,u)+1.2*lean,lerp(2.0,2.1,u)); tgt.location=(lerp(0,-.5,lean),0,lerp(1.75,2.05,lean)); cam.data.lens=45; cam.data.dof.aperture_fstop=1.8
    elif t<ST('b2')-.35:                             # 2 Sage steps in, MCU
        u=ease(seg(t,ST('s1')-.35,EN('s1')))
        cam.location=(lerp(.75,.7,u),lerp(-5.0,-4.7,u),2.05); tgt.location=(S.root.location.x,0,2.0); cam.data.lens=65; cam.data.dof.aperture_fstop=2.0
        S.root.rotation_euler[2]=math.radians(-4)
    elif t<ST('b3')-.35:                             # 3 Buzz CU, looks at his empty hand
        u=ease(seg(t,ST('b2')-.35,EN('b2')))
        cam.location=(lerp(-.35,-.4,u),lerp(-4.9,-4.4,u),2.1); tgt.location=(-.5,0,2.0); cam.data.lens=85; cam.data.dof.aperture_fstop=1.8
        r=ease(seg(t,ST('b2')+4.4,ST('b2')+5.0))*(1-ease(seg(t,EN('b2')-.2,EN('b2')+.3)))
        if r>0:
            B.arm(1,(.36,-.2,a-.05),(lerp(.24,.16,r),lerp(-.08,-.42,r),lerp(a-.42,a+.02,r)),'fist' if t>ST('b2')+5.6 else 'open',(math.radians(-70*r),0,0))
            B.root.rotation_euler[0]=math.radians(5*r)
    elif t<ST('s2')-.35:                             # 4 Energy single, counting
        u=ease(seg(t,ST('b3')-.35,EN('b3')))
        cam.location=(-.45,lerp(-5.6,-5.2,u),1.95); tgt.location=(-.5,0,1.75); cam.data.lens=50; cam.data.dof.aperture_fstop=2.2
        g=ease(seg(t,ST('b3')+1.2,ST('b3')+1.6))*(1-ease(seg(t,EN('b3')-.6,EN('b3'))))
        if g>0: B.arm(1,(.38,-.12,a-.12),(.24,-.3,a+.02),'open' if t<ST('b3')+4.2 else 'relaxed',(math.radians(-60),0,0))
        B.root.rotation_euler[0]=math.radians(2.5*math.sin(seg(t,ST('b3'),ST('b3')+.8)*math.pi))   # the nod
        uc.data.energy=9000*(1+.15*g)
    elif t<ST('b4')-.35:                             # 5 Calm MCU, slow drift; hand toward mouth
        u=ease(seg(t,ST('s2')-.35,EN('s2')))
        cam.location=(lerp(.85,.65,u),-4.8,2.05); tgt.location=(.55,0,1.95); cam.data.lens=65; cam.data.dof.aperture_fstop=2.0
        h=ease(seg(t,ST('s2')+1.6,ST('s2')+2.2))*(1-ease(seg(t,ST('s2')+4.4,ST('s2')+5.0)))
        if h>0: S.arm(0,(-.36,-.18,a-.1),(lerp(-.36,-.12,h),lerp(-.07,-.34,h),lerp(a-.66,a-.2,h)),'relaxed',(math.radians(-80*h),0,math.radians(30*h)))
        uc.data.energy=9000
    elif t<ST('b5')-.35:                             # 6 two-shot gag
        cam.location=(0,-6.0,1.85); tgt.location=(0,0,1.7); cam.data.lens=35*1.25; cam.data.dof.aperture_fstop=2.8
        turn=ease(seg(t,ST('b4')+.2,ST('b4')+.6))
        B.root.rotation_euler[2]=math.radians(lerp(10,40,turn)); S.root.rotation_euler[2]=math.radians(-10)
    elif t<EV['end']-.1:                             # 7 CTA: pull back, side by side
        u=ease(seg(t,ST('b5')-.35,EN('s4')))
        cam.location=(0,lerp(-5.8,-7.0,u),lerp(1.9,2.1,u)); tgt.location=(0,0,1.65); cam.data.lens=42; cam.data.dof.aperture_fstop=2.8
        p=ease(seg(t,EN('s4')-1.8,EN('s4')-1.3))
        if p>0: B.arm(1,(.4,-.2,a-.3),(.3,-.45,a-.7),'open',(math.radians(-30*p),0,0))
        uc.data.energy=9000*(1+.12*u)
    else:                                            # 8 END CARD: products only
        u=ease(seg(t,EV['end'],DUR))
        for ch in (B,S): ch.product_mode(True); ch.root.location.z=-ch.z0+.0; ch.root.rotation_euler=(0,0,ch.root.rotation_euler[2])
        B.root.location.x=-.38; S.root.location.x=.38
        cam.location=(lerp(-.5,.5,u),lerp(-5.4,-5.0,u),1.4); tgt.location=(0,0,.95); cam.data.lens=50; cam.data.dof.aperture_fstop=2.2

if __name__=='__main__':
    out=os.environ.get('OUT','frames'); os.makedirs(out,exist_ok=True)
    if os.environ.get('TIMES'):
        for t in [float(x) for x in os.environ['TIMES'].split(',')]:
            apply(t); sc.render.filepath=f'{out}/t_{t:06.2f}.png'; bpy.ops.render.render(write_still=True)
    else:
        N=int(round(DUR*FPS)); a0=int(os.environ.get('START','0')); step=int(os.environ.get('STEP','1'))
        for f in range(a0,N,step):
            p=f'{out}/f{f:05d}.png'
            if os.path.exists(p): continue
            t0=time.time(); apply(f/FPS); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
            print('FRAME',f,N,round(time.time()-t0,1),flush=True)
