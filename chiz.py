"""Multfilm 3D, kompyuter versiyasi: loyihalar/ papkasidagi loyihalarni ketma-ket video qiladi.
python chiz.py --bolak 0 --bolaklar 16      kadrlarning bir qismi -> bolak-00.mp4
python chiz.py --ovoz                       butun film ovozi -> ovoz.wav
python chiz.py --rasm 0                     bitta kadr -> rasm.png
Loyihada "blender" amallari bo'lsa (S.bl), kadrlarni haqiqiy Blender 5.3.1 chizadi (blender/ papkasi: shu repo, blender shoxi)."""
import sys, argparse, asyncio, base64, glob, json, os, subprocess, threading, functools, http.server, time, wave
from playwright.async_api import async_playwright
a = argparse.ArgumentParser(); a.add_argument('--bolak', type=int, default=0); a.add_argument('--bolaklar', type=int, default=1); a.add_argument('--ovoz', action='store_true'); a.add_argument('--rasm', type=int); a.add_argument('--fayl'); a.add_argument('--dan', type=int); a.add_argument('--gacha', type=int); a.add_argument('--chiqish'); A = a.parse_args()
OLCHAM = int(os.environ.get('OLCHAM', 1080)); SIFAT = int(os.environ.get('SIFAT', 8)); FPS = 24
L = [A.fayl] if A.fayl else sorted(glob.glob('loyihalar/*.json')); assert L, 'loyihalar/ papkasida loyiha yo\'q'

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *x): pass

def yoz(ok): return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', '-vf', f'scale={ok[0]}:{ok[1]}:force_original_aspect_ratio=decrease,pad={ok[0]}:{ok[1]}:-1:-1,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-g', '48', A.chiqish or f'bolak-{A.bolak:02d}.mp4'], stdin=subprocess.PIPE)

async def main():
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory='.')); threading.Thread(target=s.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        b = await p.chromium.launch(channel=os.environ.get('BRAUZER') or None, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--js-flags=--max-old-space-size=6000'])
        g = await b.new_page(viewport={'width': 1280, 'height': 800}); g.set_default_timeout(0); g.on('pageerror', lambda e: print('XATO', e, flush=True))
        await g.goto(f'http://127.0.0.1:{s.server_port}/' + os.environ.get('SAHIFA', 'kompyuter.html')); await g.wait_for_function('window.__t')
        async def och(f): await g.evaluate("async f=>{const q=await (await fetch('/'+f)).json();__t.load(q);await __t.ready();await new Promise(r=>setTimeout(r,1500))}", f)
        N = [round(json.load(open(f, encoding='utf-8'))['S']['dur'] * FPS) for f in L]; T = sum(N)
        if A.ovoz:
            w = wave.open('ovoz.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000)
            for f, n in zip(L, N):
                await och(f); d = n / FPS; t = 0
                while t < d - 1e-6:
                    l = min(20, d - t); r = await g.evaluate("async([t,l])=>{const b=await __t.mixSeg(__t.S.aud,t,l),L=b.getChannelData(0),R=b.numberOfChannels>1?b.getChannelData(1):L,o=new Int16Array(L.length*2);for(let i=0;i<L.length;i++){o[i*2]=Math.max(-1,Math.min(1,L[i]))*32767;o[i*2+1]=Math.max(-1,Math.min(1,R[i]))*32767}const u=new Uint8Array(o.buffer);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)}", [t, l]); w.writeframes(base64.b64decode(r)); t += l
            w.close()
            if os.path.exists('umumiy-ovoz.json'):  # butun film bo'ylab musiqa va tovushlar
                import numpy as np
                U = json.load(open('umumiy-ovoz.json')); r_ = wave.open('ovoz.wav'); X = np.frombuffer(r_.readframes(r_.getnframes()), np.int16).astype(np.float32).reshape(-1, 2).copy(); r_.close(); d = len(X) / 48000; t = 0
                while t < d - 1e-3:
                    l = min(20, d - t); r = await g.evaluate("async([u,t,l])=>{const b=await __t.mixSeg(u,t,l),L=b.getChannelData(0),R=b.numberOfChannels>1?b.getChannelData(1):L,o=new Int16Array(L.length*2);for(let i=0;i<L.length;i++){o[i*2]=Math.max(-1,Math.min(1,L[i]*.5))*32767;o[i*2+1]=Math.max(-1,Math.min(1,R[i]*.5))*32767}const u8=new Uint8Array(o.buffer);let s='';for(let i=0;i<u8.length;i+=32768)s+=String.fromCharCode(...u8.subarray(i,i+32768));return btoa(s)}", [U, t, l])
                    q = np.frombuffer(base64.b64decode(r), np.int16).astype(np.float32).reshape(-1, 2) * 2; a0 = round(t * 48000); n_ = min(len(q), len(X) - a0); X[a0:a0 + n_] += q[:n_]; t += l
                X = np.tanh(X / 32768 * 1.05) * 31000; w = wave.open('ovoz.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(X.astype(np.int16).tobytes()); w.close()
            print('ovoz tayyor', T / FPS, 's'); await b.close(); return
        f0, f1 = (A.rasm, A.rasm + 1) if A.rasm is not None else (A.dan, A.gacha) if A.dan is not None else (T * A.bolak // A.bolaklar, T * (A.bolak + 1) // A.bolaklar)
        ff = None; ok = None
        if A.dan is not None: await och(sorted(glob.glob('loyihalar/*.json'))[0]); ok = await g.evaluate('q=>__t.size(q)', OLCHAM)
        t0 = time.time(); base = 0
        for f, n in zip(L, N):
            lo, hi = max(f0, base), min(f1, base + n)
            q = json.load(open(f, encoding='utf-8'))['S']; usul = os.environ.get('CHIZUVCHI', 'avto'); bl = os.path.isdir('blender') and A.rasm is None and (usul == 'blender' or usul == 'avto' and bool(q.get('bl')))
            if lo < hi and bl:
                await och(f); wh = await g.evaluate("q=>{const [w,h]=__t.size(q);__t.begin(w,h);return [w,h]}", OLCHAM); ok = ok or wh
                glb = os.path.abspath(f'sahna-{A.bolak}.glb'); open(glb, 'wb').write(base64.b64decode(await g.evaluate("async()=>{const b=await __t.glbBlob();return await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result.split(',')[1]);f.readAsDataURL(b)})}")))
                out = os.path.abspath(f'kadr-{A.bolak}-{base}'); print('Blender chizadi:', f, lo - base, '-', hi - base, flush=True)
                pr = await asyncio.create_subprocess_exec(sys.executable, 'render.py', '--glb', glb, '--size', str(round(OLCHAM * float(os.environ.get('MASSHTAB', 1)) / 2) * 2), '--samples', os.environ.get('NAMUNA', '32'), '--dan', str(lo - base), '--gacha', str(hi - base), '--out', out, cwd='blender'); assert await pr.wait() == 0, 'Blender xatosi'
                for i in range(lo, hi):
                    d = base64.b64encode(open(f'{out}/{i - base:05d}.png', 'rb').read()).decode(); j = await g.evaluate("async([t,d])=>{const im=new Image();im.src='data:image/png;base64,'+d;await im.decode();__t.frame(t,im);return __t.oc.toDataURL('image/jpeg',.97).split(',')[1]}", [(i - base) / FPS, d]); ff = ff or yoz(ok); ff.stdin.write(base64.b64decode(j))
                await g.evaluate("__t.end()")
            elif lo < hi:
                await och(f); wh = await g.evaluate("([q,n])=>{const [w,h]=__t.size(q);__t.begin(w,h);__t.HQ=n;__t.SHM=n>1?4096:2048;return [w,h]}", [OLCHAM, int(os.environ.get('RASM_SIFAT', 64)) if A.rasm is not None else SIFAT])
                ok = ok or wh
                for i in range(lo, hi):
                    d = base64.b64decode(await g.evaluate("([t,k])=>{__t.frame(t);return __t.oc.toDataURL('image/'+k,.97).split(',')[1]}", [(i - base) / FPS, 'png' if A.rasm is not None else 'jpeg']))
                    if A.rasm is not None: open('rasm.png', 'wb').write(d); continue
                    if not ff: ff = yoz(ok)
                    ff.stdin.write(d)
                    if (i - lo) % 12 == 0: print(f'kadr {i} / {f0}-{f1}, {time.time() - t0:.0f} s', flush=True)
                await g.evaluate("__t.HQ=1;__t.end()")
            base += n
        if ff: ff.stdin.close(); assert ff.wait() == 0
        print('tayyor', f1 - f0, 'kadr', round(time.time() - t0), 's'); await b.close()
asyncio.run(main())
