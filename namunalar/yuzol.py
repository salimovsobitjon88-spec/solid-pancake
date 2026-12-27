"""Oddiy videodan mimika: 52 ta ARKit ko'rsatkichi, bosh burilishi (gradus). python3 yuzol.py video.mp4 chiqish.json"""
import sys, json, os, cv2, numpy as np, mediapipe as mp
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as T
MD = next(p for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), '../inson_asos/face_landmarker.task'), '/home/claude/real/yuzmodel/face_landmarker.task') if os.path.exists(p))
def ol(video):
    c = cv2.VideoCapture(video); fps = c.get(5) or 24; D = T.FaceLandmarker.create_from_options(T.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path=MD), running_mode=T.RunningMode.VIDEO, output_face_blendshapes=True, output_facial_transformation_matrixes=True, num_faces=1)); K, B, R, i = None, [], [], 0
    while True:
        ok, f = c.read()
        if not ok: break
        r = D.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(f, cv2.COLOR_BGR2RGB)), int(i * 1000 / fps)); i += 1
        if r.face_blendshapes:
            K = [q.category_name for q in r.face_blendshapes[0]]; B.append([q.score for q in r.face_blendshapes[0]]); m = np.array(r.facial_transformation_matrixes[0])[:3, :3]; m = m / np.linalg.norm(m, axis=0); R.append(np.degrees([np.arctan2(m[2, 1], m[2, 2]), np.arcsin(-m[2, 0]), np.arctan2(m[1, 0], m[0, 0])]))
        else: B.append(None); R.append(None)
    n = len(K); ok = np.array([b is not None for b in B]); B = np.array([b if b is not None else [np.nan] * n for b in B], float); R = np.array([r if r is not None else [np.nan] * 3 for r in R], float); t = np.arange(len(B))
    for A in (B, R):
        for j in range(A.shape[1]): A[:, j] = np.interp(t, t[ok], A[ok, j])
    def eur(A, mc, be):                             # tinch paytda silliq, tez harakatda kechikmaydi
        X = A.copy(); dx = np.zeros(A.shape[1]); al = lambda c_: 1 / (1 + fps / (2 * np.pi * c_))
        for k in range(1, len(A)): d = (A[k] - X[k - 1]) * fps; dx += al(1.) * (d - dx); a = al(mc + be * np.abs(dx)); X[k] = X[k - 1] + a * (A[k] - X[k - 1])
        return X
    return dict(fps=fps, nom=K, B=eur(B, 2.2, 3.5).round(4).tolist(), R=eur(R, 1.5, .08).round(3).tolist(), topildi=float(ok.mean()))
if __name__ == '__main__': d = ol(sys.argv[1]); json.dump(d, open(sys.argv[2], 'w')); B = np.array(d['B']); print('kadr', len(B), 'fps', d['fps'], 'topildi', d['topildi']); [print(n, B[:, j].max().round(2), B[:, j].std().round(3)) for j, n in enumerate(d['nom']) if B[:, j].max() > .25]; print(np.array(d['R']).min(0), np.array(d['R']).max(0))
