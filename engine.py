"""Scene templates for automatic 3D fact shorts.  Every template: f(s,cam,D,p) -> up(t) -> list of labels
label = dict(t=text,x=0..1,y=0..1 (top-down),k='pill'|'big'|'hud')"""
import sys,json,time
from objects import *
from objects import _b,_s,_c,_limb
from bpy_extras.object_utils import world_to_camera_view as w2c
RR=random.Random
def proj(p): 
    bpy.context.view_layer.update(); s=bpy.context.scene; c=w2c(s,s.camera,Vector(p)); return c.x,1-c.y,c.z
def lab(t,p,k='pill',dy=0):
    x,y,z=proj(p)
    return [dict(t=str(t),x=min(.80,max(.20,x)),y=min(.62,max(.12,y+dy)),k=k)] if t and z>0 and -.1<x<1.1 and -.15<y<1.1 else []
def num(v): return f'{v:,.0f}' if abs(v)>=10 or v==int(v) else f'{v:.1f}'
def counter(c,u):
    if not c: return []
    a,b=float(c.get('from',0)),float(c['to']); u=ease(min(1,u*1.25)); v=a*(b/a)**u if a>0 and b>0 and max(a,b)/min(a,b)>50 else lerp(a,b,u)
    return [dict(t=f"{num(v)} {c.get('unit','')}".strip(),x=.5,y=.135,k='hud')]
def make(name,fog=None,**k): f=OBJ[name][0]; return f(fog,**k) if name not in PLANETS else f(**k)
def inst(o): return link(S.objects.new(o.name,o.data))
def dims(o): bpy.context.view_layer.update(); return o.dimensions
def width(o,rot=0):
    P=[(v.co.x*math.cos(rot)-v.co.y*math.sin(rot)) for v in o.data.vertices]; return max(P)-min(P)
FACE=dict(elephant=.45,trex=.4,blue_whale=.35,shark=.35,airplane=.4,car=-.6,bus=-.5,ship=.35,person=0,house=.35,burj_khalifa=.3,pyramid=.6,mountain=.6,volcano=.4)
SMALLLIFT={'blue_whale','shark','airplane'}
# ---------------- environments
def env(kind,U=1.0,ground=True):
    """U = typical size of the subject in scene units"""
    r=RR(3)
    if kind=='space':
        f=Fog((0,0,0),(0,0,0),(0,0,0),0); w=bpy.context.scene.world.node_tree; n=w.nodes; t=n.new('ShaderNodeTexEnvironment'); t.image=S.images.load(os.path.join(T,'night-sky.png'),check_existing=True); bg=n.new('ShaderNodeBackground'); bg.inputs[1].default_value=1.5; w.links.new(t.outputs[0],bg.inputs[0])
        lp=n.new('ShaderNodeLightPath'); am=n.new('ShaderNodeBackground'); am.inputs[0].default_value=(.25,.4,.8,1); am.inputs[1].default_value=.10; mx=n.new('ShaderNodeMixShader'); w.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); w.links.new(am.outputs[0],mx.inputs[1]); w.links.new(bg.outputs[0],mx.inputs[2]); w.links.new(mx.outputs[0],[q for q in n if q.type=='OUTPUT_WORLD'][0].inputs[0])
        f.sun=light('SUN',5.5,(1,.96,.9),(-6,-7,4),(0,0,0),angle=.01); return f
    P=dict(day=((.03,.20,.80),(.38,.72,1),(.3,.62,.9),(.10,.27,.05),4.5,(1,.92,.78)),desert=((.05,.26,.75),(.85,.72,.52),(.8,.62,.4),(.62,.40,.18),5,(1,.85,.62)),snow=((.10,.28,.62),(.72,.84,.95),(.7,.8,.9),(.80,.88,.96),3,(.85,.93,1)),night=((.002,.006,.03),(.012,.03,.09),(.01,.02,.05),(.03,.06,.05),.35,(.45,.6,1)),sunset=((.05,.08,.35),(1,.36,.10),(.7,.25,.12),(.16,.12,.05),4,(1,.5,.22)))[kind]
    f=Fog(P[0],P[1],P[2],.10/U/6); f.bg.inputs[1].default_value=.9; f.sun=light('SUN',P[4],P[5],(-40,-45,60),(0,0,0),angle=.03)
    if ground:
        def gc(n,l,q):
            tc=n.new('ShaderNodeTexCoord'); a=n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=1.1/U; a.inputs['Detail'].default_value=9; l.new(tc.outputs['Object'],a.inputs['Vector']); rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=.38; e[1].position=.64; e[0].color=(*[c*.55 for c in P[3]],1); e[1].color=(*[min(1,c*1.35+.02) for c in P[3]],1); l.new(a.outputs[0],rp.inputs[0]); l.new(rp.outputs[0],q.inputs['Base Color'])
        g=mat('grd',P[3],.95,fog=f,bump=(6/U,.6,.05*U),custom=gc); f.ground=grid(120,120,60*U,60*U,lambda x,y: max(0,math.hypot(x,y)/U-7)*.10*U*(.5+.5*fbm(x*.10/U,y*.10/U)) if y>0 else 0,g)
    if kind in('day','desert','sunset','snow'):
        cm=mat('cloud',(1,1,1),1,emit=.25,fog=f)
        for i in range(8):
            cx,cy,cz=(-1)**i*r.uniform(1,14)*U,r.uniform(16,26)*U,r.uniform(3,15)*U
            for k in range(8): prim('ico_sphere',cm,subdivisions=3,radius=1,loc=(cx+r.uniform(-1.7,1.7)*U,cy+r.uniform(-.5,.5)*U,cz+r.uniform(-.2,.35)*U),scale=(r.uniform(.7,1.3)*U,.7*U,r.uniform(.35,.62)*U))
    return f
# ---------------- 1 compare real sizes
def compare(s,cam,D,p):
    it=[i for i in p['items'] if i['obj'] in OBJ][:5]; planets=all(i['obj'] in PLANETS for i in it); f=env('space' if planets else p.get('env','day'),1.0*20); f_=None if planets else f
    real=[float(i.get('size_m') or OBJ[i['obj']][1]) for i in it]; mx=max(real); L=[];x=0
    for i,r in zip(it,real):
        o=make(i['obj'],f_); k=20*max(r/mx,.012); rot=FACE.get(i['obj'],0); w=width(o,rot)*k; x+=w/2+(.0 if not L else max(1.0,.10*(w+L[-1][2]))); o.scale=(k,)*3; o.rotation_euler=(0,0,rot); d=dims(o); h=max(v.co.z for v in o.data.vertices)*k; o.location=(x,0,10-h/2 if planets else -.035*h*(i['obj'] in('volcano','mountain'))); L.append((o,x,w,h,o.location.z)); x+=w/2
    n=len(L); st=D*.82/n
    A=W_=1080/1920
    def fr(i):
        o,x,w,h,z=L[i]; return Vector((x,0,z+h*.55)),max(h*1.75,w*1.25/A)
    allw=(L[0][1]-L[0][2]/2+L[-1][1]+L[-1][2]/2)/2; tw=L[-1][1]+L[-1][2]/2-L[0][1]+L[0][2]/2; end=(Vector((allw,0,max(l[4]+l[3]*.5 for l in L))),max(tw*1.12/A,max(l[3] for l in L)*1.7))
    def up(t):
        i=min(n-1,int(t/st)); u=ease((t-i*st)/(st*.45)); a=fr(max(0,i-1)); b=fr(i); c=a[0].lerp(b[0],u); H=math.exp(lerp(math.log(a[1]),math.log(b[1]),u))
        k=ease((t-D*.84)/(D*.13)); c=c.lerp(end[0],k); H=math.exp(lerp(math.log(H),math.log(end[1]),k)); H*=1.04-.05*(t/D)
        d=H/(36/35)*.98; look(cam,c+Vector((-.10*d,-d,.16*d)),c+Vector((0,0,-.05*H)),35)
        for (o,x,w,h,z),j in zip(L,range(n)): 
            if planets: o.rotation_euler=(0.2,0,t*.35+j)
        return [q for j,(o,x,w,h,z) in enumerate(L) if j==i or k>.6 for q in lab(it[j].get('label'),(x,0,z+h),dy=-.045 if k<.6 else -.03-.05*(j%2))]
    return up
# ---------------- 2 stack to a target
def stack(s,cam,D,p):
    n=int(max(2,min(30,p.get('count',5)))); f=env(p.get('env','day'),20); o=make(p['obj'],f); h=max(v.co.z for v in o.data.vertices); k=60/(n*h); rot=FACE.get(p['obj'],0); T_=[o]+[inst(o) for _ in range(n-1)]
    g=None
    if p.get('target') in OBJ and p['target'] not in PLANETS: g=make(p['target'],f); gh=max(v.co.z for v in g.data.vertices); g.scale=(60/gh,)*3; gw=width(g,.4)*60/gh; g.rotation_euler=(0,0,.4); g.location=(gw/2+width(o,rot)*k/2+4,12,0)
    span=D*.62; x0=(g.location.x*.5 if g else 0); W_=(gw+width(o,rot)*k+8) if g else 10
    def up(t):
        c=0
        for i,q in enumerate(T_):
            a=(t-.1-i*span/n)/.2; q.hide_render=a<=0
            if a>0: c=i+1; b=clamp(a); b=1+2.2*(b-1)**3+1.2*(b-1)**2; q.scale=(k,k,k*max(.02,b)); q.location=(0,0,i*k*h); q.rotation_euler=(0,0,rot)
        u=clamp(t/(span+.1)); z=lerp(k*h*.6,58,u); z2=ease((t-span*.82)/(D*.24)); H=lerp(max(16,k*h*2.4),max(98,W_*1.2*16/9),z2); d=H*.98; a=-.3+.2*t/D; cx=lerp(0,x0,z2)
        look(cam,(cx+d*math.sin(a),-d*math.cos(a),lerp(z,34,z2)+.12*d),(cx,0,lerp(z,27,z2)),35)
        return [dict(t=f'×{c}',x=.5,y=.14,k='big')]+(lab(p.get('label'),(g.location.x if g else 0,0,60),dy=-.03) if z2>.6 else [])
    return up
# ---------------- 3 ocean surface: drop / float
def ocean(s,cam,D,p):
    f=Fog((.03,.20,.80),(.38,.72,1),(.3,.62,.9),.0006); f.bg.inputs[1].default_value=.9; light('SUN',4.5,(1,.92,.78),(60,-60,80),(0,0,0),angle=.02)
    o=make(p['obj'],f if p['obj'] not in PLANETS else None); P=[v.co for v in o.data.vertices]; h=max(v.z for v in P); w=width(o,FACE.get(p['obj'],0)); k=min(70/h,62/w); o.scale=(k,)*3; h*=k; w*=k; rot=FACE.get(p['obj'],0)
    wm=mat('sea',(.004,.09,.17),.08,0,fog=f,bump=(.35,.35,1.2),spec=.8); sea=prim('plane',wm,size=1); md=sea.modifiers.new('o','OCEAN'); md.geometry_mode='GENERATE'; md.repeat_x=md.repeat_y=4; md.resolution=md.viewport_resolution=14; md.spatial_size=60; md.size=2.2; md.wave_scale=1.5; md.choppiness=1.1; md.wind_velocity=11; md.random_seed=3; sea.location=(-264,-130,0); prim('plane',wm,size=6000,loc=(0,0,-1.2)); r=RR(5)
    fm=mat('foam',(.93,.98,1),.6,emit=.35,fog=f); dr=[]; base=prim('ico_sphere',fm,subdivisions=2,radius=1).data; S.objects.remove(bpy.context.object); act=p.get('action','drop'); R0=max(5,w*.42)
    if act=='drop':
        for i in range(900): dr.append((link(S.objects.new('d',base)),r.random()*6.283,r.uniform(3,17),abs(r.gauss(1,.33))*r.uniform(14,50),r.uniform(.12,.6),r.uniform(0,.35)))
    ring=prim('torus',fm,major_radius=1,minor_radius=.12,major_segments=90,minor_segments=10)
    for v in ring.data.vertices: v.co*=1+.10*noise.noise(v.co*4)
    t0=D*.35; z0=38; ti=t0+math.sqrt(2*z0/62)
    def up(t):
        md.time=1+t*1.3; u=t-ti; ring.hide_render=act!='drop' or u<=0
        if act=='drop':
            z=z0+.8*math.sin(t*2) if t<t0 else (z0-.5*62*(t-t0)**2 if u<0 else -u*max(22,h*.6)); o.location=(0,0,z); o.rotation_euler=(0,0,rot+t*.1)
            if u>0: ring.location=(0,0,.4); ring.scale=(R0+20*u,R0+20*u,max(1,9*math.exp(-3*u)))
            for q,a,vr,vz,sz,dl in dr:
                w_=u-dl*.6; q.hide_render=w_<=0
                if w_>0: zz=vz*w_-19*w_*w_; q.hide_render=zz<-1; q.location=((R0+vr*w_)*math.cos(a),(R0+vr*w_)*math.sin(a),zz); q.scale=(sz,sz,sz*1.25)
        else: o.location=(0,0,-.22*h+.9*math.sin(t*1.6)); o.rotation_euler=(.04*math.sin(t*1.3),.05*math.sin(t*1.7),rot+.1*t)
        sh=1.3*math.exp(-3*u) if (act=='drop' and u>0) else 0; look(cam,(18-3*t/D+sh*math.sin(t*50),-150+12*t/D,10+sh*math.sin(t*63)),(0,0,36+2*math.sin(t)),25)
        return counter(p.get('counter'),t/D)+(lab(p.get('label'),(0,0,o.location.z+h),dy=-.045) if u<0 or act!='drop' else [])
    return up
# ---------------- 4 sinking / diving
def dive(s,cam,D,p):
    a_m=float(p.get('from_m',0)); b_m=float(p.get('to_m',1000)); f=Fog((.25,.85,.95),(.03,.42,.62),(.005,.12,.3),.006); sun=light('SUN',3,(.75,.95,1),(20,-30,100),(0,0,0),angle=.3); spot=light('AREA',26000,(.8,.93,1),(-26,-40,20),(4,46,-10),size=30)
    big={'burj_khalifa'}; o=make(p['obj'],f) if p['obj']!='burj_khalifa' else tower_(f,1.0); lit=[n for m in o.data.materials for n in m.node_tree.nodes if n.name=='LIT']; h=max(v.co.z for v in o.data.vertices); rot=FACE.get(p['obj'],0); k=min(64/h,58/width(o,rot)); o.scale=(k,)*3; h*=k
    r=RR(2); fm=[mat('f%d'%i,c,.35,.2,fog=f) for i,c in enumerate([(.95,.5,.05),(.8,.85,.9),(.95,.85,.1)])]; fb=[fish(m) for m in fm]; sch=[]
    for i in range(110 if a_m<900 else 0): q=link(S.objects.new('fi',fb[i%3].data)); sch.append((q,i%3,r.gauss(0,11),r.gauss(0,8),r.gauss(0,8),r.uniform(1,1.9),r.random()*6))
    for q in fb: q.location=(0,0,9999)
    m=mat('snow',(.8,.9,1),1,emit=.35,fog=f); base=prim('ico_sphere',m,subdivisions=1,radius=1).data; S.objects.remove(bpy.context.object); sn=[]
    for i in range(260): q=link(S.objects.new('s',base)); q.scale=(r.uniform(.07,.22),)*3; sn.append((q,r.uniform(-38,38),r.uniform(-20,80),r.uniform(0,110),r.uniform(.5,1.4),r.random()*6))
    def up(t):
        u=ease(min(1,t/D*1.2)); dm=lerp(a_m,b_m,u); k1=clamp(dm/330); k2=clamp((dm-250)/500)
        f.set(*[lerp3(lerp3(a,b,k1),c,k2) for a,b,c in(((.16,.72,.88),(.02,.3,.55),(.003,.04,.12)),((.03,.42,.62),(.006,.1,.26),(.001,.012,.04)),((.005,.12,.3),(.001,.03,.1),(.0002,.003,.012)))],.006); sun.data.energy=lerp(3.2,.15,clamp(dm/600)); spot.data.energy=lerp(9000,60000,k2)
        for n in lit: n.inputs[1].default_value=lerp(0,3.2,clamp((dm-180)/260))
        o.location=(4,46,-12-h/2+3*math.sin(t*1.1)); o.rotation_euler=(.06,.09*math.sin(t*.9)+.05,rot+t*.14)
        for q,kf,x,y,z,sz,ph in sch: d=-1 if kf==1 else 1; q.location=(d*(-55+t*15)+x,12+y+kf*7,6+z+t*7-kf*7+math.sin(t*2+ph)); q.scale=(sz,)*3; q.rotation_euler=(0,0,-d*math.pi/2+.16*math.sin(t*13+ph))
        for q,x,y,z,sp,ph in sn: q.location=(x+.6*math.sin(t*3+ph),y,-70+(z+t*sp*30)%110)
        look(cam,(-4+3*math.sin(t*.4),-62,-14),(4,46,-12+lerp(6,0,t/D)),26); return [dict(t=f'{dm:,.0f} m',x=.5,y=.135,k='hud')]+(lab(p.get('label'),(4,46,-12+h/2),dy=-.045))
    return up
# ---------------- 5 space
def space(s,cam,D,p):
    f=env('space'); mn=p.get('main','earth'); a=make(mn); a.scale=(2,)*3; act=p.get('action','spin'); st=p.get('state'); at=atmosphere() if mn=='earth' else None
    if at: at.scale=(2,)*3
    if mn=='sun' or p.get('second')=='sun': f.sun.data.energy=2.2
    B=None; fade=[]
    if mn=='earth' and st in('frozen','burnt','dry','dark','flooded'):
        B=earth(state=st)
        for m in B.data.materials:
            n=m.node_tree.nodes; l=m.node_tree.links; pr=n['Principled BSDF'] if 'Principled BSDF' in n else [q for q in n if q.type=='BSDF_PRINCIPLED'][0]
            if pr.inputs['Alpha'].is_linked: continue
            nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=6; tc=n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'],nz.inputs['Vector']); mr=n.new('ShaderNodeMapRange'); l.new(nz.outputs[0],mr.inputs[0]); mr.inputs[3].default_value=1; mr.inputs[4].default_value=0; l.new(mr.outputs[0],pr.inputs['Alpha']); fade.append(mr)
    b=None; sec=p.get('second')
    if sec in OBJ:
        b=make(sec); r_=OBJ[sec][1]/max(1,OBJ[mn][1] or 1) if sec in PLANETS else .1
        if mn=='black_hole': r_=.5
        bs=max(.30,min(3.4,r_))*2 if sec in PLANETS else .55; wd=max(max(abs(v.co.x),abs(v.co.y),v.co.z) for v in b.data.vertices); bs=bs if sec in PLANETS else bs/wd; b.scale=(bs,)*3; br=.5*bs if sec in PLANETS else .28
    deb=[]
    if act=='collide':
        am=[mat('d1',(.25,.10,.05),.9,emit=1.3,ecol=(1,.16,.01)),mat('d2',(.18,.15,.13),.95)]; ab=[asteroid() for _ in range(2)]; r=RR(4)
        for q,m in zip(ab,am): q.data=q.data.copy(); q.data.materials.clear(); q.data.materials.append(m); q.location=(0,0,999)
        for i in range(240): v=Vector((r.gauss(.7,.8),r.gauss(-.5,.8),r.gauss(.35,.8))); deb.append((link(S.objects.new('db',ab[i%2].data)),v*r.uniform(.5,1.8),r.uniform(.02,.13),r.random()*6))
        fl=prim('uv_sphere',glow('flash',(1,.55,.18),6),True,segments=48,ring_count=24,radius=1)
    hit=D*.55
    def up(t):
        u=t/D; sp=.22
        if act=='stop': ang=.5*(min(t,D*.45)-max(0,min(t,D*.45)-D*.25)**2/(D*.4)); 
        elif act=='fast': ang=.3*t+1.1*t*t
        else: ang=sp*t
        sc=2*{'shrink':lerp(1,.18,ease(u*1.1)),'grow':lerp(.35,1.35,ease(u*1.1))}.get(act,1); a.scale=(sc,)*3; a.location=(0,0,1-sc/2); a.rotation_euler=(.38 if mn!='saturn' else .42,.12,ang-1.55)
        a.location=Vector((0,0,1))-(a.rotation_euler.to_matrix()@Vector((0,0,.5*sc)))
        if at: at.scale=a.scale; at.location=a.location; at.rotation_euler=a.rotation_euler; at.hide_render=(st=='burnt' and u>.6)
        if B:
            q=ease((u-.18)/.55); B.scale=tuple(x*1.004 for x in a.scale); B.rotation_euler=a.rotation_euler; B.location=Vector((0,0,1))-(a.rotation_euler.to_matrix()@Vector((0,0,.5*sc*1.004)))
            for mr in fade: mr.inputs[1].default_value=lerp(.15,.78,q); mr.inputs[2].default_value=lerp(.22,.85,q)
            if st=='dark': f.sun.data.energy=lerp(5.5,.02,q)
            B.hide_render=q<=0
        dist=4.75 if mn!='black_hole' else 7.2; tgt=Vector((0,0,.92)); L=[]
        if b:
            R_=1+br
            if act=='approach': pos=Vector((lerp(3.4,.55*R_+.35,ease(u)),lerp(6,-.2,ease(u)),1+lerp(2.0,.9+br*.6,ease(u))))
            elif act=='recede': pos=Vector((lerp(.9,3.0,ease(u)),lerp(-.6,9,ease(u)),1+lerp(1.1,2.6,ease(u))))
            elif act=='collide': v=clamp(t/hit); pos=Vector((1.9,-1.5,2.6)).lerp(Vector((.55,-.45,1.25)),v**1.7)*1
            else: w=-2.2+t*.55; q=1.25+br*1.25; pos=Vector((q*math.cos(w),q*math.sin(w),1+.35*math.sin(w)+.3)); dist=(5.3 if mn!='black_hole' else 8)+br*4.5; q+=1.2*(mn=='black_hole'); pos=Vector((q*math.cos(w),q*math.sin(w),1+.35*math.sin(w)+.3))
            b.rotation_euler=(.2,.0,t*.3); b.location=pos-(b.rotation_euler.to_matrix()@Vector((0,0,.5*b.scale[0] if sec in PLANETS else .28))); b.hide_render=act=='collide' and t>hit
            if act!='collide' or t<hit: L=lab(p.get('second_label'),pos+Vector((0,0,br)),dy=-.04)
        sh=0
        if act=='collide':
            w=t-hit; fl.hide_render=w<=0 or w>1.2; sh=.10*math.exp(-3*w) if w>0 else 0
            if w>0: fl.location=(.55,-.45,1.25); fl.scale=(.25+1.5*w,)*3; fl.active_material.node_tree.nodes['S'].inputs[1].default_value=9*math.exp(-3.2*w)
            for q,v,sz,ph in deb: q.hide_render=w<=0; q.location=Vector((.5,-.4,1.2))+v*(1-math.exp(-1.3*max(0,w)))*1.7; q.scale=(sz,)*3; q.rotation_euler=(ph+t*2,ph,t)
        z=1.06-.12*u if act not in('recede',) else 1+.12*u; dd=dist*z; look(cam,Vector((1.2*math.sin(-.3+.2*u)*dd*.2+sh*math.sin(t*60),-dd,1.2+sh*math.sin(t*47)))+Vector((0,0,.12*dd)),tgt,35)
        return L+(lab(p.get('label'),(0,0,1+sc/2*(1.0 if mn!='black_hole' else .8)),dy=-.05) if not(L and L[0]['t']==p.get('label')) else [])+counter(p.get('counter'),u)
    return up
# ---------------- 6 city with effects
def city(s,cam,D,p):
    ef=p.get('effect','calm'); f=env('day' if ef not in('dark',) else 'day',12); f.set((.03,.20,.80),(.38,.72,1),(.3,.62,.9),.0035); r=RR(8)
    road=mat('road',(.035,.037,.04),.9,fog=f,bump=(1.5,.3,.05)); ln=mat('line',(.9,.85,.5),.7,fog=f); wk=mat('walk',(.42,.40,.38),.9,fog=f)
    prim('cube',road,False,(0,60,-.05),(4.2,110,.06)); 
    for s_ in(-1,1): prim('cube',wk,False,(s_*5.6,60,0),(1.4,110,.12))
    for i in range(26): prim('cube',ln,False,(0,-30+i*5,.02),(.09,1.1,.012))
    BL=[]; cols=[(.62,.36,.22),(.75,.68,.55),(.28,.38,.50),(.80,.76,.70),(.50,.22,.16),(.36,.42,.40)]
    def bm(i):
        def cu(n,l,q):
            tc=n.new('ShaderNodeTexCoord'); br=n.new('ShaderNodeTexBrick'); br.offset=0; br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=1.5; br.inputs['Row Height'].default_value=1.7; br.inputs['Mortar Size'].default_value=.36; br.inputs['Mortar Smooth'].default_value=0; sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],sp.inputs[0]); ad=n.new('ShaderNodeMath'); l.new(sp.outputs[0],ad.inputs[0]); l.new(sp.outputs[1],ad.inputs[1]); co=n.new('ShaderNodeCombineXYZ'); l.new(ad.outputs[0],co.inputs[0]); l.new(sp.outputs[2],co.inputs[1]); l.new(co.outputs[0],br.inputs['Vector'])
            br.inputs['Color1'].default_value=(.05,.10,.16,1); br.inputs['Color2'].default_value=(.10,.18,.27,1); br.inputs['Mortar'].default_value=(*cols[i],1); l.new(br.outputs[0],q.inputs['Base Color'])
            wn=n.new('ShaderNodeTexWhiteNoise'); sn=n.new('ShaderNodeVectorMath'); sn.operation='SNAP'; sn.inputs[1].default_value=(1.5,1.7,1); l.new(co.outputs[0],sn.inputs[0]); l.new(sn.outputs[0],wn.inputs['Vector']); gt=n.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.5; l.new(wn.outputs[0],gt.inputs[0]); iv=n.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; l.new(br.outputs[1],iv.inputs[1]); m1=n.new('ShaderNodeMath'); m1.operation='MULTIPLY'; l.new(gt.outputs[0],m1.inputs[0]); l.new(iv.outputs[0],m1.inputs[1]); m2=n.new('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.name='LIT'; m2.inputs[1].default_value=0; l.new(m1.outputs[0],m2.inputs[0]); l.new(m2.outputs[0],q.inputs['Emission Strength']); q.inputs['Emission Color'].default_value=(1,.6,.22,1)
        return mat('bld%d'%i,cols[i],.7,fog=f,custom=cu)
    bms=[bm(i) for i in range(6)]
    for s_ in(-1,1):
        y=-6
        while y<120:
            w=r.uniform(4,7); h=r.choice([9,12,15,20,27,34])*r.uniform(.9,1.15); o=_b(r.choice(bms),(4,w/2,h/2),(0,0,h/2)); 
            for v in o.data.vertices: v.co.z+=0
            o.location=(s_*(11.2),y+w/2,h/2); BL.append((o,o.location.copy(),r.random())); y+=w+r.choice([.3,.3,2.5])
    def put(o,x,y,h,rot,z=.12): k=h/max(v.co.z for v in o.data.vertices); o.scale=(k,)*3; o.location=(x,y,z); o.rotation_euler=(0,0,rot); MV.append((o,o.location.copy(),rot,r.random(),h)); return o
    MV=[]; cc=[(.85,.03,.02),(.05,.25,.7),(.9,.9,.9),(.95,.6,.05)]; cb=[car(f,c) for c in cc]; pb=[person(f,c) for c in((.05,.35,.75),(.8,.12,.1),(.95,.7,.1),(.1,.5,.2))]; tb=tree(f); bb=bus(f)
    for i in range(12): put(cb[i] if i<4 else inst(cb[i%4]),(-1)**i*2.0,1+i*5.2+r.uniform(-1,1),1.5,(-1)**i*math.pi/2,.02)
    for i in range(18): put(pb[i] if i<4 else inst(pb[i%4]),(-1)**i*r.uniform(4.7,6.2),-2+i*2.2,1.72,r.uniform(-.5,.5))
    TR=[]
    for i in range(12): o=tb if i==0 else inst(tb); k=6; o.scale=(k,)*3; o.location=((-1)**i*6.6,2+i*5,.1); TR.append(o)
    put(bb,2.1,34,3.2,math.pi/2,.02)
    ex=None
    if ef=='flood': 
        wm=mat('fl',(.02,.14,.17),.06,fog=f,bump=(.9,.5,.5),spec=.9); ex=grid(130,130,160,160,lambda x,y:.35*fbm(x*.12,y*.12)+.08*fbm(x*.6,y*.6),wm); ex.location=(0,55,-2)
    if ef=='meteor': ex=asteroid(); ex.scale=(9,)*3; mm=mat('hot',(.12,.05,.03),.9,emit=1.1,ecol=(1,.12,.005),bump=(3,1,.2)); ex.data.materials.clear(); ex.data.materials.append(mm); tr=prim('cone',glow('tail',(1,.45,.10),1.6,axis=2),True,vertices=32,radius1=5.5,radius2=1,depth=60,end_fill_type='NOTHING')
    pt=[]
    if ef in('freeze','wind','heat'):
        m=mat('pt',{'freeze':(1,1,1),'wind':(.55,.42,.26),'heat':(1,.35,.05)}[ef],.9,emit={'freeze':.5,'wind':.1,'heat':4}[ef],fog=f); base=prim('ico_sphere',m,subdivisions=1,radius=1).data; S.objects.remove(bpy.context.object)
        for i in range(520): q=link(S.objects.new('p',base)); z_=r.uniform(.02,.07); q.scale=(z_*(5 if ef=='wind' else 1),z_,z_); pt.append((q,r.uniform(-14,14),r.uniform(-8,45),r.uniform(0,22),r.random()))
    lits=[n for m in bms for n in m.node_tree.nodes if n.name=='LIT']; snowy=[road,wk]+bms
    sm=mat('snowcap',(.92,.96,1),.8,fog=f); sc=prim('cube',sm,False,(0,60,-1),(70,120,.5)) if ef=='freeze' else None
    DAY=((.03,.20,.80),(.38,.72,1),(.3,.62,.9)); TO=dict(dark=((.0006,.001,.006),(.002,.004,.016),(.002,.003,.01)),freeze=((.28,.42,.60),(.62,.74,.86),(.6,.7,.8)),heat=((.45,.10,.02),(1,.42,.10),(.8,.3,.08)),wind=((.25,.20,.14),(.55,.42,.27),(.5,.38,.24)),flood=((.05,.09,.14),(.22,.30,.36),(.2,.27,.32)),meteor=((.10,.06,.12),(.75,.30,.12),(.5,.2,.1)))
    def up(t):
        u=t/D; q=ease((u-.12)/.5); L=[]
        if ef in TO: f.set(*[lerp3(a,b,q) for a,b in zip(DAY,TO[ef])],lerp(.0035,{'dark':.004,'wind':.016,'freeze':.010}.get(ef,.006),q)); f.sun.data.energy=lerp(4.5,{'dark':.015,'freeze':1.2,'wind':1.3,'flood':1.0}.get(ef,3.0),q)
        for n in lits: n.inputs[1].default_value=(3.0*q if ef=='dark' else 0)
        w=max(0,t-D*.15)
        for i,(o,l,rot,rn,h) in enumerate(MV):
            x,y,z=l; o.rotation_euler=(0,0,rot)
            if ef=='float': k=max(0,w-rn*.5); zz=(1.5+3.2*rn)*k**1.25*(1.0 if h<3 else .6); o.location=(x+.5*math.sin(k+rn*9)*min(1,k),y,z+zz); o.rotation_euler=(.35*k*(rn-.5)*2,.4*k*(rn-.3),rot+.3*k*(rn-.5))
            elif ef=='wind': k=max(0,w-.3-rn*.8); o.location=(x+(1.2+5*rn)*k**2*.6,y-2*k,z+(1+4*rn)*k**1.3); o.rotation_euler=(k*2*(rn+.2),k*3*rn,rot+k*2)
            elif ef=='flood': lv=lerp(-1.5,9.5,ease(u*1.1)); o.location=(x+.4*math.sin(t+rn*9),y,max(z,lv-h*.55)); o.rotation_euler=((.18*math.sin(t*1.3+rn*8),.2*math.sin(t*1.1+rn*5),rot) if lv>h*.5 else (0,0,rot))
            elif ef=='quake': j=.12*min(1,w)*math.sin(t*38+i); o.location=(x+j,y,z+abs(j)); 
            elif h<2 and rn<.8 and h>1.6: o.location=(x,y-.9*t*(.6+rn),z+.03*abs(math.sin(t*8+rn*6)))
            elif h<1.6: o.location=(x,y+(5*t if x>0 else -5*t),z)
        if ef=='quake':
            for o,l,rn in BL: k=max(0,w-.4-rn); o.rotation_euler=(.02*math.sin(t*22+rn*9)*min(1,w)+.05*k*(rn-.5),-math.copysign(1,l.x)*.045*k*rn*2,0); o.location=l-Vector((0,0,1.4*k*rn))
        if ef=='wind':
            for i,o in enumerate(TR): o.rotation_euler=(0,min(1.0,.55*w)+.08*math.sin(t*14+i),0)
        if ef=='flood': ex.location.z=lerp(-1.5,9.5,ease(u*1.1))+.12*math.sin(t*2)
        if sc: sc.location.z=lerp(-.75,-.15,q)
        if ef=='meteor':
            v=ease(u*1.05)**1.5; pos=Vector((-26,120,95)).lerp(Vector((2,40,22)),v); ex.location=pos; ex.rotation_euler=(t,t*.7,0); d=(Vector((-26,120,95))-Vector((2,40,22))).normalized(); tr.rotation_euler=(-d).to_track_quat('Z','Y').to_euler(); tr.location=pos+d*30+Vector((0,0,4.5))
        for a,x,y,z,rn in pt:
            if ef=='freeze': a.location=(x+math.sin(t*2+rn*9),y,(z-t*(3+3*rn))%22); a.hide_render=rn>q*1.2
            elif ef=='wind': a.location=((x+14+t*(22+20*rn))%34-17,y,z*.6); a.hide_render=rn>q*1.2
            else: a.location=(x+.6*math.sin(t*3+rn*9),y,(z+t*(2+4*rn))%22); a.hide_render=rn>q
        sh={'quake':.12*min(1,w),'meteor':.05*u,'wind':.05*q}.get(ef,0); hz=lerp(2.7,3.3,u) if ef not in('flood','float') else lerp(2.7,12.5 if ef=='flood' else 6,ease(u*1.05))
        look(cam,(-.8+sh*math.sin(t*41),lerp(-13,-9.5,u),hz+sh*math.sin(t*53)),(.4,24,{'flood':lerp(6,9,u),'float':lerp(6,9.5,u),'meteor':lerp(10,14,u)}.get(ef,6.2)),24)
        return ([dict(t=p['label'],x=.5,y=.135,k='hud')] if p.get('label') and u>.08 else [])+counter(p.get('counter'),u)
    return up
# ---------------- 7 zoom out to space
def zoomout(s,cam,D,p):
    f=env('day',12); o=make(p.get('obj','person'),f); h=max(v.co.z for v in o.data.vertices); rot=FACE.get(p.get('obj','person'),0); zo=p.get('obj','person'); big=zo not in PLANETS and OBJ[zo][1]>60; k=min(15/h,34/width(o,rot)) if big else min(1.8/h,3.0/width(o,rot)); o.scale=(k,)*3; o.rotation_euler=(0,0,rot); o.location.z=-{'volcano':.11,'mountain':.05}.get(zo,0)*h*k; r=RR(6); hb=[house(f,c) for c in((.85,.62,.35),(.75,.75,.7),(.6,.35,.28))]; tb=tree(f)
    for i in range(170):
        a=r.random()*6.283; d=r.uniform(24,130) if big else r.uniform(9,130); q=inst(hb[i%3]) if i%2 else inst(tb); q.scale=(r.uniform(1.6,2.2) if big else r.uniform(6,8),)*3; q.location=(d*math.cos(a),d*math.sin(a),0); q.rotation_euler=(0,0,r.random()*6)
    for q in hb+[tb]: q.location=(0,0,-999)
    gnd=[x for x in bpy.context.scene.objects if x.name!='cam']; e=earth(); e.scale=(2,)*3; e.location=(0,0,5000-1); at=atmosphere(); at.scale=(2,)*3; at.location=e.location; ti=D*.52; c=p.get('counter') or dict(to=400,unit='km')
    w=bpy.context.scene.world.node_tree; 
    def up(t):
        A=t<ti
        for x in gnd: x.hide_render=not A and x.type!='LIGHT'
        e.hide_render=at.hide_render=A; u=t/ti
        if A:
            h0=9 if big else 2.2; H=h0*(260/h0)**ease(u); wh=ease((u-.72)/.28); f.set(lerp3((.03,.20,.80),(1,1,1),wh),lerp3((.38,.72,1),(1,1,1),wh),lerp3((.3,.62,.9),(1,1,1),wh),lerp(.0008,.02,wh)); look(cam,(.5,-(lerp(44,30,ease(u)) if big else lerp(4.6,18,ease(u))),H),(0,0,lerp(8,1,ease(u)) if big else 1.0),30)
        else:
            v=(t-ti)/(D-ti); wh=1-ease(v/.25); f.set(lerp3((0,0,.004),(1,1,1),wh),lerp3((0,0,.004),(1,1,1),wh),lerp3((0,0,.004),(1,1,1),wh),2.0*wh); d=lerp(1.55,6.4,ease(v)); e.rotation_euler=(.55,0,2.9+.25*v); e.location=Vector((0,0,5000))-(e.rotation_euler.to_matrix()@Vector((0,0,1))); at.location=e.location; at.rotation_euler=e.rotation_euler; look(cam,(0,-d,5000+.12*d),(0,0,5000),35)
        return counter(c,t/D)
    return up
# ---------------- 8 through the Earth
def core(s,cam,D,p):
    env('space'); e=earth(); at=None; me=e.data
    for v in me.vertices: v.co-=Vector((0,0,.5))
    # keep the back half; the cut face (y=0) shows the layers
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(0,-1,0),clear_outer=True); bm.to_mesh(me); bm.free()
    L=[(1.0,(.16,.08,.04),0),(.985,(.30,.045,.012),.10),(.80,(.62,.10,.008),.30),(.546,(1,.27,.01),.75),(.19,(1,.70,.16),2.2)]
    for i,(r_,c,em) in enumerate(L):
        q=prim('cylinder',mat('ly%d'%i,c,.9,emit=em,bump=(6,.6,.03)),False,(0,-.002*i,0),rot=(math.pi/2,0,0),vertices=128,radius=.5*r_,depth=.004)
    fr_=S.objects.new('front',me.copy()); link(fr_)
    for v in fr_.data.vertices: v.co=Vector((-v.co.x,-v.co.y,v.co.z))
    hole=prim('cube',mat('hole',(.004,.004,.006),1),False,(0,-.014,0),(.06,.004,.502)); o=make(p.get('obj','person')); h=max(max(abs(v.co.x)*2,v.co.z) for v in o.data.vertices); k=.15/h; o.scale=(k,)*3
    for x in(e,): x.rotation_euler=(0,0,0)
    light('AREA',30,(1,.95,.9),(-1,-2,1.5),(0,0,0),size=1.5)
    c=p.get('counter') or dict(to=12742,unit='km')
    def up(t):
        u=t/D; v=ease(clamp((u-.10)/.80)); z=lerp(.60,-.60,v); sl=ease((u-.02)/.16); fr_.location=(-1.6*sl,-.02-.6*sl,.15*sl); fr_.rotation_euler=(0,0,-1.1*sl); fr_.hide_render=sl>=1; o.rotation_euler=(.25*math.sin(t*3),t*1.6,.3*math.sin(t*2)); o.location=Vector((0,-.06,z))-(o.rotation_euler.to_matrix()@Vector((0,0,.075))); zm=ease(u*1.6)*(1-ease((u-.78)/.2)); d=lerp(2.35,1.25,zm); look(cam,(.35*d*math.sin(-.5+.5*u),-d,z*zm*.8+.10*d),(0,0,z*zm*.8),35)
        return counter(c,clamp((u-.10)/.80)/1.25)
    return up
# ---------------- 9 single hero object
def hero(s,cam,D,p):
    en=p.get('env','day'); ob=p['obj']; pl=ob in PLANETS; en='space' if pl else en; f=env(en,8); o=make(ob,f if en!='space' else None); h=max(v.co.z for v in o.data.vertices); rot=FACE.get(ob,0); k=min(9.5/h,(15 if ob=='volcano' else 9.2)/width(o,rot)); H=h*k; mo=p.get('motion','turn'); n=int(max(1,min(12,p.get('count',1)))); lift=(1.6 if ob in SMALLLIFT or en=='space' else 0); O=[o]+[inst(o) for _ in range(n-1)]; r=RR(9); off=[(0,0,0)]+[(r.uniform(-7,7),r.uniform(3,26),0) for _ in range(n-1)]
    if en!='space': light('AREA',1600,(1,.95,.88),(-9,-12,12),(0,0,4),size=6)
    ER=[]
    if ob=='volcano' and mo=='shake':     # eruption: lava bombs and a dark ash column
        lv=glow('lava',(1,.20,.02),9); ash=mat('ash',(.10,.085,.08),1,fog=f); light('POINT',5000,(1,.25,.05),(0,-1.5,H*.95+1),shadow_soft_size=1)
        lb=prim('ico_sphere',lv,subdivisions=2,radius=1).data; S.objects.remove(bpy.context.object); ab=prim('ico_sphere',ash,subdivisions=3,radius=1).data; S.objects.remove(bpy.context.object); re_=RR(6)
        for i in range(110): ER.append((link(S.objects.new('lb',lb)),1,re_.random()*1.6,(re_.gauss(0,1.7),re_.gauss(0,1.7),re_.uniform(6,12)),re_.uniform(.05,.17)))
        for i in range(46): ER.append((link(S.objects.new('ab',ab)),0,re_.random()*4,(re_.gauss(0,.35),re_.gauss(0,.35),re_.uniform(2.2,2.9)),re_.uniform(.45,.8)))
    def up(t):
        u=t/D; sc=k*{'grow':lerp(.12,1,ease(u*1.15)),'shrink':lerp(1,.12,ease(u*1.15))}.get(mo,1); L=[]
        for i,(q,(x,y,z)) in enumerate(zip(O,off)):
            z=lift+(.25*math.sin(t*1.8+i) if lift else 0); a=rot+(t*.35 if mo=='turn' else .12*math.sin(t+i)); rx=0
            if mo=='drop': tt=D*.28; z+=max(0,40*(1-(t-i*.12)/tt)) if t-i*.12<tt else .9*abs(math.sin((t-tt)*7))*math.exp(-3.5*(t-tt)); 
            if mo=='fly': x+=lerp(6.5,-6.5,u)*(-1 if ob in('car','bus') else 1) if n==1 else lerp(9,-9,u); z+=2.5+(6*u if ob=='rocket' else 0)
            if mo=='launch': z+=1.6*max(0,t-.4)**2.2
            if mo=='shake': x+=.10*math.sin(t*45+i); rx=.02*math.sin(t*39)
            if mo=='walk': x+=lerp(2.2,-1.6,u); z+=.12*abs(math.sin(t*6+i))
            q.scale=(sc,)*3; q.location=(x,y,z-({'volcano':.11,'mountain':.05}.get(ob,0)*h*sc)); q.rotation_euler=(rx,0,a)
        for q,l_,ph,v,sz in ER:
            if l_: w=(t+ph)%1.6; q.location=(v[0]*w*.8,v[1]*w*.8,H*.86+v[2]*w-5.5*w*w); q.scale=(sz,)*3; q.hide_render=q.location.z<.1
            else: w=(t+ph)%4; q.location=(v[0]*w*1.3+.25*w*w,v[1]*w+.6,H*.85+v[2]*w); q.scale=(sz*(.6+.75*w),)*3
        z0=O[0].location.z; top=z0+h*sc; fz={'launch':.75*(z0),'fly':0,'drop':0}.get(mo,0); d=21*lerp(1.08,.92,u); dl=D*.28; sh=.18*math.exp(-5*(t-dl)) if mo=='drop' and t>dl else 0
        look(cam,(d*math.sin(-.25+.3*u)+sh*math.sin(t*60),-d,3.2+fz*.6+sh*math.sin(t*71)),(0,0,H*.48+lift*.8+fz+(1.5 if mo=='fly' else 0)),35)
        return lab(p.get('label'),(O[0].location.x,0,top),dy=-.05)+counter(p.get('counter'),u)
    return up
# ---------------- 10 object pressing on a finger nail
def finger(s,cam,D,p):
    f=Fog((.02,.10,.22),(.012,.07,.17),(.004,.02,.06),.012)
    def sss(n,l,q): q.inputs['Subsurface Weight'].default_value=.25; q.inputs['Subsurface Radius'].default_value=(.5,.2,.1)
    g=lathe([(.05,-7.2),(1.5,-7.0),(2.6,-6.2),(3.25,-4.6),(3.45,-2.2),(3.3,1),(3.15,4),(3.4,7),(3.55,9),(3.35,12),(3.3,30)],48,mat('skinf',(.80,.43,.25),.45,fog=f,bump=(1.6,.12,.1),custom=sss)); g.rotation_euler=(-math.pi/2,0,0); bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); g.select_set(True); bpy.context.view_layer.objects.active=g; bpy.ops.object.transform_apply(rotation=True)
    for v in g.data.vertices:
        if v.co.z>0: v.co.z*=.8
    md=g.modifiers.new('s','SUBSURF'); md.levels=md.render_levels=2; bpy.context.view_layer.update(); fe=g.evaluated_get(bpy.context.evaluated_depsgraph_get())
    def sf(x,y): ok,q,_,_=fe.ray_cast(Vector((x,y,20)),Vector((0,0,-1))); return q.z if ok else 0
    V=[];nu,nv=30,36
    for j in range(nv):
        for i in range(nu): a=(i/(nu-1)-.5)*2; b=j/(nv-1); y=lerp(-6,-1.4,b); w=2.15*(max(0,1-abs(2*b-1)**3.2))**(1/2.4); V.append((a*w,y+.55*a*a*(1 if b<.5 else -1),lerp(sf(a*w,y),sf(0,y)-.14*(a*w)**2,.35)+.07*(1-a**8)+(.10 if b<.12 else 0)))
    na=mesh('nail',V,[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)],mat('nail',(1,.50,.46),.14,fog=f,spec=.8),True); so=na.modifiers.new('so','SOLIDIFY'); so.thickness=-.1
    o=make(p.get('obj','car'),f); h=max(v.co.z for v in o.data.vertices); rot=-1.25+FACE.get(p.get('obj','car'),0)*0; k=min(3.6/h,3.6/width(o,rot)); light('AREA',14000,(1,.93,.82),(-14,-22,22),(0,-3,2),size=9); light('AREA',9000,(.25,.65,1),(18,14,12),(0,-2,2),size=8); th=D*.5
    def up(t):
        u=t-th; sq=math.exp(-5*u)*math.cos(u*17) if u>0 else 0; pr=1-math.exp(-9*u) if u>0 else 0; b=.9*abs(math.sin(u*7))*math.exp(-3.8*u) if u>0 else 0
        o.location=(0,-3.7,2.62+min(60,30*max(0,-u)**2)+b-.26*pr); o.scale=(k*(1+.1*sq),k*(1+.1*sq),k*(1-.22*sq)); o.rotation_euler=(0,.12*(1 if u<0 else sq),rot); g.scale=(1+.07*pr,1,1-.1*pr); na.scale=(1+.05*pr,1,1); na.location.z=-.26*pr; sh=.35*math.exp(-6*u) if u>0 else 0
        look(cam,(lerp(-19,-16,t/D)+sh*math.sin(t*70),-21+sh*math.sin(t*55),lerp(17,14.5,t/D)),(1.2,-1.6,3.4),40); return [dict(t=p['label'],x=.5,y=.14,k='hud')] if p.get('label') and u>0 else []
    return up
TYPES=dict(compare=compare,stack=stack,ocean=ocean,dive=dive,space=space,city=city,zoomout=zoomout,core=core,hero=hero,finger=finger)
def render(scene,D,out,fps=24,scale=.6667,spp=6,frames='all',threads=0,part=(0,1)):
    s,cam=reset((int(round(1080*scale/2)*2),int(round(1920*scale/2)*2)),spp); newfile(); up=TYPES[scene['type']](s,cam,D,scene); n=round(D*fps); os.makedirs(out,exist_ok=True)
    if threads: s.render.threads_mode='FIXED'; s.render.threads=threads
    fr=range(part[0]*n//part[1],(part[0]+1)*n//part[1]) if frames=='all' else [min(n-1,int(x*n)) for x in frames]; meta={}
    for i in fr:
        up(i/fps); bpy.context.view_layer.update(); meta[i]=up(i/fps) or []; p=f'{out}/{i:04d}.jpg'
        if not os.path.exists(p): t=time.time(); s.render.filepath=p; bpy.ops.render.render(write_still=True); print('FR',scene['type'],i,n,round(time.time()-t,2),flush=True)
    json.dump(meta,open(f'{out}/meta.json' if part[1]==1 else f'{out}/meta{part[0]}.json','w'))
if __name__=='__main__':   # engine.py scenes.json index out [frames|all] [scale]
    E_=json.load(open(sys.argv[1]))['scenes'][int(sys.argv[2])]; fr=sys.argv[4] if len(sys.argv)>4 else 'all'
    render(E_,float(E_.get('dur',5)),sys.argv[3],frames=fr if fr=='all' else [float(x) for x in fr.split(',')],scale=float(sys.argv[5]) if len(sys.argv)>5 else .6667,part=tuple(map(int,sys.argv[6].split('/'))) if len(sys.argv)>6 else (0,1))
