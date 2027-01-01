import sys,subprocess,glob,json
from PIL import Image,ImageDraw,ImageFont
i,n=sys.argv[1],int(sys.argv[2]);f=glob.glob(f'/mnt/user-data/uploads/*{i}*')[0];d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout);F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16);c=Image.new('RGB',(1920,270*((n+3)//4)));g=ImageDraw.Draw(c)
for k in range(n):
    t=d*(k+.5)/n;subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-ss',str(t),'-i',f,'-frames:v','1','-vf','scale=480:270','/tmp/_k.png']);c.paste(Image.open('/tmp/_k.png').convert('RGB'),(k%4*480,k//4*270));g.text((k%4*480+6,k//4*270+4),f'{i} {int(t//60)}:{int(t%60):02}',font=F,fill='yellow',stroke_width=2,stroke_fill='black')
c.save(f'/tmp/au/d{i}.png');print(i,round(d/60,1))
