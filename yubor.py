"""python3 klonla.py ovoz-sorov.json ovoz-javob.json  — so'rovni shifrlab serverga yuboradi, tayyor ovozlarni olib keladi"""
import json, os, subprocess, sys, tempfile, time, secrets
from nacl.public import PrivateKey, PublicKey, SealedBox
Q = json.load(open(sys.argv[1], encoding='utf-8')); assert Q.get('rozilik') is True, "rozilik yo'q"
D = os.path.dirname(os.path.abspath(__file__)); U = subprocess.check_output(['git', '-C', D, 'remote', 'get-url', 'origin'], text=True).strip(); g = lambda *a, c=D: subprocess.run(['git', *a], cwd=c, capture_output=True, text=True)
ish = secrets.token_hex(6); open(f'{D}/ish.txt', 'w').write(ish); g('add', '-A'); g('commit', '-qm', 'Ovoz ishi ' + ish); r = g('push', '-q', 'origin', 'HEAD:ovoz-talaffuz'); assert r.returncode == 0, r.stderr
def ol(shox, nom):
    t = tempfile.mkdtemp(); 
    if g('clone', '-q', '--depth', '1', '-b', shox, U, t).returncode == 0 and os.path.exists(f'{t}/{nom}'): return open(f'{t}/{nom}', 'rb').read()
def kut(shox, nom, ok=lambda b: True, daq=90):
    e = time.time() + daq * 60
    while time.time() < e:
        b = ol(shox, nom)
        if b and ok(b): return b
        time.sleep(10)
    sys.exit(shox + ': kutish vaqti tugadi')
K = json.loads(kut('tal-kalit', 'kalit.json', lambda b: json.loads(b)['ish'] == ish)); print('kalit olindi', time.strftime('%H:%M'), flush=True)
me = PrivateKey.generate(); open(sys.argv[2]+'.kalit','w').write(bytes(me).hex()+' '+ish); os.chmod(sys.argv[2]+'.kalit',0o600); Q['javob_kalit'] = bytes(me.public_key).hex(); t = tempfile.mkdtemp(); open(f'{t}/{ish}.enc', 'wb').write(SealedBox(PublicKey(bytes.fromhex(K['kalit']))).encrypt(json.dumps(Q).encode()))
g('init', '-q', '-b', 'tal-sir', c=t); g('add', '.', c=t); g('-c', 'user.name=render', '-c', 'user.email=render@users.noreply.github.com', 'commit', '-qm', 'sir', c=t); r = g('push', '-qf', U, 'tal-sir', c=t); assert r.returncode == 0, r.stderr
b = SealedBox(me).decrypt(kut('tal-javob', ish + '.enc', daq=330)); open(sys.argv[2], 'wb').write(b); print('tayyor', len(json.loads(b)), 'ta ovoz', time.strftime('%H:%M'))
