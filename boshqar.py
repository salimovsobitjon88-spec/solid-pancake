#!/usr/bin/env python3
"""Film render boshqaruvchisi. Reja: film.json.

  boshqar.py mahalliy            shu kompyuterda hammasi: chizish, tekshirish, yig'ish
  boshqar.py reja  N             qolgan kadrlarni N mashinaga bo'ladi -> ish.json, GITHUB_OUTPUT
  boshqar.py chiz  i DAQIQA      i-mashinaning ulushini chizadi, vaqt tugasa to'xtaydi
  boshqar.py tekshir [oxirgi]    buzuq kadrni o'chiradi (qayta chizilsin); oxirgi: o'chirmaydi, faqat aytadi
  boshqar.py yig                 tayyor kadrlardan klip, kliplardan film.mp4, hisobot
Kadr nomi: kadr/<id>-<belgi>-<raqam>.png. Belgi sahna kodi va sozlamadan olinadi: sahna o'zgarsa faqat o'sha qayta chiziladi.
"""
import glob, hashlib, json, os, re, subprocess, sys, time

JOY = os.path.abspath(os.environ.get("FILM_JOY", "."))
KOD = os.path.abspath(os.environ.get("FILM_KOD", JOY))          # yuz.py, tana.py ... turgan papka
KADR, KLIP = JOY + "/kadr", JOY + "/klip"


def reja_oqi():
    r = json.load(open(JOY + "/film.json", encoding="utf-8")); ids = [k["id"] for k in r["kadrlar"]]
    assert len(set(ids)) == len(ids), "id takrorlangan"
    for k in r["kadrlar"]:
        assert re.fullmatch(r"[a-z0-9_]+", k["id"]), f"id faqat a-z, 0-9 va _: {k['id']}"
        k["belgi"] = belgi(r, k); k["soni"] = int(k["gacha"]) - int(k["dan"]) + 1
        assert k["soni"] > 0, k["id"]
    return r


def modullar(yol, bor=None):
    """Sahna import qilgan mahalliy modullar, ichma-ich."""
    bor = {} if bor is None else bor
    if yol in bor: return bor
    t = bor[yol] = open(yol, encoding="utf-8").read()
    for q in re.findall(r"^\s*(?:from\s+(\w+)\s+import|import\s+([\w, ]+))|;\s*(?:from\s+(\w+)\s+import|import\s+([\w, ]+))|:\s*from\s+(\w+)\s+import", t, re.M):
        for n in re.findall(r"\w+", " ".join(q)):
            for p in (KOD, KOD + "/namunalar", JOY + "/sahnalar"):
                if os.path.isfile(f"{p}/{n}.py"): modullar(f"{p}/{n}.py", bor); break
    return bor


def belgi(r, k):
    h = hashlib.sha256()
    for y, t in sorted(modullar(JOY + "/" + k["sahna"]).items()): h.update(os.path.basename(y).encode() + t.encode())
    h.update(json.dumps([k.get(x, r.get(x)) for x in ("size", "namuna", "fps", "sid")] + [k["dan"]]).encode())
    return h.hexdigest()[:8]


def fayl(k, f): return f"{KADR}/{k['id']}-{k['belgi']}-{f:05d}.png"
def klip(k): return f"{KLIP}/{k['id']}-{k['belgi']}-{k['soni']}.mp4"


def qolgan(r):
    q = []
    for k in r["kadrlar"]:
        if not os.path.exists(klip(k)):
            f = [n for n in range(k["dan"], k["gacha"] + 1) if not os.path.exists(fayl(k, n))]
            if f: q.append((k["id"], f, bool(k.get("ketma_ket"))))
    return q


def bol(q, n):
    """Kadrlar navbat bilan tarqatiladi (og'ir joy hammaga teng tushadi). ketma_ket sahna bo'linmaydi."""
    M = [[] for _ in range(n)]; yuk = [0] * n
    for i, f, kk in sorted(q, key=lambda x: (not x[2], -len(x[1]))):
        if kk or len(f) < 2:
            j = yuk.index(min(yuk)); M[j].append([i, f]); yuk[j] += len(f); continue
        s = min(n, len(f)); tar = sorted(range(n), key=lambda j: yuk[j])[:s]
        for a, j in enumerate(tar): M[j].append([i, f[a::s]]); yuk[j] += len(f[a::s])
    return [m for m in M if m]


def chiqar(**k):
    p = os.environ.get("GITHUB_OUTPUT")
    if p: open(p, "a").write("".join(f"{a}={b}\n" for a, b in k.items()))


def reja(n):
    r = reja_oqi(); kerak = {f"{k['id']}-{k['belgi']}" for k in r["kadrlar"]}
    for y in glob.glob(KADR + "/*.png") + glob.glob(KADR + "/vaqt-*.txt"):          # eski ko'rinishdagi kadrlar yig'ilib qolmasin
        if "-".join(os.path.basename(y).replace("vaqt-", "").split("-")[:2]) not in kerak: os.remove(y)
    q = qolgan(r); M = bol(q, n) if q else []
    json.dump(M, open(JOY + "/ish.json", "w")); soni = sum(len(f) for _, f, _ in q); jami = sum(k["soni"] for k in r["kadrlar"])
    chiqar(matritsa=json.dumps(list(range(len(M)))), qoldi=soni)
    print(f"jami {jami} kadr, qoldi {soni}, mashina {len(M)}:", [sum(len(f) for _, f in m) for m in M]); return M


BPY = r'''
import sys, os, json, time, runpy, warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
a = json.loads(sys.argv[1]); sys.argv = ["sahna"]
os.chdir(a["kod"]); sys.path[:0] = [a["kod"], a["kod"] + "/namunalar", a["joy"] + "/sahnalar"]
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True); t = time.time()
runpy.run_path(a["sahna"], run_name="__main__"); S = bpy.context.scene
S.camera = S.camera or next(o for o in S.objects if o.type == "CAMERA")
R = S.render; R.resolution_percentage = 100
if a["size"]:
    k = a["size"] / min(R.resolution_x, R.resolution_y); R.resolution_x = round(R.resolution_x * k / 2) * 2; R.resolution_y = round(R.resolution_y * k / 2) * 2
if a["fps"] and R.fps != a["fps"]: print("DIQQAT: sahna fps", R.fps, "film fps", a["fps"], flush=True)
R.engine = "CYCLES" if R.engine != "CYCLES" else R.engine; C = S.cycles; C.device = "CPU"
if a["namuna"]: C.samples = a["namuna"]
C.use_adaptive_sampling = True; C.use_denoising = True; C.denoiser = "OPENIMAGEDENOISE"; C.seed = a["sid"]; R.use_persistent_data = True
R.image_settings.media_type = "IMAGE"; R.image_settings.file_format = "PNG"; R.image_settings.color_mode = "RGB"; R.image_settings.color_depth = "8"
print("SAHNA", a["id"], round(time.time() - t, 1), flush=True); oldin = None
for f in a["f"]:
    if time.time() > a["tugash"]: print("VAQT TUGADI", flush=True); break
    if a["kk"]:
        for q in range(S.frame_start if oldin is None else oldin + 1, f): S.frame_set(q)
        oldin = f
    t = time.time(); S.frame_set(f); y = a["nom"] % f; R.filepath = y + ".tmp.png"
    bpy.ops.render.render(write_still=True); os.replace(y + ".tmp.png", y)      # yarim yozilgan fayl qolmaydi
    print("KADR", a["id"], f, round(time.time() - t, 1), flush=True)
'''


def chiz(i, daqiqa):
    r = reja_oqi(); K = {k["id"]: k for k in r["kadrlar"]}; os.makedirs(KADR, exist_ok=True); tugash = time.time() + daqiqa * 60; yiqildi = []
    for id_, f in json.load(open(JOY + "/ish.json"))[i]:
        k = K[id_]
        for urinish in (1, 2):
            f = [n for n in f if not os.path.exists(fayl(k, n))]
            if not f or time.time() > tugash: break
            a = dict(id=id_, f=f, kod=KOD, joy=JOY, sahna=JOY + "/" + k["sahna"], size=k.get("size", r.get("size")), namuna=k.get("namuna", r.get("namuna")),
                     fps=r.get("fps"), sid=k.get("sid", r.get("sid", 0)), kk=bool(k.get("ketma_ket")), tugash=tugash, nom=f"{KADR}/{id_}-{k['belgi']}-%05d.png")
            p = subprocess.Popen([sys.executable, "-c", BPY, json.dumps(a)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace"); oxir = []
            for s in p.stdout:
                oxir = (oxir + [s])[-25:]
                if s.startswith(("KADR", "SAHNA", "DIQQAT", "VAQT")): print(s, end="", flush=True)
                if s.startswith("KADR"): open(f"{KADR}/vaqt-{id_}-{k['belgi']}-{i}.txt", "a").write(s.split()[-1] + "\n")
            if p.wait() == 0: break
            print(f"XATO {id_}, urinish {urinish}:\n" + "".join(oxir), flush=True)
        else: yiqildi.append(id_)
    if yiqildi: print("BU SAHNALAR YIQILDI:", yiqildi)


def tekshir(oxirgi=False):
    """Buzuq: ochilmaydi, o'lchami boshqa, yoki ikki qo'shnisi o'xshash-u o'zi keskin boshqa (yakka sakrash, qora kadr).
    Kesim, chaqmoq boshi va sekin qorayish bunga tushmaydi. Qayta chizilganda ham o'sha chiqsa, sahna shunday degani: qabul qilinadi."""
    import cv2, numpy as np
    r = reja_oqi(); eski = set(json.load(open(JOY + "/shubhali.json"))) if os.path.exists(JOY + "/shubhali.json") else set(); yangi = []
    for k in r["kadrlar"]:
        if os.path.exists(klip(k)): continue
        P, olc = {}, {}
        for f in range(k["dan"], k["gacha"] + 1):
            y = fayl(k, f)
            if not os.path.exists(y): continue
            m = cv2.imread(y)
            if m is None: yangi.append((y, "ochilmadi")); continue
            olc[f] = m.shape; P[f] = cv2.resize(m, (64, 64), interpolation=cv2.INTER_AREA).astype("float32")
        if not P: continue
        S = list(olc.values()); kop = max(set(S), key=S.count)
        for f in P:
            if olc[f] != kop: yangi.append((fayl(k, f), "o'lchami boshqa")); continue
            if f - 1 in P and f + 1 in P:
                d = lambda a, b: float(np.abs(P[a] - P[b]).mean()); y = min(d(f, f - 1), d(f, f + 1)); q = d(f - 1, f + 1)
                if y > 6 and y > 4 * q + 2: yangi.append((fayl(k, f), f"yakka sakrash {y:.0f}/{q:.0f}"))
            else:                                    # sahnaning cheti: qo'shnisi yorug', o'zi qop-qora
                q = P.get(f + 1, P.get(f - 1))
                if q is not None and P[f].mean() < 3 and q.mean() > 25: yangi.append((fayl(k, f), "yakka qora chet kadr"))
    och = 0
    for y, s in yangi:
        n = os.path.basename(y); qabul = n in eski and s.startswith("yakka")
        print(("QABUL (ikki marta ham shunday) " if qabul else "BUZUQ ") + n, s)
        if not oxirgi and not qabul: os.remove(y); och += 1
    json.dump(sorted(eski | {os.path.basename(y) for y, _ in yangi}), open(JOY + "/shubhali.json", "w")); print("tekshirildi, qayta chiziladi:", och); return och


def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
def olcham(y): return tuple(int(x) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", y], capture_output=True, text=True, check=True).stdout.strip().strip(",").split(","))
def davom(y): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", y], capture_output=True, text=True, check=True).stdout)


def yig():
    r = reja_oqi(); fps = r.get("fps", 24); os.makedirs(KLIP, exist_ok=True); H = []; bor = []
    for k in r["kadrlar"]:
        kam = [] if os.path.exists(klip(k)) else [f for f in range(k["dan"], k["gacha"] + 1) if not os.path.exists(fayl(k, f))]
        if not os.path.exists(klip(k)) and not kam:
            ff("-framerate", fps, "-start_number", k["dan"], "-i", f"{KADR}/{k['id']}-{k['belgi']}-%05d.png", "-c:v", "libx264", "-crf", 14, "-pix_fmt", "yuv420p", "-video_track_timescale", 90000, klip(k))
        T = [float(x) for y in glob.glob(f"{KADR}/vaqt-{k['id']}-{k['belgi']}-*.txt") for x in open(y).read().split()]
        H.append(dict(id=k["id"], kadr=k["soni"], yetmaydi=len(kam), soniya_kadr=round(sum(T) / len(T), 1) if T else None))
        if not kam: bor.append(k)
    toliq = len(bor) == len(r["kadrlar"]); nom = JOY + ("/film.mp4" if toliq else "/film-chala.mp4")
    if not toliq and os.path.exists(JOY + "/film.mp4"): os.remove(JOY + "/film.mp4")
    if bor:
        W, B = max((olcham(klip(k)) for k in bor), key=lambda o: o[0] * o[1]); manba = []
        for k in bor:                                   # o'lchami boshqa sahna filmnikiga moslanadi
            y = klip(k)
            if olcham(y) != (W, B):
                y = JOY + f"/moslangan-{k['id']}.mp4"; print("o'lchami moslandi:", k["id"], olcham(klip(k)), "->", (W, B))
                ff("-i", klip(k), "-vf", f"scale={W}:{B}:force_original_aspect_ratio=decrease:flags=lanczos,pad={W}:{B}:(ow-iw)/2:(oh-ih)/2,setsar=1", "-c:v", "libx264", "-crf", 14, "-pix_fmt", "yuv420p", "-video_track_timescale", 90000, y)
            manba.append(y)
        lst = JOY + "/royxat.txt"; open(lst, "w").write("".join(f"file '{y}'\n" for y in manba)); ff("-f", "concat", "-safe", 0, "-i", lst, "-c", "copy", JOY + "/ovozsiz.mp4")
        t = 0.; kir, fl = [], []
        for k in bor:
            if k.get("ovoz"): kir += ["-i", JOY + "/" + k["ovoz"]]; ms = round(t * 1000); fl.append(f"[{len(kir)//2}:a]atrim=0:{k['soni']/fps},adelay={ms}|{ms}[a{len(fl)}]")
            t += k["soni"] / fps
        if r.get("ovoz") and toliq: kir += ["-i", JOY + "/" + r["ovoz"]]; fl.append(f"[{len(kir)//2}:a]anull[a{len(fl)}]")
        if fl:
            g = ";".join(fl) + ";" + "".join(f"[a{i}]" for i in range(len(fl))) + f"amix=inputs={len(fl)}:normalize=0:duration=longest,apad,atrim=0:{t},alimiter=limit=0.95[o]"
            ff("-i", JOY + "/ovozsiz.mp4", *kir, "-filter_complex", g, "-map", "0:v", "-map", "[o]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", nom)
        else: ff("-i", JOY + "/ovozsiz.mp4", "-c", "copy", "-movflags", "+faststart", nom)
        assert abs(davom(nom) - t) < .2, (davom(nom), t)
    qol = sum(h["yetmaydi"] * (h["soniya_kadr"] or 0) for h in H); h = dict(toliq=toliq, film=os.path.basename(nom) if bor else None, qolgan_mashina_daqiqa=round(qol / 60), sahnalar=H)
    json.dump(h, open(JOY + "/hisobot.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(h, ensure_ascii=False, indent=1))
    s = os.environ.get("GITHUB_STEP_SUMMARY")
    if s: open(s, "a").write(("## Film tayyor\n" if toliq else "## Film hali chala\n") + "| Sahna | Kadr | Yetmaydi | Soniya/kadr |\n|---|---|---|---|\n" + "".join(f"| {x['id']} | {x['kadr']} | {x['yetmaydi']} | {x['soniya_kadr']} |\n" for x in H))
    chiqar(toliq=str(toliq).lower()); return h


if __name__ == "__main__":
    b, a = sys.argv[1], sys.argv[2:]
    if b == "reja": reja(int(a[0]))
    elif b == "chiz": chiz(int(a[0]), float(a[1]))
    elif b == "tekshir": tekshir(bool(a))
    elif b == "yig": yig()
    elif b == "mahalliy":
        for _ in range(3):
            if not reja(1): break
            chiz(0, float(a[0]) if a else 1e6); tekshir()
        yig()
    else: sys.exit(__doc__)
