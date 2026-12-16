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
def worn(name,base,under,hi,seed=0):
    """Realistic, slightly weathered moulded plastic: tonal variation, finger smudges,
    micro-scratches, dust specks, micro surface bump and crevice occlusion."""
    if name in _M: return _M[name]
    M=bpy.data.materials.new(name); M.use_nodes=True; nt=M.node_tree; N=nt.nodes; L=nt.links.new
    b=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord')
    def noise(scale,detail=4,rough=.5,dim='3D'):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough
        L(tc.outputs['Object'],n.inputs['Vector']); return n
    def ramp(inp,a,b_,ca,cb):
        r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=a; e[1].position=b_; e[0].color=ca; e[1].color=cb; L(inp,r.inputs['Fac']); return r
    def math(op,a,b2=None,v=None):
        m=N.new('ShaderNodeMath'); m.operation=op
        L(a,m.inputs[0]) if not isinstance(a,(int,float)) else m.inputs[0].__setattr__('default_value',a)
        if b2 is not None:
            L(b2,m.inputs[1]) if not isinstance(b2,(int,float)) else m.inputs[1].__setattr__('default_value',b2)
        return m.outputs[0]
    # tonal variation
    tone=ramp(noise(2.2,5,.55).outputs['Fac'],.15,.6,hexc(under),hexc(base))
    # crevice occlusion
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.06; ao.samples=8
    occ=N.new('ShaderNodeMix'); occ.data_type='RGBA'; occ.blend_type='MULTIPLY'
    L(tone.outputs['Color'],occ.inputs[6]); occ.inputs[7].default_value=hexc(under)
    inv=math('SUBTRACT',1.0,ao.outputs['AO']); L(math('MULTIPLY',inv,.6),occ.inputs['Factor'])
    # smudges / finger oil
    smudge=ramp(noise(5.5,10,.7).outputs['Fac'],.48,.62,(0,0,0,1),(1,1,1,1))
    # micro scratches: thin voronoi edges, masked sparse
    vo=N.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=22; L(tc.outputs['Object'],vo.inputs['Vector'])
    lines=ramp(vo.outputs['Distance'],0,.012,(1,1,1,1),(0,0,0,1))
    sparse=ramp(noise(3.5,3,.5).outputs['Fac'],.55,.68,(0,0,0,1),(1,1,1,1))
    scr=math('MULTIPLY',lines.outputs['Color'],sparse.outputs['Color'])
    # dust specks
    dust=ramp(noise(90,2,.4).outputs['Fac'],.75,.8,(0,0,0,1),(1,1,1,1))
    # colour = occluded tone + lighter scratches + grey dust
    c1=N.new('ShaderNodeMix'); c1.data_type='RGBA'; L(occ.outputs[2],c1.inputs[6]); c1.inputs[7].default_value=hexc(hi); L(math('MULTIPLY',scr,.55),c1.inputs['Factor'])
    c2=N.new('ShaderNodeMix'); c2.data_type='RGBA'; L(c1.outputs[2],c2.inputs[6]); c2.inputs[7].default_value=hexc('#b9b2a4'); L(math('MULTIPLY',dust.outputs['Color'],.18),c2.inputs['Factor'])
    L(c2.outputs[2],b.inputs['Base Color'])
    # roughness
    r=math('ADD',math('MULTIPLY',smudge.outputs['Color'],.22),.34); r=math('ADD',r,math('MULTIPLY',scr,.3)); r=math('ADD',r,math('MULTIPLY',dust.outputs['Color'],.35))
    L(r,b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value=.18; L(math('ADD',math('MULTIPLY',smudge.outputs['Color'],.35),.12),b.inputs['Coat Roughness'])
    b.inputs['Specular IOR Level'].default_value=.5
    # bump: micro surface + scratch grooves
    micro=noise(350,2,.5); h=math('SUBTRACT',math('MULTIPLY',micro.outputs['Fac'],.25),math('MULTIPLY',scr,.6))
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.002; L(h,bp.inputs['Height'])
    L(bp.outputs['Normal'],b.inputs['Normal']); L(bp.outputs['Normal'],b.inputs['Coat Normal'])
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

def band(P,mz,x0,x1,top,bot,m,off,name,NX=40,NZ=8):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); G=[]
    for i in range(NX+1):
        x=x0+(x1-x0)*i/NX; zt=top(x); zb=bot(x); col=[]
        for j in range(NZ+1):
            z=zb+(zt-zb)*j/NZ; col.append(bm.verts.new(surf(x,mz+z,off)[0]))
        G.append(col)
    for i in range(NX):
        for j in range(NZ): bm.faces.new((G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.data.materials.append(m); o.parent=P; smooth(o); return o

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
        col='#d9a024' if E else '#4f2f72'
        body=worn(kind+'_body','#f7c200','#cc8a00','#fce08a') if E else worn(kind+'_body','#5a3682','#3a2056','#9480ad'); s.body_m=body
        ink=mat('pupil','#2b1a10',rough=.25,coat=.6); white=mat('eyewhite','#f1eee4',rough=.18,coat=.7)
        s.root=bpy.data.objects.new(kind+'_root',None); bpy.context.collection.objects.link(s.root)
        s.root.location=loc; s.root.rotation_euler=(0,0,rotz); P=s.root
        z0=LEG+.09; s.z0=z0; z1=z0+BH
        _before=set(bpy.data.objects.keys())
        s.body=cyl(R,BH,(0,0,z0+BH/2),P,body,bevel=.06)
        cyl(R,CAPH,(0,0,z1+CAPH/2),P,body,bevel=.05)
        cyl(.08,.15,(0,0,z1+CAPH+.06),P,body,bevel=.03)
        s.product=set(bpy.data.objects.keys())-_before
        # ---- face
        ez=z1-.25; s.ez=ez; s.eyes=[]; s.pupils=[]; s.lids=[]; s.glints=[]; s.brows=[]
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
            pts=[surf(x,z,.008)[0] for x,z in zip(xs,zs)]
            s.brows.append((tube(pts,bw,P,mat(kind+'_brow',bc),'brow'),pts))
        mz=z1-.47; s.mz=mz
        if E:
            band_=lambda *A,**k: band(P,mz,*A,**k)
            W=.15; H=.115; K=.045
            top=lambda x: .018+K*(x/W)**2                      # smiling upper edge, corners up
            bot=lambda x: top(x)-(H+.018)*math.sqrt(max(0,1-(x/W)**2))**.9
            s.mouth=band_(-W,W,top,bot,mat('mouth','#4a130f',rough=.55),.0015,'grin')
            tw=W*.78
            s.teeth=band_(-tw,tw,lambda x: top(x)-.004,lambda x: top(x)-.026-.004*(1-(x/tw)**2),white,.0022,'teeth')
            tl=.065
            s.tongue=band_(-tl,tl,lambda x: bot(x)+.004+.05*math.sqrt(max(0,1-(x/tl)**2)),lambda x: bot(x)+.004,mat('tongue','#d9585e',rough=.45),.0022,'tongue')
            # lip rim and cheek creases for depth
            rim=[surf(x,mz+top(x)+.002,.0)[0] for x in [W*k/10 for k in range(-10,11)]]
            tube(rim,.0045,P,mat('liprim','#b37a10',rough=.5),'lip')
            s.talk_parts=[s.mouth,s.teeth,s.tongue]; s.talk_pivot=mz+top(0); s.talk_min=.32
            for d in (-1,1):
                tube([surf(d*(W+.004),mz+top(d*W)+.022,.0)[0],surf(d*(W+.022),mz+top(d*W)+.004,.0)[0],surf(d*(W+.016),mz+top(d*W)-.02,.0)[0]],.004,P,mat('crease','#b37a10',rough=.5),'crease')
        else:
            s.mouth=tube([surf(-.1,mz+.02,.004)[0],surf(-.02,mz-.012,.006)[0],surf(.07,mz-.008,.006)[0],surf(.125,mz+.035,.004)[0]],.0085,P,mat('smile','#2c1747'),'smile')
            ctop=lambda x: -.008+2.0*(x-.015)**2
            cw=.085; cx=.01
            cbot=lambda x: ctop(x)-.075*math.sqrt(max(0,1-((x-cx)/cw)**2))
            om=band(P,mz,cx-cw,cx+cw,ctop,cbot,mat('calmmouth','#26102f',rough=.55),.002,'calmopen')
            ot=band(P,mz,cx-.04,cx+.04,lambda x: cbot(x)+.004+.026*math.sqrt(max(0,1-((x-cx)/.04)**2)),lambda x: cbot(x)+.004,mat('tongue','#d9585e',rough=.45),.0026,'calmtongue')
            s.talk_parts=[om,ot]; s.talk_pivot=mz+ctop(cx); s.talk_min=0.0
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
        txt=mat(kind+'_txt','#5a3208' if E else '#e9e3ee',rough=.55); t.data.materials.append(txt); t.parent=P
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
        s.product|=set(o.name for o in bpy.data.objects if o.parent==P and o.name.split('.')[0] in ('bolt','leaf','rib','sprig','stem',kind+'_lbl'))
        # ---- arms (shoulder at side, mid-upper body)
        s.arms=[]; s.hands=[]
        for i,d in enumerate((-1,1)):
            sh=Vector((d*(R-.005),0,z1-.62))
            s.arms.append(tube([sh,sh+Vector((d*.12,-.02,-.2)),sh+Vector((d*.16,-.03,-.42))],.019,P,body,'arm'))
            s.hands.append(Hand(P,body,d))
        # ---- legs + sneakers
        s.legs=[]; s.shoes=[]
        upper=worn(kind+'_canvas','#e8e3d8','#bdb6a8','#f4f1ea') if E else worn(kind+'_canvas','#5d3d85','#35204d','#8d76a8'); sole=worn('sole','#ebe6da','#c9c2b2','#f6f3ec')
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
    def descendants(s):
        out=[]; st=[s.root]
        while st:
            o=st.pop(); 
            for c in o.children: out.append(c); st.append(c)
        return out
    def product_mode(s,on):
        for o in s.descendants():
            if o.type in ('MESH','CURVE','FONT'): o.hide_render = on and (o.name not in s.product)
    def talk(s,k):
        k=s.talk_min+(1-s.talk_min)*k
        for o in s.talk_parts:
            o.scale=(1,1,max(k,.001)); o.location=(0,0,s.talk_pivot*(1-k)); o.hide_render=(k<.02)
    def blink(s,k):   # k 0 open .. 1 shut
        for e in s.eyes: e.scale=(e.scale[0],e.scale[1],(1.08)*(1-.9*k))
        for o in s.pupils+s.glints: o.hide_render=k>.5
    def brow(s,dz):
        for o,pts in s.brows: set_tube(o,[p+Vector((0,0,dz)) for p in pts])
    def pose_default(s):
        z=s.z0
        a=z+BH-.62; s.arm(0,(-.32,-.02,a-.25),(-.36,-.04,a-.55),'relaxed',(0,0,-.15)); s.arm(1,(.32,-.02,a-.25),(.36,-.04,a-.55),'relaxed',(0,0,.15))
        s.leg(0,(-.1,0,z/2),(-.11,0),-.08); s.leg(1,(.1,0,z/2),(.11,0),.08)
