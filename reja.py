"""Film rejasi: har bir sahna (loyihalar/*.json) bo'laklarga bo'linadi. Oldin chizilgan bo'laklar qayta chizilmaydi.
python reja.py BOR.txt      -> GITHUB_OUTPUT uchun l1, l2, l3 (chiziladigan bo'laklar)
python reja.py --royxat     -> filmning hamma bo'laklari tartib bilan"""
import glob, hashlib, json, math, os, sys
FPS = 24; CHEK = 240
E = {**dict(q.strip().split('=', 1) for q in open('sozlama.env', encoding='utf-8') if '=' in q and not q.startswith('#'))}
# bitta kadrning taxminiy vaqti, soniya (720p, 32 namuna)
OGIR = {'olov': 110, 'tutun': 60, 'tuman': 40, 'suv': 35, 'okean': 20, 'jun': 6}
def usul(q): c = E.get('CHIZUVCHI', 'avto'); return c == 'blender' or c != 'ilova' and bool(q.get('bl'))
def vaqt(q):
    k = (int(E.get('OLCHAM', 720)) / 720) ** 2
    if usul(q): k *= float(E.get('MASSHTAB', 1)) ** 2
    if not usul(q): return 2.5 * k * max(1, int(E.get('SIFAT', 1)) * .75)
    n = {b.get('ish') for b in q.get('bl') or []}; real = sum(o.get('kind') == 'real' for o in q.get('objs', []))
    return (12 + min(30, real * 4) + (12 if q.get('env') in ('haqiqiy', 'kun', 'tong', 'tun') else 0) + sum(OGIR.get(x, 0) for x in n)) * k * max(.6, int(E.get('NAMUNA', 32)) / 32)
def reja():
    L = []; F = sorted(glob.glob('loyihalar/*.json')); ar = None
    for f in F:
        q = json.load(open(f, encoding='utf-8'))['S']; ar = ar or q.get('ar'); n = max(1, round(q['dur'] * FPS)); v = vaqt(q)
        h = hashlib.sha256(json.dumps([{k: x for k, x in q.items() if k != 'aud'}, ar, {k: x for k, x in E.items() if k in ('OLCHAM', 'SIFAT', 'NAMUNA', 'CHIZUVCHI', 'KINO', 'VERSIYA', 'MASSHTAB', 'SAHIFA')}], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
        b = max(1, min(n, math.ceil(n * v / max(1300, min(10800, n * v / 20)))))
        L += [{'f': f, 'dan': n * i // b, 'gacha': n * (i + 1) // b, 'nom': f'b-{h}-{n * i // b:06d}-{n * (i + 1) // b:06d}.mp4', 'bl': int(usul(q)), 'v': round((n * (i + 1) // b - n * i // b) * v)} for i in range(b)]
    return L
if __name__ == '__main__':
    L = reja()
    if '--royxat' in sys.argv: print('\n'.join(q['nom'] for q in L)); sys.exit()
    bor = set(open(sys.argv[1]).read().split()) if len(sys.argv) > 1 and os.path.exists(sys.argv[1]) else set(); K = [q for q in L if q['nom'] not in bor]
    print(f"{len(L)} bo'lak, {len(L) - len(K)} tasi tayyor, qolganiga taxminan {sum(q['v'] for q in K) / 3600 / max(1, min(20, len(K))):.1f} soat", file=sys.stderr)
    K = K[:CHEK * 3]
    for i in range(3): S = K[i * CHEK:(i + 1) * CHEK]; print(f'l{i + 1}=' + (json.dumps(S, ensure_ascii=False) if S else '')); print(f'n{i + 1}={len(S)}')
