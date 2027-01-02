"""Ecrit les sous-titres des conversations dans ProjectY.lua, d'apres Voix_a_transcrire/transcription.txt (ligne vide = "subtitle test N", N = numero du .wav).
python3 soustitres.py ProjectY.lua <Scripts_ProjectY> <Voix_a_transcrire> [US|FR]      (a relancer apres chaque modif de transcription.txt)"""
import sys,re,os,wave,shv2
f,N,V=sys.argv[1:4]; LANG=sys.argv[4] if len(sys.argv)>4 else 'US'; DEB='-- <SOUS-TITRES> (genere par source_slp/soustitres.py)'; FIN='-- </SOUS-TITRES>'
num={}; dur={}
for w in os.listdir(V):
    m=re.match(r'(\d\d)_([HF])_(.+)\.wav$',w)
    if m: num[(m.group(2),m.group(3))]=int(m.group(1))
txt={}; cur=None
for l in sum([open(V+'/'+q,encoding='utf-8-sig').read().splitlines() for q in('transcription.txt','transcription_2.txt') if os.path.exists(V+'/'+q)],[]):
    m=re.match(r'(\d\d)_[HF]_\S+\.wav',l)
    if m: cur=int(m.group(1))
    m=re.match(r'\s*%s\s*:\s*(.*\S)'%LANG,l)
    if m and cur: txt[cur]=m.group(1)
L=[]
def c(x,py=False):
    for y in x['s']:
        if y['n']=='effect' and py:
            K=set(); D=0
            for k,W in y['p']:
                if k!='audio': continue
                p=W[0][1]; b=p.split('\\')[-1]; m=re.match(r'(dialog_\d\d)_(\d\d)(p\d)?_(us|br)\.wav$',b) or re.match(r'(\w+?_\d\d)_(\d\d)(p\d)?_(us|br)\.wav$',b)
                K.add(num[('F' if 'FEMALE' in p.upper() else 'H',m.group(1)+(m.group(3) or ''))]); w=wave.open(os.path.dirname(f)+'/../../'+p.replace('\\','/')); D=max(D,w.getnframes()/w.getframerate())
            n=min(K); t=txt.get(n,'subtitle test %d'%n)
            if len(K)>1: print('plusieurs phrases pour',y['t'],sorted(K)); t=txt.get(n,'subtitle test '+'/'.join(map(str,sorted(K))))
            L.append(('py_'+y['t'],t.replace('\\','').replace('"',"'"),round(D+.7,1)))
        c(y,y['n']=='group' and y['t']=='py')
c(shv2.lire(N+'/pysoundsfx.shadvs')); L.sort(key=lambda l:l[0]); assert len(L)>60
bloc=DEB+"""
-- Notre copie du jeu donne chaque replique de conversation et qui la dit (AI.GetDebugPoint detournee, voir source_slp/mouchard.py).
-- On l'affiche si le joueur est assez pres pour l'entendre.
Level.SousTitresDistance = 120.0;
Level.SousTitres = {};
Level.SousTitresDuree = {};
function Level.ST( nom, duree, texte )
	Level.SousTitres[nom] = texte;
	Level.SousTitresDuree[nom] = duree;
end
-- Temps qu'il reste a la phrase affichee : un rire ou une petite reponse (_v_talk_) ne l'efface pas avant la fin.
Level.SousTitreReste = 0.0;
"""+''.join('Level.ST( "%s", %g, "%s" );\n'%(a,d,t) for a,t,d in L)+"""
function Level.AfficherReplique( npc, nom )
	local texte = Level.SousTitres[nom];
	if ( texte == nil ) then
		return;
	end;
	local p = AI.GetPosition( npc );
	local player = Level.GetPlayer();
	if ( p == nil or player == nil ) then
		return;
	end;
	local x, y, z = node.GetPosition( Entity.GetNode( player ) );
	local dx = p.x - x;
	local dy = p.y - y;
	local dz = p.z - z;
	local d = dx * dx + dy * dy + dz * dz;
	if ( d < Level.SousTitresDistance * Level.SousTitresDistance ) then
		if ( string.find( nom, "_v_talk_", 1, true ) == nil ) then
			Level.SetSubtitle( texte, Level.SousTitresDuree[nom] );
			Level.SousTitreReste = Level.SousTitresDuree[nom] - 0.8;
		elseif ( Level.SousTitreReste <= 0.0 ) then
			Level.SetSubtitle( texte, Level.SousTitresDuree[nom] );
		end;
	end;
	local m = 0;
	local r = 0.0;
	while ( r < 600.0 and r * r < d ) do
		r = r + 10.0;
		m = m + 1;
	end;
	local ligne = string.gsub( texte, "\\n", " " ); -- la console ne compte qu'une ligne par message
	print( "Project Y : " .. ligne .. " at " .. m .. " m" );
end

function Level.LireRepliques( vider )
	AI.Invoke( "Level.LireRepliques( false )", 0.1 );
	if ( vider == true ) then
		Level.SousTitreReste = 0.0;
	elseif ( Level.SousTitreReste > 0.0 ) then
		Level.SousTitreReste = Level.SousTitreReste - 0.11;
	end;
	for i = 1, 16 do
		local npc, nom = AI.GetDebugPoint();
		if ( npc == nil or nom == nil ) then
			break;
		end;
		if ( vider != true ) then
			Level.AfficherReplique( npc, nom );
		end;
	end;
end
"""+FIN+'\n'
raw=open(f,'rb').read(); crlf=b'\r\n' in raw; s=raw.decode('latin1').replace('\r\n','\n')
if DEB in s: s=s[:s.index(DEB)]+bloc+s[s.index(FIN)+len(FIN)+1:]
else:
    s=s.rstrip('\n')+'\n\n'+bloc; k='	Level.OnFinishLoad_Common();\n'; assert s.count(k)==1; s=s.replace(k,k+'	Level.LireRepliques( true );\n')
open(f,'wb').write((s.replace('\n','\r\n') if crlf else s).encode('latin1','replace')); print(len(L),'sons ;',sum(1 for l in L if not l[1].startswith('subtitle test')),'deja transcrits')
