"""koʻrilmagan darslar: har biridan vaqt boʻyicha teng 16 kadr, kalit kadrlarsiz"""
import json,subprocess,os,sys,time
from concurrent.futures import ThreadPoolExecutor as TP
from PIL import Image,ImageDraw,ImageFont
T0=time.time();D='/home/claude/darslar/varaq/';L=json.load(open('/home/claude/darslar/royxat.json'));L=L if isinstance(L,list) else list(L.values());F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
def bir(e):
    i=e['n'][-5:];o=D+i+'.jpg'
    if os.path.exists(o) or time.time()-T0>540:return
    n=16;c=Image.new('RGB',(1920,1080));g=ImageDraw.Draw(c)
    for k in range(n):
        t=e['s']*(k+.5)/n;r=subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-ss',str(t),'-i',e['yol'][0],'-frames:v','1','-vf','scale=480:270:force_original_aspect_ratio=decrease,pad=480:270:-1:-1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
        if len(r)==480*270*3:c.paste(Image.frombytes('RGB',(480,270),r),(k%4*480,k//4*270))
        g.text((k%4*480+6,k//4*270+4),f'{i} {int(t//60)}:{int(t%60):02}',font=F,fill='yellow',stroke_width=2,stroke_fill='black')
    c.save(o,quality=88)
q=[e for e in L if e['holat']=='organildi' and not e.get('tasvir')]
with TP(3) as p:list(p.map(bir,q))
print(len(os.listdir(D)),'/',len(q),round(time.time()-T0))
