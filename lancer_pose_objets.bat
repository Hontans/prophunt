@echo off
rem Lance (ou relance) la pose automatique des objets prop-hunt sur civilwar et l'equipement obligatoire des joueurs. Laisser cette fenetre ouverte.
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | Where-Object { $_.CommandLine -like '*placer.js*' -or $_.CommandLine -like '*loadouts.js*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
cd /d F:\games\huntModedSwap\prophunt\tools\patches
echo Prop-hunt (civilwar) : pose des objets + equipement obligatoire. Laisse cette fenetre ouverte.
start "" /b cmd /c "node loadouts.js auto >> F:\games\huntModedSwap\prophunt\notes\loadouts.log 2>&1"
node placer.js auto civilwar 0 >> F:\games\huntModedSwap\prophunt\notes\placer.log 2>&1
