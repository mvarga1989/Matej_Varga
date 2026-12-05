@echo off
REM ============================================================================
REM  Posalji web na GitHub (mvarga1989/Matej_Varga, grana main).
REM  GitHub Actions nakon pusha sam izgradi i objavi stranicu:
REM  https://mvarga1989.github.io/Matej_Varga/
REM ============================================================================
chcp 65001 >nul
cd /d "%~dp0"

where git >nul 2>&1
if errorlevel 1 (
  echo GRESKA: git nije instaliran ili nije u PATH-u.
  goto :kraj
)

echo [1/4] Provjera izgradnje s Hugom ...
if not exist "node_modules\" (
  where npm >nul 2>&1
  if errorlevel 1 (
    echo GRESKA: Node.js / npm nije instaliran. Instaliraj ga s https://nodejs.org pa pokreni ponovno.
    goto :kraj
  )
  echo   Instaliram npm pakete teme (samo prvi put^) ...
  call npm install --no-fund --no-audit
)
set "PATH=%~dp0node_modules\.bin;%PATH%"
where hugo >nul 2>&1
if errorlevel 1 (
  echo   Hugo nije pronaden, preskacem provjeru.
) else (
  hugo --gc --minify --quiet -d "%TEMP%\hugo_provjera_matej_varga"
  if errorlevel 1 (
    echo.
    echo GRESKA: stranica se ne moze izgraditi. Nista nije poslano.
    goto :kraj
  )
  echo   Izgradnja OK.
)

echo.
echo [2/4] Promjene:
git status --short
set "N=0"
for /f %%i in ('git status --porcelain ^| find /c /v ""') do set "N=%%i"
if "%N%"=="0" (
  echo   Nema promjena za slanje.
  goto :push
)

echo.
set "PORUKA="
set /p "PORUKA=Opis promjene (Enter = 'Update site %DATE%'): "
if "%PORUKA%"=="" set "PORUKA=Update site %DATE%"

echo.
echo [3/4] Commit ...
git add -A
git commit -m "%PORUKA%"
if errorlevel 1 (
  echo GRESKA kod commita.
  goto :kraj
)

:push
echo.
echo [4/4] Slanje na GitHub ...
git pull --rebase origin main
if errorlevel 1 (
  echo GRESKA: pull nije uspio, rijesi konflikt pa pokreni ponovno.
  goto :kraj
)
git push origin main
if errorlevel 1 (
  echo GRESKA: push nije uspio, provjeri prijavu na GitHub.
  goto :kraj
)

echo.
echo Gotovo. Objavu prati na: https://github.com/mvarga1989/Matej_Varga/actions
echo Stranica: https://mvarga1989.github.io/Matej_Varga/

:kraj
echo.
pause
