import re,sys
n,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
t=open(f'/home/claude/asr/matn/{n}.txt').read()
t=' '.join(re.sub(r'^\[[\d:.]+\] ?','',l) for l in t.splitlines());t=re.sub(r'\s+',' ',t)
print(len(t));print(t[a:b])
