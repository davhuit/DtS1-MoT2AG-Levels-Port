@echo off
rem Lance Project Y dans Alekhine's Gun avec les costumes de Moment of Truth.
rem Le jeu d'origine n'est PAS modifie : ce script fabrique un dossier de jeu a part (raccourcis vers le vrai jeu + nos Scripts).
setlocal
set "LEVEL=%~1"
if "%LEVEL%"=="" set "LEVEL=ProjectY"
if "%AG%"=="" set "AG=C:\Program Files (x86)\Steam\steamapps\common\Alekhine's Gun"
set "JEU=%LOCALAPPDATA%\AG_ProjectY"
set "NOS=%~dp0Scripts_ProjectY"
if not exist "%AG%\AlekhinesGun.exe" goto absent
if not exist "%NOS%\Templates\Actors.shadvs" goto scripts
if not exist "%AG%\Levels\%LEVEL%\%LEVEL%.SWD" goto noniveau
if not exist "%JEU%" mkdir "%JEU%"
for %%D in (Levels Models Players Shaders Sounds Textures UI) do if not exist "%JEU%\%%D\" mklink /J "%JEU%\%%D" "%AG%\%%D" >nul
for %%D in (Levels Models Players Shaders Sounds Textures UI) do if not exist "%JEU%\%%D\" goto lien
for %%F in (AlekhinesGun.exe engine.shadvs glayer2.dll steam_api.dll steam_appid.txt vfs20.dll vorbis.dll xaudio2.ini) do copy /y "%AG%\%%F" "%JEU%\%%F" >nul
if not exist "%JEU%\AlekhinesGun.exe" goto echec
xcopy "%NOS%" "%JEU%\Scripts\" /e /y /q /i >nul
if errorlevel 1 goto echec
rem Levels\<niveau>\Intro.ogg = petite video plein ecran avant le chargement (facultative)
if exist "%AG%\Levels\%LEVEL%\Intro.ogg" goto video
>>"%JEU%\Scripts\startup.shad" echo $ System:LoadLevel( '%LEVEL%' , 0 );
goto pret
:video
>>"%JEU%\Scripts\startup.shad" echo $ if ( System:PlayVideo( "Levels\\%LEVEL%\\Intro.ogg" , "System:LoadLevel( '%LEVEL%' , 0 )" ) == false ) then System:LoadLevel( '%LEVEL%' , 0 ); end;
:pret
if "%NOGAME%"=="1" goto fin
cd /d "%JEU%"
rem Notre copie du jeu a droit a 4 Go de memoire ; journaux et plantages dans AG_Tools\Journaux
if exist "%~dp0Surveiller_AG.ps1" (start "" /min powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Surveiller_AG.ps1" -Jeu "%JEU%" -Sortie "%~dp0Journaux") else (start "" "%JEU%\AlekhinesGun.exe" -console)
goto fin

:absent
echo Alekhine's Gun introuvable : %AG%
pause
goto fin
:scripts
echo Dossier introuvable : %NOS%
pause
goto fin
:noniveau
echo Niveau introuvable : %LEVEL% (il faut d'abord l'exporter)
pause
goto fin
:lien
echo Impossible de creer les raccourcis dans %JEU%
pause
goto fin
:echec
echo Impossible de copier les fichiers dans %JEU%
pause
:fin
endlocal
