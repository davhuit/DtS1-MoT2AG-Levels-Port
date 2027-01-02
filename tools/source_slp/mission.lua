-- <MISSION> (source_slp/mission.lua) : mission de Moment of Truth. Declencheurs et ancres : source_slp/mission.py ; textes : missiontext.shadvs
-- Chaque photo : position de l'oeil puis direction, devant une des 4 planches a dessin (mission_photos.json)
Level.PhotoVues = {
--PHOTOS--
};
-- ALARME (comme dans MoT) : sirene 3 minutes, gardes et officiers en alerte maximale, scientifiques autour du temoin affoles ;
-- au bout de 3 minutes les sorties sont bloquees et la mission est perdue. false = la sirene et les gardes seulement.
-- Le minuteur du moteur (Level.StartMessageTimer) est mort dans AG (jamais lu) : compte a rebours fait ici.
Level.AlarmeFatale = true;
Level.AlarmeTemps = {};
Level.AlarmeTemps['180'] = "03:00";
Level.AlarmeTemps['150'] = "02:30";
Level.AlarmeTemps['120'] = "02:00";
Level.AlarmeTemps['90']  = "01:30";
Level.AlarmeTemps['60']  = "01:00";
Level.AlarmeTemps['45']  = "00:45";
Level.AlarmeTemps['30']  = "00:30";
Level.AlarmeTemps['20']  = "00:20";
for i = 1, 9 do
	Level.AlarmeTemps[tostring( i )] = "00:0" .. tostring( i );
end;
Level.AlarmeTemps['10']  = "00:10";

-- Bouton enfonce, ou trop de morts
function Level.OnAlert( alertGroupId )
	if ( AI.IsLocalAlert( 20 ) != false ) then
		return;
	end;
	local temoin = Level.Temoin;
	Level.Temoin = nil;
	Level.DireTest( "[alarm] button pressed" );
	AI.SetLocalAlert( 20, true, 180 );
	Level.EnableAlarmSound( true );
	AI.PlayerEnterZone( AI.FindPlayer(), "alarm", 'ALRM' ); -- plus de monde reconnait le joueur (zones.shadvs)
	Level.DireMission( 'ALRM' );
	Level.AlerterGardes();
	Level.AffolerCivils( temoin );
	if ( Level.AlarmeFatale == true and Level.AlarmeLancee == false ) then
		Level.AlarmeLancee = true;
		Level.AlarmeReste  = 180;
		AI.Invoke( "Level.TicAlarme( '180' )", 4.0 ); -- apres le premier message
	end;
end

-- tous les gardes et officiers encore debout : attention 2 = ALARME
function Level.AlerterGardes()
	local actors = AI.GetActors();
	local n = 0;
	for i in actors do
		local npc   = actors[i];
		local actor = AI.GetBaseActor( npc );
		if ( actor != nil and Actor.IsNeutralized( actor ) != true ) then
			local t = Actor.GetActorType( actor );
			if ( ( t == Actor.ACTOR_TYPE_SOLDIER or t == Actor.ACTOR_TYPE_OFFICER ) and AI.GetAttention( npc ) != 2 ) then
				AI.DirtyChangeAttention( npc, 2 );
				n = n + 1;
			end;
		end;
	end;
	Level.DireTest( "[alarm] guards on alert: " .. tostring( n ) );
end

-- MoT : les scientifiques du meme secteur que le bouton. Ici : a moins de 10 metres environ de celui qui a sonne.
function Level.AffolerCivils( temoin )
	if ( temoin == nil ) then
		return;
	end;
	local p = AI.GetPosition( temoin );
	local actors = AI.GetActors();
	for i in actors do
		local npc   = actors[i];
		local actor = AI.GetBaseActor( npc );
		if ( actor != nil and Actor.IsNeutralized( actor ) != true and Actor.GetActorType( actor ) == Actor.ACTOR_TYPE_CIVILIAN ) then
			local q = AI.GetPosition( npc );
			local x = q.x - p.x;
			local y = q.y - p.y;
			local z = q.z - p.z;
			if ( x * x + z * z < 10000.0 and y * y < 225.0 ) then
				AI.DirtyChangeAttention( npc, 2 );
			end;
		end;
	end;
end

-- une fois par seconde. Le texte evite de compter deux fois si un appel a survecu a un chargement.
function Level.TicAlarme( reste )
	if ( Level.AlarmeLancee != true or tostring( Level.AlarmeReste ) != reste ) then
		return;
	end;
	if ( Level.IsMissionTaskCompleted( 'LEAV' ) == true ) then
		return;
	end;
	if ( Level.AlarmeReste <= 0 ) then
		Level.EnableAlarmSound( false );
		Level.FailedMission( Level.GetMissionText( 'ALFA' ) );
		return;
	end;
	local texte = Level.AlarmeTemps[reste];
	if ( texte != nil ) then
		local duree = 6.0;
		if ( Level.AlarmeReste <= 10 ) then
			duree = 1.0; -- les 10 dernieres secondes une par une
		end;
		Level.SetPlayerMessage( Level.GetPlayer(), texte .. " " .. Level.GetMissionText( 'ALTM' ), duree );
		Level.DireTest( "[alarm] time left " .. texte );
	end;
	if ( reste == '120' or reste == '60' ) then
		Level.AlerterGardes(); -- ceux qui se sont calmes
	end;
	Level.AlarmeReste = Level.AlarmeReste - 1;
	AI.Invoke( "Level.TicAlarme( '" .. tostring( Level.AlarmeReste ) .. "' )", 1.0 );
end

function Level.OnFinishAlert( alertGroupId )
	if ( alertGroupId == 20 ) then
		AI.SetLocalAlert( 20, false );
		Level.EnableAlarmSound( false );
		AI.PlayerLeaveZone( AI.FindPlayer(), "alarm", 'ALRM' );
		if ( Level.AlarmeLancee == false ) then
			Level.DireMission( 'ALFI' );
		end;
	end;
end

function Level.EtatMission()
	Level.FotoMade     = { false, false, false, false };
	Level.PhotoEnCours = 0;
	Level.StationSmoke = false;
	Level.CrashAlert   = false;
	Level.LocalAlarm   = false;
	Level.CrashSound   = false;
	Level.CrashSound2  = false;
	Level.EnterRoom    = false;
	Level.TropDeMorts  = false;
	Level.AlarmeLancee = false;
	Level.AlarmeReste  = 0;
end

function Level.DebutMission()
	Level.EtatMission();
	Level.DebutReactions();

	Level.AddActionHandler( Level.AH_ACTOR_KILLED, 'CRIS', "OnKilledCris" );
	Level.AddActionHandler( Level.AH_ACTOR_KILLED, 'MGAS', "OnKilledProfessor" );
	Level.AddActionHandler( Level.AH_ACTOR_NUMKILLED, 'Soldier', 5 );
	Level.AddActionHandler( Level.AH_ACTOR_NUMKILLED, 'Civilian', 3 );
	Level.AddActionHandler( Level.AH_ACTOR_NUMKILLED, 'Officer', 0 );

	-- cles des deux coffres : le professeur et le colonel
	local professeur = Level.FindActor( 'MGAS' );
	local colonel    = Level.FindActor( 'CRIS' );
	if ( professeur != nil ) then
		Level.PutDoorKey( professeur, 'KLAB', 'KLAB' );
	else
		print( "Project Y : MGAS not found" );
	end;
	if ( colonel != nil ) then
		Level.PutDoorKey( colonel, 'KKAB', 'KKAB' );
	else
		print( "Project Y : CRIS not found" );
	end;

	Level.OnAddMissionTask( 'FOTO' );
	Level.OnAddMissionTask( 'SEF1' );
	Level.OnAddMissionTask( 'SEF2' );
end

-- appele au debut et apres un chargement
function Level.CoffresMission()
	local c = { 'SEF1', 'SEF2' };
	local k = { 'KLAB', 'KKAB' };
	for i = 1, 2 do
		local d = Level.FindDoor( c[i] );
		if ( d != nil ) then
			Level.SetDoorUnlockKey( d, k[i] );
			Level.SetDoorLockPick( d, 0 );
			Level.SetDoorNotifyScript( d, true, true );
		else
			print( "Project Y : safe not found " .. c[i] );
		end;
	end;
	if ( Level.CrashSound == true ) then
		Level.SonPanne( 'broke01', true );
	end;
	if ( Level.CrashSound2 == true ) then
		Level.SonPanne( 'broke02', true );
		Level.EnableEffect( 'SMKS', true );
	else
		Level.EnableEffect( 'SMKS', false );
	end;
end

function Level.SauverMission()
	for i = 1, 4 do
		Stream.WriteBool( Level.FotoMade[i] );
	end;
	Stream.WriteBool( Level.StationSmoke );
	Stream.WriteBool( Level.CrashAlert );
	Stream.WriteBool( Level.LocalAlarm );
	Stream.WriteBool( Level.CrashSound );
	Stream.WriteBool( Level.CrashSound2 );
	Stream.WriteBool( Level.TropDeMorts );
	Stream.WriteBool( Level.AlarmeLancee );
	Stream.WriteInt( Level.AlarmeReste );
end

function Level.ChargerMission( version )
	Level.EtatMission();
	for i = 1, 4 do
		Level.FotoMade[i] = Stream.ReadBool();
	end;
	Level.StationSmoke = Stream.ReadBool();
	Level.CrashAlert   = Stream.ReadBool();
	Level.LocalAlarm   = Stream.ReadBool();
	Level.CrashSound   = Stream.ReadBool();
	Level.CrashSound2  = Stream.ReadBool();
	Level.TropDeMorts  = Stream.ReadBool();
	if ( version > 1 ) then
		Level.AlarmeLancee = Stream.ReadBool();
		Level.AlarmeReste  = Stream.ReadInt();
		if ( Level.AlarmeLancee == true ) then
			AI.Invoke( "Level.ReprendreAlarme()", 1.0 );
		end;
	end;
end

-------------------------------- reactions des gardes --------------------------------
-- zones.shadvs et les 8 zones "stop_XXXX" viennent de source_slp/reactions.py : forme du garde x tenue du joueur x zone.
function Level.DebutReactions()
	local joueur = AI.FindPlayer();
	AI.SetPlayerForm( joueur, "Scientist" ); -- tenue de depart
	AI.PlayerEnterZone( joueur, "global:know", 'GLKP' );
	AI.PlayerEnterZone( joueur, "global", 'GLBL' );
end

-- les 5 phrases de MoT, selon le garde qui barre le passage
Level.PhraseStop = {};
Level.PhraseStop['stop_AS06'] = 'STP1';
Level.PhraseStop['stop_AS13'] = 'STP1';
Level.PhraseStop['stop_AS02'] = 'STP2';
Level.PhraseStop['stop_AS08'] = 'STP2';
Level.PhraseStop['stop_AS14'] = 'STP2';
Level.PhraseStop['stop_MS08'] = 'STP3';
Level.PhraseStop['stop_MS09'] = 'STP4';
Level.PhraseStop['stop_MS18'] = 'STP5';

function Level.OnStopMove( npcId, npc, player, zoneName )
	print( "Project Y : " .. tostring( npcId ) .. " stops the player, zone " .. tostring( zoneName ) );
	local cle = Level.PhraseStop[zoneName];
	if ( cle != nil ) then
		Level.DireMission( cle );
	end;
	AI.HandleVoice( npc, 2 );
end

-- L'officier AmericanOfficer04 passe voir ses trois gardes ; il leur dit un mot s'ils sont encore debout
function Level.VoirGarde( garde )
	local npc = AI.FindNPC( garde );
	if ( npc == nil ) then
		return;
	end;
	local actor = AI.GetBaseActor( npc );
	if ( actor == nil or Actor.IsNeutralized( actor ) == true ) then
		return;
	end;
	local p = AI.GetPosition( npc );
	local actors = AI.GetActors();
	for i in actors do
		local a = AI.GetBaseActor( actors[i] );
		if ( a != nil and Actor.IsNeutralized( a ) != true and Actor.GetActorType( a ) == Actor.ACTOR_TYPE_OFFICER ) then
			local q = AI.GetPosition( actors[i] );
			local x = q.x - p.x;
			local y = q.y - p.y;
			local z = q.z - p.z;
			if ( x * x + z * z < 900.0 and y * y < 100.0 ) then
				AI.HandleVoice( actors[i], 'py_male_usa_v_talk_kivok' );
				return;
			end;
		end;
	end;
end

function Level.OnSetup_VoirMS18() Level.VoirGarde( 'MS18' ); end
function Level.OnSetup_VoirMS09() Level.VoirGarde( 'MS09' ); end
function Level.OnSetup_VoirMS08() Level.VoirGarde( 'MS08' ); end

function Level.ReprendreAlarme()
	if ( AI.IsLocalAlert( 20 ) == false ) then
		AI.SetLocalAlert( 20, true, Level.AlarmeReste + 1 );
	end;
	Level.EnableAlarmSound( true );
	AI.PlayerEnterZone( AI.FindPlayer(), "alarm", 'ALRM' );
	Level.AlerterGardes();
	AI.Invoke( "Level.TicAlarme( '" .. tostring( Level.AlarmeReste ) .. "' )", 1.0 );
end

function Level.DireMission( cle )
	Level.SetPlayerMessage( Level.GetPlayer(), Level.GetMissionText( cle ), 5.0 );
end

-------------------------------- objectifs --------------------------------
function Level.OnAddMissionTask( taskId )
	if ( Level.HasMissionTask( taskId ) == true ) then
		return;
	end;
	if ( taskId == 'FOTO' ) then
		Level.AddMissionTask( 'TSK1', taskId, true, false );
	elseif ( taskId == 'SEF1' ) then
		Level.AddMissionTask( 'TSK2', taskId, true, false );
		Actor.MarkAsTarget( Level.FindActor( 'MGAS' ), true );
	elseif ( taskId == 'SEF2' ) then
		Level.AddMissionTask( 'TSK3', taskId, true, false );
		Actor.MarkAsTarget( Level.FindActor( 'CRIS' ), true );
	elseif ( taskId == 'LEAV' ) then
		Level.AddMissionTask( 'TSK4', taskId, true, true );
	end;
end

function Level.OnCompleteMissionTask( taskId )
	if ( Level.IsMissionTaskCompleted( taskId ) == true ) then
		return;
	end;
	print( "Project Y : objective done " .. taskId );
	Level.CompleteMissionTask( taskId, taskId == 'LEAV' );
	if ( taskId != 'LEAV' and
	     Level.IsMissionTaskCompleted( 'FOTO' ) == true and
	     Level.IsMissionTaskCompleted( 'SEF1' ) == true and
	     Level.IsMissionTaskCompleted( 'SEF2' ) == true ) then
		Level.OnAddMissionTask( 'LEAV' );
	end;
end

function Level.OnKilledCris()
	Level.FailedMission( Level.GetMissionText( 'FCOL' ) );
end

function Level.OnKilledProfessor()
	Level.FailedMission( Level.GetMissionText( 'FPRO' ) );
end

-- trop de morts : un avertissement, puis l'alarme (limites de MoT : 8 soldats, 6 scientifiques, 2 officiers)
function Level.CompterMorts( limite, morts, cle )
	if ( Level.AlarmeLancee == true ) then
		return;
	end;
	local reste = limite - morts;
	if ( reste <= 0 ) then
		if ( Level.TropDeMorts == false ) then
			Level.TropDeMorts = true;
			Level.OnAlert( 20 );
		end;
		return;
	end;
	Level.SetPlayerMessage( Level.GetPlayer(), Level.GetMissionText( cle ) .. " " .. tostring( reste ) .. " " .. Level.GetMissionText( 'KILN' ), 8.0 );
end

function Level.OnActorNumKilled( numCivilian, numSoldiers, numOfficers, numMajors, numOverall, actorTypeId )
	if ( actorTypeId == Actor.ACTOR_TYPE_SOLDIER ) then
		Level.CompterMorts( 8, numSoldiers, 'KILS' );
	elseif ( actorTypeId == Actor.ACTOR_TYPE_CIVILIAN ) then
		Level.CompterMorts( 6, numCivilian, 'KILC' );
	elseif ( actorTypeId == Actor.ACTOR_TYPE_OFFICER ) then
		Level.CompterMorts( 2, numOfficers, 'KILO' );
	end;
end

function Level.OnTestActionTrigger( actionId, actor )
	if ( actionId == 'FOT1' ) then
		return Level.FotoMade[1] == false;
	elseif ( actionId == 'FOT2' ) then
		return Level.FotoMade[2] == false;
	elseif ( actionId == 'FOT3' ) then
		return Level.FotoMade[3] == false;
	elseif ( actionId == 'FOT4' ) then
		return Level.FotoMade[4] == false;
	elseif ( actionId == 'SEF1' or actionId == 'SEF2' ) then
		local d = Level.FindDoor( actionId );
		return d != nil and Level.IsDoorOpened( d ) == true and Level.IsMissionTaskCompleted( actionId ) == false;
	elseif ( actionId == 'SMKS' ) then
		return Level.StationSmoke == false;
	elseif ( actionId == 'CRAL' ) then
		return Level.CrashAlert == false;
	elseif ( actionId == 'CLLA' ) then
		return Level.LocalAlarm == false;
	end;
	return true;
end

-------------------------------- photos --------------------------------
function Level.PrendrePhoto( n )
	if ( Level.FotoMade[n] == true ) then
		return;
	end;
	local v = Level.PhotoVues[n];
	if ( Level.StartFotoCameraGame( v[1], v[2], v[3], v[4], v[5], v[6], 1 ) == true ) then
		Level.PhotoEnCours = n;
		print( "Project Y : camera open " .. n );
		-- viseur d'Alekhine ; notre copie du jeu demarre avec la nettete deja bonne (Surveiller_AG.ps1, 0x7602bd) : pas de cercle rouge, A suffit
		Level.SetSubtitle( Level.GetMissionText( 'PHLP' ), 6.0 );
		Level.StartPlayerCustomAnim( "Custom_Binocular", true, 'FOTO', false );
		AI.Invoke( "Level.StopPlayerCustomAnim(false)", 0.2 );
	end;
end

function Level.OnAction_FOT1() Level.PrendrePhoto( 1 ); end
function Level.OnAction_FOT2() Level.PrendrePhoto( 2 ); end
function Level.OnAction_FOT3() Level.PrendrePhoto( 3 ); end
function Level.OnAction_FOT4() Level.PrendrePhoto( 4 ); end

function Level.OnFotoCameraGame( finished )
	local n = Level.PhotoEnCours;
	if ( n == 0 ) then
		return;
	end;
	if ( finished == false ) then
		Level.PhotoEnCours = 0;
		Level.FotoMade[n] = true;
		print( "Project Y : photo taken " .. n );
		Level.StartFotoCameraGame( false );
		Level.EnableMapMark( 'FOT' .. tostring( n ), false );
		AI.StartDecamouflage( 50.0, 150.0, 3.0, true );
		AI.Invoke( "AI.StopDecamouflage()", 1.0 );
		if ( Level.FotoMade[1] == true and Level.FotoMade[2] == true and Level.FotoMade[3] == true and Level.FotoMade[4] == true ) then
			AI.Invoke( "Level.OnCompleteMissionTask('FOTO')", 0.5 );
		else
			AI.Invoke( "Level.DireMission('FMAD')", 0.5 );
		end;
	else
		-- camera closed, no photo : on repropose l'action
		Level.PhotoEnCours = 0;
		print( "Project Y : camera closed, no photo" );
		local joueur = Entity.GetNode( Level.GetPlayer() );
		if ( n == 1 ) then
			FotoTrigger_1.OnEnterArea( FotoTrigger_1, joueur );
		elseif ( n == 2 ) then
			FotoTrigger_02.OnEnterArea( FotoTrigger_02, joueur );
		elseif ( n == 3 ) then
			FotoTrigger_03.OnEnterArea( FotoTrigger_03, joueur );
		else
			FotoTrigger_04.OnEnterArea( FotoTrigger_04, joueur );
		end;
	end;
end

-------------------------------- coffres --------------------------------
function Level.OnAction_SEF1()
	Level.OnCompleteMissionTask( 'SEF1' );
	Level.EnableMapMark( 'MAK2', false );
end

function Level.OnAction_SEF2()
	Level.OnCompleteMissionTask( 'SEF2' );
	Level.EnableMapMark( 'MAK1', false );
end

function Level.OnOpenDoor( doorId )
	if ( doorId == 'SEF1' ) then
		AI.StartDecamouflage( 50.0, 70.0, 2.0, true );
		GetDocsTrigger01.OnEnterArea( GetDocsTrigger01, Entity.GetNode( Level.GetPlayer() ) );
	elseif ( doorId == 'SEF2' ) then
		AI.StartDecamouflage( 50.0, 70.0, 2.0, true );
		GetDocsTrigger02.OnEnterArea( GetDocsTrigger02, Entity.GetNode( Level.GetPlayer() ) );
	end;
end

function Level.OnCloseDoor( doorId )
end

function Level.OnEnter_CheckKey1()
	if ( Actor.HasItem( Level.GetPlayer(), 'KLAB' ) != true and Level.IsMissionTaskCompleted( 'SEF1' ) == false ) then
		Level.DireMission( 'NKEY' );
	end;
end

function Level.OnEnter_CheckKey2()
	if ( Actor.HasItem( Level.GetPlayer(), 'KKAB' ) != true and Level.IsMissionTaskCompleted( 'SEF2' ) == false ) then
		Level.DireMission( 'NKEY' );
	end;
end

function Level.OnInventoryChanged()
	local player = Level.GetPlayer();
	if ( player == nil ) then
		return;
	end;
	if ( Actor.HasItem( player, 'KLAB' ) == true ) then
		Level.EnableMapMark( 'MAK2', false );
		Level.EnableMapMark( 'MAK4', false );
		Level.EnableMapMark( 'MAK6', false );
	end;
	if ( Actor.HasItem( player, 'KKAB' ) == true ) then
		Level.EnableMapMark( 'MAK1', false );
	end;
end

-------------------------------- diversions --------------------------------
function Level.SonPanne( nom, marche )
	local s = Level.FindSound( nom );
	print( "Project Y : sound " .. nom .. " " .. tostring( s ) .. " " .. tostring( marche ) );
	if ( s == -1 or s == nil ) then
		return;
	end;
	if ( marche == true ) then
		Level.PlaySound( s );
	else
		Level.StopSound( s );
	end;
end

-- fausse panne du laboratoire : fumee, bruit ; l'assistante va parler au scientifique AS11, qui vient reparer
function Level.OnAction_SMKS()
	Level.StationSmoke = true;
	Level.CrashSound2  = true;
	Level.EnableMapMark( 'MAK5', false );
	print( "Project Y : fake failure" );
	Level.EnableEffect( 'SMKS', true );
	Level.SonPanne( 'broke02', true );
	AI.StartDecamouflage( 50.0, 80.0, 0.5, true );
	local npc = AI.FindNPC( 'MP07' );
	if ( npc != nil ) then
		print( "Project Y : failure, MP07 available " .. tostring( AI.IsDefault( npc ) ) );
		Level.RunAnchorJob3_Run( npc, 'AN66', 'AN69', 'AN67', true );
	end;
end

function Level.OnSetup_TalkScientist()
	local npc = AI.FindNPC( 'AS11' );
	if ( npc != nil and AI.IsDefault( npc ) == true ) then
		Level.RunAnchorJob2_Run( npc, 'AN71', 'AN70', false, false );
	end;
end

function Level.OnExecute_ResetStation()
	Level.CrashSound2 = false;
	Level.SonPanne( 'broke02', false );
	Level.EnableEffect( 'SMKS', false );
	print( "Project Y : failure repaired" );
end

-- signal de panne du sous-sol : le soldat MS06 court prevenir l'officier MO01, qui envoie un scientifique
function Level.OnAction_CRAL()
	Level.CrashAlert = true;
	Level.CrashSound = true;
	Level.EnableMapMark( 'MAK6', false );
	Level.SonPanne( 'broke01', true );
	AI.StartDecamouflage( 150.0, 250.0, 5.0, true );
	local npc = AI.FindNPC( 'MS06' );
	if ( npc != nil and AI.IsDefault( npc ) == true ) then
		Level.RunAnchorJob2_Run( npc, 'AN72', 'AN73', false, true );
	end;
end

function Level.OnSetup_TalkOfficer()
	local liste = { 'DS24', 'DS25', 'DS23' };
	for i = 1, 3 do
		local npc = AI.FindNPC( liste[i] );
		if ( npc != nil and AI.IsDefault( npc ) == true ) then
			Level.RunAnchorJob2_Run( npc, 'AN75', 'AN76', false, true );
			break;
		end;
	end;
	local officier = AI.FindNPC( 'MO01' );
	if ( officier != nil and AI.IsDefault( officier ) == true ) then
		Level.RunAnchorJob( officier, 'AN77', false );
	end;
end

function Level.OnExecute_ResetCrash()
	Level.CrashSound = false;
	Level.SonPanne( 'broke01', false );
end

-- poste de controle : on appelle l'officier MO03 ailleurs
function Level.OnAction_CLLA()
	Level.LocalAlarm = true;
	Level.EnableMapMark( 'MAK4', false );
	Level.StartPlayerCustomAnim( "Custom_TurnRadioNew", true, 'CLLA', true );
	AI.StartDecamouflage( 50.0, 80.0, 5.0, true );
	AI.Invoke( "Level.StopPlayerCustomAnim(false)", 4.0 );
	AI.Invoke( "Level.AppelOfficier()", 5.0 );
end

function Level.AppelOfficier()
	local npc = AI.FindNPC( 'MO03' );
	if ( npc != nil and AI.IsDefault( npc ) == true ) then
		Level.RunAnchorJob( npc, 'AN78', true );
	end;
end

-- quelqu'un approche du bureau du colonel : le garde AS02 vient voir, une fois par minute au plus
function Level.OnEnter_Room()
	if ( Level.EnterRoom == true ) then
		return;
	end;
	Level.EnterRoom = true;
	AI.Invoke( "Level.OnRoomTriggerTime()", 60.0 );
	local npc = AI.FindNPC( 'AS02' );
	if ( npc != nil and AI.IsDefault( npc ) == true ) then
		Level.RunAnchorJob( npc, 'AN79', true );
	end;
end

function Level.OnRoomTriggerTime()
	Level.EnterRoom = false;
end

-------------------------------- marques et sortie --------------------------------
function Level.OnEnter_Mark3()
	Level.EnableMapMark( 'MAK3', false );
end

function Level.OnEnter_MarkTualet()
	Level.EnableMapMark( 'TUAL', false );
end

function Level.OnEnter_Exit()
	if ( Level.HasMissionTask( 'LEAV' ) == true and Level.IsMissionTaskCompleted( 'LEAV' ) == false ) then
		Level.OnCompleteMissionTask( 'LEAV' );
	end;
end

function Level.OnMenuClicked( clickId, param1 )
	if ( clickId == "ScoreMenu.Continue" ) then
		System:LoadLevel( 'gamemenu', 0 );
	end;
end
-- </MISSION>

