import bpy, math, random, numpy as np
from mathutils import Vector, Matrix, noise
S=bpy.data
def reset(res=(1080,1920),spp=16):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=0.05
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    try: c.denoising_quality='FAST'; c.denoising_prefilter='FAST'
    except Exception as e: print(e)
    c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=2;c.use_light_tree=False;c.transmission_bounces=2;c.transparent_max_bounces=12;c.volume_bounces=0
    c.caustics_reflective=c.caustics_refractive=False
    s.render.resolution_x,s.render.resolution_y=res; s.render.resolution_percentage=100
    s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95
    s.view_settings.view_transform='AgX'
    try: s.view_settings.look='AgX - Medium High Contrast'
    except Exception: pass
    s.render.use_persistent_data=True
    cam=S.objects.new('cam',S.cameras.new('cam')); s.collection.objects.link(cam); s.camera=cam
    cam.data.clip_end=5000; cam.data.clip_start=.05
    s.world=S.worlds.new('w')
    return s,cam
def look(cam,pos,tgt,lens=35,roll=0):
    cam.location=pos; d=Vector(tgt)-Vector(pos)
    cam.rotation_euler=(d.to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); cam.data.lens=lens
class Fog:
    """shared gradient fog; set(up,mid,down,density) any frame"""
    def __init__(s,up,mid,down,dens,strength=1):
        g=s.g=S.node_groups.new('fog','ShaderNodeTree'); I=g.interface
        I.new_socket('Dir',in_out='INPUT',socket_type='NodeSocketVector')
        I.new_socket('Color',in_out='OUTPUT',socket_type='NodeSocketColor'); I.new_socket('Fac',in_out='OUTPUT',socket_type='NodeSocketFloat')
        N=g.nodes;L=g.links; i=N.new('NodeGroupInput');o=N.new('NodeGroupOutput')
        sp=N.new('ShaderNodeSeparateXYZ'); L.new(i.outputs[0],sp.inputs[0])
        mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-.8; mr.inputs[2].default_value=.8; L.new(sp.outputs[2],mr.inputs[0])
        r=s.r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements.new(.5); r.color_ramp.interpolation='EASE'; L.new(mr.outputs[0],r.inputs[0]); L.new(r.outputs[0],o.inputs[0])
        lp=N.new('ShaderNodeLightPath'); m=s.d=N.new('ShaderNodeMath'); m.operation='MULTIPLY'; L.new(lp.outputs['Ray Length'],m.inputs[0])
        e=N.new('ShaderNodeMath'); e.operation='EXPONENT'; L.new(m.outputs[0],e.inputs[0])
        q=N.new('ShaderNodeMath'); q.operation='SUBTRACT'; q.inputs[0].default_value=1; L.new(e.outputs[0],q.inputs[1])
        k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; L.new(q.outputs[0],k.inputs[0]); L.new(lp.outputs['Is Camera Ray'],k.inputs[1]); L.new(k.outputs[0],o.inputs[1])
        s.set(up,mid,down,dens)
        w=bpy.context.scene.world; w.use_nodes=True; n=w.node_tree.nodes; n.clear(); l=w.node_tree.links
        tc=n.new('ShaderNodeTexCoord'); gg=n.new('ShaderNodeGroup'); gg.node_tree=g; bg=s.bg=n.new('ShaderNodeBackground'); ow=n.new('ShaderNodeOutputWorld')
        l.new(tc.outputs['Generated'],gg.inputs[0]); l.new(gg.outputs[0],bg.inputs[0]); l.new(bg.outputs[0],ow.inputs[0])
    def set(s,up,mid,down,dens):
        for e,c in zip(s.r.color_ramp.elements,(down,mid,up)): e.color=(*c,1)
        s.d.inputs[1].default_value=-dens
def mat(name,col=(.5,.5,.5),rough=.5,metal=0,emit=0,ecol=None,fog=None,bump=None,trans=0,alpha=1,spec=.5,custom=None):
    m=S.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
    p=n.new('ShaderNodeBsdfPrincipled'); o=n.new('ShaderNodeOutputMaterial')
    p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    p.inputs['Transmission Weight'].default_value=trans; p.inputs['Alpha'].default_value=alpha; p.inputs['Specular IOR Level'].default_value=spec
    p.inputs['Emission Color'].default_value=(*(ecol or col),1); p.inputs['Emission Strength'].default_value=emit
    if bump:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bump[0]; t.inputs['Detail'].default_value=5
        tc=n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'],t.inputs['Vector'])
        b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump[1]; b.inputs['Distance'].default_value=bump[2] if len(bump)>2 else .2; l.new(t.outputs[0],b.inputs['Height']); l.new(b.outputs[0],p.inputs['Normal'])
    out=p.outputs[0]
    if custom: custom(n,l,p)
    if fog:
        ge=n.new('ShaderNodeNewGeometry'); ng=n.new('ShaderNodeVectorMath'); ng.operation='SCALE'; ng.inputs['Scale'].default_value=-1; l.new(ge.outputs['Incoming'],ng.inputs[0])
        gg=n.new('ShaderNodeGroup'); gg.node_tree=fog.g; l.new(ng.outputs[0],gg.inputs[0])
        e=n.new('ShaderNodeEmission'); l.new(gg.outputs[0],e.inputs[0]); mx=n.new('ShaderNodeMixShader'); l.new(gg.outputs[1],mx.inputs[0]); l.new(out,mx.inputs[1]); l.new(e.outputs[0],mx.inputs[2]); out=mx.outputs[0]
    l.new(out,o.inputs[0]); return m
def glow(name,col,strength,op=.2,axis=None,edge=True):
    """additive soft emission (rays, halos)"""
    m=S.materials.new(name); m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
    t=n.new('ShaderNodeBsdfTransparent'); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1)
    a=n.new('ShaderNodeAddShader'); o=n.new('ShaderNodeOutputMaterial'); f=n.new('ShaderNodeLayerWeight'); f.inputs[0].default_value=.5
    k=n.new('ShaderNodeMath');k.operation='SUBTRACT';k.inputs[0].default_value=1;l.new(f.outputs['Facing'],k.inputs[1])
    q=n.new('ShaderNodeMath');q.operation='POWER';l.new(k.outputs[0],q.inputs[0]);q.inputs[1].default_value=2.5
    tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sp.inputs[0])
    z=n.new('ShaderNodeMath');z.operation='MULTIPLY';l.new(q.outputs[0],z.inputs[0])
    if axis is None: z.inputs[1].default_value=1
    else: l.new(sp.outputs[axis],z.inputs[1])
    s=n.new('ShaderNodeMath');s.operation='MULTIPLY';l.new(z.outputs[0],s.inputs[0]);s.inputs[1].default_value=strength;s.name='S'
    l.new(s.outputs[0],e.inputs[1]);l.new(t.outputs[0],a.inputs[0]);l.new(e.outputs[0],a.inputs[1]);l.new(a.outputs[0],o.inputs[0]);return m
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh(name,v,f,m=None,smooth=False):
    me=S.meshes.new(name); me.from_pydata([tuple(a) for a in v],[],[tuple(int(i) for i in a) for a in f]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=link(S.objects.new(name,me)); 
    if m: me.materials.append(m)
    return o
def prim(k,m=None,smooth=True,loc=(0,0,0),scale=1,rot=(0,0,0),**a):
    getattr(bpy.ops.mesh,'primitive_'+k+'_add')(**a); o=bpy.context.object
    if smooth: bpy.ops.object.shade_smooth()
    if m: o.data.materials.append(m)
    o.location=loc; o.scale=scale if hasattr(scale,'__len__') else (scale,)*3; o.rotation_euler=rot; return o
def grid(nx,ny,sx,sy,fn,m=None,name='grid'):
    v=[(x:=(i/(nx-1)-.5)*sx,y:=(j/(ny-1)-.5)*sy,fn(x,y)) for j in range(ny) for i in range(nx)]
    f=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
    return mesh(name,v,f,m,True)
def lathe(prof,n=24,m=None,name='lathe',smooth=True):
    v=[(r*math.cos(a),r*math.sin(a),z) for r,z in prof for a in [2*math.pi*k/n for k in range(n)]]
    f=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(prof)-1) for k in range(n)]
    f+= [tuple(range(n))[::-1],tuple((len(prof)-1)*n+k for k in range(n))]
    return mesh(name,v,f,m,smooth)
def join(obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); return o
def light(k,energy,col=(1,1,1),loc=(0,0,0),tgt=None,**a):
    d=S.lights.new(k,k); d.energy=energy; d.color=col
    for x,y in a.items(): setattr(d,x,y)
    o=link(S.objects.new(k,d)); o.location=loc
    if tgt is not None: o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def fbm(x,y,z=0,o=6,h=.9): return noise.fractal(Vector((x,y,z)),h,2.0,o)
def tower_mat(fog=None,lit=1.0):
    def cu(n,l,p):
        tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],sp.inputs[0])
        def M(op,a,b=None):
            q=n.new('ShaderNodeMath');q.operation=op
            for i,x in enumerate((a,b)):
                if x is None: continue
                if isinstance(x,(int,float)): q.inputs[i].default_value=x
                else: l.new(x,q.inputs[i])
            return q.outputs[0]
        z=sp.outputs[2]; fr=M('FRACT',M('MULTIPLY',z,1.0)); band=M('LESS_THAN',fr,.28)
        ang=M('ADD',M('MULTIPLY',sp.outputs[0],1.7),M('MULTIPLY',sp.outputs[1],2.3)); fa=M('FRACT',ang); mull=M('LESS_THAN',fa,.16)
        frame=M('MAXIMUM',band,mull)
        mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(frame,mx.inputs[0]); mx.inputs[6].default_value=(.05,.16,.28,1); mx.inputs[7].default_value=(.75,.8,.84,1); l.new(mx.outputs[2],p.inputs['Base Color'])
        co=n.new('ShaderNodeCombineXYZ'); l.new(M('FLOOR',z),co.inputs[2]); l.new(M('FLOOR',ang),co.inputs[0])
        wn=n.new('ShaderNodeTexWhiteNoise'); l.new(co.outputs[0],wn.inputs['Vector'])
        on=M('MULTIPLY',M('GREATER_THAN',wn.outputs[0],.62),M('SUBTRACT',1,frame)); st=M('MULTIPLY',on,lit); st.node.name='LIT'
        p.inputs['Emission Color'].default_value=(1,.50,.13,1); l.new(st,p.inputs['Emission Strength'])
    return mat('tower',(.3,.4,.5),.18,.55,fog=fog,custom=cu)
def tower(m):
    """Burj-Khalifa-like tower, 82.8 units tall, base at z=0"""
    obs=[]
    def cyl(x,y,r,h): 
        obs.append(prim('cylinder',None,False,(x,y,h/2),vertices=20,radius=r,depth=h))
        obs.append(prim('cylinder',None,False,(x,y,h+.15),vertices=20,radius=r*.86,depth=.5))
    H=[[50,41,29,16],[46,36,24,11],[43,32,19.5,7]]
    for w in range(3):
        a=w*2*math.pi/3+.5
        for j,h in enumerate(H[w]):
            d=1.5+j*1.45; cyl(d*math.cos(a),d*math.sin(a),1.35-.1*j,h)
            b=prim('cube',None,False,(d*.5*math.cos(a),d*.5*math.sin(a),h/2),(d*.5,.8,h/2),(0,0,a)); obs.append(b)
    cyl(0,0,1.75,57); cyl(0,0,1.25,63); cyl(0,0,.85,68)
    obs.append(lathe([(.55,60),(.5,72),(.28,73),(.22,78),(.05,82.8)],12))
    o=join(obs); o.data.materials.clear(); o.data.materials.append(m); o.name='tower'; return o
def fish(m,name='fish',fat=1.0):
    prof=[(.01,-1),(.1,-.92),(.2,-.7),(.27,-.35),(.26,0),(.17,.45),(.07,.85),(.05,1)]
    b=lathe(prof,14,m); b.scale=(.45*fat,1.0,1); b.rotation_euler=(math.pi/2,0,0)
    t=mesh('t',[(0,-.95,0),(0,-1.45,.38),(0,-1.28,0),(0,-1.45,-.38),(.03,-1.1,0)],[(0,1,2),(0,2,3),(4,2,1),(4,3,2)],m)
    d=mesh('d',[(0,.35,.22),(0,-.1,.5),(0,-.45,.2),(.03,0,.2)],[(0,1,2),(3,1,0)],m)
    return join([b,t,d])   # head +y
def clamp(x,a=0,b=1): return max(a,min(b,x))
def ease(x): x=clamp(x); return x*x*(3-2*x)
def lerp(a,b,u): return a+(b-a)*u
def lerp3(a,b,u): return tuple(lerp(x,y,u) for x,y in zip(a,b))
