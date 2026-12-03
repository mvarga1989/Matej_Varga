@echo off
REM Build the whole site fresh (public\) and upload it to aeci.ch with FreeFileSync
cd /d "%~dp0"

echo [1/2] Building the site with Hugo ...
hugo --gc --minify

pause
