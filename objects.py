"""Object library. Every maker returns ONE object, base at z=0, about 1 unit tall/long as noted in SIZE."""
from lib import *
import os
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex')
_M={}
def M(name,*a,fog=None,**k):
    key=(name,id(fog)); 
    if key not in _M: _M[key]=mat(name,*a,fog=fog,**k)
    return _M[key]
def newfile(): _M.clear()
def _c(m,r,d,loc=(0,0,0),rot=(0,0,0),v=24): return prim('cylinder',m,True,loc,rot=rot,vertices=v,radius=r,depth=d)
def _b(m,sc,loc=(0,0,0),rot=(0,0,0),bev=.0,taper=None):
    o=prim('cube',m,False,loc,1,rot)
    for v in o.data.vertices:
        x,y,z=v.co; t=taper if (taper and z>0) else (1,1); v.co=Vector((x*sc[0]*t[0],y*sc[1]*t[1],z*sc[2]))
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.modifier_apply(modifier='b'); bpy.ops.object.shade_smooth_by_angle(angle=.6)
    return o
def _s(m,r,loc,sc=(1,1,1),rot=(0,0,0)): return prim('uv_sphere',m,True,loc,tuple(r*a for a in sc),rot,segments=24,ring_count=14,radius=1)
def _limb(m,p,q,r1,r2):
    p,q=Vector(p),Vector(q); d=q-p; o=lathe([(.01,-r1),(r1*.8,-r1*.6),(r1,0),(r2,d.length),(r2*.8,d.length+r2*.6),(.01,d.length+r2)],14,m); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.location=p; return o
def _norm(o,h=1.0,by='z'):
    bpy.context.view_layer.update(); P=np.array([tuple(v.co) for v in o.data.vertices]); lo,hi=P.min(0),P.max(0); s=h/((hi-lo)[2] if by=='z' else (hi-lo).max()); c=((lo+hi)/2)
    for v in o.data.vertices: v.co=Vector(((v.co.x-c[0])*s,(v.co.y-c[1])*s,(v.co.z-lo[2])*s))
    return o
def person(fog=None,shirt=(.05,.35,.75),arms='down'):
    sk=M('skin',(.62,.36,.21),.5,fog=fog); sh=M('shirt%s'%(shirt,),shirt,.7,fog=fog); pt=M('pant',(.06,.07,.12),.8,fog=fog); hr=M('hair',(.02,.015,.01),.6,fog=fog); sho=M('shoe',(.03,.03,.03),.5,fog=fog); ey=M('eye',(.01,.01,.01),.2,fog=fog)
    P=[]
    for s in(-1,1):
        P+=[_limb(pt,(s*.11,0,.92),(s*.13,0,.12),.105,.065),_b(sho,(.065,.14,.045),(s*.13,-.05,.05),bev=.03)]
        a={'down':((s*.24,0,1.40),(s*.33,-.02,1.12),(s*.35,-.10,.88)),'up':((s*.24,0,1.42),(s*.42,0,1.62),(s*.40,-.03,1.92)),'out':((s*.24,0,1.42),(s*.50,0,1.40),(s*.76,0,1.44))}[arms]
        P+=[_limb(sh,a[0],a[1],.075,.06),_limb(sk,a[1],a[2],.052,.04),_s(sk,.055,a[2])]
        P.append(_s(ey,.018,(s*.05,-.135,1.70)))
    P+=[lathe([(.02,.86),(.17,.88),(.18,1.0),(.17,1.1),(.215,1.35),(.17,1.47),(.06,1.52)],22,sh),_c(sk,.055,.14,(0,0,1.53)),_s(sk,.145,(0,0,1.69),(.88,.95,1.12)),_s(hr,.152,(0,.025,1.74),(.93,.98,1.0))]
    P[-4].scale=(1,.68,1); return _norm(join(P))
def tower_(fog=None,lit=0): return _norm(tower(tower_mat(fog,lit)))
def eiffel(fog=None):
    m=M('iron',(.33,.20,.11),.55,.4,fog=fog); P=[]
    f=lambda z: 62*math.exp(-z/95)+1.2*(1-z/330)
    zs=np.linspace(0,300,26)
    for sx in(-1,1):
        for sy in(-1,1):
            for a,b in zip(zs[:-1],zs[1:]):
                w=max(1.6,9*math.exp(-a/110)); P.append(_limb(m,(sx*f(a),sy*f(a),a),(sx*f(b),sy*f(b),b),w*.55,w*.5))
    for i,(a,b) in enumerate(zip(zs[:-1],zs[1:])):
        for k in range(4):
            A=math.pi/2*k; R_=Matrix.Rotation(A,3,'Z')
            P+=[_limb(m,R_@Vector((-f(a),-f(a),a)),R_@Vector((f(b),-f(b),b)),.9,.9),_limb(m,R_@Vector((f(a),-f(a),a)),R_@Vector((-f(b),-f(b),b)),.9,.9)] if a>40 else []
    for z,h in((57,5),(115,4),(276,4)): P.append(_b(m,(f(z)+4,f(z)+4,h),(0,0,z)))
    P.append(_limb(m,(0,0,300),(0,0,330),1.6,.4)); return _norm(join(P))
def pyramid(fog=None):
    m=M('sand1',(.66,.50,.28),.9,fog=fog,bump=(9,.5,.02)); P=[]
    for i in range(28): w=1.15*(1-i/28)/1.46; P.append(_b(m,(w,w,.5/28),(0,0,(i+.5)/28)))
    return _norm(join(P))
def minar(fog=None):
    """Minar-e-Pakistan style tower"""
    m=M('marble',(.85,.80,.70),.5,fog=fog); P=[lathe([(9,0),(9,1.5),(7.5,1.6),(7.5,3),(3.6,3.2),(3.2,12),(2.6,30),(2.2,48),(2.9,50),(2.9,53),(2.0,53.2),(2.0,57),(2.3,58),(2.1,61),(1.2,64),(.25,66),(.12,70)],32,m)]
    for k in range(10):
        a=k*math.pi/5; q=lathe([(.1,0),(1.5,2),(1.9,6),(1.2,11),(.05,15)],8,m); q.scale=(.45,1,1); q.rotation_euler=(0,.28,a); q.location=(5.2*math.cos(a),5.2*math.sin(a),2); P.append(q)
        P.append(_limb(m,(3.2*math.cos(a),3.2*math.sin(a),10),(2.25*math.cos(a),2.25*math.sin(a),48),.28,.2))
    return _norm(join(P))
def mountain(fog=None,res=170):
    def cu(n,l,p):
        ge=n.new('ShaderNodeNewGeometry'); a=n.new('ShaderNodeSeparateXYZ'); l.new(ge.outputs['Normal'],a.inputs[0]); tc=n.new('ShaderNodeTexCoord'); b=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],b.inputs[0]); nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=9; nz.inputs['Detail'].default_value=8; l.new(tc.outputs['Object'],nz.inputs['Vector'])
        h=n.new('ShaderNodeMath'); h.operation='MULTIPLY_ADD'; l.new(nz.outputs[0],h.inputs[0]); h.inputs[1].default_value=.6; l.new(b.outputs[2],h.inputs[2]); mr=n.new('ShaderNodeMapRange'); l.new(h.outputs[0],mr.inputs[0]); mr.inputs[1].default_value=.80; mr.inputs[2].default_value=.95
        mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(mr.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(.17,.135,.12,1); mx.inputs[7].default_value=(.95,.97,1,1); l.new(mx.outputs[2],p.inputs['Base Color'])
    def h(x,y):
        r0=math.hypot(x,y); a=math.atan2(y,x); X=x+2.5*noise.noise(Vector((x*.09,y*.09,2))); Y=y+2.5*noise.noise(Vector((x*.09,y*.09,8)))
        q=min(1,r0/(31+4.5*(1+math.cos(3*a+.8+r0*.05))+6*noise.noise(Vector((math.cos(a)*1.3+5,math.sin(a)*1.3,.4))))); base=min(1,1.07*(1-q)**1.3) if q>.02 else 1.05*(1-q)**1.3
        rd=noise.ridged_multi_fractal(Vector((X*.055+3,Y*.055+1,.3)),.95,2.1,7,1,2)/2.4; e_=max(0,1-(max(abs(x),abs(y))/35)**8)
        return (80*base*(.62+.38*min(1,rd)*min(1,q*6)+(.38*(1-min(1,q*6))))+13*rd*min(1,q*2.2)*(1-q*.75)+3*rd)*e_
    return _norm(grid(res,res,70,70,h,mat('rockm',(.2,.17,.15),.9,fog=fog,bump=(30,.5,.01),custom=cu)))
def _meta(balls,m,res=.045):
    d=S.metaballs.new('mb'); d.resolution=res; d.render_resolution=res; d.threshold=.35; o=link(S.objects.new('mb',d))
    for (x,y,z,r) in balls: e=d.elements.new(); e.co=(x,y,z); e.radius=r
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=S.meshes.new_from_object(o.evaluated_get(dg)); S.objects.remove(o); q=link(S.objects.new('meta',me)); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return q
def _chain(p,q,r1,r2,n=8): return [tuple(lerp(a,b,i/(n-1)) for a,b in zip(p,q))+(lerp(r1,r2,i/(n-1)),) for i in range(n)]
def elephant(fog=None):   # faces -x
    m=M('eleph',(.33,.32,.33),.85,fog=fog,bump=(14,.4,.02)); iv=M('ivory',(.93,.88,.75),.35,fog=fog); ey=M('eye',(.01,.01,.01),.2,fog=fog)
    b=_chain((-.55,0,1.62),(.62,0,1.55),.95,.92,6)+_chain((-1.05,0,1.95),(-1.30,0,2.0),.62,.55,3)
    for x in(-.62,.68):
        for y in(-.36,.36): b+=_chain((x,y,1.2),(x,y,.16),.40,.33,7)
    b+=_chain((-1.6,0,1.75),(-1.82,0,1.1),.30,.22,6)+_chain((-1.82,0,1.05),(-1.80,0,.45),.21,.16,6)+_chain((-1.82,0,.40),(-2.0,0,.30),.16,.13,3)+_chain((1.2,0,1.7),(1.42,0,.95),.12,.08,7)
    P=[_meta(b,m)]
    for s in(-1,1):
        P.append(_s(m,1,(-.98,s*.62,1.85),(.36,.07,.52),(s*.35,0,.35*s))); P.append(_s(ey,.045,(-1.46,s*.33,2.08)))
        P.append(_limb(iv,(-1.52,s*.22,1.62),(-1.95,s*.27,1.38),.065,.03))
    return _norm(join(P))
def trex(fog=None):   # faces -x
    m=M('trex',(.13,.20,.04),.75,fog=fog,bump=(10,.6,.03)); w=M('tooth',(.95,.92,.8),.4,fog=fog); ey=M('eyeY',(1,.65,.05),.2,emit=.6,fog=fog)
    b=_chain((-.5,0,1.95),(.45,0,1.75),.72,.70,6)+_chain((.7,0,1.75),(2.9,0,1.85),.55,.12,14)+_chain((-.75,0,2.2),(-1.15,0,2.75),.52,.46,5)+_chain((-1.3,0,2.95),(-2.0,0,2.90),.46,.30,6)+_chain((-1.35,0,2.62),(-1.9,0,2.52),.26,.18,5)
    for s in(-1,1): b+=_chain((.15,s*.36,1.5),(-.12,s*.42,1.0),.50,.34,5)+_chain((-.1,s*.42,.95),(.25,s*.42,.48),.28,.19,5)+_chain((.25,s*.42,.45),(.05,s*.42,.12),.18,.18,4)+_chain((0,s*.42,.10),(-.35,s*.42,.08),.18,.14,4)+_chain((-.95,s*.34,1.85),(-1.12,s*.36,1.6),.14,.10,4)+_chain((-1.12,s*.36,1.58),(-1.28,s*.34,1.62),.10,.08,3)
    P=[_meta(b,m,.05)]
    for s in(-1,1):
        P.append(_s(ey,.055,(-1.52,s*.30,3.08)))
        for i in range(8): P.append(prim('cone',w,True,(-1.42-i*.085,s*(.27-.013*i),2.74),rot=(math.pi,0,0),vertices=8,radius1=.03,radius2=0,depth=.13))
    return _norm(join(P))
def whale(fog=None):
    m=M('bwhale',(.09,.20,.32),.45,fog=fog,bump=(5,.2,.02)); bl=M('belly',(.62,.72,.78),.5,fog=fog); P=[]
    o=lathe([(.02,-6),(.25,-5.4),(.5,-4),(.95,-2),(1.25,0),(1.35,2),(1.25,3.8),(.9,5.2),(.45,6),(.05,6.3)],28,m); o.scale=(1,1,1); o.rotation_euler=(0,-math.pi/2,0); P.append(o)
    for s in(-1,1): P+=[_s(m,1,(-1.9,s*1.6,-.55),(.45,1.1,.10),(0,0,s*.5)),_s(m,1,(6.0,s*.9,0),(.5,1.0,.08),(0,0,-s*.45))]
    P.append(prim('cone',m,True,(3.6,0,.75),(1,.25,1),(0,.5,0),vertices=12,radius1=.5,radius2=.05,depth=.8)); o=join(P); o.data.materials.append(bl); k=len(o.data.materials)-1
    for p in o.data.polygons:
        if p.normal.z<-.55 and p.center.x<2.5: p.material_index=k
    return _norm(o,1,'max')
def bird(fog=None):   # faces -x, wings open
    m=M('bird',(.75,.10,.05),.6,fog=fog); wg=M('birdw',(.10,.22,.60),.6,fog=fog); bl=M('birdb',(.95,.80,.55),.6,fog=fog); bk=M('beak',(.95,.50,.05),.4,fog=fog); ey=M('eye',(.01,.01,.01),.2,fog=fog)
    P=[_s(m,.5,(0,0,1),(1.35,.8,.8),(0,.25,0)),_s(bl,.42,(-.10,0,.90),(1.25,.82,.8),(0,.25,0)),_s(m,.34,(-.62,0,1.42)),_b(m,(.55,.16,.05),(.85,0,.86),(0,.25,0),bev=.03)]
    P.append(prim('cone',bk,True,(-1.0,0,1.38),1,(0,-math.pi/2,0),vertices=16,radius1=.10,radius2=.005,depth=.30))
    for s in(-1,1):
        P.append(_s(ey,.055,(-.80,s*.24,1.50))); P.append(_s(wg,.5,(.10,s*.78,1.38),(.62,1.35,.10),(s*.55,0,0))); P.append(_limb(bk,(0,s*.15,.62),(.02,s*.17,.22),.03,.025)); P.append(_b(bk,(.12,.05,.02),(-.05,s*.17,.2),bev=.01))
    return _norm(join(P))
def shark(fog=None):
    m=M('shark',(.22,.27,.32),.45,fog=fog); bl=M('belly2',(.8,.83,.85),.5,fog=fog); ey=M('eye',(.01,.01,.01),.2,fog=fog)
    o=lathe([(.02,-3.2),(.12,-2.9),(.2,-2.2),(.5,-.8),(.62,.4),(.55,1.5),(.35,2.3),(.05,2.9)],24,m); o.rotation_euler=(0,-math.pi/2,0); P=[o]
    def fin(pts): 
        q=mesh('fin',pts,[(0,1,2,3)],m); z=q.modifiers.new('s','SOLIDIFY'); z.thickness=.07; z.offset=0; bpy.context.view_layer.objects.active=q; bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.ops.object.modifier_apply(modifier='s'); P.append(q)
    fin([(-.3,0,.5),(.5,0,.45),(.75,0,1.25),(.45,0,1.2)]); fin([(2.6,0,.05),(3.0,0,.0),(3.75,0,1.25),(3.45,0,1.15)]); fin([(2.7,0,.05),(3.0,0,0),(3.45,0,-.75),(3.2,0,-.7)])
    for s in(-1,1): fin([(-.7,s*.45,-.2),(.1,s*.45,-.2),(.65,s*1.5,-.45),(.35,s*1.5,-.45)]); P.append(_s(ey,.05,(-2.2,s*.33,.12)))
    o=join(P); o.data.materials.append(bl); k=len(o.data.materials)-1
    for p in o.data.polygons:
        if p.normal.z<-.35 and p.center.z<0 and abs(p.center.y)<.62: p.material_index=k
    return _norm(o,1,'max')
def car(fog=None,col=(.85,.03,.02)):
    P=[];red=M('car%s'%(col,),col,.18,.3,fog=fog,spec=.8);gl=M('gls',(.02,.04,.06),.05,fog=fog,spec=1);bk=M('tyre',(.02,.02,.02),.8,fog=fog);ch=M('chr',(.8,.8,.82),.2,1,fog=fog);lp=M('lamp',(1,.9,.6),.3,emit=4,fog=fog);tl=M('tl',(1,.02,.01),.3,emit=3,fog=fog)
    P+=[_b(red,(1.85,.92,.38),(0,0,.95),bev=.18),_b(gl,(1.25,.84,.36),(-.15,0,1.62),bev=.09,taper=(.68,.84)),_b(red,(.82,.70,.05),(-.15,0,1.99),bev=.04)]
    for sx in(-1,1):
        for sy in(-1,1): P+=[_c(bk,.45,.32,(sx*1.12,sy*.86,.45),(math.pi/2,0,0)),_c(ch,.24,.03,(sx*1.12,sy*1.03,.45),(math.pi/2,0,0),16)]
        P+=[_s(lp,1,(1.80,sx*.6,1.02),(.10,.2,.13)),_s(tl,1,(-1.80,sx*.6,1.02),(.10,.2,.1))]
    return _norm(join(P))
def bus(fog=None):
    y=M('busc',(.95,.55,.03),.35,fog=fog);gl=M('gls',(.02,.04,.06),.05,fog=fog,spec=1);bk=M('tyre',(.02,.02,.02),.8,fog=fog);lp=M('lamp',(1,.9,.6),.3,emit=4,fog=fog); P=[_b(y,(5.5,1.25,1.3),(0,0,1.85),bev=.2)]
    for s in(-1,1):
        for i in range(7): P.append(_b(gl,(.6,.03,.42),(-4.4+i*1.42,s*1.25,2.35),bev=.02))
        for x in(-3.6,3.4): P.append(_c(bk,.55,.35,(x,s*1.05,.55),(math.pi/2,0,0)))
        P.append(_s(lp,.2,(5.48,s*.85,1.1),(.4,1,1)))
    P.append(_b(gl,(.03,1.05,.55),(5.5,0,2.3))); return _norm(join(P))
def plane(fog=None):   # nose -x
    w=M('planew',(.92,.93,.95),.3,fog=fog); r=M('planer',(.02,.32,.18),.35,fog=fog); g=M('eng',(.35,.37,.4),.3,.7,fog=fog); gl=M('gls',(.02,.04,.06),.05,fog=fog)
    o=lathe([(.05,-35),(.8,-33),(2,-28),(3.1,-18),(3.2,0),(3.2,20),(2.9,27),(1.8,32),(.1,35)],26,w); o.rotation_euler=(0,-math.pi/2,0); P=[o]
    def wing(pts,m,t=.7): q=mesh('w',[(x,y,z+t/2) for x,y,z in pts]+[(x,y,z-t/2) for x,y,z in pts],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m); P.append(q)
    for s in(-1,1):
        wing([(-8,s*2,-1.2),(6,s*2,-1.2),(15,s*32,1.8),(11,s*32,1.8)],w); wing([(26,s*1,1),(32,s*1,1),(36,s*11,2),(33,s*11,2)],w,.4); P+=[_c(g,1.7,5.5,(-4,s*10.5,-2.7),(0,math.pi/2,0)),_b(gl,(.8,.3,.35),(-31.2,s*.75,1.0))]
        for i in range(24): P.append(_b(gl,(.38,.06,.5),(-24+i*2,s*3.1,.9)))
    q=mesh('t',[(24,.3,2),(33,.3,2),(37,.3,13),(32,.3,13),(24,-.3,2),(33,-.3,2),(37,-.3,13),(32,-.3,13)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],r); P.append(q); return _norm(join(P),1,'max')
def rocket(fog=None):
    w=M('rk',(.9,.91,.93),.35,fog=fog); bk=M('rkb',(.06,.06,.07),.5,fog=fog); r=M('rkr',(.85,.08,.04),.4,fog=fog); P=[lathe([(4.5,0),(4.5,70),(4.5,95),(4.2,103),(3.2,111),(1.6,118),(.1,121)],32,w),_c(bk,4.55,4,(0,0,68)),_c(bk,4.55,2,(0,0,36)),_c(r,4.56,6,(0,0,88))]
    for k in range(4): a=k*math.pi/2+.4; P.append(_b(bk,(3.2,.3,6),(6.5*math.cos(a),6.5*math.sin(a),6),(0,0,a),taper=(.35,1)))
    for k in range(5): a=k*1.257; P.append(prim('cone',bk,True,(2.4*math.cos(a),2.4*math.sin(a),-1.2),vertices=16,radius1=1.3,radius2=.7,depth=3))
    return _norm(join(P))
def house(fog=None,col=(.85,.62,.35)):
    w=M('hs%s'%(col,),col,.85,fog=fog); r=M('roof',(.45,.10,.06),.7,fog=fog); gl=M('winl',(1,.75,.35),.3,emit=.5,fog=fog); d=M('door',(.25,.12,.05),.6,fog=fog)
    P=[_b(w,(4,3.2,2.2),(0,0,2.2)),mesh('rf',[(-4.6,-3.8,4.3),(4.6,-3.8,4.3),(4.6,3.8,4.3),(-4.6,3.8,4.3),(-4.6,0,7),(4.6,0,7)],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(3,2,1,0)],r),_b(d,(.6,.06,1.15),(0,-3.22,1.15)),_b(r,(.4,.4,1.2),(2.4,1.2,6.6))]
    for x in(-2.4,2.4): P.append(_b(gl,(.75,.06,.65),(x,-3.22,2.4)))
    return _norm(join(P))
def tree(fog=None):
    b=M('bark',(.18,.10,.05),.9,fog=fog); g=M('leaf',(.06,.30,.05),.8,fog=fog,bump=(6,.8,.1)); P=[_limb(b,(0,0,0),(0,0,4.5),.45,.25)]; r=random.Random(4)
    for i in range(11): P.append(prim('ico_sphere',g,True,(r.uniform(-1.7,1.7),r.uniform(-1.7,1.7),r.uniform(4.2,7.4)),r.uniform(1.1,1.9),subdivisions=2,radius=1))
    return _norm(join(P))
def ship(fog=None):
    P=[];rd=M('hullr',(.45,.04,.03),.5,fog=fog);bk=M('hullb',(.03,.05,.09),.4,fog=fog);w=M('shw',(.92,.92,.9),.4,fog=fog);gl=M('gls',(.02,.04,.06),.05,fog=fog); n=20
    st=[[(x:=-100+200*i/(n-1),-(b:=14*(1-max(0,(x-40)/60)**2)*(1-.25*max(0,(-x-70)/30))),18+4*max(0,x/100)**3),(x,-b*.9,4),(x,0,0),(x,b*.9,4),(x,b,18+4*max(0,x/100)**3)] for i in range(n)]
    o=mesh('h',[p for a in st for p in a],[(i*5+k,(i+1)*5+k,(i+1)*5+(k+1)%5,i*5+(k+1)%5) for i in range(n-1) for k in range(5)]+[(4,3,2,1,0)],bk); o.data.materials.append(rd)
    for p in o.data.polygons: p.material_index=1 if p.center.z<6 else 0
    P=[o]
    for i,(l,wd) in enumerate(((62,11.5),(56,10.5),(48,9.5),(38,8))): P+=[_b(w,(l,wd,2.2),(-14,0,21+i*4.4)),_b(gl,(l+.1,wd+.1,.6),(-14,0,21.4+i*4.4))]
    for x in(-40,-10): P.append(_c(rd,4,12,(x,0,44),(0,-.15,0)))
    return _norm(join(P),1,'max')
def ball(fog=None):
    a=M('bw',(.92,.92,.92),.4,fog=fog); b=M('bb',(.03,.03,.03),.4,fog=fog); o=prim('ico_sphere',a,True,subdivisions=5,radius=.5); o.data.materials.append(b)
    V=[Vector(v).normalized() for v in [(0,s*1,t*1.618) for s in(-1,1) for t in(-1,1)]+[(s*1,t*1.618,0) for s in(-1,1) for t in(-1,1)]+[(t*1.618,0,s*1) for s in(-1,1) for t in(-1,1)]]
    for p in o.data.polygons: p.material_index=1 if max(p.center.normalized().dot(v) for v in V)>.945 else 0
    return _norm(o)
def icecube(fog=None): return _norm(_b(M('ice',(.70,.90,1),.08,fog=fog,bump=(2,.3,.1),emit=.12,alpha=.72,spec=1),(1,1,1),bev=.16))
def coin(fog=None):
    g=M('gold',(1,.62,.12),.22,.9,fog=fog); P=[_c(g,1,.16,rot=(math.pi/2,0,0),v=48),prim('torus',g,True,rot=(math.pi/2,0,0),major_radius=.93,minor_radius=.09,major_segments=48,minor_segments=8)]; return _norm(join(P))
def volcano(fog=None):
    def f(x,y):
        r=math.hypot(x,y); h=max(0,1-r/1.0)**1.4; rim=.62; return min(h,rim-(max(0,.10-(h-rim))*0)) if h<rim else rim-min(.16,(h-rim)*1.4)
    m=M('volc',(.13,.09,.08),.95,fog=fog,bump=(9,.7,.03)); lv=M('lava',(1,.22,.02),.5,emit=7,fog=fog); o=grid(110,110,2.1,2.1,lambda x,y:f(x,y)+.035*fbm(x*4,y*4),m); q=prim('cylinder',lv,True,(0,0,.50),vertices=30,radius=.20,depth=.03); return _norm(join([o,q]))
# ---- planets: radius .5, centre at z=.5
def _tex(n,f,cs='sRGB'): t=n.new('ShaderNodeTexImage'); t.image=S.images.load(os.path.join(T,f),check_existing=True); t.image.colorspace_settings.name=cs; return t
def sphere(m,seg=96): 
    o=prim('uv_sphere',m,True,segments=seg,ring_count=seg//2,radius=.5)
    for v in o.data.vertices: v.co.z+=.5
    return o
def earth(fog=None,state='normal'):
    def cu(n,l,p):
        t=_tex(n,'earth-blue-marble.jpg'); w=_tex(n,'earth-water.png','Non-Color'); b=_tex(n,'earth-topology.png','Non-Color'); nt=_tex(n,'earth-night.jpg')
        bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.012; l.new(b.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],p.inputs['Normal'])
        hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=1.15; hs.inputs['Value'].default_value=1.9; l.new(t.outputs[0],hs.inputs['Color'])
        def mixto(src,col,fac):
            x=n.new('ShaderNodeMix'); x.data_type='RGBA'; l.new(src,x.inputs[6]); x.inputs[7].default_value=(*col,1); 
            if isinstance(fac,(int,float)): x.inputs[0].default_value=fac
            else: l.new(fac,x.inputs[0])
            return x.outputs[2]
        c=hs.outputs[0]; nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=7; nz.inputs['Detail'].default_value=9; mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.42; mr.inputs[2].default_value=.58; l.new(nz.outputs[0],mr.inputs[0])
        if state=='frozen': c=mixto(mixto(c,(.42,.62,.85),.62),(.80,.90,1),mr.outputs[0])
        if state=='burnt':
            c=mixto(mixto(c,(.10,.05,.03),.85),(.35,.10,.03),mr.outputs[0]); m2=n.new('ShaderNodeMapRange'); m2.inputs[1].default_value=.60; m2.inputs[2].default_value=.72; m2.inputs[4].default_value=6; l.new(nz.outputs[0],m2.inputs[0]); l.new(m2.outputs[0],p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value=(1,.2,.02,1)
        elif state=='dry': c=mixto(c,(.42,.28,.15),w.outputs[0])
        elif state=='flooded': c=mixto(c,(.02,.12,.28),.88)
        elif state=='dark': c=mixto(c,(0,0,.01),.96); l.new(nt.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1.4
        l.new(c,p.inputs['Base Color'])
    o=sphere(mat('earth_'+state,(.1,.3,.6),.45,fog=fog,custom=cu),128)
    if state in('normal','dark','flooded'):
        def cc(n,l,p):
            t=_tex(n,'clouds.png'); x=n.new('ShaderNodeMath'); x.operation='MULTIPLY'; x.inputs[1].default_value=.75 if state!='dark' else .1; l.new(t.outputs[1],x.inputs[0]); l.new(x.outputs[0],p.inputs['Alpha'])
        c=sphere(mat('clouds',(1,1,1),1,fog=fog,custom=cc),96)
        for v in c.data.vertices: v.co=(v.co-Vector((0,0,.5)))*1.012+Vector((0,0,.5))
        o=join([o,c])
    return o
def atmosphere(col=(.25,.55,1),s=1.0): 
    a=prim('uv_sphere',None,True,segments=64,ring_count=32,radius=.525); m=S.materials.new('atm'); m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear(); f=n.new('ShaderNodeLayerWeight');f.inputs[0].default_value=.5; r=n.new('ShaderNodeValToRGB'); E_=r.color_ramp.elements; E_[0].position=.0;E_[0].color=(0,0,0,1);E_[1].position=1;E_[1].color=(0,0,0,1)
    k=E_.new(.74);k.color=(.75,.75,.75,1);k=E_.new(.35);k.color=(.03,.03,.03,1); l.new(f.outputs['Facing'],r.inputs[0]); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); q=n.new('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=s; l.new(r.outputs[0],q.inputs[0]); l.new(q.outputs[0],e.inputs[1]); t=n.new('ShaderNodeBsdfTransparent'); ad=n.new('ShaderNodeAddShader'); o=n.new('ShaderNodeOutputMaterial'); l.new(e.outputs[0],ad.inputs[0]);l.new(t.outputs[0],ad.inputs[1]);l.new(ad.outputs[0],o.inputs[0])
    a.data.materials.append(m)
    for v in a.data.vertices: v.co.z+=.5
    a.visible_shadow=False; return a
def moon(fog=None):
    def cu(n,l,p):
        t=_tex(n,'lunar_surface.jpg'); b=_tex(n,'lunar_bumpmap.jpg','Non-Color'); g=n.new('ShaderNodeGamma'); g.inputs[1].default_value=1.1; l.new(t.outputs[0],g.inputs[0]); l.new(g.outputs[0],p.inputs['Base Color']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.01; l.new(b.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],p.inputs['Normal'])
    return sphere(mat('moon',(.5,.5,.5),.95,fog=fog,custom=cu))
def _noiseplanet(name,cols,scale,bands=None,rough=.9,emit=0):
    def cu(n,l,p):
        tc=n.new('ShaderNodeTexCoord'); nz=n.new('ShaderNodeTexNoise'); nz.inputs['Detail'].default_value=10; nz.inputs['Scale'].default_value=scale; mp=n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],nz.inputs['Vector']); f=nz.outputs[0]
        if bands:
            mp.inputs['Scale'].default_value=(.6,.6,bands); nz.inputs['Distortion'].default_value=.35
        r=n.new('ShaderNodeValToRGB'); E_=r.color_ramp.elements
        while len(E_)<len(cols): E_.new(.5)
        for i,(e,c) in enumerate(zip(E_,cols)): e.position=.33+.34*i/(len(cols)-1); e.color=(*c,1)
        l.new(f,r.inputs[0]); l.new(r.outputs[0],p.inputs['Base Color']); l.new(r.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=emit
    return sphere(mat(name,(.5,.5,.5),rough,custom=cu))
def mars(fog=None): return _noiseplanet('mars',[(.16,.05,.025),(.45,.15,.06),(.62,.25,.10),(.78,.42,.22)],3.5)
def venus(fog=None): return _noiseplanet('venus',[(.55,.33,.12),(.80,.58,.28),(.92,.78,.50)],2.2,4)
def jupiter(fog=None): return _noiseplanet('jup',[(.32,.16,.08),(.70,.45,.28),(.88,.74,.58),(.60,.32,.18),(.92,.84,.72)],2.6,11)
def saturn(fog=None):
    o=_noiseplanet('sat',[(.62,.48,.28),(.82,.68,.44),(.90,.80,.58)],2.2,12); m=mat('ring',(.78,.68,.52),.9,emit=.08); P=[o]
    for a,b in((.62,.76),(.775,.93),(.955,1.12)):
        n=120; P.append(mesh('r',[(r*math.cos(t),r*math.sin(t),.5) for r in(a,b) for t in np.linspace(0,2*math.pi,n,False)],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m))
    return join(P)
def sun(fog=None): return _noiseplanet('sun',[(.75,.10,.0),(1,.32,.02),(1,.62,.10),(1,.85,.35)],7,emit=1.25)
def blackhole(fog=None):
    k=S.materials.new('bh'); k.use_nodes=True; k.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1); k.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
    o=sphere(k)
    for v in o.data.vertices: v.co=(v.co-Vector((0,0,.5)))*.55+Vector((0,0,.5))
    def cu(n,l,p):
        tc=n.new('ShaderNodeTexCoord'); g=n.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=5; g.inputs['Detail'].default_value=6; g.inputs['Distortion'].default_value=2; l.new(tc.outputs['Object'],g.inputs['Vector']); r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[0].color=(.5,.06,.0,1); r.color_ramp.elements[1].position=.65; r.color_ramp.elements[1].color=(1,.72,.32,1); l.new(g.outputs[0],r.inputs[0]); l.new(r.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=5
    m=mat('disk',(0,0,0),1,custom=cu); P=[o]; n=140; nr=10; rs=np.linspace(.36,.95,nr); V=[(r*math.cos(t),r*math.sin(t),.5+.012*math.sin(3*t+r*9)) for r in rs for t in np.linspace(0,2*math.pi,n,False)]
    P.append(mesh('dk',V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(nr-1) for i in range(n)],m,True)); q=prim('torus',m,True,(0,0,.5),rot=(math.pi/2,0,0),major_radius=.335,minor_radius=.022,major_segments=90,minor_segments=10); P.append(q); return join(P)
def asteroid(fog=None):
    o=prim('ico_sphere',M('ast',(.20,.17,.15),.95,fog=fog,bump=(5,.9,.05)),True,subdivisions=5,radius=.5)
    for v in o.data.vertices: v.co*=1+.32*noise.noise(v.co*2.3)+.12*noise.noise(v.co*7)
    return _norm(o)
# name -> (maker, real size in metres, 'h' height | 'l' length | 'd' diameter, Urdu name)
OBJ=dict(person=(person,1.7,'h'),bird=(bird,.25,'h'),burj_khalifa=(tower_,828,'h'),eiffel_tower=(eiffel,330,'h'),pyramid=(pyramid,139,'h'),minar_e_pakistan=(minar,70,'h'),mountain=(mountain,8849,'h'),elephant=(elephant,3.2,'h'),trex=(trex,4,'h'),blue_whale=(whale,30,'l'),shark=(shark,5,'l'),car=(car,1.5,'h'),bus=(bus,3.2,'h'),airplane=(plane,70,'l'),rocket=(rocket,121,'h'),house=(house,7,'h'),tree=(tree,10,'h'),ship=(ship,350,'l'),football=(ball,.22,'d'),ice_cube=(icecube,.03,'h'),gold_coin=(coin,.03,'d'),volcano=(volcano,3000,'h'),asteroid=(asteroid,10000,'d'),
 earth=(earth,12742e3,'d'),moon=(moon,3474e3,'d'),mars=(mars,6779e3,'d'),venus=(venus,12104e3,'d'),jupiter=(jupiter,139820e3,'d'),saturn=(saturn,116460e3,'d'),sun=(sun,1392700e3,'d'),black_hole=(blackhole,0,'d'))
PLANETS={'earth','moon','mars','venus','jupiter','saturn','sun','black_hole'}
