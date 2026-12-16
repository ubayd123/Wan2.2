"""Energy & Calm 3D characters, matched to ads/reference/energy_calm_character_ref.png."""
import bpy, bmesh, math
from mathutils import Vector, Euler
FONT='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
def hexc(h,a=1):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4) for x in c)+(a,)
_M={}
def mat(name,col,rough=.35,metal=0,coat=0,emit=0):
    if name in _M: return _M[name]
    M=bpy.data.materials.new(name); M.use_nodes=True; b=M.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=hexc(col); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.12
    if emit: b.inputs['Emission Color'].default_value=hexc(col); b.inputs['Emission Strength'].default_value=emit
    _M[name]=M; return M
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
def own(o,parent,m=None):
    if m is not None: o.data.materials.clear(); o.data.materials.append(m)
    o.parent=parent; return o
def cyl(r,h,loc,parent,m,bevel=.05,seg=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=h,location=loc); o=bpy.context.object; smooth(o)
    if bevel:
        md=o.modifiers.new('bv','BEVEL'); md.width=bevel; md.segments=10; md.limit_method='ANGLE'; o.modifiers.new('wn','WEIGHTED_NORMAL')
    return own(o,parent,m)
def sph(r,loc,parent,m,scale=(1,1,1),seg=32,keep=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=loc); o=bpy.context.object
    if keep:
        bm=bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if (v.co.z<-1e-4 if keep=='top' else v.co.z>1e-4)],context='VERTS')
        bm.to_mesh(o.data); bm.free()
    o.scale=scale; o.rotation_euler=rot; smooth(o); return own(o,parent,m)
def tube(pts,r,parent,m,name='tube',closed=False,poly=False):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=5; cu.use_fill_caps=True
    if poly:
        sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
        for p,q in zip(sp.points,pts): p.co=(q[0],q[1],q[2],1)
    else:
        sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
        for bp,p in zip(sp.bezier_points,pts): bp.co=p; bp.handle_left_type=bp.handle_right_type='AUTO'
    sp.use_cyclic_u=closed
    o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); o.parent=parent; return o
def set_tube(o,pts):
    for bp,p in zip(o.data.splines[0].bezier_points,pts): bp.co=p; bp.handle_left_type=bp.handle_right_type='AUTO'

R=.225        # body radius
BH=1.69       # body height (below cap seam)
CAPH=.36      # cap cylinder height
LEG=.47       # leg length
def sy(x,o=0): return -math.sqrt(max(R**2-x**2,0))-o   # front surface y at x
def surf(x,z,off=0):
    th=math.asin(max(-1,min(1,x/R))); return Vector(((R+off)*math.sin(th),-(R+off)*math.cos(th),z)), th

class Hand:
    """Cartoon 4-finger glove-less hand in body colour. pose: fist | open | relaxed"""
    def __init__(s,parent,m,side):
        s.root=bpy.data.objects.new('hand',None); bpy.context.collection.objects.link(s.root); s.root.parent=parent; s.m=m; s.side=side; s.root.scale=(1.5,1.5,1.5)
        s.palm=sph(.042,(0,0,0),s.root,m,scale=(1,.75,1.05))
        s.fingers=[]
        for i in range(3):
            f=bpy.data.objects.new('fing',None); bpy.context.collection.objects.link(f); f.parent=s.root
            seg=cyl(.014,.05,(0,0,-.025),f,m,bevel=0,seg=16); tip=sph(.0145,(0,0,-.05),f,m,seg=16)
            f.location=((i-1)*.024,0,-.035); s.fingers.append(f)
        s.thumb=bpy.data.objects.new('thumb',None); bpy.context.collection.objects.link(s.thumb); s.thumb.parent=s.root
        cyl(.014,.04,(0,0,-.02),s.thumb,m,bevel=0,seg=16); sph(.0145,(0,0,-.04),s.thumb,m,seg=16)
        s.thumb.location=(-side*.035,-.012,-.005)
    def pose(s,p,loc,rot=(0,0,0)):
        s.root.location=loc; s.root.rotation_euler=rot
        for i,f in enumerate(s.fingers):
            if p=='fist': f.location=((i-1)*.024,-.03,-.03); f.rotation_euler=(math.radians(-150),0,0); f.scale=(1,1,.55)
            elif p=='open': f.location=((i-1)*.026,0,-.035); f.rotation_euler=(0,(i-1)*.25,0); f.scale=(1,1,1)
            else: f.location=((i-1)*.024,-.005,-.035); f.rotation_euler=(math.radians(-25-i*8),(i-1)*.12,0); f.scale=(1,1,.9)
        s.thumb.rotation_euler=(math.radians(-60 if p=='fist' else -20),s.side*math.radians(35),0)

class Inhaler:
    def __init__(s,kind,loc=(0,0,0),rotz=0):
        s.kind=kind; E=kind=='energy'
        col='#efbd16' if E else '#5e3a93'
        body=mat(kind+'_body',col,rough=.42,coat=.12); s.body_m=body
        ink=mat('pupil','#2b1a10',rough=.25,coat=.6); white=mat('eyewhite','#fbfaf4',rough=.2,coat=.6)
        s.root=bpy.data.objects.new(kind+'_root',None); bpy.context.collection.objects.link(s.root)
        s.root.location=loc; s.root.rotation_euler=(0,0,rotz); P=s.root
        z0=LEG+.09; s.z0=z0; z1=z0+BH
        s.body=cyl(R,BH,(0,0,z0+BH/2),P,body,bevel=.06)
        cyl(R,CAPH,(0,0,z1+CAPH/2),P,body,bevel=.05)
        bpy.ops.mesh.primitive_torus_add(major_radius=R-.002,minor_radius=.0035,location=(0,0,z1+.002)); own(bpy.context.object,P,mat(kind+'_seam','#a07a00' if E else '#45266e',rough=.5))
        cyl(.08,.15,(0,0,z1+CAPH+.06),P,body,bevel=.03)
        # ---- face
        ez=z1-.25; s.ez=ez; s.eyes=[]; s.pupils=[]; s.lids=[]; s.glints=[]
        def put(o,x,z,off): p,th=surf(x,z,off); o.location=p; o.rotation_euler=(o.rotation_euler[0],0,th); return o
        for d in (-1,1):
            ex=d*.08
            e=put(sph(.112,(0,0,0),P,white,scale=(.8,.42,1.08),seg=48),ex,ez,-.012); s.eyes.append(e)
            if not E:
                e.data.materials.append(body)
                for f in e.data.polygons:
                    c=f.center
                    if c.z > -.012 + d*.15*c.x: f.material_index=1
            px=ex+(.014 if E else .022); pz=ez-(.008 if E else .035)
            s.pupils.append(put(sph(.05,(0,0,0),P,ink,scale=(.92,.35,1.08)),px,pz,.022))
            s.glints.append(put(sph(.012,(0,0,0),P,mat('glint','#ffffff',emit=4)),px+.016,pz+.022,.04))
            if not E:
                tube([surf(ex+k*.08*math.sqrt(1-(-.0115/.105)**2),ez-.0125+d*.15*k*.08*.8,.03-.012*abs(k)**4)[0] for k in (-1,-.5,0,.5,1)],.007,P,mat('lash','#2c1747'),'lidline')
            if E: xs=[ex-.065,ex,ex+.06]; zs=([ez+.12,ez+.145,ez+.135] if d<0 else [ez+.135,ez+.145,ez+.12]); bw=.013; bc='#4a2a12'
            else: xs=[ex-.065,ex,ex+.06]; zs=([ez+.115,ez+.145,ez+.125] if d<0 else [ez+.125,ez+.145,ez+.115]); bw=.017; bc='#2c1747'
            tube([surf(x,z,.008)[0] for x,z in zip(xs,zs)],bw,P,mat(kind+'_brow',bc),'brow')
        mz=z1-.47; s.mz=mz
        if E:
            def shape(pts,m,off,name,K=8):
                cx=sum(p[0] for p in pts)/len(pts); cz=sum(p[1] for p in pts)/len(pts)
                me=bpy.data.meshes.new(name); bm=bmesh.new(); rings=[]
                c=bm.verts.new((cx,sy(cx,off),mz+cz))
                for k in range(1,K+1):
                    u=k/K; rings.append([bm.verts.new((cx+(x-cx)*u, sy(cx+(x-cx)*u,off), mz+cz+(z-cz)*u)) for x,z in pts])
                n=len(pts)
                for i in range(n):
                    j=(i+1)%n; bm.faces.new((c,rings[0][i],rings[0][j]))
                    for k in range(K-1): bm.faces.new((rings[k][i],rings[k+1][i],rings[k+1][j],rings[k][j]))
                bm.normal_update(); bm.to_mesh(me); bm.free()
                o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.data.materials.append(m); o.parent=P; smooth(o)
                return o
            N=32; W=.15; H=.12
            grin=[(W*math.cos(math.pi+math.pi*i/N), H*math.sin(math.pi+math.pi*i/N)) for i in range(N+1)]
            grin=[(x,y+ .02*(1-(x/W)**2)) for x,y in grin]
            s.mouth=shape(grin[:-1],mat('mouth','#5c1712',rough=.5),.003,'grin')
            teeth=[(-W*.82,.006),(W*.82,.006),(W*.76,-.026),(-W*.76,-.026)]
            s.teeth=shape(teeth,white,.0045,'teeth')
            tg=[(.06*math.cos(math.pi*i/14),-H*.9+.045*math.sin(math.pi*i/14)) for i in range(15)]
            s.tongue=shape(tg[:-1]+[(0,-H*.93)],mat('tongue','#e8676b',rough=.45),.0045,'tongue')
        else:
            s.mouth=tube([surf(-.1,mz+.02,.004)[0],surf(-.02,mz-.012,.006)[0],surf(.07,mz-.008,.006)[0],surf(.125,mz+.035,.004)[0]],.0085,P,mat('smile','#2c1747'),'smile')
        # ---- label + icon
        cu=bpy.data.curves.new(kind+'_lbl','FONT'); cu.body='ENERGY' if E else 'CALM'; cu.font=bpy.data.fonts.load(FONT,check_existing=True)
        cu.size=.19 if E else .21; cu.space_character=1.05; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.003
        tmp=bpy.data.objects.new('tmp',cu); bpy.context.collection.objects.link(tmp)
        me=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(tmp)
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces[:])
        for _ in range(3): bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True)
        bm.to_mesh(me); bm.free()
        t=bpy.data.objects.new(kind+'_lbl',me); bpy.context.collection.objects.link(t)
        t.location=(.03,-(R+.02),z0+(.72 if E else .8)); t.rotation_euler=(math.radians(90),math.radians(-90),0)
        txt=mat(kind+'_txt','#6d3d08' if E else '#f6f2ff',rough=.45); t.data.materials.append(txt); t.parent=P
        sw=t.modifiers.new('sw','SHRINKWRAP'); sw.target=s.body; sw.offset=.005
        iz=z0+.24; lw=.006
        if E:   # bolt + leaf outline
            bolt=[(-.012,.035),(.012,.035),(0,.008),(.018,.008),(-.014,-.035),(-.002,-.006),(-.018,-.006)]
            tube([Vector((1.6*x-.02,sy(1.6*x-.02,.002),iz+1.6*z)) for x,z in bolt],lw,P,txt,'bolt',closed=True,poly=True)
            leaf=[(.018+.022*math.sin(a),.005+.03*math.cos(a)*(1 if a<math.pi else .8)) for a in [i*math.pi/8 for i in range(16)]]
            tube([Vector((1.6*x+.01,sy(1.6*x+.01,.002),iz+1.6*z)) for x,z in leaf],lw,P,txt,'leaf',closed=True)
            tube([Vector((.022,sy(.022,.002),iz-.02)),Vector((.03,sy(.03,.002),iz+.0)),Vector((.032,sy(.032,.002),iz+.02))],lw*.8,P,txt,'rib')
        else:   # three-leaf sprig outline
            for ang in (-40,0,40):
                a=math.radians(ang); pts=[]
                for i in range(16):
                    u=i/16*2*math.pi; lx=.011*math.sin(u); lz=.022+.02*math.cos(u)
                    pts.append(1.6*Vector((lx*math.cos(a)+lz*math.sin(a), 0, -lx*math.sin(a)+lz*math.cos(a))))
                tube([Vector((p.x,sy(p.x,.002),iz-.02+p.z)) for p in pts],lw,P,txt,'sprig',closed=True)
            tube([Vector((0,sy(0,.002),iz-.035)),Vector((0,sy(0,.002),iz))],lw,P,txt,'stem')
        # ---- arms (shoulder at side, mid-upper body)
        s.arms=[]; s.hands=[]
        for i,d in enumerate((-1,1)):
            sh=Vector((d*(R-.005),0,z1-.62))
            s.arms.append(tube([sh,sh+Vector((d*.12,-.02,-.2)),sh+Vector((d*.16,-.03,-.42))],.019,P,body,'arm'))
            s.hands.append(Hand(P,body,d))
        # ---- legs + sneakers
        s.legs=[]; s.shoes=[]
        upper=mat(kind+'_canvas','#f3f1ec' if E else '#7b4fb8',rough=.85); sole=mat('sole','#f8f7f2',rough=.7)
        lace=mat('lace','#ffffff',rough=.6)
        for i,d in enumerate((-1,1)):
            s.legs.append(tube([Vector((d*.09,0,z0+.03)),Vector((d*.092,0,z0/2)),Vector((d*.095,0,.1))],.02,P,body,'leg'))
            sh=bpy.data.objects.new('shoe',None); bpy.context.collection.objects.link(sh); sh.parent=P; sh.scale=(1.7,1.7,1.7)
            sph(.1,(0,-.04,.045),sh,upper,scale=(.5,1.3,.42))
            sph(.1,(0,-.04,.02),sh,sole,scale=(.55,1.36,.22))
            sph(.05,(0,-.14,.035),sh,sole,scale=(1.05,.9,.65),keep='top')
            for k in range(3): cyl(.006,.06,(0,-.045+k*.025-.02,.093-k*.004),sh,lace,bevel=0,seg=12).rotation_euler=(0,math.radians(90),0)
            sph(.035,(0,.03,.085),sh,upper,scale=(1.2,1,.8))   # ankle collar
            s.shoes.append(sh)
        s.pose_default()
    def arm(s,i,elbow,hand,pose='relaxed',hrot=(0,0,0)):
        d=-1 if i==0 else 1; sh=Vector((d*(R-.005),0,s.z0+BH-.62))
        set_tube(s.arms[i],[sh,Vector(elbow),Vector(hand)]); s.hands[i].pose(pose,Vector(hand)+Vector((0,0,-.03)),hrot)
    def leg(s,i,knee,foot,rotz=0):
        d=-1 if i==0 else 1
        set_tube(s.legs[i],[Vector((d*.09,0,s.z0+.03)),Vector(knee),Vector((foot[0],foot[1],.12))])
        s.shoes[i].location=(foot[0],foot[1],0); s.shoes[i].rotation_euler=(0,0,rotz)
    def pose_default(s):
        z=s.z0
        a=z+BH-.62; s.arm(0,(-.32,-.02,a-.25),(-.36,-.04,a-.55),'relaxed',(0,0,-.15)); s.arm(1,(.32,-.02,a-.25),(.36,-.04,a-.55),'relaxed',(0,0,.15))
        s.leg(0,(-.1,0,z/2),(-.11,0),-.08); s.leg(1,(.1,0,z/2),(.11,0),.08)
