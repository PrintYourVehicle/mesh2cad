// tiny software rasterizer: per-pixel normals, z-buffer; mode 0 = shaded, 1 = zebra (reflection stripes)
// usage: zr in.bin out.ppm W H ex ey ez tx ty tz ux uy uz fov_deg mode stripes
// in.bin: int32 nv, int32 nt, float32 xyz[nv*3], float32 nrm[nv*3], int32 tri[nt*3], float32 col[nv] (0..1 tint, <0 = none)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct { float x, y, z; } v3;
static v3 sub(v3 a, v3 b) { return (v3){a.x - b.x, a.y - b.y, a.z - b.z}; }
static float dot(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static v3 crs(v3 a, v3 b) { return (v3){a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static v3 nrmz(v3 a) { float l = sqrtf(dot(a, a)); return l > 0 ? (v3){a.x / l, a.y / l, a.z / l} : a; }
int main(int argc, char **argv) {
    if (argc < 18) { fprintf(stderr, "args\n"); return 1; }
    FILE *f = fopen(argv[1], "rb"); int nv, nt; fread(&nv, 4, 1, f); fread(&nt, 4, 1, f);
    float *P = malloc(nv * 12), *N = malloc(nv * 12), *C = malloc(nv * 4); int *T = malloc(nt * 12);
    fread(P, 4, nv * 3, f); fread(N, 4, nv * 3, f); fread(T, 4, nt * 3, f); fread(C, 4, nv, f); fclose(f);
    int W = atoi(argv[3]), H = atoi(argv[4]);
    v3 eye = {atof(argv[5]), atof(argv[6]), atof(argv[7])}, tg = {atof(argv[8]), atof(argv[9]), atof(argv[10])}, up = {atof(argv[11]), atof(argv[12]), atof(argv[13])};
    float fov = atof(argv[14]) * M_PI / 180; int mode = atoi(argv[15]); float stripes = atof(argv[16]); int ortho = atoi(argv[17]);
    v3 fw = nrmz(sub(tg, eye)), rt = nrmz(crs(fw, up)), uu = crs(rt, fw);
    float foc = (H / 2) / tanf(fov / 2);
    float *zb = malloc(W * H * 4); unsigned char *img = malloc(W * H * 3);
    for (int i = 0; i < W * H; i++) { zb[i] = 1e30f; img[3 * i] = 245; img[3 * i + 1] = 245; img[3 * i + 2] = 248; }
    float *sx = malloc(nv * 4), *sy = malloc(nv * 4), *sz = malloc(nv * 4);
    float oscale = ortho ? (H / 2) / (tanf(fov / 2) * sqrtf(dot(sub(tg, eye), sub(tg, eye)))) : 0;
    for (int i = 0; i < nv; i++) {
        v3 p = sub((v3){P[3 * i], P[3 * i + 1], P[3 * i + 2]}, eye);
        float z = dot(p, fw);
        if (ortho) { sx[i] = W / 2 + dot(p, rt) * oscale; sy[i] = H / 2 - dot(p, uu) * oscale; }
        else { sx[i] = W / 2 + foc * dot(p, rt) / z; sy[i] = H / 2 - foc * dot(p, uu) / z; }
        sz[i] = z;
    }
    v3 L = nrmz((v3){0.3f, 1.0f, 0.4f});
    for (int t = 0; t < nt; t++) {
        int a = T[3 * t], b = T[3 * t + 1], c = T[3 * t + 2];
        if (sz[a] <= 1 || sz[b] <= 1 || sz[c] <= 1) continue;
        float x0 = fminf(sx[a], fminf(sx[b], sx[c])), x1 = fmaxf(sx[a], fmaxf(sx[b], sx[c]));
        float y0 = fminf(sy[a], fminf(sy[b], sy[c])), y1 = fmaxf(sy[a], fmaxf(sy[b], sy[c]));
        int X0 = fmaxf(0, floorf(x0)), X1 = fminf(W - 1, ceilf(x1)), Y0 = fmaxf(0, floorf(y0)), Y1 = fminf(H - 1, ceilf(y1));
        float den = (sy[b] - sy[c]) * (sx[a] - sx[c]) + (sx[c] - sx[b]) * (sy[a] - sy[c]);
        if (fabsf(den) < 1e-12f) continue;
        for (int y = Y0; y <= Y1; y++) for (int x = X0; x <= X1; x++) {
            float px = x + .5f, py = y + .5f;
            float w0 = ((sy[b] - sy[c]) * (px - sx[c]) + (sx[c] - sx[b]) * (py - sy[c])) / den;
            float w1 = ((sy[c] - sy[a]) * (px - sx[c]) + (sx[a] - sx[c]) * (py - sy[c])) / den;
            float w2 = 1 - w0 - w1;
            if (w0 < 0 || w1 < 0 || w2 < 0) continue;
            float z = w0 * sz[a] + w1 * sz[b] + w2 * sz[c];
            int id = y * W + x; if (z >= zb[id]) continue; zb[id] = z;
            v3 n = nrmz((v3){w0 * N[3 * a] + w1 * N[3 * b] + w2 * N[3 * c], w0 * N[3 * a + 1] + w1 * N[3 * b + 1] + w2 * N[3 * c + 1], w0 * N[3 * a + 2] + w1 * N[3 * b + 2] + w2 * N[3 * c + 2]});
            v3 pw = {w0 * P[3 * a] + w1 * P[3 * b] + w2 * P[3 * c], w0 * P[3 * a + 1] + w1 * P[3 * b + 1] + w2 * P[3 * c + 1], w0 * P[3 * a + 2] + w1 * P[3 * b + 2] + w2 * P[3 * c + 2]};
            v3 vd = nrmz(sub(pw, eye));
            if (dot(n, vd) > 0) n = (v3){-n.x, -n.y, -n.z};
            float r, g, bl;
            if (mode == 1) {
                v3 rf = sub(vd, (v3){2 * dot(vd, n) * n.x, 2 * dot(vd, n) * n.y, 2 * dot(vd, n) * n.z});
                float s = 0.5f + 0.5f * (rf.y * 0.8f + rf.x * 0.6f);
                int band = (int)floorf(s * stripes) & 1;
                float k = band ? 0.95f : 0.12f; r = g = bl = k;
            } else {
                float dif = fmaxf(0, dot(n, L)), amb = 0.25f;
                v3 h = nrmz(sub(L, vd)); float sp = powf(fmaxf(0, dot(n, h)), 40);
                r = amb + 0.65f * dif + 0.3f * sp; g = r; bl = r * 1.03f;
            }
            float ct = w0 * C[a] + w1 * C[b] + w2 * C[c];
            if (C[a] >= 0 && ct >= 0) { // tint: blue(0) -> red(1)
                float tr = ct, tb = 1 - ct; r = r * 0.45f + 0.55f * tr; g = g * 0.45f + 0.55f * (1 - fabsf(ct - .5f) * 2) * .8f; bl = bl * 0.45f + 0.55f * tb;
            }
            img[3 * id] = fminf(255, r * 255); img[3 * id + 1] = fminf(255, g * 255); img[3 * id + 2] = fminf(255, bl * 255);
        }
    }
    FILE *o = fopen(argv[2], "wb"); fprintf(o, "P6 %d %d 255\n", W, H); fwrite(img, 1, W * H * 3, o); fclose(o);
    return 0;
}
