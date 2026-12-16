import bpy, math, sys, time
sys.path.insert(0,'.')
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import chars3d as C
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=48; sc.cycles.use_denoising=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=75
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.view_settings.exposure=-.85
# worktop with wood
bpy.ops.mesh.primitive_plane_add(size=12,location=(0,2,0)); top=bpy.context.object
M=bpy.data.materials.new('wood'); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']
tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.25,1,1)
wv=nt.nodes.new('ShaderNodeTexWave'); wv.bands_direction='Y'; wv.inputs['Scale'].default_value=1.6; wv.inputs['Distortion'].default_value=5; wv.inputs['Detail'].default_value=5
cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=C.hexc('#6b4226'); cr.color_ramp.elements[1].color=C.hexc('#a87545')
nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'],cr.inputs['Fac']); nt.links.new(cr.outputs['Color'],b.inputs['Base Color'])
b.inputs['Roughness'].default_value=.45; top.data.materials.append(M)
# back wall, cabinets, window light
bpy.ops.mesh.primitive_plane_add(size=14,location=(0,6,3),rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(C.mat('wall','#ece6dc',rough=.8))
bpy.ops.mesh.primitive_cube_add(size=1,location=(2.5,5.5,1.2)); o=bpy.context.object; o.scale=(5,1,2.4); o.data.materials.append(C.mat('cab','#f4f1ea',rough=.5))
bpy.ops.mesh.primitive_cube_add(size=1,location=(2.5,5.0,2.45)); o=bpy.context.object; o.scale=(5.2,1.4,.1); o.data.materials.append(C.mat('ctop','#8a5a32',rough=.5))
bpy.ops.object.light_add(type='AREA',location=(-4,0,3.5)); L=bpy.context.object; L.data.energy=1800; L.data.size=3; L.data.color=(1,.95,.88); L.rotation_euler=(0,math.radians(-60),0)
bpy.ops.object.light_add(type='AREA',location=(2,-4,3)); L=bpy.context.object; L.data.energy=500; L.data.size=4; L.rotation_euler=(math.radians(50),0,math.radians(25))
bpy.ops.object.light_add(type='AREA',location=(1,3,3)); L=bpy.context.object; L.data.energy=500; L.data.size=2; L.rotation_euler=(math.radians(-40),0,0); L.data.color=(1,.85,.7)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.58,.55,1); w.node_tree.nodes['Background'].inputs[1].default_value=.4
# characters
E=C.Inhaler('energy',(-.5,0,0),math.radians(14)); K=C.Inhaler('calm',(.55,.15,0),math.radians(-10))
E.root.rotation_euler[1]=math.radians(-4); K.root.rotation_euler[1]=math.radians(3)
z=E.z0; a=z+C.BH-.62
E.arm(0,(-.42,-.03,a+.12),(-.36,-.06,a+.5),'fist',(0,0,0))
E.arm(1,(.44,-.02,a-.25),(.24,-.08,a-.42),'fist',(0,math.radians(90),0))
E.leg(0,(-.17,0,z/2),(-.24,-.03),-.3); E.leg(1,(.15,0,z/2),(.22,-.03),.3)
K.arm(0,(-.3,-.02,a-.3),(-.36,-.07,a-.66),'relaxed',(0,0,-.1))
K.arm(1,(.42,.0,a-.22),(.24,-.06,a-.42),'relaxed',(0,math.radians(90),0))
K.leg(0,(.0,-.02,z/2),(.1,-.1),.25); K.leg(1,(.1,0,z/2),(.12,.08),.1)
# coin + keys
bpy.ops.mesh.primitive_cylinder_add(radius=.2,depth=.03,location=(1.3,-.6,.015)); bpy.context.object.data.materials.append(C.mat('coin','#c9c4b6',rough=.25,metal=1))
bpy.ops.mesh.primitive_torus_add(major_radius=.16,minor_radius=.016,location=(-1.4,-.5,.018)); bpy.context.object.data.materials.append(C.mat('steel','#b8b8b8',rough=.2,metal=1))
bpy.ops.object.camera_add(location=(0,-6.4,2.3)); cam=bpy.context.object; sc.camera=cam; cam.data.lens=55
tr=cam.constraints.new('TRACK_TO'); t=bpy.data.objects.new('tgt',None); bpy.context.collection.objects.link(t); t.location=(0,0,1.45); tr.target=t
cam.data.dof.use_dof=True; cam.data.dof.focus_object=t; cam.data.dof.aperture_fstop=2.2
sc.render.filepath=sys.argv[-1]
t0=time.time(); bpy.ops.render.render(write_still=True); print('TIME',time.time()-t0)
