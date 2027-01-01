"""Blender ustaxona: EL4CTEO vositalari (MIT) va MifBlender addoni (MIT) oynasiz, pip bpy ichida.

import ustaxona as Z
Z.ish('precipitation', type='rain', loop_frames=96)    # EL4CTEO vositasi
Z.yordam('precipitation')                              # izohi va parametrlari
Z.mif('build_tree', preset='oval', height=6)           # MifBlender buyrug'i, avval Z.mif_yukla()
Z.mif_yordam('build_tree'); Z.mif_qidir('tree')
"""
import ast, glob, importlib, inspect, os, subprocess, sys

JOY = os.path.dirname(os.path.abspath(__file__))
VOSITA = os.path.join(JOY, "vositalar")
MIF_REPO = "https://github.com/mifsopo1/MifBlender"
MIF_COMMIT = "900bbd6118adeea56aad1c6db1b58cb016f67ef6"      # 1.5.8, 2026-12-26, tekshirilgan nusxa
MIF_JOY = os.environ.get("MIF_JOY", os.path.expanduser("~/.mifblender-uz"))
_ADDON = os.path.join("src", "mifblender_mcp", "blender-addon")
if VOSITA not in sys.path:
    sys.path.append(VOSITA)


def royxat():
    return sorted(os.path.basename(f)[:-3] for f in glob.glob(VOSITA + "/*.py") if not os.path.basename(f).startswith("_"))


def _modul(nom):
    if nom not in royxat():
        raise ValueError(f"{nom} yo'q. Borlari: {royxat()}")
    return importlib.import_module(nom)


def yordam(nom):
    m = _modul(nom)
    print(m.__doc__); print("run" + str(inspect.signature(m.run)))


def ish(nom, **kw):
    """Vositani chaqiradi. Asl run() notanish parametrni indamay tashlab yuboradi, bu yerda xato beriladi."""
    f = _modul(nom).run
    bor = [p.name for p in inspect.signature(f).parameters.values() if p.kind != p.VAR_KEYWORD]
    yot = [k for k in kw if k not in bor]
    if yot:
        raise TypeError(f"{nom}: notanish parametr {yot}. Borlari: {bor}")
    return f(**kw)


def mif_yukla():
    """MifBlender'ni rasmiy reposidan, aniq tekshirilgan nusxada oladi. Bir marta yetadi."""
    if not os.path.isdir(os.path.join(MIF_JOY, _ADDON, "MifBlender")):
        os.makedirs(MIF_JOY, exist_ok=True)
        g = lambda *a: subprocess.run(["git", "-C", MIF_JOY, *a], check=True)
        g("init", "-q")
        g("fetch", "-q", "--depth", "1", MIF_REPO, MIF_COMMIT)
        g("checkout", "-q", "FETCH_HEAD", "--", _ADDON)
    return MIF_JOY


def _mif():
    y = os.path.join(mif_yukla(), _ADDON)
    if y not in sys.path:
        sys.path.append(y)
    import MifBlender
    from MifBlender import server
    if not getattr(MifBlender, "_ustaxona", False):
        MifBlender.register(); MifBlender._ustaxona = True
    return server


def mif(nom, **params):
    r = _mif()._execute({"op": nom, "params": params})
    if not r.get("ok"):
        raise RuntimeError(f"{nom}: {r.get('error') or r}")
    return r


def mif_qidir(soz=""):
    return [n for n in sorted(_mif().op_names()) if soz in n]


def mif_yordam(nom):
    """Buyruq izohi: parametrlar, birliklar (ko'pi sm yoki m, izohda yozilgan)."""
    d = os.path.join(mif_yukla(), _ADDON, "MifBlender")
    for f in sorted(glob.glob(d + "/ops_*.py")):
        s = open(f, encoding="utf-8").read()
        if f"def op_{nom}(" in s:
            for x in ast.walk(ast.parse(s)):
                if isinstance(x, ast.FunctionDef) and x.name == "op_" + nom:
                    print(ast.get_docstring(x)); return
    print("topilmadi:", nom)
