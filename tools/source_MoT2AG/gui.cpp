// MoT2AG 2.1 - window: pick what to convert, pick where, click Convert. Nothing is ever changed in the source folder.
#ifndef UNICODE
#define UNICODE
#define _UNICODE
#endif
#define _WIN32_WINNT 0x0600
#include <windows.h>
#include <commctrl.h>
#include <commdlg.h>
#include <shellapi.h>
#include <shobjidl.h>
#undef min
#undef max
#include "core.h"
#include "bump.h"
#include <set>
#include <cstdio>
#include <cstdarg>
typedef std::wstring Wst;
enum { ID_SRC = 100, ID_DIR, ID_FILES, ID_DST, ID_DSTB, ID_TEX, ID_BOX, ID_REP, ID_GO, ID_BAR, ID_LOG, ID_OPEN, WM_SAY = WM_APP, WM_PROG, WM_END };
static HWND g_w; static HFONT g_font; static HANDLE g_log = INVALID_HANDLE_VALUE; static bool g_fr; static volatile bool g_busy, g_stop; static std::vector<Wst> g_src; static Wst g_out, g_mot, g_home; static bool g_tex, g_box, g_rep;
static const wchar_t *T(const wchar_t *en, const wchar_t *fr) { return g_fr ? fr : en; }
static std::string Utf(const Wst &s) { if (s.empty()) return ""; const int n = WideCharToMultiByte(CP_UTF8, 0, s.c_str(), (int)s.size(), nullptr, 0, nullptr, nullptr); std::string r(n, '\0'); WideCharToMultiByte(CP_UTF8, 0, s.c_str(), (int)s.size(), &r[0], n, nullptr, nullptr); return r; }
static Wst Wide(const std::string &s, UINT cp = CP_UTF8) { if (s.empty()) return L""; const int n = MultiByteToWideChar(cp, 0, s.c_str(), (int)s.size(), nullptr, 0); Wst r(n, L'\0'); if (n) MultiByteToWideChar(cp, 0, s.c_str(), (int)s.size(), &r[0], n); return r; }
static void Say(const wchar_t *f, ...) { static thread_local wchar_t b[4096]; va_list a; va_start(a, f); _vsnwprintf(b, 4090, f, a); va_end(a); b[4090] = 0; Wst s = b; s += L"\r\n"; DWORD w; const std::string u = Utf(s); if (g_log != INVALID_HANDLE_VALUE) WriteFile(g_log, u.data(), (DWORD)u.size(), &w, nullptr); if (g_w) SendMessageW(g_w, WM_SAY, 0, (LPARAM)s.c_str()); }
static LONG WINAPI Crash(EXCEPTION_POINTERS *e) { wchar_t t[200]; swprintf(t, 200, L"CRASH %08lX at %p", e->ExceptionRecord->ExceptionCode, e->ExceptionRecord->ExceptionAddress); const std::string u = Utf(t); DWORD w; if (g_log != INVALID_HANDLE_VALUE) WriteFile(g_log, u.data(), (DWORD)u.size(), &w, nullptr); MessageBoxW(nullptr, (Wst(t) + L"\n\nMoT2AG.log").c_str(), L"MoT2AG", MB_ICONERROR); return EXCEPTION_EXECUTE_HANDLER; }
static std::runtime_error Win(const char *what) { char b[256]; snprintf(b, sizeof b, "%s (Windows error %lu)", what, GetLastError()); return std::runtime_error(b); }
static Wst Low(Wst s) { if (!s.empty()) CharLowerBuffW(&s[0], (DWORD)s.size()); return s; }
static Wst Name(const Wst &p) { const size_t i = p.find_last_of(L"\\/"); return i == Wst::npos ? p : p.substr(i + 1); }
static Wst Dir(const Wst &p) { const size_t i = p.find_last_of(L"\\/"); return i == Wst::npos ? L"." : p.substr(0, i); }
static bool Exists(const Wst &p) { return GetFileAttributesW(p.c_str()) != INVALID_FILE_ATTRIBUTES; }
static bool IsDir(const Wst &p) { const DWORD a = GetFileAttributesW(p.c_str()); return a != INVALID_FILE_ATTRIBUTES && (a & FILE_ATTRIBUTE_DIRECTORY); }
static void MkDirs(const Wst &p) { if (p.empty() || IsDir(p)) return; const Wst up = Dir(p); if (up != p && up != L".") MkDirs(up); if (!CreateDirectoryW(p.c_str(), nullptr) && !IsDir(p)) throw Win("can't create a folder"); }
static Buf Read(const Wst &p) { HANDLE h = CreateFileW(p.c_str(), GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, 0, nullptr); if (h == INVALID_HANDLE_VALUE) throw Win("can't open the file");
    const DWORD n = GetFileSize(h, nullptr); if (n == INVALID_FILE_SIZE || n > 0x20000000) { CloseHandle(h); throw Win("bad file size"); } Buf b(n, '\0'); DWORD r = 0; const BOOL ok = !n || ReadFile(h, &b[0], n, &r, nullptr); CloseHandle(h); if (!ok || r != n) throw Win("can't read the file"); return b; }
static void Write(const Wst &p, const Buf &b) { MkDirs(Dir(p)); HANDLE h = CreateFileW(p.c_str(), GENERIC_WRITE, 0, nullptr, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr); if (h == INVALID_HANDLE_VALUE) throw Win("can't write the file"); DWORD w = 0; const BOOL ok = WriteFile(h, b.data(), (DWORD)b.size(), &w, nullptr); CloseHandle(h); if (!ok || w != b.size()) throw Win("can't write the file"); }
static void Walk(const Wst &d, std::vector<Wst> &out) { WIN32_FIND_DATAW f; HANDLE h = FindFirstFileW((d + L"\\*").c_str(), &f); if (h == INVALID_HANDLE_VALUE) return;
    do { const Wst n = f.cFileName; if (n == L"." || n == L"..") continue; const Wst p = d + L"\\" + n; if (f.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) { if (!(f.dwFileAttributes & FILE_ATTRIBUTE_REPARSE_POINT)) Walk(p, out); } else if (n.size() > 4 && Low(n.substr(n.size() - 4)) == L".smf") out.push_back(p); } while (FindNextFileW(h, &f)); FindClose(h); }
// ...\Game\Models\a\b.smf -> root ...\Game, rest Models\a\b.smf
static void Split(const Wst &p, Wst &root, Wst &rest) {
    size_t e = p.find_last_of(L"\\/"); while (e != Wst::npos && e > 0) { const size_t b = p.find_last_of(L"\\/", e - 1); const size_t s = b == Wst::npos ? 0 : b + 1; const Wst n = Low(p.substr(s, e - s)); if (n == L"models" || n == L"players" || n == L"levels") { root = p.substr(0, s ? s - 1 : 0); rest = p.substr(s); return; } e = b; }
    root = Dir(p); rest = L"Models\\" + Name(p); }
static DWORD WINAPI Work(void *) {
    std::vector<Wst> files; for (auto &p : g_src) { Say(T(L"From: %ls", L"Source : %ls"), p.c_str()); if (IsDir(p)) Walk(p, files); else if (Exists(p)) files.push_back(p); else Say(T(L"  not found", L"  introuvable")); }
    Say(T(L"To: %ls", L"Destination : %ls"), g_out.c_str()); Say(T(L"%d models found.", L"%d modèles trouvés."), (int)files.size()); Say(L"");
    int ok = 0, kept = 0, bad = 0, tex = 0, tkept = 0, nocol = 0, boxes = 0, bumps = 0, old = 0; std::set<Wst> done, miss; const Wst dst = Low(g_out);
    for (size_t i = 0; i < files.size() && !g_stop; i++) { const Wst &p = files[i]; if (g_w) PostMessageW(g_w, WM_PROG, i + 1, files.size());
        try { Wst root, rest; Split(p, root, rest); if (Low(root) == dst) throw std::runtime_error("source and destination are the same folder"); const Buf d = Read(p); Info I; const Buf r = Convert(d, I, g_box); const Wst to = g_out + L"\\" + rest;
            if (!g_rep && Exists(to)) kept++; else { Write(to, r); ok++; if (files.size() <= 300) Say(L"  %ls   %d -> 203%ls", rest.c_str(), I.from, I.collision ? L"" : g_box ? T(L"   + box collision", L"   + collision simple") : T(L"   (no collision)", L"   (sans collision)")); }
            if (!I.collision) { nocol++; boxes += g_box; }
            if (g_tex) for (size_t a = d.find("textures:"); a != Buf::npos; a = d.find("textures:", a + 9)) { size_t e = a + 9; while (e < d.size() && (unsigned char)d[e] >= 32 && d[e] != ':' && d[e] != '"') e++; Buf t = d.substr(a + 9, e - a - 9); const size_t dot = t.find('.'); if (dot == Buf::npos || dot + 4 > t.size()) continue; t.resize(dot + 4);
                if (t.find("..") != Buf::npos || t[0] == '\\' || t[0] == '/') continue; Wst tw = Wide(t, 1251); for (auto &c : tw) if (c == L'/') c = L'\\'; const Wst rel = L"\\Textures\\" + tw, src = root + rel; if (!done.insert(Low(src)).second) continue;
                const bool bmp = Low(rel).find(L".bmp") != Wst::npos; Buf dds;
                if (Exists(g_out + rel) && !g_rep) { tkept++; if (bmp && Exists(src)) { const Buf raw = Read(g_out + rel); if (BumpToDds(raw, dds)) old++; } }
                else if (Exists(src) && bmp && BumpToDds(Read(src), dds)) { Write(g_out + rel, dds); tex++; bumps++; }
                else if (Exists(src)) { MkDirs(Dir(g_out + rel)); if (!CopyFileW(src.c_str(), (g_out + rel).c_str(), FALSE)) throw Win("can't copy a texture"); SetFileAttributesW((g_out + rel).c_str(), FILE_ATTRIBUTE_NORMAL); tex++; } else miss.insert(tw); }
        } catch (std::exception &z) { bad++; Say(T(L"  SKIPPED %ls: %ls", L"  IGNORÉ %ls : %ls"), Name(p).c_str(), Wide(z.what()).c_str()); } }
    Say(L""); if (g_stop) Say(T(L"Stopped.", L"Arrêté."));
    Say(T(L"%d models converted, %d already there and kept, %d skipped.", L"%d modèles convertis, %d déjà présents et gardés, %d ignorés."), ok, kept, bad); if (g_tex) Say(T(L"%d textures copied, %d already there and kept.", L"%d textures copiées, %d déjà présentes et gardées."), tex, tkept);
    if (bumps) Say(T(L"%d of them are normal maps, converted to the Alekhine's Gun format.", L"Dont %d reliefs (normal maps), convertis au format d'Alekhine's Gun."), bumps);
    if (old) Say(T(L"%d normal maps already there are still in the Moment of Truth format (uneven lighting): tick \"Replace files\" to convert them.", L"%d reliefs déjà présents sont encore au format de Moment of Truth (éclairage inégal) : coche « Remplacer » pour les convertir."), old);
    if (!miss.empty()) { Say(T(L"%d textures not found in the source game:", L"%d textures introuvables dans le jeu source :"), (int)miss.size()); int k = 0; for (auto &t : miss) { if (++k > 30) { Say(L"  ..."); break; } Say(L"  %ls", t.c_str()); } }
    if (nocol) { if (g_box) Say(T(L"%d models without collision got a simple box.", L"%d modèles sans collision ont reçu une boîte simple."), boxes); else Say(T(L"%d models have no collision: in game, the player walks through them.", L"%d modèles n'ont pas de collision : en jeu, le joueur passe à travers."), nocol); }
    Say(L""); Say(bad ? T(L"Finished, with skipped models (see above).", L"Terminé, avec des modèles ignorés (voir plus haut).") : T(L"Done. Restart the level editor to see the new models.", L"Terminé. Relance l'éditeur de niveau pour voir les nouveaux modèles."));
    if (g_w) PostMessageW(g_w, WM_END, bad, ok); return bad; }
// ---- window
static void FindGames(Wst &mot, Wst &ag) { std::vector<Wst> libs; wchar_t b[1024]; DWORD n = sizeof b; if (!RegGetValueW(HKEY_CURRENT_USER, L"Software\\Valve\\Steam", L"SteamPath", RRF_RT_REG_SZ, nullptr, b, &n)) { Wst s = b; for (auto &c : s) if (c == L'/') c = L'\\'; libs.push_back(s);
        try { const Buf v = Read(s + L"\\steamapps\\libraryfolders.vdf"); for (size_t a = v.find("\"path\""); a != Buf::npos; a = v.find("\"path\"", a + 6)) { const size_t q = v.find('"', a + 6), e = q == Buf::npos ? q : v.find('"', q + 1); if (e == Buf::npos) break; Buf t; for (size_t i = q + 1; i < e; i++) { if (v[i] == '\\' && i + 1 < e && v[i + 1] == '\\') i++; t += v[i]; } libs.push_back(Wide(t)); } } catch (std::exception &) {} }
    for (auto &l : libs) { const Wst c = l + L"\\steamapps\\common\\"; if (mot.empty() && IsDir(c + L"Death to Spies Moment of Truth")) mot = c + L"Death to Spies Moment of Truth"; if (ag.empty() && IsDir(c + L"Alekhine's Gun")) ag = c + L"Alekhine's Gun"; } }
static bool PickDir(Wst &p, const wchar_t *title) { IFileOpenDialog *d = nullptr; bool ok = false; if (FAILED(CoCreateInstance(CLSID_FileOpenDialog, nullptr, CLSCTX_INPROC_SERVER, IID_PPV_ARGS(&d)))) return false; DWORD o = 0; d->GetOptions(&o); d->SetOptions(o | FOS_PICKFOLDERS | FOS_FORCEFILESYSTEM); d->SetTitle(title);
    IShellItem *it = nullptr; if (!p.empty() && SUCCEEDED(SHCreateItemFromParsingName(p.c_str(), nullptr, IID_PPV_ARGS(&it)))) { d->SetFolder(it); it->Release(); } if (SUCCEEDED(d->Show(g_w)) && SUCCEEDED(d->GetResult(&it))) { wchar_t *s = nullptr; if (SUCCEEDED(it->GetDisplayName(SIGDN_FILESYSPATH, &s))) { p = s; CoTaskMemFree(s); ok = true; } it->Release(); } d->Release(); return ok; }
static void ShowSrc() { Wst t; if (g_src.size() == 1) t = g_src[0]; else if (!g_src.empty()) { wchar_t b[300]; swprintf(b, 300, T(L"%d items, from ", L"%d éléments, de "), (int)g_src.size()); t = b + Dir(g_src[0]); } SetDlgItemTextW(g_w, ID_SRC, t.c_str()); }
static Wst Text(int id) { wchar_t b[4096]; GetDlgItemTextW(g_w, id, b, 4096); Wst s = b; while (!s.empty() && (s.back() == L' ' || s.back() == L'"' || (s.size() > 3 && s.back() == L'\\'))) s.pop_back(); while (!s.empty() && (s[0] == L' ' || s[0] == L'"')) s.erase(0, 1); return s; }
static int g_dpi = 96; static int S(int v) { return MulDiv(v, g_dpi, 96); }
static HWND Ctl(const wchar_t *c, const wchar_t *t, DWORD st, int id, DWORD ex = 0) { HWND h = CreateWindowExW(ex, c, t, WS_CHILD | WS_VISIBLE | st, 0, 0, 10, 10, g_w, (HMENU)(INT_PTR)id, GetModuleHandleW(nullptr), nullptr); SendMessageW(h, WM_SETFONT, (WPARAM)g_font, TRUE); return h; }
static void Layout() { RECT r; GetClientRect(g_w, &r); const int W = r.right, H = r.bottom, m = S(14), bw = S(120), h = S(26); auto P = [](int id, int x, int y, int w, int hh) { MoveWindow(GetDlgItem(g_w, id), x, y, w, hh, TRUE); };
    P(1, m, S(12), W - 2 * m, S(20)); P(ID_SRC, m, S(34), W - 2 * m - 2 * bw - S(16), h); P(ID_DIR, W - m - 2 * bw - S(8), S(34), bw, h); P(ID_FILES, W - m - bw, S(34), bw, h);
    P(2, m, S(72), W - 2 * m, S(20)); P(ID_DST, m, S(94), W - 2 * m - bw - S(8), h); P(ID_DSTB, W - m - bw, S(94), bw, h);
    P(ID_TEX, m, S(132), W - 2 * m, S(22)); P(ID_BOX, m, S(156), W - 2 * m, S(22)); P(ID_REP, m, S(180), W - 2 * m, S(22));
    P(ID_GO, m, S(212), S(160), S(34)); P(ID_BAR, m + S(172), S(219), W - 2 * m - S(172), S(20)); P(ID_LOG, m, S(258), W - 2 * m, H - S(258) - S(46)); P(ID_OPEN, W - m - S(220), H - S(36), S(220), h); }
static LRESULT CALLBACK Proc(HWND w, UINT m, WPARAM a, LPARAM b) {
    switch (m) {
    case WM_SIZE: Layout(); return 0;
    case WM_GETMINMAXINFO: ((MINMAXINFO *)b)->ptMinTrackSize = { S(600), S(480) }; return 0;
    case WM_CTLCOLORSTATIC: { const int c = (HWND)b == GetDlgItem(w, ID_LOG) ? COLOR_WINDOW : COLOR_3DFACE; SetTextColor((HDC)a, GetSysColor(COLOR_WINDOWTEXT)); SetBkColor((HDC)a, GetSysColor(c)); return (LRESULT)GetSysColorBrush(c); }     // opaque: the log is redrawn over itself
    case WM_DROPFILES: if (!g_busy) { HDROP d = (HDROP)a; g_src.clear(); const UINT n = DragQueryFileW(d, ~0u, nullptr, 0); for (UINT i = 0; i < n; i++) { Wst p(DragQueryFileW(d, i, nullptr, 0) + 1, L'\0'); DragQueryFileW(d, i, &p[0], (UINT)p.size()); p.pop_back(); g_src.push_back(p); } DragFinish(d); ShowSrc(); } return 0;
    case WM_SAY: { HWND e = GetDlgItem(w, ID_LOG); const int n = GetWindowTextLengthW(e); SendMessageW(e, EM_SETSEL, n, n); SendMessageW(e, EM_REPLACESEL, FALSE, b); return 0; }
    case WM_PROG: SendDlgItemMessageW(w, ID_BAR, PBM_SETRANGE32, 0, b); SendDlgItemMessageW(w, ID_BAR, PBM_SETPOS, a, 0); return 0;
    case WM_END: g_busy = false; SetDlgItemTextW(w, ID_GO, T(L"Convert", L"Convertir")); MessageBeep(a ? MB_ICONWARNING : MB_ICONINFORMATION); return 0;
    case WM_COMMAND: switch (LOWORD(a)) {
        case ID_DIR: { Wst p = g_src.size() == 1 && IsDir(g_src[0]) ? g_src[0] : IsDir(g_mot + L"\\Models") ? g_mot + L"\\Models" : g_mot; if (PickDir(p, T(L"Folder of models to convert", L"Dossier de modèles à convertir"))) { g_src = { p }; ShowSrc(); } break; }
        case ID_FILES: { std::vector<wchar_t> f(65536); const Wst init = g_src.size() == 1 ? (IsDir(g_src[0]) ? g_src[0] : Dir(g_src[0])) : g_mot + L"\\Models"; OPENFILENAMEW o = { sizeof o }; o.hwndOwner = w; o.lpstrFilter = L"SMF (*.smf)\0*.smf\0"; o.lpstrFile = f.data(); o.nMaxFile = (DWORD)f.size(); o.lpstrInitialDir = init.c_str(); o.Flags = OFN_ALLOWMULTISELECT | OFN_EXPLORER | OFN_FILEMUSTEXIST | OFN_NOCHANGEDIR | OFN_HIDEREADONLY;
            if (GetOpenFileNameW(&o)) { g_src.clear(); const Wst d = f.data(); const wchar_t *p = f.data() + d.size() + 1; if (!*p) g_src.push_back(d); while (*p) { g_src.push_back(d + L"\\" + p); p += wcslen(p) + 1; } ShowSrc(); } break; }
        case ID_DSTB: { Wst p = Text(ID_DST); if (PickDir(p, T(L"Alekhine's Gun folder (or any other)", L"Dossier d'Alekhine's Gun (ou un autre)"))) SetDlgItemTextW(w, ID_DST, p.c_str()); break; }
        case ID_OPEN: ShellExecuteW(w, L"open", Text(ID_DST).c_str(), nullptr, nullptr, SW_SHOWNORMAL); break;
        case ID_GO: if (g_busy) { g_stop = true; break; } { const Wst s = Text(ID_SRC); g_out = Text(ID_DST); if (g_src.size() < 2 && !s.empty()) g_src = { s };
            if (g_src.empty() || s.empty()) { MessageBoxW(w, T(L"First choose what to convert.", L"Choisis d'abord ce qu'il faut convertir."), L"MoT2AG", MB_ICONINFORMATION); break; } if (g_out.size() < 3) { MessageBoxW(w, T(L"First choose the destination folder.", L"Choisis d'abord le dossier de destination."), L"MoT2AG", MB_ICONINFORMATION); break; }
            g_tex = IsDlgButtonChecked(w, ID_TEX); g_box = IsDlgButtonChecked(w, ID_BOX); g_rep = IsDlgButtonChecked(w, ID_REP); SetDlgItemTextW(w, ID_LOG, L""); SendDlgItemMessageW(w, ID_BAR, PBM_SETPOS, 0, 0); g_busy = true; g_stop = false; SetDlgItemTextW(w, ID_GO, T(L"Stop", L"Arrêter")); CloseHandle(CreateThread(nullptr, 0, Work, nullptr, 0, nullptr)); } break;
        } return 0;
    case WM_DESTROY: PostQuitMessage(0); return 0; }
    return DefWindowProcW(w, m, a, b); }
int WINAPI wWinMain(HINSTANCE hi, HINSTANCE, LPWSTR, int) {
    SetUnhandledExceptionFilter(Crash); static wchar_t me[32768]; GetModuleFileNameW(nullptr, me, 32768); g_home = Dir(me); g_fr = false;      // always English
    g_log = CreateFileW((g_home + L"\\MoT2AG.log").c_str(), GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr); Say(L"MoT2AG 2.1");
    int argc = 0; wchar_t **argv = CommandLineToArgvW(GetCommandLineW(), &argc); if (argc == 4 && Wst(argv[1]) == L"-test") { g_src = { argv[2] }; g_out = argv[3]; g_tex = g_box = true; return (int)Work(nullptr); }
    CoInitializeEx(nullptr, COINIT_APARTMENTTHREADED); INITCOMMONCONTROLSEX ic = { sizeof ic, ICC_PROGRESS_CLASS | ICC_STANDARD_CLASSES }; InitCommonControlsEx(&ic); HDC dc = GetDC(nullptr); g_dpi = GetDeviceCaps(dc, LOGPIXELSX); ReleaseDC(nullptr, dc);
    g_font = CreateFontW(-S(12), 0, 0, 0, FW_NORMAL, 0, 0, 0, DEFAULT_CHARSET, 0, 0, CLEARTYPE_QUALITY, 0, L"Segoe UI"); Wst ag; FindGames(g_mot, ag); if (ag.empty()) ag = g_home + L"\\Converted"; for (int i = 1; i < argc; i++) g_src.push_back(argv[i]);
    WNDCLASSW c = {}; c.lpfnWndProc = Proc; c.hInstance = hi; c.lpszClassName = L"MoT2AG"; c.hCursor = LoadCursorW(nullptr, (LPCWSTR)IDC_ARROW); c.hIcon = LoadIconW(nullptr, (LPCWSTR)IDI_APPLICATION); c.hbrBackground = (HBRUSH)(COLOR_3DFACE + 1); RegisterClassW(&c);
    g_w = CreateWindowExW(WS_EX_ACCEPTFILES, L"MoT2AG", T(L"MoT2AG 2.1 - Moment of Truth models to Alekhine's Gun", L"MoT2AG 2.1 - modèles de Moment of Truth vers Alekhine's Gun"), WS_OVERLAPPEDWINDOW | WS_CLIPCHILDREN, CW_USEDEFAULT, CW_USEDEFAULT, S(760), S(600), nullptr, nullptr, hi, nullptr);
    Ctl(L"STATIC", T(L"1. What to convert (a folder, or .SMF files; you can also drop them here)", L"1. À convertir (un dossier, ou des fichiers .SMF ; tu peux aussi les glisser ici)"), 0, 1); Ctl(L"EDIT", L"", WS_TABSTOP | ES_AUTOHSCROLL, ID_SRC, WS_EX_CLIENTEDGE); Ctl(L"BUTTON", T(L"Folder...", L"Dossier..."), WS_TABSTOP, ID_DIR); Ctl(L"BUTTON", T(L"Files...", L"Fichiers..."), WS_TABSTOP, ID_FILES);
    Ctl(L"STATIC", T(L"2. Where to put the result (the Alekhine's Gun folder)", L"2. Où mettre le résultat (le dossier d'Alekhine's Gun)"), 0, 2); Ctl(L"EDIT", ag.c_str(), WS_TABSTOP | ES_AUTOHSCROLL, ID_DST, WS_EX_CLIENTEDGE); Ctl(L"BUTTON", T(L"Browse...", L"Parcourir..."), WS_TABSTOP, ID_DSTB);
    Ctl(L"BUTTON", T(L"Also copy the textures the models use", L"Copier aussi les textures utilisées par les modèles"), WS_TABSTOP | BS_AUTOCHECKBOX, ID_TEX); Ctl(L"BUTTON", T(L"Add a simple box collision to models that have none (furniture only: not rooms, buildings or skies)", L"Ajouter une collision simple aux modèles qui n'en ont pas (meubles seulement : pas les pièces, immeubles, ciels)"), WS_TABSTOP | BS_AUTOCHECKBOX, ID_BOX); Ctl(L"BUTTON", T(L"Replace files that are already in the destination", L"Remplacer les fichiers déjà présents dans la destination"), WS_TABSTOP | BS_AUTOCHECKBOX, ID_REP); CheckDlgButton(g_w, ID_TEX, BST_CHECKED);
    Ctl(L"BUTTON", T(L"Convert", L"Convertir"), WS_TABSTOP | BS_DEFPUSHBUTTON, ID_GO); Ctl(PROGRESS_CLASSW, L"", 0, ID_BAR); HWND lg = Ctl(L"EDIT", L"", WS_VSCROLL | ES_MULTILINE | ES_READONLY | ES_AUTOVSCROLL, ID_LOG, WS_EX_CLIENTEDGE); SendMessageW(lg, EM_SETLIMITTEXT, 0x7ffffffe, 0); Ctl(L"BUTTON", T(L"Open the destination folder", L"Ouvrir le dossier de destination"), WS_TABSTOP, ID_OPEN);
    ShowSrc(); Layout(); ShowWindow(g_w, SW_SHOWNORMAL); UpdateWindow(g_w); MSG m; while (GetMessageW(&m, nullptr, 0, 0) > 0) if (!IsDialogMessageW(g_w, &m)) { TranslateMessage(&m); DispatchMessageW(&m); }
    g_stop = true; return 0; }
