"""Talaffuzni tozalash: TTS (OmniVoice) va ovoz rangini ko'chirish (Chatterbox VC). So'rov va javob shifrlangan."""
import base64, json, os, random, subprocess, sys, time, numpy as np, soundfile as sf, torch
from nacl.public import PrivateKey, PublicKey, SealedBox
U = os.environ['MANBA']; TMP = os.environ.get('RUNNER_TEMP', '/tmp')
def sh(*a, **k): return subprocess.run(a, capture_output=True, text=True, **k)
def chiqar(shox, nom, b):
    d = f'{TMP}/{shox}'; sh('rm', '-rf', d); os.makedirs(d); open(f'{d}/{nom}', 'wb').write(b); sh('git', 'init', '-q', '-b', shox, cwd=d); sh('git', 'add', '.', cwd=d)
    sh('git', '-c', 'user.name=render', '-c', 'user.email=render@users.noreply.github.com', 'commit', '-qm', shox, cwd=d); r = sh('git', 'push', '-qf', U, shox, cwd=d); r.returncode and sys.exit('push: ' + shox)
torch.set_num_threads(os.cpu_count() or 4); from omnivoice import OmniVoice
m = OmniVoice.from_pretrained('k2-fsa/OmniVoice', device_map='cpu', dtype=torch.float32)
k = PrivateKey.generate(); ish = os.environ['ISH']; chiqar('tal-kalit', 'kalit.json', json.dumps({'ish': ish, 'kalit': bytes(k.public_key).hex()}).encode()); print('kalit chiqdi', flush=True)
I = None
for _ in range(120):
    d = f'{TMP}/s'; sh('rm', '-rf', d)
    if sh('git', 'clone', '-q', '--depth', '1', '-b', 'tal-sir', U, d).returncode == 0 and os.path.exists(f'{d}/{ish}.enc'):
        I = json.loads(SealedBox(k).decrypt(open(f'{d}/{ish}.enc', 'rb').read())); break
    time.sleep(5)
if not I: sys.exit("so'rov kelmadi")
if I.get('rozilik') is not True: sys.exit("rozilik yo'q")
W = lambda n: f'{TMP}/a_{n}.wav'; M = {}
for n, v in I['namunalar'].items(): open(W(n), 'wb').write(base64.b64decode(v['a'])); M[n] = v['matn']
out = {}
for q in I['qadamlar']:
    t = time.time(); n = q['n']
    try:
        if q['tur'] == 'tts':
            s = q.get('urug', 0); random.seed(s); np.random.seed(s); torch.manual_seed(s); kw = {}
            if q.get('ref'): kw = dict(ref_audio=W(q['ref']), ref_text=M[q['ref']])
            elif q.get('ovoz'): kw = dict(instruct=q['ovoz'])
            a = m.generate(text=q['t'], language=q.get('til', 'uz'), num_step=q.get('qadam', 32), **kw)[0]; sf.write(W(n), np.asarray(a).squeeze(), 24000); M[n] = q['t']
        elif q['tur'] == 'fleurs':  # google/fleurs (CC-BY 4.0), adabiy o'zbekcha o'qilgan gap: faqat talaffuz manbai
            import csv, tarfile; from huggingface_hub import hf_hub_download as H
            f = lambda p: H('google/fleurs', p, repo_type='dataset')
            A = [x for x in csv.reader(open(f('data/uz_uz/dev.tsv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE) if len(x) > 6]
            from collections import Counter; print(len(A), Counter(x[6] for x in A), A[0][1:3] + A[0][5:], flush=True)
            R = [x for x in A if 6 < int(x[5]) / 16000 < 10.5 and not any(c.isdigit() for c in x[2])]; E = [x for x in R if x[6].strip().lower() == 'male']; R = E or R
            x = R[q['i'] * 7 % len(R)]; T = tarfile.open(f('data/uz_uz/audio/dev.tar.gz')); z = next(y for y in T if y.name.endswith(x[1])); open(f'{TMP}/f.wav', 'wb').write(T.extractfile(z).read())
            sh('ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/f.wav', '-af', 'highpass=f=70,loudnorm=I=-20:TP=-2', '-ar', '24000', '-ac', '1', W(n)); M[n] = x[2]; print(len(R), 'ta gap')
        else:
            r = sh(f'{os.environ["HOME"]}/vc/bin/python', 'vc.py', W(q['manba']), W(q['ref']), W(n))
            if r.returncode: raise RuntimeError(r.stderr[-700:])
            M[n] = M[q['manba']]
        sh('ffmpeg', '-v', 'error', '-y', '-i', W(n), '-c:a', 'flac', f'{TMP}/{n}.flac'); out[n] = {'t': M[n], 'a': base64.b64encode(open(f'{TMP}/{n}.flac', 'rb').read()).decode()}
    except Exception as e: out[n] = {'xato': str(e)}; print(n, 'XATO', str(e)[-500:])
    print(n, round(time.time() - t), 's', flush=True)
chiqar('tal-javob', f'{ish}.enc', SealedBox(PublicKey(bytes.fromhex(I['javob_kalit']))).encrypt(json.dumps(out, ensure_ascii=False).encode())); print('tayyor')
