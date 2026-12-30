// lvl <MoT> <niveau.SWD> <AG> <sortie.json> : lit les objets d'une carte, convertit leurs modeles et copie les textures, sans rien ecraser
#include "core.h"
#include <filesystem>
#include <fstream>
#include <iterator>
#include <map>
#include <set>
#include <cstdio>
#include <cmath>
namespace fs = std::filesystem; using S = std::string;
static S low(S s) { for (auto &c : s) { c = tolower((unsigned char)c); if (c == '\\') c = '/'; } return s; }
static Buf rd(const fs::path &p) { std::ifstream f(p, std::ios::binary); if (!f) throw std::runtime_error("lecture " + p.string()); return Buf((std::istreambuf_iterator<char>(f)), {}); }
static std::map<S, S> idx(const fs::path &r) { std::map<S, S> m; if (fs::exists(r)) for (auto &e : fs::recursive_directory_iterator(r)) if (e.is_regular_file()) { S s = fs::relative(e.path(), r).string(); m[low(s)] = s; } return m; }
static void wr(const fs::path &p, const Buf &b) { fs::create_directories(p.parent_path()); std::ofstream f(p, std::ios::binary); f << b; if (!f) throw std::runtime_error("ecriture " + p.string()); }
int main(int c, char **v) { const fs::path M = v[1], A = v[3]; const Buf d = rd(v[2]); const size_t o = d.find("HSRB"), sz = U(d, o + 4); const uint32_t n = U(d, o + 8);
  auto mm = idx(M / "Models"), mt = idx(M / "Textures"), am = idx(A / "Models"), at = idx(A / "Textures"); std::set<S> models; FILE *j = fopen(v[4], "w"); fputs("[", j); int k = 0;
  for (size_t a = d.find("models:", o); a != Buf::npos && a < o + 8 + sz; a = d.find("models:", a + 7)) { const size_t e = d.find('\0', a); if (W(d, a - 2) != e - a + 1) continue; const S name = d.substr(a + 7, e - a - 7); fprintf(j, "%s[%u,\"", k++ ? ",\n" : "", U(d, a - 6)); for (char x : name) fprintf(j, x == '\\' ? "\\\\" : "%c", x); fprintf(j, "\",%u", U(d, e + 9)); for (int i = 0; i < 10; i++) fprintf(j, ",%.7g", Fl(d, e + 14 + i * 4)); fputs("]", j); models.insert(name); }
  fputs("]", j); fclose(j); printf("%d objets lus sur %u annonces, %d modeles\n", k, n, (int)models.size()); int ok = 0, kept = 0, tx = 0, tk = 0; std::set<S> done;
  for (auto &m : models) { S key = low(m); if (!mm.count(key)) { printf("MODELE ABSENT %s\n", m.c_str()); continue; } try { const Buf s = rd(M / "Models" / mm[key]); Info I; const Buf r = Convert(s, I); if (am.count(key)) kept++; else { wr(A / "Models" / mm[key], r); ok++; } if (!I.collision) printf("  sans collision : %s\n", m.c_str()); float b[6]; const size_t q = s.find("BBOX"); for (int i = 0; i < 6; i++) b[i] = Fl(s, q + 8 + i * 4); if (key.find("doors") != S::npos) printf("  porte %s boite %.1f %.1f %.1f / %.1f %.1f %.1f\n", m.c_str(), b[0], b[1], b[2], b[3], b[4], b[5]);
      for (const char *px : { "textures:", "game:", "levels:" }) for (size_t a = s.find(px); a != Buf::npos; a = s.find(px, a + 5)) { size_t e = a + strlen(px); const size_t st = e; while (e < s.size() && (unsigned char)s[e] >= 32 && s[e] != ':') e++; S t = s.substr(st, e - st); const size_t dot = t.find('.'); if (dot == S::npos || dot + 4 > t.size()) continue; t.resize(dot + 4); if (px[0] != 't') { if (done.insert(px + t).second) printf("  autre chemin %s%s\n", px, t.c_str()); continue; }
        const S tkey = low(t); if (!done.insert(tkey).second) continue; if (at.count(tkey)) tk++; else if (mt.count(tkey)) { const fs::path to = A / "Textures" / mt[tkey]; fs::create_directories(to.parent_path()); fs::copy_file(M / "Textures" / mt[tkey], to); tx++; } else printf("  texture absente %s\n", t.c_str()); }
    } catch (std::exception &z) { printf("ERREUR %s : %s\n", m.c_str(), z.what()); } }
  printf("%d modeles convertis, %d deja la ; %d textures copiees, %d deja la\n", ok, kept, tx, tk); }
