// MoT2AG - converts Death to Spies / Moment of Truth .SMF models (version 201 or 202) to version 203, the only one Alekhine's Gun loads.
// 202 -> 203: an alignment field (pad count + pad bytes) at the start of every VRTS chunk and of the SDVS chunk.
// 201 -> 202: 3 more floats per material group in MGRP: the centre of the group.
#pragma once
#include <cstdint>
#include <cstring>
#include <cfloat>
#include <functional>
#include <stdexcept>
#include <string>
#include <vector>
#include <algorithm>
typedef std::string Buf;
inline uint32_t U(const Buf &d, size_t o) { if (o + 4 > d.size()) throw std::runtime_error("file is cut short"); uint32_t v; memcpy(&v, &d[o], 4); return v; }
inline uint16_t W(const Buf &d, size_t o) { if (o + 2 > d.size()) throw std::runtime_error("file is cut short"); uint16_t v; memcpy(&v, &d[o], 2); return v; }
inline float Fl(const Buf &d, size_t o) { uint32_t u = U(d, o); float f; memcpy(&f, &u, 4); return f; }
inline void Add(Buf &b, const void *p, size_t n) { b.append((const char *)p, n); }
inline void AddU(Buf &b, uint32_t v) { Add(b, &v, 4); }
inline void PutU(Buf &b, size_t o, uint32_t v) { memcpy(&b[o], &v, 4); }
inline bool Tag(const Buf &d, size_t o, const char *t) { return o + 4 <= d.size() && !memcmp(&d[o], t, 4); }
inline bool IsTag(const Buf &d, size_t o) { if (o + 8 > d.size()) return false; for (int i = 0; i < 4; i++) { unsigned char c = d[o + i]; if (c < 48 || c > 90) return false; } return true; }

struct Conv {
    const Buf &d; Buf o; int ver; bool cols = false;
    Conv(const Buf &in) : d(in) {}
    void Vrts(size_t a, uint32_t n) { Add(o, "VRTS", 4); uint32_t pad = (0u - (uint32_t)(o.size() + 8)) & 3; AddU(o, n + 4 + pad); AddU(o, pad); o.append(pad, '\0'); Add(o, &d[a + 8], n); }
    void Groups(size_t a, uint32_t n, const std::vector<size_t> &faces, const std::vector<size_t> &verts) {      // 201
        uint32_t k = U(d, a + 8); if (n != 4 + k * 10) throw std::runtime_error("unexpected material groups");
        if (verts.empty() || faces.empty()) throw std::runtime_error("no geometry for the material groups");
        Add(o, "MGRP", 4); AddU(o, 4 + k * 22); AddU(o, k); size_t f = 0; const size_t F = faces[0] + 8, V = verts[0] + 8, nv = U(d, verts[0] + 4) / 12, nf = U(d, faces[0] + 4) / 6;
        for (uint32_t i = 0; i < k; i++) {
            const size_t r = a + 12 + i * 10; const uint32_t gf = U(d, r + 6); double sum[3] = { 0, 0, 0 }; size_t cnt = 0;       // average of the triangle corners
            for (size_t j = f; j < f + gf && j < nf; j++) for (int c = 0; c < 3; c++) { const size_t v = W(d, F + j * 6 + c * 2); if (v < nv) { cnt++; for (int x = 0; x < 3; x++) sum[x] += Fl(d, V + v * 12 + x * 4); } }
            f += gf; Add(o, &d[r], 10); for (int x = 0; x < 3; x++) { const float c = cnt ? (float)(sum[x] / cnt) : 0; Add(o, &c, 4); }
        }
    }
    void Chunks(size_t a, size_t e) {
        while (a + 8 <= e) {
            if (!IsTag(d, a)) throw std::runtime_error("unknown chunk"); const uint32_t n = U(d, a + 4); if (n > e - a - 8) throw std::runtime_error("bad chunk size");
            if (Tag(d, a, "BLOD") || Tag(d, a, "NODE")) { const size_t at = o.size(); Add(o, &d[a], 8); if (Tag(d, a, "NODE")) Node(a + 8, a + 8 + n); else Chunks(a + 8, a + 8 + n); PutU(o, at + 4, (uint32_t)(o.size() - at - 8)); }
            else { if (Tag(d, a, "COLS")) cols = true; Add(o, &d[a], 8 + n); }
            a += 8 + n;
        }
        if (a != e) throw std::runtime_error("bytes left over");
    }
    void Node(size_t a, size_t e) {
        if (!Tag(d, a, "MESH")) { if (d.substr(a, e - a).find("VRTS") != Buf::npos) throw std::runtime_error("unknown node"); Add(o, &d[a], e - a); return; }
        for (size_t q = a + 8; q < e && q < a + 600; q++) {     // the chunk list starts where it runs exactly to the end of the node
            if (!IsTag(d, q)) continue; size_t k = q; std::vector<size_t> L; while (k + 8 <= e && IsTag(d, k) && U(d, k + 4) <= e - k - 8) { L.push_back(k); k += 8 + U(d, k + 4); }
            if (k != e || (!Tag(d, q, "FACE") && !Tag(d, q, "VRTS") && !Tag(d, q, "NODE") && !Tag(d, q, "MGRP"))) continue;
            std::vector<size_t> F, V; for (size_t c : L) { if (Tag(d, c, "FACE")) F.push_back(c); if (Tag(d, c, "VRTS")) V.push_back(c); }
            Add(o, &d[a], q - a);
            for (size_t c : L) { const uint32_t n = U(d, c + 4);
                if (Tag(d, c, "VRTS")) Vrts(c, n); else if (Tag(d, c, "MGRP") && ver == 201) Groups(c, n, F, V);
                else if (Tag(d, c, "NODE") || Tag(d, c, "BLOD")) Chunks(c, c + 8 + n); else Add(o, &d[c], 8 + n); }
            return;
        }
        if (d.substr(a, e - a).find("VRTS") != Buf::npos) throw std::runtime_error("mesh not understood"); Add(o, &d[a], e - a);
    }
};
// a solid box, same layout as the original models: CSHP + triangle tree
inline Buf BoxCols(const Buf &name, const float *b) {
    static const int Q[6][4] = { {0,2,3,1},{4,5,7,6},{0,1,5,4},{2,6,7,3},{0,4,6,2},{1,3,7,5} }; float v[8][3]; for (int i = 0; i < 8; i++) { v[i][0] = b[3 * (i & 1)]; v[i][1] = b[1 + 3 * (i >> 1 & 1)]; v[i][2] = b[2 + 3 * (i >> 2 & 1)]; }
    Buf c; AddU(c, (uint32_t)name.size() + 1); c += name; c += '\0'; AddU(c, 3); AddU(c, 0x68); const float m[7] = { 0,0,0,0,0,0,1 }; Add(c, m, 28); AddU(c, 8); Add(c, v, 96); AddU(c, 12);
    for (auto &q : Q) { const uint16_t f[6] = { (uint16_t)q[0],(uint16_t)q[1],(uint16_t)q[2],(uint16_t)q[0],(uint16_t)q[2],(uint16_t)q[3] }; Add(c, f, 12); }
    std::vector<Buf> N; std::function<uint32_t(int, int)> go = [&](int a, int n) { const uint32_t me = (uint32_t)N.size(); N.push_back(""); float lo[3] = { FLT_MAX, FLT_MAX, FLT_MAX }, hi[3] = { -FLT_MAX, -FLT_MAX, -FLT_MAX };
        for (int i = a; i < a + n; i++) for (int k : Q[i]) for (int x = 0; x < 3; x++) { lo[x] = std::min(lo[x], v[k][x]); hi[x] = std::max(hi[x], v[k][x]); }
        Buf r; for (int x = 0; x < 3; x++) { const float t = (lo[x] + hi[x]) / 2; Add(r, &t, 4); } for (int x = 0; x < 3; x++) { const float t = (hi[x] - lo[x]) / 2; Add(r, &t, 4); }
        if (n == 1) { r += '\3'; AddU(r, 2 * a); AddU(r, 2 * a + 1); } else { r += '\0'; const uint32_t l = go(a, n / 2), g = go(a + n / 2, n - n / 2); AddU(r, l); AddU(r, g); } N[me] = r; return me; }; go(0, 6);
    Buf t; AddU(t, (uint32_t)N.size()); for (auto &n : N) t += n; Add(c, "CTRE", 4); AddU(c, (uint32_t)t.size()); c += t;
    Buf s; AddU(s, 1); Add(s, "CSHP", 4); AddU(s, (uint32_t)c.size()); s += c; Buf r = "COLS"; AddU(r, (uint32_t)s.size()); return r + s;
}
enum { R_OK, R_ALREADY };
struct Info { int from = 0; bool collision = false; };
inline Buf Convert(const Buf &d, Info &inf, bool addBox = false) {
    if (d.size() < 32 || memcmp(&d[0], "SMF1", 4)) throw std::runtime_error("not an SMF model"); inf.from = (int)U(d, 8);
    if (inf.from < 201 || inf.from > 203) throw std::runtime_error("unsupported version " + std::to_string(inf.from));
    const size_t end = 8 + (size_t)U(d, 4); if (!Tag(d, end, "SDVS")) throw std::runtime_error("material block not found");
    Conv c(d); c.ver = inf.from; Add(c.o, &d[0], 24);
    if (inf.from == 203) { for (size_t a = 24; a + 8 <= end; a += 8 + (size_t)U(d, a + 4)) if (Tag(d, a, "COLS")) c.cols = true; inf.collision = c.cols; if (c.cols || !addBox) return d; Add(c.o, &d[24], end - 24); }
    else c.Chunks(24, end);
    inf.collision = c.cols;
    if (addBox && !c.cols) { const size_t m = d.find("MESH"), b = d.find("BBOX"); if (m != Buf::npos && b != Buf::npos) { float f[6]; for (int i = 0; i < 6; i++) f[i] = Fl(d, b + 8 + i * 4); for (int i = 0; i < 3; i++) if (f[i + 3] - f[i] < .2f) f[i + 3] += .2f; c.o += BoxCols(Buf(&d[m + 4]), f); } }
    size_t s = end + 8; if (inf.from == 203) s += 4 + (size_t)U(d, s); if (s > d.size()) throw std::runtime_error("file is cut short");
    const size_t at = c.o.size(); const uint32_t n = (uint32_t)(d.size() - s), pad = (0u - (uint32_t)(at + 12)) & 3; Add(c.o, "SDVS", 4); AddU(c.o, 4 + pad + n); AddU(c.o, pad); c.o.append(pad, '\0'); Add(c.o, &d[s], n);
    PutU(c.o, 4, (uint32_t)at - 8); PutU(c.o, 8, 203); return c.o;
}
