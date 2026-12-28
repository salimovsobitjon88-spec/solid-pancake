import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))));ARG,sys.argv=sys.argv,['t']
from inson import *
K_=dict(uzun=True,uz=2.4,K=22,kot=.02,tut=.5,rad=.0008)
ODAM={
'erkak':dict(m=dict(yosh={'young':.68,'old':.32},irq=(.05,.95,0),mushak=.05,nishon=[('chin/chin-width-incr',.45),('chin/chin-prominent-incr',.25),('nose/nose-scale-vert-incr',.15),('nose/nose-hump-incr',.25),('forehead/forehead-scale-vert-decr',.6),('head/head-fat-decr',.5),('torso/torso-muscle-pectoral-decr',1.),('torso/measure-shoulder-dist-decr',.35),('mouth/mouth-laugh-lines-in',.4),('mouth/mouth-upperlip-volume-incr',.15),('mouth/mouth-lowerlip-volume-incr',.35),('head/head-square',.25),('torso/measure-shoulder-dist-decr',.55),('chin/chin-bones-incr',.55),('chin/chin-height-incr',.20),('eyebrows/eyebrows-trans-down',.45),('forehead/forehead-trans-forward',.2)]+LR_('arms/*-upperarm-shoulder-muscle-decr',.7)+LR_('eyes/*-eye-bag-incr',.35)+LR_('eyes/*-eye-eyefold-down',.35)+LR_('cheek/*-cheek-bones-incr',.35)+LR_('cheek/*-cheek-volume-decr',.35)),tteri=(.92,.77,.66),teri='young_caucasian_male',tola='erkakcha',to=dict(),mel=.80,qiz=.2,qosh=12,qz=.95,qr=(.05,.03,.019),koz='brownlight',oyoq_yop=1,kiy=['male_koylak01','shoes01']),
'ayol':dict(m=dict(yosh={'young':1.},erkak=0.,irq=(.05,.95,0)),teri='young_caucasian_female',tteri=(1.,.86,.77),det=.75,tola='farqli',to=dict(uz=3.0,soni=42000,rad=.0019),mel=.80,qiz=.5,qosh=1,qz=1.3,qr=(.07,.042,.025),koz='green',kiy=['female_elegantsuit01','shoes03']),
'bobo':dict(m=dict(yosh={'old':1.},irq=(0,1.,0),vazn=.2),teri='old_caucasian_male',tola='short04',to=dict(uz=.50,yon_uz=.22,kot=.07,orqa=True),oq=(.50,.49,.47),mel=.12,qiz=0.,qosh=4,qz=.75,qr=(.33,.30,.26),koz='lightblue',oyoq_yop=1,kiy=['male_elegantsuit01','shoes04']),
'buvi':dict(m=dict(yosh={'old':1.},erkak=0.,irq=(0,1.,0),vazn=.25),teri='old_caucasian_female',tola='rehmanpolanski_hair_bun_brown',to=dict(uz=.5,yon_uz=.4,kot=.03,orqa=True,tut=.35),oq=(.58,.565,.54),mel=.10,qiz=0.,qosh=1,qz=.9,qr=(.30,.26,.22),koz='bluegreen',kiy=['female_elegantsuit01','shoes03'],tus={'female_elegantsuit01':(.75,.85,1.)}),
'ota':dict(m=dict(yosh={'young':.45,'old':.55},irq=(.0,.35,.65),mushak=.2,vazn=.2),teri='middleage_african_male',tola='short04',to=dict(uz=.07,yon_uz=.05,kot=.05,tut=.2),mel=1.,qiz=.1,qosh=10,qz=1.5,qr=(.012,.009,.007),koz='brown',oyoq_yop=1,kiy=['male_casualsuit05','shoes04']),
'ona':dict(m=dict(yosh={'young':.6,'old':.4},erkak=0.,irq=(.05,.95,0),vazn=.1),teri='middleage_caucasian_female',tola='long01',to=dict(K_,uz=3.0,K=26),mel=.38,qiz=.35,qosh=4,qz=1.1,qr=(.10,.065,.04),koz='brownlight',kiy=['toigo_female_double-breasted_suit','shoes03']),
'bola':dict(m=dict(yosh={'child':1.},irq=(0,1.,0)),teri='young_caucasian_male2',tola='culturalibre_hair_02',to=dict(uz=.24,yon_uz=.13,tut=.35,kot=.07),mel=.33,qiz=.4,qosh=4,qz=.8,qr=(.12,.075,.045),koz='blue',oyoq_yop=1,kiy=['male_casualsuit06','shoes06']),
'qiz':dict(m=dict(yosh={'child':1.},erkak=0.,irq=(.0,1.,0)),teri='young_caucasian_female2',tola='ponytail01',to=dict(K_,uz=2.0),mel=.45,qiz=.7,qosh=1,qz=.8,qr=(.11,.062,.035),koz='green',oyoq_yop=1,kiy=['female_casualsuit01','shoes05'])}
def portret(n,fayl,W=560,H=680,sp=48,burch=.35,uz=13,lens=85,dz=-.25,mimi=None,butun=False):
    bpy.ops.wm.read_factory_settings(use_empty=True);m,O=inson(ODAM[n]);r=O['suyak'];turish(r);mim(O,**(mimi or dict(kulgi=.18)));sc,c=yuz.studiya(W,H,sp);sifat.yorug(sc,'courtyard',.36,120);z=m['koz'][1][0][2]
    for l in list(sc.objects):
        if l.type=='LIGHT':
            k=l.name.split('.')[0];l.location=V(l.location)*2.2+V((0,0,z));l.data.size*=2;l.data.energy={'asosiy':430,'toldiruvchi':10,'kontur':230}[k];l.data.color={'asosiy':(1,.95,.89),'toldiruvchi':(.9,.94,1),'kontur':(1,.93,.84)}[k]
    if butun:
        zb=m['tag_z'];jh=__import__('jihoz');jh.quti(400,400,.1,(0,0,zb-.05),yuz.mat('pol',(.22,.20,.18),.7)[0],0);h=z-zb+1.4;t=V((0,0,zb+h/2-.35));c.data.lens=60;uz=h*60/36*1.12
        for l in sc.objects:
            if l.type=='LIGHT':l.location*=1.8;l.data.energy*=4;l.data.size*=2
    else: t=V((0,0,z+dz));c.data.lens=lens
    c.location=t+V((math.sin(burch)*uz,-math.cos(burch)*uz,.2));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update();sc.cycles.denoising_prefilter='ACCURATE';sc.cycles.use_adaptive_sampling=False;e=m['koz'][1][0];c.data.dof.use_dof=not butun;c.data.dof.focus_distance=(V(e)-c.location).length;c.data.dof.aperture_fstop=1.8
    sc.view_settings.use_white_balance=True;sc.view_settings.white_balance_temperature=5900;sc.render.filepath=fayl;bpy.ops.render.render(write_still=True);return m,O
if __name__=='__main__': portret(ARG[1],f'/tmp/p_{ARG[1]}{"_b" if len(ARG)>2 else ""}.png',butun=len(ARG)>2,**(dict(W=300,H=600,sp=20) if len(ARG)>2 else {}))
