// Se branche sur Alekhine's Gun deja lance et note l'endroit exact d'un plantage (n'altere rien). Suivi_AG.exe pid fichier
#include <windows.h>
#include <tlhelp32.h>
#include <stdio.h>
#include <map>
#include <string>
#include <vector>
static FILE* F;
static std::map<DWORD,HANDLE> T;
struct Mod{DWORD b,e;std::string n;}; static std::vector<Mod> M;
static void L(const char*f,...){va_list a;va_start(a,f);vfprintf(F,f,a);va_end(a);fflush(F);}
static void mods(DWORD pid){M.clear();HANDLE s=CreateToolhelp32Snapshot(TH32CS_SNAPMODULE,pid);if(s==INVALID_HANDLE_VALUE)return;MODULEENTRY32 m;m.dwSize=sizeof m;if(Module32First(s,&m))do{M.push_back({(DWORD)m.modBaseAddr,(DWORD)m.modBaseAddr+m.modBaseSize,m.szModule});}while(Module32Next(s,&m));CloseHandle(s);}
static std::string where(DWORD a){for(auto&m:M)if(a>=m.b&&a<m.e){char b[300];sprintf(b,"%s+0x%lx",m.n.c_str(),a-m.b);return b;}return "";}
static DWORD rd(HANDLE p,DWORD a,bool*ok=0){DWORD v=0;SIZE_T n=0;BOOL r=ReadProcessMemory(p,(void*)a,&v,4,&n);if(ok)*ok=r&&n==4;return v;}
static void report(HANDLE p,DWORD pid,DWORD tid,EXCEPTION_RECORD&r,const char*k){
 mods(pid);L("\n=== %s code %08lx adresse %08lx (%s)\n",k,r.ExceptionCode,(DWORD)r.ExceptionAddress,where((DWORD)r.ExceptionAddress).c_str());
 if(r.ExceptionCode==EXCEPTION_ACCESS_VIOLATION)L("acces %s a %08lx\n",r.ExceptionInformation[0]?"en ecriture":"en lecture",(DWORD)r.ExceptionInformation[1]);
 CONTEXT c;memset(&c,0,sizeof c);c.ContextFlags=CONTEXT_FULL;if(!T.count(tid)||!GetThreadContext(T[tid],&c)){L("pas de contexte\n");return;}
 L("eax %08lx ebx %08lx ecx %08lx edx %08lx esi %08lx edi %08lx ebp %08lx esp %08lx eip %08lx\n",c.Eax,c.Ebx,c.Ecx,c.Edx,c.Esi,c.Edi,c.Ebp,c.Esp,c.Eip);
 DWORD R[6]={c.Eax,c.Ebx,c.Ecx,c.Edx,c.Esi,c.Edi};const char*N[6]={"eax","ebx","ecx","edx","esi","edi"};
 for(int i=0;i<6;i++){bool ok;DWORD v=rd(p,R[i],&ok);if(ok){L("[%s]",N[i]);for(int j=0;j<16;j++)L(" %08lx",rd(p,R[i]+4*j));L("\n");}}
 L("pile (adresses de code):\n");int n=0;for(DWORD a=c.Esp;a<c.Esp+0x3000&&n<160;a+=4){bool ok;DWORD v=rd(p,a,&ok);if(!ok)break;std::string w=where(v);if(!w.empty()){L("  +%04lx %08lx %s\n",a-c.Esp,v,w.c_str());n++;}}
 if(r.ExceptionCode==EXCEPTION_STACK_OVERFLOW){MEMORY_BASIC_INFORMATION mi;DWORD top=c.Esp;while(VirtualQueryEx(p,(void*)top,&mi,sizeof mi)&&mi.State==MEM_COMMIT)top=(DWORD)mi.BaseAddress+mi.RegionSize;
  L("fond de pile:\n");for(DWORD a=top-0x1800;a<top;a+=4){DWORD v=rd(p,a);std::string w=where(v);if(!w.empty())L("  %08lx %08lx %s\n",a,v,w.c_str());}}
 L("pile brute:");for(int i=0;i<64;i++)L("%s%08lx",i%8?" ":"\n  ",rd(p,c.Esp+4*i));L("\n");
}
int main(int argc,char**argv){
 if(argc<3)return 2; DWORD pid=strtoul(argv[1],0,10); F=fopen(argv[2],"w"); if(!F)return 1; PROCESS_INFORMATION pi={0};
 pi.hProcess=OpenProcess(PROCESS_VM_READ|PROCESS_QUERY_INFORMATION,FALSE,pid);
 if(!pi.hProcess||!DebugActiveProcess(pid)){L("impossible de suivre le jeu, erreur %lu\n",GetLastError());return 3;}
 DebugSetProcessKillOnExit(FALSE); L("Suivi du jeu en marche (pid %lu)\n",pid);
 DEBUG_EVENT e;bool run=true;int fc=0;std::string last;
 while(run&&WaitForDebugEvent(&e,INFINITE)){DWORD k=DBG_CONTINUE;
  switch(e.dwDebugEventCode){
  case CREATE_PROCESS_DEBUG_EVENT:T[e.dwThreadId]=e.u.CreateProcessInfo.hThread;if(e.u.CreateProcessInfo.hFile)CloseHandle(e.u.CreateProcessInfo.hFile);break;
  case CREATE_THREAD_DEBUG_EVENT:T[e.dwThreadId]=e.u.CreateThread.hThread;break;
  case EXIT_THREAD_DEBUG_EVENT:T.erase(e.dwThreadId);break;
  case LOAD_DLL_DEBUG_EVENT:if(e.u.LoadDll.hFile)CloseHandle(e.u.LoadDll.hFile);break;
  case EXIT_PROCESS_DEBUG_EVENT:L("\nJeu ferme, code %08lx\n",e.u.ExitProcess.dwExitCode);run=false;break;
  case OUTPUT_DEBUG_STRING_EVENT:{char b[400];SIZE_T n=0;DWORD l=e.u.DebugString.nDebugStringLength;if(l>399)l=399;if(!e.u.DebugString.fUnicode&&ReadProcessMemory(pi.hProcess,e.u.DebugString.lpDebugStringData,b,l,&n)){b[n]=0;fprintf(F,"dbg: %s\n",b);fflush(F);}break;}
  case EXCEPTION_DEBUG_EVENT:{auto&x=e.u.Exception;DWORD c=x.ExceptionRecord.ExceptionCode;
    if(c==EXCEPTION_BREAKPOINT||c==EXCEPTION_SINGLE_STEP){k=DBG_CONTINUE;break;}
    k=DBG_EXCEPTION_NOT_HANDLED;
    bool grave=c==EXCEPTION_ACCESS_VIOLATION||c==EXCEPTION_STACK_OVERFLOW||c==EXCEPTION_ILLEGAL_INSTRUCTION||c==EXCEPTION_INT_DIVIDE_BY_ZERO||c==0xC0000374||c==0xC0000417||c==0xC0000409;
    if(!x.dwFirstChance){SYSTEMTIME t;GetLocalTime(&t);L("\n%02d:%02d:%02d\n",t.wHour,t.wMinute,t.wSecond);report(pi.hProcess,e.dwProcessId,e.dwThreadId,x.ExceptionRecord,"PLANTAGE");}
    else if(grave&&fc<8){fc++;report(pi.hProcess,e.dwProcessId,e.dwThreadId,x.ExceptionRecord,"erreur (1re chance)");}
    break;}
  }
  ContinueDebugEvent(e.dwProcessId,e.dwThreadId,k);}
 fclose(F);return 0;}
