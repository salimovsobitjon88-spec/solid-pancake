"""priborlar va markaziy ekran rasmlari (oʻz dizaynimiz)"""
import math,sys,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F=next(p for p in('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if __import__('os').path.exists(p))
def ft(s):return ImageFont.truetype(F,s)
def matn(d,x,y,t,s,c=(235,240,245)):d.text((x,y),t,font=ft(s),fill=c,anchor='mm')
def nur(im,k=10):b=im.filter(ImageFilter.GaussianBlur(k));return Image.blend(im,__import__('PIL.ImageChops',fromlist=['x']).add(im,b),.8)
def pribor(f):
    W,H=1800,640;im=Image.new('RGB',(W,H),(3,4,6));d=ImageDraw.Draw(im);cx,cy,R=900,335,265
    def nq(cx,cy,r,a):return cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))
    for i in range(81):
        a=150+240*i/80;k=i%10==0;c=(230,45,35) if i>=70 else (200,210,220);d.line([nq(cx,cy,R,a),nq(cx,cy,R-(34 if k else 18),a)],fill=c,width=6 if k else 3)
        if k:x,y=nq(cx,cy,R-62,a);matn(d,x,y,str(i//10),34,c)
    d.arc((cx-R-16,cy-R-16,cx+R+16,cy+R+16),150,150+240*.33,fill=(240,120,40),width=10);a=150+240*.33;d.line([nq(cx,cy,R-90,a),nq(cx,cy,R-4,a)],fill=(255,90,40),width=9)
    matn(d,cx,cy-20,'58',150);matn(d,cx,cy+75,'mph',34,(150,160,170));matn(d,cx,cy+205,'D 6',52,(240,130,60))
    matn(d,300,120,'RANGE',28,(130,140,150));matn(d,300,180,'214 mi',58);d.line((150,250,450,250),fill=(50,56,62),width=3);matn(d,300,305,'TEMP',28,(130,140,150));d.rounded_rectangle((160,345,440,362),8,fill=(40,46,52));d.rounded_rectangle((160,345,305,362),8,fill=(90,170,230));matn(d,300,420,'FUEL',28,(130,140,150));d.rounded_rectangle((160,460,440,477),8,fill=(40,46,52));d.rounded_rectangle((160,460,365,477),8,fill=(235,235,235))
    matn(d,1500,120,'TRIP',28,(130,140,150));matn(d,1500,180,'46.8 mi',58);d.line((1350,250,1650,250),fill=(50,56,62),width=3);matn(d,1500,305,'NEXT TURN',28,(130,140,150));matn(d,1500,365,'12 mi',52);matn(d,1500,470,'6:42 PM',48);nur(im).save(f)
def markaz(f):
    W,H=1400,900;im=Image.new('RGB',(W,H),(14,18,23));d=ImageDraw.Draw(im);r=random.Random(3)
    for i in range(26):
        x,y=r.uniform(0,W),r.uniform(0,H);p=[(x,y)];a=r.uniform(0,6.28)
        for _ in range(40):a+=r.uniform(-.25,.25);x+=45*math.cos(a);y+=45*math.sin(a);p.append((x,y))
        d.line(p,fill=(38,46,55),width=r.choice((3,5,9)),joint='curve')
    p=[(520,900)];x,y=520,900;a=-1.35
    for i in range(20):a+=.16*math.sin(i*.55);x+=46*math.cos(a);y+=46*math.sin(a);p.append((x,y))
    d.line(p,fill=(25,80,150),width=26,joint='curve');d.line(p,fill=(70,160,255),width=15,joint='curve');x,y=p[6];d.polygon([(x,y-38),(x+27,y+28),(x,y+13),(x-27,y+28)],fill=(255,255,255))
    d.rounded_rectangle((900,60,1350,300),26,fill=(24,30,38));matn(d,1125,125,'Ridge Road',52);matn(d,1125,210,'12 mi   14 min',42,(140,190,240));d.rounded_rectangle((900,620,1350,840),26,fill=(24,30,38));matn(d,1125,690,'Open Road FM',44);d.rounded_rectangle((950,760,1300,770),5,fill=(60,68,78));d.rounded_rectangle((950,760,1090,770),5,fill=(240,130,60));d.rectangle((0,0,86,H),fill=(8,10,13))
    for i,c in enumerate(((240,130,60),(150,160,170),(150,160,170),(150,160,170))):d.rounded_rectangle((20,120+190*i,66,166+190*i),10,outline=c,width=5)
    nur(im,6).save(f)
if __name__=='__main__':
    o=sys.argv[1] if len(sys.argv)>1 else '.';pribor(o+'/pribor.png');markaz(o+'/markaz.png')
