# generate tiling textures with PIL
from PIL import Image, ImageDraw, ImageFilter
import random, math
random.seed(7)
D='/home/claude/work/tex/'
# chopon: indigo quilted, vertical seams; tile represents 4 quilt columns
W,H=512,512
im=Image.new('RGB',(W,H),(17,22,44)); px=im.load()
for y in range(H):
    for x in range(W):
        n=random.randint(-6,6)
        c=px[x,y]; px[x,y]=(c[0]+n,c[1]+n,c[2]+n)
d=ImageDraw.Draw(im)
for i in range(4):
    x0=i*W//4
    # puffy shading across each column
    for x in range(W//4):
        t=math.sin(math.pi*x/(W//4))
        for y in range(0,H):
            c=px[x0+x,y]; k=0.82+0.22*t
            px[x0+x,y]=(int(c[0]*k),int(c[1]*k),int(c[2]*k))
    d.line([(x0,0),(x0,H)],fill=(14,16,34),width=3)
    for y in range(0,H,10): d.point((x0+2,y),fill=(150,120,60))  # stitch
im=im.filter(ImageFilter.GaussianBlur(0.6)); im.save(D+'chopon.png')
# lamellar armour plates: rows of plates, staggered
W,H=512,512
im=Image.new('RGB',(W,H),(20,20,22)); d=ImageDraw.Draw(im)
rows,cols=8,10
ph=H//rows; pw=W//cols
for r in range(rows):
    off=(pw//2)*(r%2)
    for c in range(-1,cols+1):
        x=c*pw+off; y=r*ph
        base=random.randint(118,140)
        for k in range(ph-4):
            s=int(base*(0.75+0.35*(k/(ph-4))))
            d.line([(x+3,y+2+k),(x+pw-3,y+2+k)],fill=(s,s,int(s*1.03)))
        d.rectangle([x+2,y+1,x+pw-2,y+ph-2],outline=(40,38,36))
        for rx in (x+pw//2-6,x+pw//2+6): d.ellipse([rx-2,y+6,rx+2,y+10],fill=(176,140,70))
im=im.filter(ImageFilter.GaussianBlur(0.5)); im.save(D+'sovut.png')
# chainmail
W=256; im=Image.new('RGB',(W,W),(25,25,27)); d=ImageDraw.Draw(im)
s=16
for j in range(0,W+s,s//2):
    for i in range(0,W+s,s):
        o=(s//2)*((j//(s//2))%2)
        d.ellipse([i+o-s//2,j-s//2,i+o+s//2,j+s//2],outline=(150,150,155),width=3)
im.save(D+'sovut_halqa.png')
# sash: crimson silk with gold stripes
W,H=256,256; im=Image.new('RGB',(W,H),(105,12,16)); d=ImageDraw.Draw(im)
for y0 in (28,36,220,228): d.line([(0,y0),(W,y0)],fill=(200,160,60),width=4)
for x in range(0,W,32):
    d.polygon([(x,128),(x+16,108),(x+32,128),(x+16,148)],outline=(205,165,70),width=2)
im.save(D+'belbog.png')
# leather
W=256; im=Image.new('RGB',(W,W),(40,22,12)); px=im.load()
for y in range(W):
    for x in range(W):
        n=random.randint(-10,10); c=px[x,y]; px[x,y]=(c[0]+n,c[1]+int(n*.7),c[2]+int(n*.5))
im=im.filter(ImageFilter.GaussianBlur(1.0)); im.save(D+'charm.png')
print('ok')
