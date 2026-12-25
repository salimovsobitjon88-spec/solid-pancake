"""Ovoz klonlash serveri (OmniVoice, Apache-2.0). ish.json: {"til":"uz","namuna":"namuna.wav"|null,"namuna_matn":"...","gaplar":[{"n":"001","t":"Salom","tez":1.0}],"rozilik":true}
Faqat ovoz egasining roziligi bilan ishlaydi."""
import json, os, sys, time, numpy as np, soundfile as sf, torch
I = json.load(open('ish.json', encoding='utf-8')); os.makedirs('chiqish', exist_ok=True)
if I.get('namuna') and I.get('rozilik') is not True: sys.exit("Ovoz egasining roziligi ko'rsatilmagan")
torch.set_num_threads(os.cpu_count() or 4); from omnivoice import OmniVoice
t0 = time.time(); m = OmniVoice.from_pretrained('k2-fsa/OmniVoice', device_map='cpu', dtype=torch.float32); print('model yuklandi', round(time.time() - t0), 's', flush=True)
def yoz(n, a): a = np.asarray(a).squeeze(); sf.write(f'chiqish/{n}.wav', a, 24000); return len(a) / 24000
kw = {}; q = int(I.get('qadam', 24))
if I.get('namuna'): kw = dict(ref_audio=I['namuna'], **({'ref_text': I['namuna_matn']} if I.get('namuna_matn') else {}))
for g in I['gaplar']:
    t = time.time(); k = dict(kw)
    if g.get('namuna'): k = dict(ref_audio=g['namuna'], ref_text=g['namuna_matn'])
    if g.get('ovoz'): k = dict(instruct=g['ovoz'])
    a = m.generate(text=g['t'], num_step=q, **({'speed': g['tez']} if g.get('tez') else {}), **k); d = yoz(g['n'], a[0]); print(g['n'], round(d, 1), 's ovoz', round(time.time() - t), 's hisob', flush=True)
