# Lance la COPIE d'Alekhine's Gun (jamais l'original) avec 4 Go autorises, note la memoire, et garde les journaux si le jeu se ferme.
param([string]$Jeu, [string]$Sortie)
$exe = Join-Path $Jeu 'AlekhinesGun.exe'
$jour = Get-Date -Format 'yyyy-MM-dd_HH-mm-ss'
$dos = Join-Path $Sortie $jour
New-Item -ItemType Directory -Force -Path $dos | Out-Null
$notes = Join-Path $dos 'resume.txt'
function Note($t) { Add-Content -LiteralPath $notes -Value $t -Encoding UTF8 }
# reglage "4 Go" (LARGE_ADDRESS_AWARE) dans l'en-tete de la copie
try {
  $b = [IO.File]::ReadAllBytes($exe)
  $pe = [BitConverter]::ToInt32($b, 0x3c)
  if ($b[0] -ne 0x4D -or $b[1] -ne 0x5A -or [BitConverter]::ToUInt32($b, $pe) -ne 0x4550) { throw 'en-tete inattendu' }
  $c = $pe + 22
  $b[$c] = [byte]($b[$c] -bor 0x20)
  # echelles : en lachant, le perso reculait de 7 u d'un coup et etait jete vers le bas (-30). Ici : recul 3, chute libre.
  $ech = @(
    @(0x2dac03, 'F2-0F-10-05-D8-16-AD-00', 'F2-0F-10-05-A8-66-AD-00'),
    @(0x2dae74, 'F3-0F-10-0D-08-8C-AE-00', 'F3-0F-10-0D-E4-AD-AC-00'),
    # descente : lachait a 10 u du bas ; descend maintenant les barreaux tant qu'il reste de la place
    @(0x2dab1b, 'F2-0F-58-15-78-C4-AC-00', 'F2-0F-58-15-68-9B-AC-00'),
    @(0x2daab5, 'F2-0F-10-0D-40-6B-B0-00', 'F2-0F-10-0D-A8-F6-AC-00'),
    # montee : sans fondu de 0,1 s vers l'animation d'arrivee (les bras retombaient pendant ce fondu)
    @(0x2da1d0, 'D9-05-60-C8-AC-00-57-6A', 'D9-EE-90-90-90-90-57-6A'))
  $ok = $b.Length -eq 8531968
  foreach ($e in $ech) { if ($ok -and [BitConverter]::ToString($b, $e[0], 8) -ne $e[1]) { $ok = $false } }
  if ($ok) { foreach ($e in $ech) { $k = 0; foreach ($h in $e[2].Split('-')) { $b[$e[0] + $k] = [Convert]::ToByte($h, 16); $k++ } } }
  Note ('Echelles adoucies : ' + $ok)
  [IO.File]::WriteAllBytes($exe, $b)
  $relu = [IO.File]::ReadAllBytes($exe)
  Note ('4 Go autorises : ' + (($relu[$c] -band 0x20) -ne 0))
} catch { Note ('4 Go : ECHEC ' + $_) }
$debut = Get-Date
$p = Start-Process -FilePath $exe -ArgumentList '-console' -WorkingDirectory $Jeu -PassThru
$null = $p.Handle
# suivi : note le chemin exact d'un plantage dans suivi.txt
$suivi = Join-Path $PSScriptRoot 'Suivi_AG.exe'
if (Test-Path -LiteralPath $suivi) {
  try { Start-Process -FilePath $suivi -ArgumentList ('{0} "{1}"' -f $p.Id, (Join-Path $dos 'suivi.txt')) -WindowStyle Hidden } catch { Note ('Suivi : ECHEC ' + $_) }
}
$mem = Join-Path $dos 'memoire.csv'
Set-Content -LiteralPath $mem -Value 'secondes;reserve_Mo;utilise_Mo' -Encoding ASCII
$maxV = 0; $maxP = 0
while (-not $p.HasExited) {
  try {
    $p.Refresh()
    $v = [int]($p.VirtualMemorySize64 / 1MB); $q = [int]($p.PrivateMemorySize64 / 1MB)
    if ($v -gt $maxV) { $maxV = $v }
    if ($q -gt $maxP) { $maxP = $q }
    Add-Content -LiteralPath $mem -Value ('{0};{1};{2}' -f [int]((Get-Date) - $debut).TotalSeconds, $v, $q) -Encoding ASCII
  } catch { }
  Start-Sleep -Seconds 2
}
Note ('Duree (s) : ' + [int]((Get-Date) - $debut).TotalSeconds)
try { Note ('Code de sortie : 0x{0:X8}' -f $p.ExitCode) } catch { Note 'Code de sortie : inconnu' }
Note ('Memoire reservee max (Mo) : ' + $maxV)
Note ('Memoire utilisee max (Mo) : ' + $maxP)
$log = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'My Games\AlekhinesGun\dts3.log'
if (Test-Path -LiteralPath $log) { Copy-Item -LiteralPath $log -Destination $dos }
Start-Sleep -Seconds 4
try {
  $ev = Get-WinEvent -FilterHashtable @{LogName='Application'; ProviderName='Application Error'; StartTime=(Get-Date).AddDays(-7)} -ErrorAction Stop |
    Where-Object { $_.Message -like '*AlekhinesGun*' } | Select-Object -First 15
  $ev | ForEach-Object { $_.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss') + "`r`n" + $_.Message + "`r`n" } |
    Set-Content -LiteralPath (Join-Path $dos 'plantages_windows.txt') -Encoding UTF8
} catch { Note ('Plantages Windows : aucun (' + $_.Exception.Message + ')') }
