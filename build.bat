@echo off
REM Gera dist\BaixadorDeVideos.exe. Rodar no Windows; precisa de Python 3.12 (py launcher) e internet.
setlocal
cd /d "%~dp0"
echo Inicio: %date% %time%
echo Pasta: %cd%
ver

echo.
echo ==== [1/6] Verificando Python 3.12
py -3.12 -VV || goto :erro
if not exist bin mkdir bin

echo.
echo ==== [2/6] deno.exe
if exist bin\deno.exe (echo Ja existe, pulando download.) else (
  powershell -NoProfile -Command "$ErrorActionPreference='Stop'; Write-Host 'Baixando...'; Invoke-WebRequest https://github.com/denoland/deno/releases/latest/download/deno-x86_64-pc-windows-msvc.zip -OutFile deno.zip -Verbose; Write-Host 'Extraindo...'; Expand-Archive deno.zip bin -Force -Verbose; Remove-Item deno.zip" || goto :erro
)
bin\deno.exe --version || goto :erro

echo.
echo ==== [3/6] ffmpeg.exe
if exist bin\ffmpeg.exe (echo Ja existe, pulando download.) else (
  powershell -NoProfile -Command "$ErrorActionPreference='Stop'; Write-Host 'Baixando...'; Invoke-WebRequest https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip -OutFile ff.zip -Verbose; Write-Host 'Extraindo...'; Expand-Archive ff.zip ffx -Force; Copy-Item (Get-ChildItem ffx -Recurse -Filter ffmpeg.exe | Select-Object -First 1).FullName bin\ffmpeg.exe -Verbose; Remove-Item ff.zip,ffx -Recurse -Force" || goto :erro
)
bin\ffmpeg.exe -version || goto :erro

echo.
echo ==== [4/6] yt-dlp.zip
if exist bin\yt-dlp.zip (echo Ja existe, pulando download.) else (
  curl.exe -fL -o bin\yt-dlp.zip https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp || goto :erro
)
dir bin

echo.
echo ==== [5/6] Ambiente virtual e dependencias
py -3.12 -m venv .venv || goto :erro
.venv\Scripts\python -m pip install -v -r requirements.txt pyinstaller || goto :erro

echo.
echo ==== [6/6] Gerando o executavel
.venv\Scripts\pyinstaller --log-level DEBUG --clean -y --onefile --windowed --name BaixadorDeVideos --collect-all customtkinter --exclude-module yt_dlp --hidden-import certifi --hidden-import Cryptodome --hidden-import mutagen --hidden-import brotli --add-binary "bin\yt-dlp.zip;bin" --add-binary "bin\ffmpeg.exe;bin" --add-binary "bin\deno.exe;bin" app.py || goto :erro

echo.
dir dist
echo SUCESSO: dist\BaixadorDeVideos.exe
echo Fim: %date% %time%
pause
exit /b 0

:erro
echo.
echo FALHOU. Veja a ultima etapa acima e a mensagem de erro.
echo Fim: %date% %time%
pause
exit /b 1
