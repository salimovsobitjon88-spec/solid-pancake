// Quyiladigan suv: MLS-MPM suyuqlik hisobi. To'siqlar masofa maydoni (sdf) orqali beriladi.
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC suv.c -o suv.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float x[3], v[3], C[9], J; } P;
static inline float clampf(float a, float b, float c) { return a < b ? b : a > c ? c : a; }
// sdf: nx*ny*nz tugundagi masofa (musbat = tashqarida), grad markaziy ayirma bilan
static inline float at(const float *s, const int *n, int i, int j, int k) { return s[(i * n[1] + j) * n[2] + k]; }
int suv_olcham(void) { return sizeof(P) / sizeof(float); }
// p: zarralar (metrda, maydon burchagidan), N: soni, h: katak, n: panjara, sdf, dt, qadam soni, g, yopishqoq
void suv_qadam(P *p, int N, float h, const int *n, const float *sdf, float dt, int qadam, float g, float K, float mu) {
  int G = n[0] * n[1] * n[2]; float inv = 1 / h, vol = h * h * h * .125f, mass = vol * 1000; float (*A)[4] = malloc(sizeof(float) * 4 * G);
  for (int q = 0; q < qadam; q++) {
    memset(A, 0, sizeof(float) * 4 * G);
    for (int a = 0; a < N; a++) {
      P *r = p + a; int b[3]; float f[3], w[3][3];
      for (int d = 0; d < 3; d++) { float X = r->x[d] * inv; b[d] = (int)(X - .5f); f[d] = X - b[d]; w[0][d] = .5f * (1.5f - f[d]) * (1.5f - f[d]); w[1][d] = .75f - (f[d] - 1) * (f[d] - 1); w[2][d] = .5f * (f[d] - .5f) * (f[d] - .5f); }
      float J = r->J, pr = K * (1 / powf(J, 7) - 1); if (pr < 0) pr = 0; float s0 = 4 * dt * vol * J * inv * inv, aff[9];
      for (int i = 0; i < 9; i++) aff[i] = mass * r->C[i]; for (int i = 0; i < 3; i++) aff[i * 4] += s0 * pr;
      for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) aff[i * 3 + j] -= s0 * mu * (r->C[i * 3 + j] + r->C[j * 3 + i]);
      for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) for (int k = 0; k < 3; k++) {
        float W = w[i][0] * w[j][1] * w[k][2], D[3] = { (i - f[0]) * h, (j - f[1]) * h, (k - f[2]) * h }; float *c = A[((b[0] + i) * n[1] + b[1] + j) * n[2] + b[2] + k];
        for (int d = 0; d < 3; d++) c[d] += W * (mass * r->v[d] + aff[d * 3] * D[0] + aff[d * 3 + 1] * D[1] + aff[d * 3 + 2] * D[2]); c[3] += W * mass; }
    }
#pragma omp parallel for
    for (int i = 0; i < n[0]; i++) for (int j = 0; j < n[1]; j++) for (int k = 0; k < n[2]; k++) {
      float *c = A[(i * n[1] + j) * n[2] + k]; if (c[3] <= 0) continue; float m = 1 / c[3]; c[0] *= m; c[1] *= m; c[2] = c[2] * m - g * dt;
      if (i > 0 && j > 0 && k > 0 && i < n[0] - 1 && j < n[1] - 1 && k < n[2] - 1 && at(sdf, n, i, j, k) < h * .5f) {
        float N_[3] = { at(sdf, n, i + 1, j, k) - at(sdf, n, i - 1, j, k), at(sdf, n, i, j + 1, k) - at(sdf, n, i, j - 1, k), at(sdf, n, i, j, k + 1) - at(sdf, n, i, j, k - 1) }; float l = sqrtf(N_[0] * N_[0] + N_[1] * N_[1] + N_[2] * N_[2]);
        if (l > 1e-9f) { float vn = (c[0] * N_[0] + c[1] * N_[1] + c[2] * N_[2]) / l; if (vn < 0) for (int d = 0; d < 3; d++) c[d] = (c[d] - vn * N_[d] / l) * .998f; } else c[0] = c[1] = c[2] = 0; }
      if (k < 3 && c[2] < 0) c[2] = 0;                                  // yer
      // yon chegaralar ochiq: suv oqib chiqib ketadi
    }
#pragma omp parallel for
    for (int a = 0; a < N; a++) {
      P *r = p + a; int b[3]; float f[3], w[3][3], v[3] = { 0 }, B[9] = { 0 };
      for (int d = 0; d < 3; d++) { float X = r->x[d] * inv; b[d] = (int)(X - .5f); f[d] = X - b[d]; w[0][d] = .5f * (1.5f - f[d]) * (1.5f - f[d]); w[1][d] = .75f - (f[d] - 1) * (f[d] - 1); w[2][d] = .5f * (f[d] - .5f) * (f[d] - .5f); }
      for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) for (int k = 0; k < 3; k++) { float W = w[i][0] * w[j][1] * w[k][2], D[3] = { i - f[0], j - f[1], k - f[2] }; float *c = A[((b[0] + i) * n[1] + b[1] + j) * n[2] + b[2] + k]; for (int d = 0; d < 3; d++) { v[d] += W * c[d]; for (int e = 0; e < 3; e++) B[d * 3 + e] += W * c[d] * D[e] * 4 * inv; } }
      float vm = .4f * h / dt; for (int d = 0; d < 3; d++) { v[d] = clampf(v[d], -vm, vm); r->v[d] = v[d]; r->x[d] = clampf(r->x[d] + dt * v[d], 2 * h, (n[d] - 3) * h); } memcpy(r->C, B, sizeof B);
      r->J = clampf(r->J * (1 + dt * (B[0] + B[4] + B[8])), .6f, 1.02f);
      // devor ichiga kirib qolgan zarrani tashqariga suramiz
      int i = r->x[0] * inv, j = r->x[1] * inv, k = r->x[2] * inv; if (i > 0 && j > 0 && k > 0 && i < n[0] - 2 && j < n[1] - 2 && k < n[2] - 2) {
        float fx = r->x[0] * inv - i, fy = r->x[1] * inv - j, fz = r->x[2] * inv - k, s = 0, gr[3] = { 0 };
        for (int t = 0; t < 8; t++) { int di = t & 1, dj = t >> 1 & 1, dk = t >> 2; float S = at(sdf, n, i + di, j + dj, k + dk), wx = di ? fx : 1 - fx, wy = dj ? fy : 1 - fy, wz = dk ? fz : 1 - fz; s += S * wx * wy * wz; gr[0] += (di ? 1 : -1) * S * wy * wz; gr[1] += (dj ? 1 : -1) * S * wx * wz; gr[2] += (dk ? 1 : -1) * S * wx * wy; }
        if (s < 0) { float l = sqrtf(gr[0] * gr[0] + gr[1] * gr[1] + gr[2] * gr[2]) + 1e-9f, vn = (r->v[0] * gr[0] + r->v[1] * gr[1] + r->v[2] * gr[2]) / l; for (int d = 0; d < 3; d++) { r->x[d] -= s * gr[d] / l; if (vn < 0) r->v[d] -= vn * gr[d] / l; } } }
    }
  }
  free(A);
}
