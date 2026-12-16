import bpy, math, sys, time
sys.path.insert(0,'.')
bpy.ops.wm.read_factory_settings(use_empty=True)
import chars3d as C
H='/tmp/claude-0/s/980674709195/scratchpad/hdri/'
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=96; sc.cycles.use_denoising=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=60
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=0
# HDRI room light
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree
env=nt.nodes.new('ShaderNodeTexEnvironment'); env.image=bpy.data.images.load(H+'interior.hdr')
mp=nt.nodes.new('ShaderNodeMapping'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value=(0,0,math.radians(float(sys.argv[-2]) if len(sys.argv)>2 else 0))
nt.links.new(tc.outputs['Generated'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],env.inputs['Vector']); nt.links.new(env.outputs['Color'],nt.nodes['Background'].inputs['Color'])
nt.nodes['Background'].inputs['Strength'].default_value=1.0
# wood table (PBR)
bpy.ops.mesh.primitive_plane_add(size=9,location=(0,1.5,0)); top=bpy.context.object
M=bpy.data.materials.new('wood'); M.use_nodes=True; n=M.node_tree.nodes; b=n['Principled BSDF']; L=M.node_tree.links.new
tc2=n.new('ShaderNodeTexCoord'); m2=n.new('ShaderNodeMapping'); m2.inputs['Scale'].default_value=(1.6,1.6,1.6); L(tc2.outputs['UV'],m2.inputs['Vector'])
def tex(f,cs='sRGB'):
    t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(H+f); t.image.colorspace_settings.name=cs; L(m2.outputs['Vector'],t.inputs['Vector']); return t
L(tex('wood_diff.jpg').outputs['Color'],b.inputs['Base Color']); L(tex('wood_rough.jpg','Non-Color').outputs['Color'],b.inputs['Roughness'])
nm=n.new('ShaderNodeNormalMap'); L(tex('wood_nor_gl.jpg','Non-Color').outputs['Color'],nm.inputs['Color']); L(nm.outputs['Normal'],b.inputs['Normal'])
top.data.materials.append(M)
# window key light (soft daylight from the left)
bpy.ops.object.light_add(type='AREA',location=(-5,-1,4)); k=bpy.context.object; k.data.energy=1400; k.data.size=4; k.data.color=(1,.94,.86)
k.rotation_euler=(0,math.radians(-55),math.radians(-10))
E=C.Inhaler('energy',(-.5,0,0),math.radians(14)); K=C.Inhaler('calm',(.55,.15,0),math.radians(-10))
E.root.rotation_euler[1]=math.radians(-4); K.root.rotation_euler[1]=math.radians(3)
z=E.z0; a=z+C.BH-.62
E.arm(0,(-.42,-.03,a+.12),(-.36,-.06,a+.5),'fist',(0,0,0))
E.arm(1,(.44,-.02,a-.25),(.24,-.08,a-.42),'fist',(0,math.radians(90),0))
E.leg(0,(-.17,0,z/2),(-.24,-.03),-.3); E.leg(1,(.15,0,z/2),(.22,-.03),.3)
K.arm(0,(-.3,-.02,a-.3),(-.36,-.07,a-.66),'relaxed',(0,0,-.1))
K.arm(1,(.42,.0,a-.22),(.24,-.06,a-.42),'relaxed',(0,math.radians(90),0))
K.leg(0,(.0,-.02,z/2),(.1,-.1),.25); K.leg(1,(.1,0,z/2),(.12,.08),.1)
# props: coin + keys ring
bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.21,depth=.03,location=(1.35,-.7,.015)); bpy.context.object.data.materials.append(C.worn('coin','#b9b3a2','#7e786a','#e2ddd0'))
bpy.context.object.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1
bpy.ops.mesh.primitive_torus_add(major_radius=.17,minor_radius=.018,location=(-1.45,-.6,.02)); bpy.context.object.data.materials.append(bpy.data.materials['coin'])
bpy.ops.object.camera_add(location=(0,-6.2,2.0)); cam=bpy.context.object; sc.camera=cam; cam.data.lens=55
t=bpy.data.objects.new('tgt',None); bpy.context.collection.objects.link(t); t.location=(0,0,1.45)
tr=cam.constraints.new('TRACK_TO'); tr.target=t
cam.data.dof.use_dof=True; cam.data.dof.focus_object=t; cam.data.dof.aperture_fstop=1.6
sc.render.filepath=sys.argv[-1]
t0=time.time(); bpy.ops.render.render(write_still=True); print('TIME',time.time()-t0)
