# Lie ce dépôt au dossier des skills de Claude Code. Utile pour modifier le skill ;
# pour seulement l'utiliser, l'installer comme plugin (voir README.md).
$skills = Join-Path $env:USERPROFILE ".claude\skills"
New-Item -ItemType Directory -Force $skills | Out-Null
$cible = Join-Path $PSScriptRoot "skills\transcription-cours-video"
$lien = Join-Path $skills "transcription-cours-video"
$ancien = Get-Item $lien -Force -ErrorAction SilentlyContinue
if ($ancien -and -not $ancien.LinkType) { throw "$lien est un vrai dossier, pas un lien : rien n'est changé." }
if ($ancien) { $ancien.Delete() }   # retire le lien, jamais le dossier visé
New-Item -ItemType Junction -Path $lien -Target $cible | Out-Null
"$lien -> $cible"
