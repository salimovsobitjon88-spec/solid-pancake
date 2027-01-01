"""9 ta dars: omnilingual 1B CTC, yozuvi tilga qarab cheklanadi"""
import onnxruntime as ort,sherpa_onnx as s,numpy as np,subprocess as sp,json,os,sys,time
A='/home/claude/asr/';P=A+'sherpa-onnx-omnilingual-asr-1600-languages-1B-ctc-int8-2025-11-12/';o=ort.SessionOptions();o.intra_op_num_threads=2;S=ort.InferenceSession(P+'model.int8.onnx',o);I=S.get_inputs()
T=[l.rstrip('\n').rsplit(' ',1)[0] for l in open(P+'tokens.txt',encoding='utf8')];print([(i.name,i.shape,i.type) for i in I],T[:8],len(T))
YO={'hi':((0x900,0x97f),),'ar':((0x600,0x6ff),),'fa':((0x600,0x6ff),),'az':((0x41,0x24f),(0x259,0x259)),'tr':((0x41,0x24f),)}
def niqob(t): return np.array([0. if i<4 or c.strip()=='' or c in "'.,?" or all(any(a<=ord(x)<=b for a,b in YO[t]) or 'a'<=x.lower()<='z' or x.isdigit() for x in c) else -1e9 for i,c in enumerate(T)],np.float32)
R=json.load(open('/home/claude/darslar/royxat.json'));L=R if isinstance(R,list) else list(R.values());B=time.time();LIM=float(sys.argv[1])
for r in sorted((r for r in L if r['holat']=='navbatda'),key=lambda r:r['s']):
    n=r['n'][5:];f=A+f'matn/{n}.txt'
    if os.path.exists(f): continue
    q=A+f'matn/{n}.qism.json';D=json.load(open(q)) if os.path.exists(q) else [];m=niqob(r['til']);a=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',r['yol'][0],'-vn','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True,stdin=sp.DEVNULL).stdout,np.int16).astype(np.float32)/32768
    c=s.VadModelConfig();c.silero_vad.model=A+'silero_vad.onnx';c.silero_vad.min_silence_duration=.35;c.silero_vad.max_speech_duration=9;c.sample_rate=16000;v=s.VoiceActivityDetector(c,buffer_size_in_seconds=100);G=[]
    def ol():
        while not v.empty():
            b0,w=v.front.start,np.array(v.front.samples,np.float32);v.pop();q=max(1,int(np.ceil(len(w)/160000)))
            for i_,y_ in enumerate(np.array_split(w,q)): G.append(((b0+i_*len(w)//q)/16000,y_))
    for i in range(0,len(a),512): v.accept_waveform(a[i:i+512]);ol()
    v.flush();ol();t0=time.time()
    for x,g in G[len(D):]:
        g=(g-g.mean())/(g.std()+1e-5);y=S.run(None,{I[0].name:g[None]})[0][0]+m;k=y.argmax(-1);k=k[np.r_[True,k[1:]!=k[:-1]]];D.append(f'[{int(x//60)}:{int(x%60):02d}] '+''.join(T[j] for j in k if j>=4).strip())
        if len(D)%15==0: json.dump(D,open(q,'w'))
        if time.time()-B>LIM: json.dump(D,open(q,'w'));print(n,'qism',len(D),len(G));sys.exit()
    open(f,'w').write('\n'.join(D)+'\n');os.path.exists(q) and os.remove(q);print(n,r['til'],r['s'],round(time.time()-t0),flush=True)
