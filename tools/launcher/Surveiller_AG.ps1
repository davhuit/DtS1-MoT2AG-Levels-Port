# Lance la COPIE d'Alekhine's Gun (jamais l'original) avec 4 Go autorises, note la memoire, et garde les journaux si le jeu se ferme.
param([string]$Jeu, [string]$Sortie)
# Frequence demandee en plein ecran (images par seconde). 0 = la plus haute de l'ecran, comme le jeu d'origine.
$Frequence = 60
# Petites echelles : 1 = montee raccourcie (pas de retour en arriere avant le haut), 0 = comme avant.
$EchelleCourte = 1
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
    # descente : glissade de 60 a 18 u/s (sur une petite echelle, la fin passait en 0,06 s)
    @(0x2da625, 'F2-0F-59-0D-70-BA-AC-00', 'F2-0F-59-0D-D0-E1-AC-00'),
    # montee : sans fondu de 0,1 s vers l'animation d'arrivee (les bras retombaient pendant ce fondu)
    @(0x2da1d0, 'D9-05-60-C8-AC-00-57-6A', 'D9-EE-90-90-90-90-57-6A'))
  $ok = $b.Length -eq 8531968
  foreach ($e in $ech) { if ($ok -and [BitConverter]::ToString($b, $e[0], 8) -ne $e[1]) { $ok = $false } }
  if ($ok) { foreach ($e in $ech) { $k = 0; foreach ($h in $e[2].Split('-')) { $b[$e[0] + $k] = [Convert]::ToByte($h, 16); $k++ } } }
  Note ('Echelles adoucies : ' + $ok)
  # plantages aleatoires du jeu d'origine : la memoire de l'IA etait partagee par deux fils sans verrou (voir source_slp\verrou.py)
  function Hexa($t) { $r = New-Object byte[] ($t.Length / 2); for ($i = 0; $i -lt $r.Length; $i++) { $r[$i] = [Convert]::ToByte($t.Substring(2 * $i, 2), 16) }; return ,$r }
  $ver = @(
    @(0x138, '91f56500', '808a6c00'),
    @(0x210, '04796c00', '00806c00'),
    @(0x260, '58280300', '00300300'),
    @(0x6060, '8b410485c07e0783c0ff894104c38b018b5008ffd283c8ffc3cccccccccccccc', '83c8fff00fc1410485c07e0248c3ff41048b01ff500883c8ffc3cccccccccccc'),
    @(0x1758fc, '83470401', 'f0ff4704'),
    @(0x176355, '83400401', 'f0ff4004'),
    @(0x17684a, '668b5610015e04663bd3', 'f0ff460466837e100190'),
    @(0x176ed7, '83400401', 'f0ff4004'),
    @(0x47f960, '538b5c2408', 'e99b902400'),
    @(0x47f9d0, '56578b7c240c', 'e95b90240090'),
    @(0x47fb00, '5356578b7c2410', 'e95b8f24009090'),
    @(0x6c8910, '000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000', '609c81ec800000000f1104240f114c24100f115424200f115c24300f116424400f116c24500f117424600f117c24706800eabd00ff152090ac000f1004240f104c24100f105424200f105c24300f106424400f106c24500f107424600f107c247081c4800000009d61c3cccccccccccc609c81ec800000000f1104240f114c24100f115424200f115c24300f116424400f116c24500f117424600f117c24706800eabd00ff152490ac000f1004240f104c24100f105424200f105c24300f106424400f106c24500f107424600f107c247081c4800000009d61c3cccccccccccc538b5c2408e96b6fdbffcccccccccccce80bffffffff742404e8e2ffffffe86dffffffc20400cccccccccccccccccccc56578b7c240ce9ab6fdbffcccccccccce8dbfeffffff742408ff742408e8deffffffe839ffffffc20800cccccccccccc5356578b7c2410e9ab70dbffcccccccce8abfeffffff742404e8e2ffffffe80dffffffc20400cccccccccccccccccccc6800eabd00ff152890ac00e9016bf9ff'))
  # exe Steam deja corrige par AG_CrashFix : on remet d'abord ces octets comme a l'origine (dans la copie), la suite les repose
  $deja = $b.Length -eq 8531968
  foreach ($e in $ver) { if ($deja -and [BitConverter]::ToString($b, $e[0], $e[2].Length / 2).Replace('-', '').ToLower() -ne $e[2]) { $deja = $false } }
  if ($deja) { foreach ($e in $ver) { $h = Hexa $e[1]; [Array]::Copy($h, 0, $b, $e[0], $h.Length) } }
  $okv = $b.Length -eq 8531968
  foreach ($e in $ver) { if ($okv -and [BitConverter]::ToString($b, $e[0], $e[1].Length / 2).Replace('-', '').ToLower() -ne $e[1]) { $okv = $false } }
  if ($okv) { foreach ($e in $ver) { $h = Hexa $e[2]; [Array]::Copy($h, 0, $b, $e[0], $h.Length) } }
  Note ('Verrou memoire IA : ' + $okv)
  # frequence d'affichage : le jeu prend la plus haute ; on remplace sa demande "0" par la notre (repli automatique si l'ecran ne l'a pas)
  if ($Frequence -gt 0 -and $Frequence -le 1000) {
    $f = '{0:x2}{1:x2}0000' -f ($Frequence -band 255), ($Frequence -shr 8)
    $frq = @(
    @(0x501f0d, '8b46148b4e0c', 'e98e6b1c0090'),
    @(0x6c8aa0, '000000000000000000000000000000000000000000000000', ('837e14007507c74614' + $f + '8b46148b4e0ce95b94e3ff')),
    # limite reelle (Windows peut laisser l'ecran a 120 malgre la demande) : voir source_slp\limite_images.py
    @(0x6c8c30, '000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000', ($f + '0000000000000000000000009c60833d44eabd0000751d6848eabd00ff15b490ac00a148eabd0031d2f735308cac00a344eabd006848eabd00ff15b090ac00a148eabd002b0540eabd003b0544eabd00730a6a00ff155091ac00ebd88b0d40eabd00030d44eabd002b0544eabd003b0544eabd0072068b0d48eabd00890d40eabd00619de93365e3ff')),
    @(0x3f59d6, 'e815981000', 'e865322d00'))
    # deja pose par AG_CrashFix (case 60 FPS) : rien a faire
    $frd = $okv
    foreach ($e in $frq) { if ($frd -and [BitConverter]::ToString($b, $e[0], $e[2].Length / 2).Replace('-', '').ToLower() -ne $e[2]) { $frd = $false } }
    $okf = $okv
    foreach ($e in $frq) { if ($okf -and [BitConverter]::ToString($b, $e[0], $e[1].Length / 2).Replace('-', '').ToLower() -ne $e[1]) { $okf = $false } }
    if ($okf) { foreach ($e in $frq) { $h = Hexa $e[2]; [Array]::Copy($h, 0, $b, $e[0], $h.Length) } }
    Note ('Limite a ' + $Frequence + ' images/s : ' + ($okf -or $frd))
  }
  # petites echelles : l'animation de depart finissait plus haut que le point d'arrivee, le perso etait ramene en bas (voir source_slp\echelle_courte.py)
  if ($EchelleCourte -eq 1) {
    $pet = @(
    @(0x6c8ac0, '0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000', '0000c04000008041cdcccc3e000000000000000065cdcdc10000003f00000000c786d804000003000000c70520eabd0000000000c70524eabd00000000008b4c24788b9104010000d94104d80dd88aac00d84234d825c48aac00d986b8040000dff1ddd8766b50d905c08aac00da3424d986b4040000d8a6c0040000d8c9d886c0040000d99eb4040000d986b8040000d8a6c4040000d8c9d886c4040000d99eb8040000d986bc040000d8a6c8040000d8c9d886c8040000d99ebc040000d8bed4040000d99ed404000058893520eabd00c30000000000000000000000000000393520eabd007505b001c22000e9ee5ec4ff0000000000000000000000000000393520eabd007519c70520eabd0000000000893524eabd00f20f100dd08aac00c3f20f5c0d806bb000c30000000000009cb826000000393524eabd007505b82a0000009dc30000000000000000000000393524eabd007511c70524eabd0000000000d905c88aac00c3d9eec300000000'),
    @(0x2dd560, 'c786d804000003000000', 'e87bb53e009090909090'),
    @(0x2e08f2, 'e8a9e10200', 'e8a9823e00'),
    @(0x2d96d4, 'f20f5c0d806bb000', 'e8e7f43e00909090'),
    @(0x2d9ac4, 'b826000000', 'e827f13e00'),
    @(0x2da1d0, 'd9ee90909090', 'e83bea3e0090'))
    $okp = $ok
    foreach ($e in $pet) { if ($okp -and [BitConverter]::ToString($b, $e[0], $e[1].Length / 2).Replace('-', '').ToLower() -ne $e[1]) { $okp = $false } }
    if ($okp) { foreach ($e in $pet) { $h = Hexa $e[2]; [Array]::Copy($h, 0, $b, $e[0], $h.Length) } }
    Note ('Petites echelles raccourcies : ' + $okp)
  }
  # voix de Moment of Truth : notre liste de sons (Scripts\pysoundsfx.shadvs = celle du jeu + le groupe py) est lue a la place de l'originale (voir source_slp\dialogues.py)
  $voix = Test-Path -LiteralPath (Join-Path $Jeu 'Scripts\pysoundsfx.shadvs')
  $avant = '536f756e64735c62617365736f756e647366782e73686164767300'
  $apres = '536372697074735c7079736f756e647366782e7368616476730000'
  if ($b.Length -ne 8531968 -or [BitConverter]::ToString($b, 0x71d4d8, 27).Replace('-', '').ToLower() -ne $avant) { $voix = $false }
  if ($voix) { $h = Hexa $apres; [Array]::Copy($h, 0, $b, 0x71d4d8, $h.Length) }
  Note ('Voix de Moment of Truth : ' + $voix)
  # mouchard : ecrit dans dts3.log chaque replique de conversation de Moment of Truth et qui la dit (voir source_slp\mouchard.py)
  $mch = @(
    @(0x6c8cd0, '00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000', '6085ff747289cb8b0325ffffff003d70795f00756289f98b118b4204ffd0505368968dac00e826c1daff83c40ca164eabd0089c12b0d60eabd0083f910733883e00f8d77f48934c580eabd006bd03081c200ebbd008914c584eabd00b92f0000008a038802434284c074064975f3c60200ff0564eabd0061515068085cae00e9886babff5689cea160eabd003b0564eabd00750431c05ec383e00f8d04c580eabd00ff70048b1083c204ff0560eabd0089f1e82903ddff5a89f1e8c101ddffb8020000005ec350726f6a6563742059203a206c696e65205b25735d20257300'),
    @(0x17f8d5, '515068085cae00', 'e9f69354009090'),
    @(0x7ac8dc, '603b4200', '548dac00'))
  $okm = $okv
  foreach ($e in $mch) { if ($okm -and [BitConverter]::ToString($b, $e[0], $e[1].Length / 2).Replace('-', '').ToLower() -ne $e[1]) { $okm = $false } }
  if ($okm) { foreach ($e in $mch) { $h = Hexa $e[2]; [Array]::Copy($h, 0, $b, $e[0], $h.Length) } }
  Note ('Mouchard des conversations : ' + $okm)
  # conversations mixtes : AG refuse de faire parler ensemble deux personnages dont le fichier de repliques differe (officier + scientifique, homme + femme) ; pas MoT. Voir source_slp\repliques_mixtes.py
  $mix = $okm -and ([BitConverter]::ToString($b, 0x1149e7, 6).Replace('-', '').ToLower() -eq '0f8534010000')
  if ($mix) { $h = Hexa '909090909090'; [Array]::Copy($h, 0, $b, 0x1149e7, $h.Length) }
  Note ('Conversations mixtes : ' + $mix)
  # carte a la manette : curseur a vitesse fixe (135 par seconde ; le jeu : 0,75 par image). Meme code que la case "map cursor" de AG_CrashFix
  $car = @(
    @(0x3e7ec7, 'f20f5905e0dfac00', 'e9f40e2e00909090'),
    @(0x6c8dc0, '00000000000000000000000000000000000000000000000000000000000000000000000000000000', 'f30f5a4c2428f20f59c1f20f5905e08dac00e9f8f0d1ffcccccccccccccccccc0000000000e06040'),
    # la carte s'ouvre sur l'etage entier, au lieu de coller au joueur
    @(0x36ae35, '0f8593000000', 'e99400000090'))
  $okc = $ok -and $okv
  foreach ($e in $car) { $v = [BitConverter]::ToString($b, $e[0], $e[1].Length / 2).Replace('-', '').ToLower(); if ($okc -and $v -ne $e[1] -and $v -ne $e[2]) { $okc = $false } }
  if ($okc) { foreach ($e in $car) { $h = Hexa $e[2]; [Array]::Copy($h, 0, $b, $e[0], $h.Length) } }
  Note ('Carte (curseur, etage entier) : ' + $okc)
  # sous-titres : un retour a la ligne dans le texte coupe les deux lignes a cet endroit (le jeu remplissait la 1re, et laissait un mot seul sur la 2e)
  $sst = @(
    @(0x6c8df0, '0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000', '5689ce8a0684c074073c0a740946ebf35ee93a18caffc60600468b44240c8908897004b8020000005ec20c00'),
    @(0x3863ae, 'e88d42feff', 'e83d2a3400'))
  $oks = $ok -and $okv
  foreach ($e in $sst) { if ($oks -and [BitConverter]::ToString($b, $e[0], $e[1].Length / 2).Replace('-', '').ToLower() -ne $e[1]) { $oks = $false } }
  if ($oks) { foreach ($e in $sst) { $h = Hexa $e[2]; [Array]::Copy($h, 0, $b, $e[0], $h.Length) } }
  Note ('Sous-titres sur deux lignes : ' + $oks)
  # photos : la nettete de depart est tiree au hasard ; ici elle est deja bonne (0), donc pas de cercle rouge : on vise, A, et c'est pris
  $okp = $ok -and ([BitConverter]::ToString($b, 0x3602bd, 12).Replace('-', '').ToLower() -eq 'f20f5ac1f30f1187b8010000')
  if ($okp) { $h = Hexa '0f57c090'; [Array]::Copy($h, 0, $b, 0x3602bd, $h.Length) }
  Note ('Photos deja nettes : ' + $okp)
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
