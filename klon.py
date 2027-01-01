"""Ovoz klonlash serveri (OmniVoice). Har ishda bir martalik kalit yaratiladi: ovoz namunasi va gaplar ochiq holda GitHubga tushmaydi.
1) ochiq kalit 'ovoz-kalit' shoxiga  2) shifrlangan so'rov 'ovoz-sir' shoxidan  3) shifrlangan javob 'tayyor-ovoz' shoxiga"""
import base64, json, os, subprocess, sys, time, numpy as np, soundfile as sf, torch
from nacl.public import PrivateKey, PublicKey, SealedBox
U = os.environ['MANBA']; TMP = os.environ.get('RUNNER_TEMP', '/tmp')
def sh(*a, **k): return subprocess.run(a, capture_output=True, text=True, **k)
def chiqar(shox, nom, b):
    d = f'{TMP}/{shox}'; sh('rm', '-rf', d); os.makedirs(d); open(f'{d}/{nom}', 'wb').write(b); sh('git', 'init', '-q', '-b', shox, cwd=d); sh('git', 'add', '.', cwd=d)
    sh('git', '-c', 'user.name=render', '-c', 'user.email=render@users.noreply.github.com', 'commit', '-qm', shox, cwd=d); r = sh('git', 'push', '-qf', U, shox, cwd=d); r.returncode and sys.exit('push: ' + shox)
torch.set_num_threads(os.cpu_count() or 4); from omnivoice import OmniVoice
t0 = time.time(); m = OmniVoice.from_pretrained('k2-fsa/OmniVoice', device_map='cpu', dtype=torch.float32); print('model yuklandi', round(time.time() - t0), 's', flush=True)
k = PrivateKey.generate(); ish = os.environ['ISH']; chiqar('ovoz-kalit', 'kalit.json', json.dumps({'ish': ish, 'kalit': bytes(k.public_key).hex()}).encode()); print("kalit chiqdi, so'rov kutilyapti", flush=True)
I = None
for _ in range(120):
    d = f'{TMP}/s'; sh('rm', '-rf', d)
    if sh('git', 'clone', '-q', '--depth', '1', '-b', 'ovoz-sir', U, d).returncode == 0 and os.path.exists(f'{d}/{ish}.enc'):
        I = json.loads(SealedBox(k).decrypt(open(f'{d}/{ish}.enc', 'rb').read())); break
    time.sleep(5)
if not I: sys.exit("so'rov kelmadi")
if I.get('rozilik') is not True: sys.exit("ovoz egasining roziligi yo'q")
nam = I.get('namunalar') or {'': {'namuna': I['namuna'], 'matn': I['namuna_matn']}}; out = []  # bir nechta ohang: gapda 'ohang' nomi
for j, (q, v) in enumerate(nam.items()): v['yol'] = f'{TMP}/namuna{j}.wav'; open(v['yol'], 'wb').write(base64.b64decode(v['namuna']))
for i, g in enumerate(I['gaplar']):
    t = time.time(); I.get('urug') is not None and torch.manual_seed(int(I['urug'])); v = nam.get(g.get('ohang', '')) or next(iter(nam.values())); a = np.asarray(m.generate(text=g['t'], ref_audio=v['yol'], ref_text=v['matn'], language=g.get('til'), speed=g.get('tezlik'), num_step=int(I.get('qadam', 24)))[0]).squeeze(); w = f'{TMP}/{i}.wav'; sf.write(w, a, 24000)
    sh('ffmpeg', '-v', 'error', '-y', '-i', w, '-af', 'loudnorm=I=-18:TP=-2', '-ar', '44100', '-b:a', '96k', f'{TMP}/{i}.mp3'); out.append({**g, 'a': base64.b64encode(open(f'{TMP}/{i}.mp3', 'rb').read()).decode()}); print(i + 1, round(len(a) / 24000, 1), 's ovoz', round(time.time() - t), 's hisob', flush=True)
if I.get('tekshir'):
    from transformers import pipeline
    w = pipeline('automatic-speech-recognition', 'openai/whisper-small', device='cpu')
    for i, g in enumerate(out):
        a, r = sf.read(f'{TMP}/{i}.wav'); import torchaudio; a = torchaudio.functional.resample(torch.tensor(a, dtype=torch.float32), r, 16000).numpy(); g['eshitildi'] = w({'raw': a, 'sampling_rate': 16000}, generate_kwargs={'language': g.get('til', 'uzbek')})['text']
chiqar('tayyor-ovoz', f'{ish}.enc', SealedBox(PublicKey(bytes.fromhex(I['javob_kalit']))).encrypt(json.dumps({'tur': 'multfilm3d-ovoz-javob', 'ovozlar': out}, ensure_ascii=False).encode())); print('tayyor')
