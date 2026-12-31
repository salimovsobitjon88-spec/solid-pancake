import numpy as np, wave
sr = 44100; a = np.zeros(sr * 9); rng = np.random.default_rng(1)
def add(t, s):
    k = int(sr * t); n = min(len(s), len(a) - k); a[k:k + n] += s[:n]
def thud(v, f, d):
    x = np.arange(int(sr * d)) / sr
    return v * np.exp(-22 * x) * (np.sin(2 * np.pi * f * x) + .4 * np.convolve(rng.standard_normal(len(x)), np.ones(30) / 30, "same"))
for k in range(1, 6): add(k / 2.1, thud(.6, 80, .2))
add(6.35, thud(1.0, 55, .4))
a += .25 * np.convolve(rng.standard_normal(len(a)), np.ones(200) / 200, "same")
a /= np.abs(a).max() * 1.2
with wave.open("s.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype(np.int16).tobytes())
