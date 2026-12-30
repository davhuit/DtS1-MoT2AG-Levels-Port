// bumps entree sortie [entree sortie ...] : relief BMP de MoT -> DXT5 d'Alekhine
#include "bump.h"
#include <cstdio>
#include <fstream>
#include <iterator>
int main(int c, char **v) { int ok = 0; for (int i = 1; i + 1 < c; i += 2) { std::ifstream f(v[i], std::ios::binary); Buf d((std::istreambuf_iterator<char>(f)), {}), o; if (!BumpToDds(d, o)) { printf("NON %s\n", v[i]); continue; } std::ofstream(v[i + 1], std::ios::binary) << o; ok++; } printf("%d convertis\n", ok); }
