"""Mashina saloni: rul, old panel, ekranlar, oʻrindiq, eshik ichi, tunnel, ship, oyna. Metrda, mashina oldi -x, haydovchi chapda (y=-.40)"""
import bpy,math,os,sys
import numpy as np
from mathutils import Vector as V,Matrix as MX
YD=-.40;RC=V((-.205,YD,.655));RT=math.radians(24);RR=.176          # rul markazi, ogʻishi, radiusi
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def M(n,c=(.5,)*3,r=.5,met=0,**k):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=met
    for q,w in k.items():b.inputs[q.replace('_',' ')].default_value=w
    return m
def charm(n,c,r=.46,k=1.,mato=0):
    """charm: mayda katakli yuza, rangi biroz notekis"""
    m=M(n,c,r);t=m.node_tree;b=t.nodes['Principled BSDF'];N,L=t.nodes.new,t.links.new;co=N('ShaderNodeTexCoord');v=N('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=620 if not mato else 1500;v.feature='SMOOTH_F1';n1=N('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=18;n1.inputs['Detail'].default_value=5;[L(co.outputs['Object'],q.inputs[0]) for q in(v,n1)]
    bu=N('ShaderNodeBump');bu.inputs['Strength'].default_value=.45*k;bu.inputs['Distance'].default_value=.0007;L(v.outputs[0],bu.inputs['Height']);b2=N('ShaderNodeBump');b2.inputs['Strength'].default_value=.25*k;b2.inputs['Distance'].default_value=.003;L(n1.outputs[0],b2.inputs['Height']);L(bu.outputs[0],b2.inputs['Normal']);L(b2.outputs[0],b.inputs['Normal'])
    h=N('ShaderNodeHueSaturation');h.inputs['Color'].default_value=(*c,1);mr=N('ShaderNodeMapRange');mr.inputs[3].default_value=.72;mr.inputs[4].default_value=1.25;L(n1.outputs[0],mr.inputs[0]);L(mr.outputs[0],h.inputs['Value']);L(h.outputs[0],b.inputs['Base Color'])
    if mato:b.inputs['Sheen Weight'].default_value=.5;b.inputs['Sheen Roughness'].default_value=.4
    return m
def ekran(n,f,k=2.2):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(f);t.links.new(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=k;b.inputs['Base Color'].default_value=(.004,.004,.005,1);b.inputs['Roughness'].default_value=.09;return m
def mesh(n,v,f,m,sub=0,ota=None,silliq=True,bur=None):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(map(int,q)) for q in f]);me.validate();me.polygons.foreach_set('use_smooth',[silliq]*len(me.polygons));me.materials.append(m);o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);o.parent=ota
    if bur:me.set_sharp_from_angle(angle=math.radians(bur))
    if sub:q=o.modifiers.new('s','SUBSURF');q.levels=1;q.render_levels=sub
    return o
def tor(P,yop_u=False,yop_v=False):
    """P[i][j] nuqtalar toʻri -> v,f"""
    a,b=len(P),len(P[0]);v=[p for r in P for p in r];return v,[(i*b+j,i*b+(j+1)%b,((i+1)%a)*b+(j+1)%b,((i+1)%a)*b+j) for i in range(a if yop_u else a-1) for j in range(b if yop_v else b-1)]
def nay(n,P,r,m,yop=False,ota=None):
    c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';s=c.splines.new('POLY');s.points.add(len(P)-1);[setattr(s.points[i],'co',(*map(float,p),1)) for i,p in enumerate(P)];s.use_cyclic_u=yop;s.use_smooth=True;c.bevel_depth=r;c.bevel_resolution=3;c.use_fill_caps=True;c.materials.append(m);o=bpy.data.objects.new(n,c);bpy.context.scene.collection.objects.link(o);o.parent=ota;return o
def chok(n,P,m,ota=None,qad=.0062,uz=.0042,r=.00055):
    """ip choki: yoʻl boʻylab qisqa ip boʻlaklari"""
    P=np.array([tuple(p) for p in P],float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=1;c.materials.append(m)
    for a in np.arange(0,d[-1]-uz,qad):s=c.splines.new('POLY');s.points.add(2);[setattr(s.points[i],'co',(*[float(np.interp(a+uz*u,d,P[:,k])) for k in range(3)],1)) for i,u in enumerate((0,.5,1))]
    o=bpy.data.objects.new(n,c);bpy.context.scene.collection.objects.link(o);o.parent=ota;return o
def quti(a,b,m,be=.006,rot=(0,0,0),ota=None,seg=4):
    c=(V(a)+V(b))/2;h=(V(b)-V(a))/2;v=[(x*h.x,y*h.y,z*h.z) for x in(-1,1) for y in(-1,1) for z in(-1,1)];o=mesh('q',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,0,ota);o.location=c;o.rotation_euler=rot;q=o.modifiers.new('b','BEVEL');q.width=be;q.segments=seg;q.harden_normals=True;return o
def rul(mt):
    """Rul boʻsh obyekt ichida: mahalliy z oʻqi haydovchiga qaraydi, y tepaga"""
    e=bpy.data.objects.new('RUL',None);bpy.context.scene.collection.objects.link(e);z=V((math.cos(RT),0,math.sin(RT)));y=V((-math.sin(RT),0,math.cos(RT)));x=y.cross(z);e.matrix_world=MX([[x[k],y[k],z[k],RC[k]] for k in range(3)]+[[0,0,0,1]])
    def yol(a,dr=0):                                                                # pasti tekis
        r=RR+dr;p=np.array([r*math.cos(a),r*math.sin(a)]);p[1]=max(p[1],-.148-dr*.8) if p[1]<-.148-dr*.8 else p[1];return p
    A=np.linspace(0,2*math.pi,160,endpoint=False);C=np.array([yol(a) for a in A])
    for _ in range(6):C=.5*C+.25*(np.roll(C,1,0)+np.roll(C,-1,0))
    T=np.roll(C,-1,0)-np.roll(C,1,0);T/=np.linalg.norm(T,axis=1,keepdims=True);Nn=np.stack([T[:,1],-T[:,0]],1);B=np.linspace(0,2*math.pi,24,endpoint=False);P=[]
    for i,a in enumerate(A):
        q=abs(math.sin(a));k=1+.16*math.exp(-((math.degrees(a)%180-32 if a<math.pi else 99)/10)**2)+.16*math.exp(-((180-math.degrees(a)-32 if a<math.pi else 99)/10)**2)     # bosh barmoq joyi qalinroq
        P.append([(C[i,0]+Nn[i,0]*.0150*k*math.cos(b),C[i,1]+Nn[i,1]*.0150*k*math.cos(b),.0182*k*math.sin(b)) for b in B])
    v,f=tor(P,True,True);mesh('rulchambar',v,f,mt['rul'],1,e);chok('rulchok',[(C[i,0]-Nn[i,0]*.0147,C[i,1]-Nn[i,1]*.0147,.0035*(-1)**i) for i in range(0,160)],mt['ip'],e,.0058,.0046,.0006)
    # kegaylar: 9, 3 va 6 soatda; chambarga kengayib kiradi
    def kegay(a,w0,w1,r0,r1,n='kegay'):
        d=np.array([math.cos(a),math.sin(a)]);s=np.array([-d[1],d[0]]);P=[]
        for u in np.linspace(0,1,9):r=r0+(r1-r0)*u;w=w0+(w1-w0)*u+.010*sm((u-.72)/.28)+.010*sm((.2-u)/.2);h=.012-.010*math.sin(u*math.pi)*.6;P.append([(*(d*r+s*w*e),h+zz) for e,zz in((-1,-.010),(-1,-.002),(-.86,.0015),(-.5,.002),(.5,.002),(.86,.0015),(1,-.002),(1,-.010),(0,-.012))])
        v,f=tor(P,False,True);mesh(n,v,f,mt['kumush'] if n=='kegay' else mt['qora'],2,e)
    kegay(0,.021,.017,.045,RR-.008);kegay(math.pi,.021,.017,.045,RR-.008)
    for s in(-1,1):kegay(math.radians(-90)+s*.20,.009,.008,.05,.140,'kegay')
    P=[]                                                                            # markaz: yumaloq uchburchaksimon yostiq
    for r,h in((.001,.036),(.30,.0355),(.60,.0335),(.82,.030),(.93,.025),(1.,.016),(1.,.0)):
        P.append([(.070*r*(1+.10*math.cos(2*a))*(abs(math.cos(a))**.15*1)*math.cos(a)/max(abs(math.cos(a)),1e-6)*abs(math.cos(a))**.75,.058*r*math.copysign(abs(math.sin(a))**.80,math.sin(a))-.004,h) for a in np.linspace(0,2*math.pi,72,endpoint=False)])
    v,f=tor(P,False,True);mesh('rulmarkaz',v,f,mt['qora'],1,e);q=[p for p in P[3]];chok('markazchok',[(x*.93,y*.93,z+.0026) for x,y,z in q+q[:1]],mt['ip'],e)
    v,f=tor([[(r*math.cos(a),r*math.sin(a)-.002,h) for a in np.linspace(0,2*math.pi,48,endpoint=False)] for r,h in((.0005,.0385),(.013,.0384),(.0150,.0375),(.0155,.034))],False,True);mesh('belgi',v,f,mt['kumush'],0,e,True,35);nay('belgi2',[(-.008,-.008,.0392),(0,.007,.0392),(.008,-.008,.0392)],.0011,mt['qora'],False,e)      # oʻylab topilgan belgi
    for s in(1,-1):                                                                 # tugmalar va uzatma yaprogʻi
        for i,(dx,dy) in enumerate(((.083,.008),(.083,-.010),(.104,.008),(.104,-.010))):quti((s*dx-.0085,dy-.0065,.0125),(s*dx+.0085,dy+.0065,.0165),mt['qora2'],.0022,(0,0,0),e)
        P=[[(s*(.085+.062*u),.036-.075*w+.022*u*(1-w),-.030-.004*math.sin(u*3)) for u in np.linspace(0,1,7)] for w in np.linspace(0,1,7)];v,f=tor(P);o=mesh('yaproq',v,f,mt['karbon'],1,e);q=o.modifiers.new('q','SOLIDIFY');q.thickness=.003
    d=nay('ustun',[(0,0,.01),(0,0,-.20)],.030,mt['qora'],False,e)
    for s in(1,-1):nay('richag',[(s*.03,.012,-.055),(s*.11,.020,-.052),(s*.155,.026,-.048)],.0065,mt['qora'],False,e)
    return e
def orindiq(y0,mt):
    """sport oʻrindiq: suyanchiq va oʻtirgich, yon yostiqlar, boʻlaklar orasidagi choklar"""
    R0=V((.205,0,.235));a=math.radians(23);dr=V((math.sin(a),0,math.cos(a)));nr=V((-math.cos(a),0,math.sin(a)));en=lambda v:np.interp(v,[0,.12,.40,.62,.70,.78,.90,1],[.225,.235,.262,.245,.175,.125,.120,.095])
    def yuza(t,v):w=en(v);b=sm((abs(t)-.50)/.42);bol=.088*np.interp(v,[0,.1,.45,.66,.76,1],[.75,.95,1,.55,.15,.10]);egi=.022*math.sin(min(v/.62,1)*math.pi)*(1-b)-.0*v;h=.0045*(1-b)*(.5-.5*math.cos(2*math.pi*v*14)) if v<.60 else 0;bosh=.035*sm((v-.74)/.1);return w*t,bol*b-egi*0+.012+bosh+h-.05*sm((abs(t)-.93)/.07)
    L=.86;Vn=np.linspace(0,1,69);T=np.sin(np.linspace(-1,1,33)*math.pi/2);P=[]
    for v in Vn:
        c=R0+dr*(L*v);ro=[]
        for t in T:x,d=yuza(t,v);ro.append(c+V((0,x,0))+nr*d)
        for t in T[::-1][1:-1]:x,d=yuza(t,v);ro.append(c+V((0,x*.97,0))-nr*(.055+.020*math.cos(t*1.5)-.02*v))
        P.append(ro)
    v,f=tor(P,False,True);k=len(P[0]);f+=[tuple(range(k))[::-1],tuple(len(P)*k-k+j for j in range(k))];o=mesh('suyanchiq',v,f,mt['charm'],1);o.location.y=y0;o.data.materials.append(mt['qoracharm']);n=len(T)
    for p in o.data.polygons:
        j=p.index%k
        if j>=n-1 or p.index>=(len(P)-1)*k or not(5<=j<n-6):p.material_index=1
    for s in(1,-1):
        for tt in(.50,):Q=[R0+dr*(L*v)+V((0,y0+yuza(s*tt,v)[0],0))+nr*(yuza(s*tt,v)[1]+.0015) for v in np.linspace(.03,.66,60)];nay('hoshiya',Q,.0022,mt['qoracharm']);chok('chok',[q+V((0,s*.006,0))+nr*.0022 for q in Q],mt['ip'])
    C0=V((.235,0,.250));cd=V((-1,0,.13)).normalized();cn=V((.13,0,1)).normalized();P=[]
    def yu(t,u):b=sm((abs(t)-.52)/.40);w=.245-.02*u;h=.0045*(1-b)*(.5-.5*math.cos(2*math.pi*u*10));return w*t,.060*b*(1-.3*u)+h-.035*sm((u-.90)/.1)-.03*sm((abs(t)-.93)/.07)
    for u in np.linspace(0,1,49):c=C0+cd*(.50*u);ro=[c+V((0,yu(t,u)[0],0))+cn*yu(t,u)[1] for t in T];ro+=[c+V((0,.97*yu(t,u)[0],0))-cn*.12 for t in T[::-1][1:-1]];P.append(ro)
    v,f=tor(P,False,True);f+=[tuple(range(k))[::-1],tuple(len(P)*k-k+j for j in range(k))];o=mesh('otirgich',v,f,mt['charm'],1);o.location.y=y0;o.data.materials.append(mt['qoracharm'])
    for p in o.data.polygons:
        j=p.index%k
        if j>=n-1 or p.index>=(len(P)-1)*k or not(5<=j<n-6):p.material_index=1
    for s in(1,-1):Q=[C0+cd*(.50*u)+V((0,y0+yu(s*.52,u)[0],0))+cn*(yu(s*.52,u)[1]+.0015) for u in np.linspace(.02,.93,50)];nay('hoshiya',Q,.0022,mt['qoracharm']);chok('chok',[q+V((0,s*.006,0))+cn*.0022 for q in Q],mt['ip'])
def qayta(o,ich,mt,n):
    """kuzov panelining ichki nusxasi: salon tomonga siljigan qoplama"""
    from mathutils.bvhtree import BVHTree
    q=o.copy();q.data=o.data.copy();bpy.context.scene.collection.objects.link(q);q.name=n;q.modifiers.clear();q.data.materials.clear();q.data.materials.append(mt);c=V((.15,0,.55));X=[v.normal.copy() for v in q.data.vertices]
    for v,nn in zip(q.data.vertices,X):
        s=1 if nn.dot(c-v.co)>0 else -1;v.co+=nn*s*ich
    for p in q.data.polygons:p.material_index=0
    return q
def shisha_tuzat():
    """yupqa oyna: ichkaridan qaralganda Fresnel toʻliq qaytaruvchi boʻlib qolmasin (salonni qorongʻi qilgan xato)"""
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        t=m.node_tree
        for f in [n for n in t.nodes if n.type=='FRESNEL']:
            if not any(n.type=='BSDF_TRANSPARENT' for n in t.nodes) or f.inputs[0].links or m.name in('linzashisha',) or m.name.startswith(('koz','k3')):continue
            g=t.nodes.new('ShaderNodeNewGeometry');r=t.nodes.new('ShaderNodeMapRange');r.inputs[3].default_value=1.5;r.inputs[4].default_value=1/1.5;t.links.new(g.outputs['Backfacing'],r.inputs[0]);t.links.new(r.outputs[0],f.inputs[0])
def salon(papka):
    for o in list(bpy.data.objects):
        if o.name=='Torus' or (o.name.split('.')[0]=='Cube' and o.name in('Cube','Cube.001','Cube.002','Cube.003','Cube.004','Cube.005','Cube.006','Cube.007','Cube.008')):bpy.data.objects.remove(o)
    mt=dict(rul=charm('rulcharm',(.016,.015,.015),.50),qora=charm('qorayumshoq',(.012,.012,.013),.55),qora2=M('pianino',(.008,.008,.009),.16),charm=charm('tancharm',(.20,.085,.035),.42),qoracharm=charm('qoracharm',(.018,.017,.017),.45),ip=M('ip',(.55,.27,.11),.8),kumush=M('kumush',(.42,.42,.43),.30,1),karbon=bpy.data.materials.get('karbon') or M('kb',(.02,)*3,.2),alk=charm('alkantara',(.020,.020,.022),.95,.6,1),gilam=charm('gilamcha',(.012,.012,.013),1.,1,1),ich=M('ichqora2',(.004,)*3,.9))
    ob={o.name:o for o in bpy.data.objects};[qayta(ob[n],d,mt['alk'],n+'_ich') for n,d in(('tom',.016),('qirra',.014))]
    # ---- old panel: kesim y boʻylab oʻzgaradi
    Y=np.linspace(-.745,.745,121);P=[]
    for y in Y:
        u=abs(y)/.745;ol=-.735+.16*u**2.6;hv=.018*math.exp(-((y-YD)/.20)**4);pz=.845-.035*u**3;tk=-.455+.06*u**4;yo=-.40+.075*math.exp(-(y/.17)**4)
        K=[(ol,pz-.03),(ol+.01,pz-.004),(ol+.08,pz+.006),(-.55,pz+.006+hv*.4),(tk-.03,pz-.002+hv*.3),(tk,pz-.016),(tk+.004,pz-.030),(tk-.012,pz-.050),(tk-.014,pz-.085),(tk-.004,pz-.100),(tk+.010,pz-.112),(tk+.006,pz-.16),(tk-.03,pz-.25),(tk-.10,pz-.36),(ol+.1,pz-.42)];P.append([(x,y,z) for x,z in K])
    v,f=tor(P);o=mesh('panel',v,f,mt['qoracharm'],2);o.data.materials.append(mt['karbon']);k=len(P[0])-1
    for p in o.data.polygons:
        if p.index%k in(7,8):p.material_index=1
    Q=[V(p[4])+V((-.004,0,.0025)) for p in P][4:-4];chok('panelchok',Q,mt['ip']);Q=[V(p[9])+V((.003,0,.000)) for p in P][4:-4];nay('panelchiziq',[V(p[10])+V((.0025,0,.004)) for p in P][3:-3],.0016,mt['kumush'])
    for y in(-.665,.0-.155,.155,.665):                                              # havo tirqishlari
        s=1 if abs(y)>.5 else .9;x=np.interp(abs(y),[0,.745],[-.462,-.40])+.004;z=.772-.012*(abs(y)>.5);quti((x-.020,y-.060*s,z-.022),(x+.002,y+.060*s,z+.022),mt['ich'],.008);R=.058*s
        L=[(x+.004,y+R*math.copysign(abs(math.cos(a))**.4,math.cos(a)),z+.021*math.copysign(abs(math.sin(a))**.4,math.sin(a))) for a in np.linspace(0,2*math.pi,60,endpoint=False)];nay('havoramka',L,.0026,mt['kumush'],True)
        for i in(-1,0,1):quti((x-.012,y-R*.96,z+i*.011-.0012),(x+.004,y+R*.96,z+i*.011+.0012),mt['qora2'],.0008,(0,-.25,0))
    def ek(n,c,w,h,og,m,ram=.006,burY=0):
        """haydovchiga qaragan ekran (sal burilgan)"""
        zz=V((math.cos(og)*math.cos(burY),math.cos(og)*math.sin(burY),math.sin(og)));yy=(V((0,0,1))-zz*zz.z).normalized();xx=yy.cross(zz);g=bpy.data.objects.new(n,None);bpy.context.scene.collection.objects.link(g);g.matrix_world=MX([[xx[i],yy[i],zz[i],c[i]] for i in range(3)]+[[0,0,0,1]])
        quti((-w/2-ram,-h/2-ram,-.012),(w/2+ram,h/2+ram,-.0008),mt['qora2'],.004,ota=g);e=mesh(n+'_e',[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],m,0,g,False);e.data.uv_layers.new().data.foreach_set('uv',[0,0,1,0,1,1,0,1]);return g
    ek('pribor',(-.436,YD,.816),.300,.1067,math.radians(20),ekran('pribor_m',papka+'/pribor.png'));ek('markaz',(-.418,-.005,.832),.235,.151,math.radians(14),ekran('markaz_m',papka+'/markaz.png',1.5),.006,math.radians(-9))
    P=[]                                                                            # priborlar soyaboni
    for t in np.linspace(-1,1,41):
        y=YD+.205*t;e=(1-abs(t)**5);P.append([(-.60,y,.843),(-.56,y,.846+.040*e),(-.48,y,.850+.050*e),(-.395,y,.845+.049*e),(-.382,y,.840+.047*e),(-.388,y,.838+.041*e),(-.47,y,.838+.036*e)])
    v,f=tor(P);mesh('soyabon',v,f,mt['qoracharm'],2);chok('soyabonchok',[V(p[3])+V((0,0,.0016)) for p in P][2:-2],mt['ip'])
    # ---- tunnel, uzatma dastagi
    P=[]
    for x in np.linspace(-.46,.62,40):
        h=.50-.10*sm((x+.46)/.30)+.045*sm((x-.02)/.12);w=.105+.015*sm((-.2-x)/.2);P.append([(x,-w-.02,.20),(x,-w,h-.03),(x,-w+.006,h-.008),(x,-w+.022,h),(x,-.03,h+.002),(x,.03,h+.002),(x,w-.022,h),(x,w-.006,h-.008),(x,w,h-.03),(x,w+.02,.20)])
    v,f=tor(P);o=mesh('tunnel',v,f,mt['qoracharm'],2);o.data.materials.append(mt['karbon'])
    for p in o.data.polygons:
        if p.index%9 in(3,4,5) and p.index//9<17:p.material_index=1
    for s in(1,-1):chok('tunnelchok',[V(p[3] if s<0 else p[6])+V((0,0,.0015)) for p in P][17:],mt['ip'])
    quti((-.20,-.030,.405),(-.10,.030,.412),mt['qora2'],.003);P=[[(-.150+.018*r*math.cos(a)*1.25+(.0-.012*h),.018*r*math.sin(a),.408+.085*h) for a in np.linspace(0,2*math.pi,32,endpoint=False)] for r,h in((.55,0),(.5,.35),(.62,.55),(1.05,.72),(1.15,.90),(.95,1.02),(.5,1.06),(.01,1.07))];v,f=tor(P,False,True);mesh('dastak',v,f,mt['qora2'],1)
    for s in(1,-1):quti((-.02,s*.052-.036,.404),(.06,s*.052+.036,.412),mt['ich'],.01) if s<0 else None
    # ---- eshik ichi
    from mathutils.bvhtree import BVHTree
    for s in(1,-1):
        X=np.linspace(-.66,.46,57);Z=[.26,.30,.36,.44,.515,.530,.545,.575,.600,.612,.640,.70,.755,.790,.812,.822,.829];P=[]
        for z in Z:
            ro=[]
            for x in X:
                u=(x+.10)/.56;tir=.060*sm((z-.515)/.03)*sm((.612-z)/.012)*sm((1.0-abs(u))/.35)*(1 if x>-.42 else sm((x+.60)/.18));y=.815-.055*sm((z-.62)/.19)**1.3-.012*math.sin((z-.26)*6)-tir;y-=.018*sm((z-.800)/.02)*0;y=.800 if z>.825 else y;ro.append((x,s*y,z+.012*sm((x-.1)/.4)*(z>.7)))
            P.append(ro)
        v,f=tor(P);o=mesh('eshikich',v,f,mt['qoracharm'],2);o.data.materials.append(mt['charm']);k=len(X)-1
        for p in o.data.polygons:
            if p.index//k in(9,10,11):p.material_index=1
        for i in(9,12):Q=[V(q)+V((0,-s*.0022,.0)) for q in P[i]][3:-3];chok('eshikchok',Q,mt['ip'])
        nay('eshikdastak',[(-.30,s*.765,.66),(-.29,s*.750,.66),(-.20,s*.748,.664),(-.19,s*.765,.664)],.0055,mt['kumush'])
        nay('belchiziq',[V(q)+V((0,-s*.002,.004)) for q in P[-1]],.004,mt['qora2'])
        for r,m in((.075,mt['ich']),):
            a=np.linspace(0,2*math.pi,49)[:-1];L=[(-.46+r*math.cos(t),s*.798,.375+r*math.sin(t)) for t in a];nay('karnay',L,.003,mt['kumush'],True);mesh('karnayich',L,[tuple(range(48))],m)
    # ---- pol, orqa devor, pedallar
    mesh('pol',[(-1.05,-.80,.215),(.72,-.80,.215),(.72,.80,.215),(-1.05,.80,.215)],[(0,1,2,3)],mt['gilam']);mesh('oldtosiq',[(-1.0,-.77,.215),(-1.0,.77,.215),(-.74,.70,.80),(-.74,-.70,.80)],[(0,1,2,3)],mt['gilam']);quti((.60,-.78,.2),(.70,.78,.90),mt['alk'],.03);[mesh('yondevor',[(-1.00,s*.77,.2),(-.60,s*.79,.2),(-.60,s*.77,.80),(-.80,s*.72,.76)],[(0,1,2,3)],mt['gilam']) for s in(1,-1)];shisha_tuzat()
    for y,w in((YD+.02,.045),(YD-.13*-1+.02,.026)):quti((-.80,y-w,.27),(-.785,y+w,.36),mt['kumush'],.004,(0,-.5,0))
    # ---- orqa koʻrinish oynasi
    g=bpy.data.objects.new('ORQAOYNA',None);bpy.context.scene.collection.objects.link(g);g.location=(-.225,-.02,1.030)
    def sh(w,h,x):return [(x,w*math.copysign(abs(math.cos(a))**.45,math.cos(a)),h*math.copysign(abs(math.sin(a))**.45,math.sin(a))) for a in np.linspace(0,2*math.pi,64,endpoint=False)]
    v,f=tor([sh(.05,.01,-.040),sh(.105,.024,-.032),sh(.123,.033,-.014),sh(.125,.035,0),sh(.122,.032,.0015)],False,True);mesh('oynaqobiq',v,f,mt['qora2'],1,g);mesh('oynayuza',sh(.1222,.0322,.0012),[tuple(range(64))],M('oynam',(.86,.87,.88),.0,1),0,g,False);nay('oynaoyoq',[(-.250,-.02,1.035),(-.265,-.02,1.052),(-.275,-.02,1.064)],.009,mt['qora2'])
    R=rul(mt);orindiq(YD,mt);orindiq(-YD,mt);return dict(mt=mt,rul=R,oyna=g)
