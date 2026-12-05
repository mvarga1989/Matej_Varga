@echo off
REM Izgradi stranicu lokalno (public\) i pokreni pregled na http://localhost:1313/Matej_Varga/
chcp 65001 >nul
cd /d "%~dp0"
if not exist "node_modules\" (
  echo Instaliram npm pakete teme (samo prvi put^) ...
  call npm install --no-fund --no-audit
)
set "PATH=%~dp0node_modules\.bin;%PATH%"
echo [1/2] Izgradnja stranice ...
hugo --gc --minify
if errorlevel 1 goto :kraj
echo.
echo [2/2] Pregled: otvori http://localhost:1313/Matej_Varga/  (Ctrl+C za kraj)
hugo server
:kraj
pause
