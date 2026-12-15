# Baixador de vídeos

App simples para baixar vídeos do YouTube: cole a URL, escolha a qualidade (ou só o áudio em MP3) e o arquivo vai para a pasta Downloads.

## Para usar

Quem recebe o executável **não precisa instalar nada**: Python, `yt-dlp`, `ffmpeg` e `deno` vão dentro dele. Só precisa de internet.

1. Abra o `BaixadorDeVideos.exe`.
2. Cole a URL e clique em **Buscar**.
3. Escolha a qualidade e clique em **Baixar**.

O app atualiza o `yt-dlp` sozinho. Quando avisar que atualizou, feche e abra de novo.

O executável não é assinado, então o Windows SmartScreen ou o antivírus podem mostrar um alerta.

## Para gerar o executável

O executável não vem no repositório.

### Windows (10/11, 64 bits)

1. Instale o [Python 3.12](https://www.python.org/downloads/release/python-31210/) com o *py launcher*.
2. Baixe o projeto (**Code → Download ZIP**) e extraia.
3. Dê dois cliques no `build.bat` e acompanhe os logs. Ele baixa o resto sozinho.
4. O resultado fica em `dist\BaixadorDeVideos.exe`.

> O build no Windows ainda não foi validado numa máquina real.

### macOS

Precisa do [uv](https://docs.astral.sh/uv/) e dos binários `bin/ffmpeg` e `bin/deno`. Depois:

```sh
./build.sh
```

O resultado fica em `dist/`. O `ffmpeg` do Homebrew é dinâmico: para distribuir o app a outro Mac, use um build estático.

## Estrutura

| Arquivo | O que é |
|---|---|
| `app.py` | Interface, download e auto-atualização do `yt-dlp` |
| `stdlib_deps.py` | Módulos da stdlib que o PyInstaller precisa embutir para o `yt-dlp` |
| `requirements.txt` | Dependências Python |
| `build.bat` / `build.sh` | Geram o executável no Windows / macOS |

## Aviso

Baixar vídeos pode violar os Termos de Serviço do YouTube. Use com conteúdo que você tem direito de baixar.
