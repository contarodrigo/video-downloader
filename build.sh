#!/bin/sh
# Gera dist/BaixadorDeVideos no Mac (para validar). Precisa de uv, bin/ffmpeg e bin/deno.
set -e
cd "$(dirname "$0")"
[ -d .venv ] || uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt pyinstaller
[ -f bin/yt-dlp.zip ] || curl -fsSL -o bin/yt-dlp.zip https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp
.venv/bin/pyinstaller --clean -y --onefile --windowed --name BaixadorDeVideos --collect-all customtkinter --exclude-module yt_dlp --hidden-import certifi --hidden-import Cryptodome --hidden-import mutagen --hidden-import brotli --add-binary "bin/yt-dlp.zip:bin" --add-binary "bin/ffmpeg:bin" --add-binary "bin/deno:bin" app.py
