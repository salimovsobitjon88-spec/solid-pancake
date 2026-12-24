"""scene.glb ichidagi subtitrlarni subs.srt ga yozadi."""
import json, os, struct
if os.path.exists('scene.glb') and not (os.path.exists('scene.py') or os.path.exists('scene.txt')):
    with open('scene.glb', 'rb') as f:
        f.read(12); n, _ = struct.unpack('<II', f.read(8)); j = json.loads(f.read(n))
    ts = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, t % 60, int(t % 1 * 1000))
    s = j['scenes'][0].get('extras', {}).get('multfilm', {}).get('subs', [])
    if s: open('subs.srt', 'w', encoding='utf-8').write(''.join(f"{i}\n{ts(x['a'])} --> {ts(x['b'])}\n{x['t']}\n\n" for i, x in enumerate(s, 1)))
