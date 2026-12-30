// Normal maps. Moment of Truth: plain BMP, X in red and Y in green. Alekhine's Gun: DXT5, X in alpha and Y in green
// (FetchNormal in Shaders\ps\CommonPS.psh reads .wyz). A plain BMP there has alpha = 1: every surface leans to one side.
#pragma once
#include "core.h"
#include <cmath>
inline bool BumpToDds(const Buf &d, Buf &out) {
    if (d.size() < 54 || d[0] != 'B' || d[1] != 'M') return false;
    const uint32_t off = U(d, 10); const int w = (int)U(d, 18), hs = (int)U(d, 22), bpp = W(d, 28), h = hs < 0 ? -hs : hs;
    if ((bpp != 24 && bpp != 32) || U(d, 30) != 0 || w < 4 || h < 4 || w > 8192 || h > 8192 || (w & (w - 1)) || (h & (h - 1))) return false;
    const size_t bp = bpp / 8, st = (w * bp + 3) / 4 * 4; if (off + st * h > d.size()) return false;
    std::vector<float> n((size_t)w * h * 3); double mb = 0, mg = 0, mr = 0; size_t unit = 0;
    for (int y = 0; y < h; y++) { const unsigned char *s = (const unsigned char *)&d[off + st * (hs > 0 ? h - 1 - y : y)];
        for (int x = 0; x < w; x++, s += bp) { float *p = &n[((size_t)y * w + x) * 3]; mb += s[0]; mg += s[1]; mr += s[2]; p[0] = s[2] / 127.5f - 1; p[1] = s[1] / 127.5f - 1; p[2] = s[0] / 127.5f - 1; const float l = std::sqrt(p[0] * p[0] + p[1] * p[1] + p[2] * p[2]); unit += std::fabs(l - 1) < .25f; } }
    const double t = (double)w * h; if (mb / t < 170 || std::fabs(mr / t - 127.5) > 40 || std::fabs(mg / t - 127.5) > 40 || unit < t * .6) return false; // an ordinary picture
    int mips = 1; while ((w >> mips) || (h >> mips)) mips++;
    out.assign("DDS ", 4); uint32_t H[31] = { 124, 0x21007, (uint32_t)h, (uint32_t)w, 0, 0, (uint32_t)mips }; H[18] = 32; H[19] = 4; H[20] = 0x35545844; H[26] = 0x401008; Add(out, H, sizeof H);
    int cw = w, ch = h;
    for (int m = 0;; m++) {
        std::vector<unsigned char> X((size_t)cw * ch), Y(X.size()); auto q = [](float v) { v = (v + 1) * 127.5f + .5f; return (unsigned char)(v < 0 ? 0 : v > 255 ? 255 : v); };
        for (size_t i = 0; i < X.size(); i++) { X[i] = q(n[i * 3]); Y[i] = q(n[i * 3 + 1]); }
        for (int by = 0; by < ch; by += 4) for (int bx = 0; bx < cw; bx += 4) { int a[16], g[16], a0 = 0, a1 = 255, g0 = 0, g1 = 255;
            for (int k = 0; k < 16; k++) { const int x = std::min(bx + k % 4, cw - 1), y = std::min(by + k / 4, ch - 1); a[k] = X[(size_t)y * cw + x]; g[k] = Y[(size_t)y * cw + x]; a0 = std::max(a0, a[k]); a1 = std::min(a1, a[k]); g0 = std::max(g0, g[k]); g1 = std::min(g1, g[k]); }
            unsigned char b[16] = { (unsigned char)a0, (unsigned char)a1 }; uint64_t bits = 0;
            if (a0 > a1) for (int k = 0; k < 16; k++) { int best = 0, be = 999; for (int c = 0; c < 8; c++) { const int v = c == 0 ? a0 : c == 1 ? a1 : ((8 - c) * a0 + (c - 1) * a1 + 3) / 7, e = std::abs(v - a[k]); if (e < be) be = e, best = c; } bits |= (uint64_t)best << (3 * k); }
            for (int k = 0; k < 6; k++) b[2 + k] = (unsigned char)(bits >> (8 * k));
            int e0 = (g0 * 63 + 127) / 255, e1 = (g1 * 63 + 127) / 255; if (e0 < e1) std::swap(e0, e1); const uint16_t c0 = e0 << 5, c1 = e1 << 5; uint32_t ci = 0; const float f0 = e0 * 255 / 63.f, f1 = e1 * 255 / 63.f, T[4] = { f0, f1, (2 * f0 + f1) / 3, (f0 + 2 * f1) / 3 };
            for (int k = 0; k < 16; k++) { int best = 0; for (int c = 1; c < 4; c++) if (std::fabs(T[c] - g[k]) < std::fabs(T[best] - g[k])) best = c; ci |= (uint32_t)best << (2 * k); }
            memcpy(b + 8, &c0, 2); memcpy(b + 10, &c1, 2); memcpy(b + 12, &ci, 4); Add(out, b, 16); }
        if (m == mips - 1) break;
        const int nw = std::max(1, cw / 2), nh = std::max(1, ch / 2); std::vector<float> r((size_t)nw * nh * 3);
        for (int y = 0; y < nh; y++) for (int x = 0; x < nw; x++) { float v[3] = {}; for (int j = 0; j < 4; j++) { const float *p = &n[((size_t)std::min(y * (ch / nh) + j / 2, ch - 1) * cw + std::min(x * (cw / nw) + j % 2, cw - 1)) * 3]; for (int c = 0; c < 3; c++) v[c] += p[c]; } const float l = std::sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]); for (int c = 0; c < 3; c++) r[((size_t)y * nw + x) * 3 + c] = l > 1e-4f ? v[c] / l : c == 2; }
        n.swap(r); cw = nw; ch = nh; }
    return true; }
