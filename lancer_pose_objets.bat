@echo off
rem Lance (ou relance) la pose automatique des objets prop-hunt sur civilwar. Laisser cette fenetre ouverte.
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | Where-Object { $_.CommandLine -like '*placer.js*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
cd /d F:\games\huntModedSwap\prophunt\tools\patches
echo Pose automatique des objets prop-hunt (civilwar). Laisse cette fenetre ouverte.
node placer.js auto civilwar 0 >> F:\games\huntModedSwap\prophunt\notes\placer.log 2>&1
