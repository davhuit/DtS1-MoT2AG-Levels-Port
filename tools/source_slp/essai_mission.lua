local log={}
local function faux(nom) local t={} return setmetatable(t,{__index=function(_,k) local v=function() return nil end rawset(t,k,v) return v end}) end
Level=faux'Level'; AI=faux'AI'; Actor=faux'Actor'; Entity=faux'Entity'; System=faux'System'; node=faux'node'; Stream={}
local T,F={}, {}
Level.HasMissionTask=function(t) return T[t]~=nil end
Level.AddMissionTask=function(x,t) T[t]=false; print('  tache',x,t) end
Level.IsMissionTaskCompleted=function(t) return T[t]==true end
Level.CompleteMissionTask=function(t,f) T[t]=true; print('  rempli',t,f) end
Level.FindDoor=function(n) return n end; Level.IsDoorOpened=function() return OUVERT end
Level.FindActor=function(n) return n end; Level.GetPlayer=function() return 'J' end; Level.FindSound=function(n) return n end
Level.PlaySound=function(s) print('  son',s) end; Level.StopSound=function(s) print('  stop',s) end
Level.GetMissionText=function(k) return '<'..k..'>' end; Level.SetPlayerMessage=function(j,t) print('  msg',t) end
Level.ApplyBriefingEquippedItems=function() return -1 end
Level.PutDoorKey=function(a,k,d) print('  cle',a,k,d) end; Level.EnableMapMark=function(m,b) print('  marque',m,b) end
Level.StartFotoCameraGame=function(...) return true end; Level.FailedMission=function(t) print('  PERDU',t) end
Level.AddActionHandler=function(...) end; System.LoadLevel=function(s,n,i) print('  menu',n,i) end
Actor.ACTOR_TYPE_SOLDIER=1; Actor.ACTOR_TYPE_CIVILIAN=0; Actor.ACTOR_TYPE_OFFICER=2
AI.FindNPC=function(n) return n end; AI.IsDefault=function() return true end; AI.IsLocalAlert=function() return SIRENE or false end; AI.SetLocalAlert=function(g,b,t) SIRENE=b; print('  sirene',b,t) end
AI.GetActors=function() return {g1=1,o1=2,s1=0,s2=0} end; AI.GetBaseActor=function(n) return n end; AI.GetAttention=function() return 0 end; AI.DirtyChangeAttention=function(n,a) print('  attention',n,a) end; AI.GetPosition=function(n) return {x=1,y=0,z=0} end
Actor.GetActorType=function(a) return a end
for _,n in pairs{'RunAnchorJob','RunAnchorJob2_Run','RunAnchorJob3_Run'} do Level[n]=function(...) print('  '..n,...) end end
AI.Invoke=function(c,t) if not c:find('LireRepliques') and not c:find('SuivreOff') then print('  +'..t,c); local f=assert(load(c)); if t<5.5 then f() end end end
AI.PlayerEnterZone=function(j,z,u) print("  entre",z,u) end; AI.PlayerLeaveZone=function(j,z,u) print("  sort",z,u) end; AI.SetPlayerForm=function(j,f) print("  tenue",f) end
local S={}; local w=function(v) S[#S+1]=v end; local r=function() return table.remove(S,1) end
Stream.WriteBool=function(v) assert(type(v)=='boolean',tostring(v)) w(v) end; Stream.WriteInt=w; Stream.ReadBool=r; Stream.ReadInt=r
for _,n in pairs{'FotoTrigger_1','FotoTrigger_02','FotoTrigger_03','FotoTrigger_04','GetDocsTrigger01','GetDocsTrigger02'} do _G[n]={OnEnterArea=function(s,j) assert(s==_G[n]) print('  repropose',n) end} end
AI.DoFile=function() end
dofile('c.lua')
print'-- debut'; Level.OnInitialize()
print'-- photo 1 annulee puis prise'; Level.OnAction_FOT1(); Level.OnFotoCameraGame(true); Level.OnAction_FOT1(); Level.OnFotoCameraGame(false); assert(Level.OnTestActionTrigger('FOT1')==false)
print'-- sauvegarde'; Level.OnSave(); Level.FotoMade=nil; Level.OnLoad(); assert(Level.FotoMade[1] and not Level.FotoMade[2] and #S==0)
for i=2,4 do Level['OnAction_FOT'..i](); Level.OnFotoCameraGame(false) end
print'-- coffres'; Level.OnEnter_CheckKey1(); OUVERT=false; assert(not Level.OnTestActionTrigger('SEF1')); OUVERT=true; assert(Level.OnTestActionTrigger('SEF1')); Level.OnOpenDoor('SEF1'); Level.OnAction_SEF1(); Level.OnEnter_Exit(); Level.OnAction_SEF2(); Level.OnInventoryChanged()
print'-- pannes'; Level.OnAction_SMKS(); Level.OnSetup_TalkScientist(); Level.OnExecute_ResetStation(); Level.OnAction_CRAL(); Level.OnSetup_TalkOfficer(); Level.OnExecute_ResetCrash(); Level.OnAction_CLLA(); Level.OnEnter_Room(); Level.OnEnter_Room()
print'-- morts'; Level.OnActorNumKilled(0,7,0,0,7,1); Level.OnActorNumKilled(0,8,0,0,8,1); Level.OnKilledCris()
print'-- alarme : 180 s, sauvegarde a 100 s, tic en double'
SIRENE=false; Level.EtatMission(); local file={}; local inv=AI.Invoke; AI.Invoke=function(c) if c:find('Alarme') then file[#file+1]=c end end
local perdu=0; Level.FailedMission=function(t) perdu=perdu+1; print('  PERDU',t) end; Level.Temoin=1
Level.OnAlert(20); Level.OnAlert(20); assert(#file==1)
local function tic() local f=file; file={}; for _,c in ipairs(f) do assert(load(c))() end end
for i=1,80 do tic() end; assert(Level.AlarmeReste==100)
Level.OnSave(); Level.EtatMission(); assert(Level.AlarmeReste==0); Level.OnLoad(); assert(Level.AlarmeReste==100 and Level.AlarmeLancee and #S==0)
file[#file+1]=file[#file]; for i=1,102 do tic() end; assert(perdu==1 and #file==0,perdu..' '..#file)
AI.Invoke=inv; Level.EtatMission()
print'-- sortie'; Level.OnEnter_Exit(); Level.OnMenuClicked('ScoreMenu.Continue')
-- fonctions appelees par les declencheurs
for _,n in pairs{'OnEnter_Mark3','OnEnter_MarkTualet','OnEnter_CheckKey2'} do assert(rawget(Level,n),n); Level[n]() end
