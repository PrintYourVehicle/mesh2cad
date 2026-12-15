import numpy as np, subprocess, os, cv2
ZR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zr')   # build: gcc -O3 -o zr zr.c -lm

def render(X, T, N, out, W, H, eye, target, up=(0, 1, 0), fov=30, mode=1, stripes=24, col=None, ortho=0):
    X = np.asarray(X, np.float32); N = np.asarray(N, np.float32); T = np.asarray(T, np.int32)
    col = np.full(len(X), -1, np.float32) if col is None else np.asarray(col, np.float32)
    b = '/tmp/zr_in.bin'
    with open(b, 'wb') as f:
        np.array([len(X), len(T)], np.int32).tofile(f); X.tofile(f); N.tofile(f); T.tofile(f); col.tofile(f)
    ppm = '/tmp/zr_out.ppm'
    subprocess.run([ZR, b, ppm, str(W), str(H), *map(str, eye), *map(str, target), *map(str, up), str(fov), str(mode), str(stripes), str(ortho)], check=True)
    img = cv2.imread(ppm); cv2.imwrite(out, img)
    return img

def vnormals(X, T):
    import trimesh
    return trimesh.Trimesh(X, T, process=False).vertex_normals
