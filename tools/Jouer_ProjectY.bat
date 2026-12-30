@echo off
rem Lance Alekhine's Gun directement dans un niveau, sans intro ni menu.
rem Double-clic : ProjectY. Autre niveau : Jouer_ProjectY.bat Bureau
rem Scripts\startup.shad est change pendant la partie, puis remis d'origine a la fermeture du jeu.
setlocal
set "LEVEL=%~1"
if "%LEVEL%"=="" set "LEVEL=ProjectY"
if "%AG%"=="" set "AG=C:\Program Files (x86)\Steam\steamapps\common\Alekhine's Gun"
set "F=%AG%\Scripts\startup.shad"
set "SAVE=%~dp0startup_original.shad"
if not exist "%F%" goto absent
if not exist "%AG%\Levels\%LEVEL%\%LEVEL%.SWD" goto noniveau

rem Copie de l'original, sauf si une partie precedente s'est mal terminee
findstr /c:"MOT2AG_TEST" "%F%" >nul
if not errorlevel 1 goto prepare
copy /y "%F%" "%SAVE%" >nul
if errorlevel 1 goto echec
:prepare
if not exist "%SAVE%" goto echec
findstr /v /c:"PlayVideo" "%SAVE%" > "%F%"
if errorlevel 1 goto echec
>>"%F%" echo // MOT2AG_TEST
>>"%F%" echo $ System:LoadLevel( '%LEVEL%' , 0 );

echo Niveau : %LEVEL%
echo Laisse cette fenetre ouverte : elle remet le fichier d'origine quand tu quittes le jeu.
if "%NOGAME%"=="1" goto remettre
cd /d "%AG%"
start "" "%AG%\AlekhinesGun.exe" -console
ping -n 16 127.0.0.1 >nul
:attente
ping -n 4 127.0.0.1 >nul
tasklist /fi "imagename eq AlekhinesGun.exe" 2>nul | find /i "AlekhinesGun.exe" >nul
if not errorlevel 1 goto attente
:remettre
copy /y "%SAVE%" "%F%" >nul
if errorlevel 1 goto echec
echo Fichier d'origine remis en place.
goto fin

:noniveau
echo Niveau introuvable : %LEVEL% (il faut d'abord l'exporter avec Ctrl+G)
pause
goto fin
:absent
echo Alekhine's Gun introuvable : %AG%
pause
goto fin
:echec
echo Impossible d'ecrire dans le dossier du jeu. Copie d'origine : %SAVE%
pause
:fin
endlocal
