import sys,gzip,base64
p=sys.argv[1]
s=open(p,encoding='utf-8').read()
assert 'alpomish' not in s, 'already'
glb=open('/home/claude/work/out/alpomish_q.glb','rb').read()
m=base64.b64encode(gzip.compress(glb,9,mtime=0)).decode()
th='data:image/webp;base64,'+base64.b64encode(open('/home/claude/work/out/th.webp','rb').read()).decode()
assert s.count('tu={m:{')==1 and s.count('},th:{erkak:')==1 and s.count('},hd:{}};var xv={')==1
s=s.replace('tu={m:{','tu={m:{alpomish:"'+m+'",',1)
s=s.replace('},th:{erkak:','},th:{alpomish:"'+th+'",erkak:',1)
old='sardor:["Sardor","Olapar seriali",1],'
assert s.count(old)==1
s=s.replace(old,old+'alpomish:["Alpomish","Dostonlar",1],',1)
old2="Bo'yi: erkak 1.8, ayol 1.6,"
assert s.count(old2)==1
s=s.replace(old2,"Bo'yi: erkak 1.8, ayol 1.6, Alpomish 1.85 (\"Alpomish\" dostonining pahlavoni: dubulg'a, sovut, chopon, orqasida kamon va o'qdon; kiyim rangi c faqat choponni bo'yaydi),",1)
open(p,'w',encoding='utf-8').write(s)
print('patched',len(m)//1024,'KB')
