@echo off
REM Gera dist\BaixadorDeVideos.exe. Rodar no Windows; precisa de Python 3.12 (py launcher) e internet.
setlocal
cd /d "%~dp0"

if not exist bin mkdir bin
if not exist bin\deno.exe (
  powershell -NoProfile -Command "Invoke-WebRequest https://github.com/denoland/deno/releases/latest/download/deno-x86_64-pc-windows-msvc.zip -OutFile deno.zip; Expand-Archive deno.zip bin -Force; Remove-Item deno.zip"
)
if not exist bin\ffmpeg.exe (
  powershell -NoProfile -Command "Invoke-WebRequest https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip -OutFile ff.zip; Expand-Archive ff.zip ffx -Force; Copy-Item (Get-ChildItem ffx -Recurse -Filter ffmpeg.exe | Select-Object -First 1).FullName bin\ffmpeg.exe; Remove-Item ff.zip,ffx -Recurse -Force"
)

if not exist bin\yt-dlp.zip curl.exe -fsSL -o bin\yt-dlp.zip https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp
py -3.12 -m venv .venv || goto :erro
.venv\Scripts\pip install -r requirements.txt pyinstaller || goto :erro
.venv\Scripts\pyinstaller --clean -y --onefile --windowed --name BaixadorDeVideos --collect-all customtkinter --exclude-module yt_dlp --hidden-import certifi --hidden-import Cryptodome --hidden-import mutagen --hidden-import brotli --add-binary "bin\yt-dlp.zip;bin" --add-binary "bin\ffmpeg.exe;bin" --add-binary "bin\deno.exe;bin" app.py || goto :erro
echo.
echo Pronto: dist\BaixadorDeVideos.exe
exit /b 0
:erro
echo FALHOU
exit /b 1
