@echo off
cd /d "%~dp0"
"sra5.exe" -b 127.255.255.255:2010 -g multimodal.grxml -p on
pause
