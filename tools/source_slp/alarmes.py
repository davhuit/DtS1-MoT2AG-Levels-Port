"""Boutons d'alarme : regles ajoutees dans NOS copies (Scripts_ProjectY) et dans le script du niveau. python3 alarmes.py <Scripts_ProjectY> <ProjectY.lua> [ecrire]
Alekhine sait appuyer sur un bouton (TASK_CALL_ALERT, ancre ALPT) mais aucune regle n'y menait. On ajoute :
 - un garde qui vient d'examiner un corps, ou qui a perdu de vue un ennemi reconnu et agressif, va au bouton ;
 - un civil en panique, une fois l'ennemi hors de vue et sans tirs autour, aussi.
Rien ne change dans ce qui rend les gardes mefiants. AI.CanCallAlert (Lua) n'autorise que dans les niveaux qui posent Level.AlarmPoints = true."""
import sys,os,shv2
S,LUA=sys.argv[1]+'/',sys.argv[2]; EC=len(sys.argv)>3
n=lambda k,v:(k,[(4,v)]); CB=('callback',[(0,'AI'),(0,'CanCallAlert')])
f='Logic/default.shadvs'; r=shv2.lire(S+f); E={x['t']:x for x in r['s'] if x['n']=='State'}
mod=[V for x in r['s'] for y in x['s'] for k,V in y['p'] if k=='fear_level'][0]; print('modele fear_level',mod)
ty={k:V[0][0] for x in r['s'] for y in x['s'] for z in [y]+y['s'] for k,V in z['p'] if len(V)==1}; print({k:ty.get(k) for k in('MEMORY_SEE_BODY','ENEMY_INFO_KNOW_FORM','STATE_NAME','ACTOR_HAS_WEAPON','MEMORY_DAMAGE')})
def T(p,s=[]): return {'n':'Transition','t':'TASK_CALL_ALERT','p':p,'s':s}
def Ru(*p): return {'n':'Rule','t':'','p':list(p),'s':[]}
c=lambda k,v:(k,[(ty[k],v)]); cmp_=lambda k,o,v:(k,[(0,o),(1,v)])
assert mod[0][0]==0 and mod[1][0]==1 and 'TASK_CALL_ALERT' not in E
calme=[c('MEMORY_BULLET_EFFECT',0),c('MEMORY_DAMAGE',0),c('ENEMY_INFO_SEE',0),CB]
E['TASK_CLINIC_BODY']['s'].append(T([cmp_('task_state_time','>',4.)]+calme))
E['TASK_IDLE_GUARDER']['s'].insert(0,T(calme,[Ru(c('ENEMY_INFO_KNOW_FORM',1),c('ENEMY_INFO_AGGRESSION',1),c('ENEMY_INFO_DEAD',0)),Ru(c('MEMORY_SEE_BODY',1),c('MEMORY_STRANGE_BODY',0))]))
E['TASK_PANIC']['s'].append(T([cmp_('task_state_time','>',8.),c('ACTOR_HAS_WEAPON',0)]+calme))
ref=lambda a,b:{'n':'Transition','t':'#ref State.%s/Transition.%s'%(a,b),'p':[],'s':[]}
assert any(y['t'].startswith('#ref State.STATE_DEFAULT_JOB/Transition.TASK_SMART_FIGHT') for x in r['s'] for y in x['s'])
etat={'n':'State','t':'TASK_CALL_ALERT','p':[('Priority',[E['TASK_SMART_FIGHT']['p'][0][1][0]])],'s':[ref('STATE_DEFAULT_JOB','TASK_SMART_FIGHT'),ref('STATE_DEFAULT_JOB','TASK_PROTECTIVE_MANOEUVRE'),ref('STATE_DEFAULT_JOB','TASK_SURRENDER'),
 {'n':'Transition','t':'TASK_PANIC','p':[c('ACTOR_HAS_WEAPON',0)],'s':[Ru(c('MEMORY_BULLET_EFFECT',1)),Ru(c('MEMORY_DAMAGE',1))]}]}
r['s'].insert([x['t'] for x in r['s']].index('TASK_CLINIC_BODY'),etat); o1=shv2.octets(r); assert shv2.octets(shv2.bloc(o1,8)[0])==o1
g='Tasks.shadvs'; t=shv2.lire(S+g); x=[x for x in t['s'] if x['t']=='TASK_CALL_ALERT'][0]; assert len(x['p'])==5
q=[y for y in t['s'] if y['t']=='TASK_INFORM_GUARD'][0]['p']; tq={k:V[0][0] for k,V in q}
x['p']+=[('SuccessTimeInterval',[(tq['SuccessTimeInterval'],60.)]),('FailedTimeInterval',[(tq['FailedTimeInterval'],45.)]),('GlobalMaxTasks',[(tq['GlobalMaxTasks'],1)])]; o2=shv2.octets(t); assert shv2.octets(shv2.bloc(o2,8)[0])==o2; print(x['p'])
h='AI/initialize.lua'; L=open(S+h,newline='').read(); nl='\r\n' if '\r\n' in L else '\n'; assert 'CanCallAlert' not in L
m='--------------------------------------------------------'+nl+'-- Name: AI.CanPointPlayer()'; assert L.count(m)==1
L=L.replace(m,nl.join(['--------------------------------------------------------','-- Name: AI.CanCallAlert()   (Project Y : boutons d\'alarme)','-- Desc: un seul a la fois, et pas si l\'alarme sonne deja','--------------------------------------------------------',
 'function AI.CanCallAlert( npc, conditions )','   if ( Level.AlarmPoints != true ) then','      return false;','   end;','   if ( AI.IsLocalAlert( 20 ) != false ) then','      return false;','   end;',
 '   return AI.Select( npc, "count = true, tactical_group = false, alive = true, task = \'TASK_CALL_ALERT\'") == 0;','end','','']) +m)
Y=open(LUA,newline='').read(); ny='\r\n' if '\r\n' in Y else '\n'; assert 'OnAlert' not in Y
a='\tLevel.OnInitialize_Common();'+ny; assert Y.count(a)==1
Y=Y.replace(a,a+ny.join(['\tLevel.AlarmPoints = true;','\tAI.Invoke( "Level.SuivreOfficiers()", 1.0 );','']))
k='\tLevel.OnLoad_Common();'+ny; assert Y.count(k)==1; Y=Y.replace(k,k+'\tLevel.AlarmPoints = true;'+ny)
Y=Y.rstrip()+ny+ny+ny.join(['-- Deux gardes suivent leur officier, comme dans MoT (ProjectY.lua, 15 unites derriere)','function Level.SuivreOfficier( garde, officier )','\tlocal g = AI.FindNPC( garde );','\tlocal o = AI.FindNPC( officier );','\tif ( g == nil or o == nil ) then','\t\treturn;','\tend;',
 '\tlocal prop = {};','\tprop["ParentPolicy"]       = true;','\tprop["WatchCommander"]     = true;','\tprop["TurnCommander"]      = true;','\tprop["DistanceRun"]        = true;','\tprop["ThinkAnimationName"] = "";','\tprop["CriticPathDistance"] = 200.0;','\tprop["FirePolicyNeutral"]  = true;',
 '\tlocal diff = { x = 0.0, y = 0.0, z = -15.0 };','\tAI.FollowActor( g, o, diff, prop );','end','','function Level.SuivreOfficiers()','\tLevel.SuivreOfficier( "MS03", "MO02" );','\tLevel.SuivreOfficier( "MS05", "MO03" );','end','',
 '-- Bouton d\'alarme enfonce : la sirene sonne 3 minutes (comme dans MoT). Les reactions des gardes ne changent PAS pour l\'instant.','function Level.OnAlert( alertGroupId )','\tif ( AI.IsLocalAlert( 20 ) != false ) then','\t\treturn;','\tend;','\tprint( "Project Y : alarme" );','\tAI.SetLocalAlert( 20, true, 180 );','\tLevel.EnableAlarmSound( true );','end','',
 'function Level.OnFinishAlert( alertGroupId )','\tif ( alertGroupId == 20 ) then','\t\tAI.SetLocalAlert( 20, false );','\t\tLevel.EnableAlarmSound( false );','\tend;','end',''])
if EC:
    for p,o in((S+f,o1),(S+g,o2),(S+h,L.encode('latin1')),(LUA,Y.encode('latin1'))): open(p,'wb').write(o); print('ecrit',p[-50:],len(o))
