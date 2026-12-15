"""Baixador de vídeos (PoC): campo de URL -> lista qualidades -> baixa em Downloads."""
import re
import subprocess
import sys
import threading
import urllib.request
import zipfile
from pathlib import Path

IS_WIN = sys.platform.startswith("win")
BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
USER_DIR = Path.home() / ".baixador-de-videos"
USER_YTDLP = USER_DIR / "yt-dlp.zip"
BUNDLED_YTDLP = BASE / "bin" / "yt-dlp.zip"
RELEASE_API = "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"
RELEASE_ASSET = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp"


def zip_version(path: Path) -> str:
    """Versão (ex.: 2026.12.12) do yt-dlp dentro do zipapp, ou '' se inválido."""
    try:
        with zipfile.ZipFile(path) as z:
            m = re.search(r"__version__\s*=\s*'([^']+)'", z.read("yt_dlp/version.py").decode())
            return m.group(1) if m else ""
    except Exception:  # noqa: BLE001
        return ""


def _pick_ytdlp() -> None:
    """Coloca no sys.path o yt-dlp mais novo entre o embutido e o baixado."""
    found = [(zip_version(p), p) for p in (BUNDLED_YTDLP, USER_YTDLP) if p.exists()]
    found = [f for f in found if f[0]]
    if found:
        sys.path.insert(0, str(max(found)[1]))


import stdlib_deps  # noqa: F401  (só para o PyInstaller embutir a stdlib)

_pick_ytdlp()
import yt_dlp  # noqa: E402
from yt_dlp.version import __version__ as YTDLP_VERSION  # noqa: E402

IS_WIN = sys.platform.startswith("win")
BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
DOWNLOADS = Path.home() / "Downloads"
AUDIO = "Só áudio (MP3)"


def update_ytdlp() -> str | None:
    """Baixa o yt-dlp novo se houver. Retorna mensagem se atualizou; None caso contrário."""
    try:
        req = urllib.request.Request(RELEASE_API, headers={"User-Agent": "baixador"})
        with urllib.request.urlopen(req, timeout=10) as r:
            import json

            latest = json.load(r)["tag_name"]
        if latest <= YTDLP_VERSION:
            return None
        USER_DIR.mkdir(exist_ok=True)
        tmp = USER_YTDLP.with_suffix(".tmp")
        urllib.request.urlretrieve(RELEASE_ASSET, tmp)
        if zip_version(tmp) != latest:
            tmp.unlink(missing_ok=True)
            return None
        tmp.replace(USER_YTDLP)
        return f"yt-dlp atualizado para {latest}. Reabra o app para aplicar."
    except Exception:  # noqa: BLE001
        return None


def bin_path(name: str) -> str | None:
    p = BASE / "bin" / (name + (".exe" if IS_WIN else ""))
    return str(p) if p.exists() else None


def base_opts() -> dict:
    opts = {"quiet": True, "no_warnings": True, "noprogress": True}
    ff = bin_path("ffmpeg")
    if ff:
        opts["ffmpeg_location"] = ff
    deno = bin_path("deno")
    if deno:
        opts["js_runtimes"] = {"deno": {"path": deno}}
    return opts


def fetch_qualities(url: str) -> tuple[str, list[str]]:
    """Retorna (título, lista de rótulos de qualidade, ex.: '1080p (~130 MB)')."""
    with yt_dlp.YoutubeDL(base_opts()) as ydl:
        info = ydl.extract_info(url, download=False)
    best: dict[int, float] = {}
    for f in info.get("formats", []):
        h = f.get("height")
        if not h or f.get("vcodec") in (None, "none"):
            continue
        size = f.get("filesize") or f.get("filesize_approx") or 0
        best[h] = max(best.get(h, 0), size)
    labels = [
        f"{h}p" + (f" (~{best[h] / 1e6:.0f} MB)" if best[h] else "")
        for h in sorted(best, reverse=True)
    ]
    return info.get("title", "?"), labels + [AUDIO]


def download(url: str, label: str, hook) -> Path:
    opts = base_opts()
    opts["outtmpl"] = str(DOWNLOADS / "%(title).150B [%(height)sp].%(ext)s")
    opts["progress_hooks"] = [hook]
    if label == AUDIO:
        opts["outtmpl"] = str(DOWNLOADS / "%(title).150B.%(ext)s")
        opts["format"] = "ba/b"
        opts["postprocessors"] = [
            {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}
        ]
    else:
        h = int(label.split("p")[0])
        opts["format"] = (
            f"bv*[height<={h}][ext=mp4]+ba[ext=m4a]/bv*[height<={h}]+ba/b[height<={h}]"
        )
        opts["merge_output_format"] = "mp4"
    DOWNLOADS.mkdir(exist_ok=True)
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        rd = info.get("requested_downloads") or []
        if rd and rd[0].get("filepath"):
            return Path(rd[0]["filepath"])
        return Path(ydl.prepare_filename(info))


def run_gui() -> None:
    import customtkinter as ctk

    ctk.set_appearance_mode("system")
    app = ctk.CTk()
    app.title("Baixador de vídeos")
    app.geometry("560x380")
    app.grid_columnconfigure(0, weight=1)

    url = ctk.CTkEntry(app, placeholder_text="Cole a URL do YouTube aqui")
    url.grid(row=0, column=0, padx=(16, 8), pady=(16, 8), sticky="ew")
    search = ctk.CTkButton(app, text="Buscar", width=90)
    search.grid(row=0, column=1, padx=(0, 16), pady=(16, 8))

    title = ctk.CTkLabel(app, text="", wraplength=520, justify="left")
    title.grid(row=1, column=0, columnspan=2, padx=16, pady=4, sticky="w")

    quality = ctk.CTkOptionMenu(app, values=["—"], state="disabled")
    quality.grid(row=2, column=0, columnspan=2, padx=16, pady=8, sticky="ew")

    dl = ctk.CTkButton(app, text="Baixar", state="disabled")
    dl.grid(row=3, column=0, columnspan=2, padx=16, pady=8, sticky="ew")

    bar = ctk.CTkProgressBar(app)
    bar.set(0)
    bar.grid(row=4, column=0, columnspan=2, padx=16, pady=8, sticky="ew")

    status = ctk.CTkLabel(app, text=f"Os arquivos vão para {DOWNLOADS}", wraplength=520)
    status.grid(row=5, column=0, columnspan=2, padx=16, pady=4, sticky="w")

    last = {"path": None}
    done_row = ctk.CTkFrame(app, fg_color="transparent")
    done_row.grid_columnconfigure((0, 1), weight=1)
    open_btn = ctk.CTkButton(done_row, text="Abrir pasta do vídeo")
    open_btn.grid(row=0, column=0, padx=(0, 6), sticky="ew")
    again_btn = ctk.CTkButton(done_row, text="Baixar outro vídeo")
    again_btn.grid(row=0, column=1, padx=(6, 0), sticky="ew")

    def open_folder():
        p = last["path"]
        if p is None:
            return
        if IS_WIN:
            subprocess.Popen(["explorer", f"/select,{p}"])
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-R", str(p)])
        else:
            subprocess.Popen(["xdg-open", str(p.parent)])

    def another():
        done_row.grid_remove()
        url.delete(0, "end")
        title.configure(text="")
        quality.configure(values=["—"], state="disabled")
        quality.set("—")
        dl.configure(state="disabled")
        bar.set(0)
        status.configure(text=f"Os arquivos vão para {DOWNLOADS}")
        url.focus_set()

    open_btn.configure(command=open_folder)
    again_btn.configure(command=another)

    def ui(fn):
        app.after(0, fn)

    def check_update():
        msg = update_ytdlp()
        if msg:
            ui(lambda: status.configure(text=msg))

    threading.Thread(target=check_update, daemon=True).start()

    def do_search():
        u = url.get().strip()
        if not u:
            return
        search.configure(state="disabled")
        dl.configure(state="disabled")
        status.configure(text="Buscando…")

        def work():
            try:
                t, labels = fetch_qualities(u)
            except Exception as e:  # noqa: BLE001
                ui(lambda: status.configure(text=f"Erro: {str(e)[:200]}"))
            else:
                def ok():
                    title.configure(text=t)
                    quality.configure(values=labels, state="normal")
                    quality.set(labels[0])
                    dl.configure(state="normal")
                    status.configure(text="Escolha a qualidade e clique em Baixar.")
                ui(ok)
            finally:
                ui(lambda: search.configure(state="normal"))

        threading.Thread(target=work, daemon=True).start()

    def do_download():
        u, q = url.get().strip(), quality.get()
        dl.configure(state="disabled")
        done_row.grid_remove()
        bar.set(0)

        def hook(d):
            if d["status"] == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                if total:
                    frac = d["downloaded_bytes"] / total
                    ui(lambda: (bar.set(frac), status.configure(text=f"Baixando… {frac:.0%}")))
            elif d["status"] == "finished":
                ui(lambda: status.configure(text="Processando…"))

        def work():
            try:
                path = download(u, q, hook)
            except Exception as e:  # noqa: BLE001
                ui(lambda: status.configure(text=f"Erro: {str(e)[:200]}"))
            else:
                last["path"] = path
                ui(lambda: (bar.set(1), status.configure(text=f"Pronto: {path.name}"), done_row.grid(row=6, column=0, columnspan=2, padx=16, pady=8, sticky="ew")))
            finally:
                ui(lambda: dl.configure(state="normal"))

        threading.Thread(target=work, daemon=True).start()

    search.configure(command=do_search)
    dl.configure(command=do_download)
    url.bind("<Return>", lambda _e: do_search())
    app.mainloop()


if __name__ == "__main__":
    # Modo teste sem janela: python app.py --cli URL [qualidade, ex. 360p]
    if len(sys.argv) > 1 and sys.argv[1] == "--update":
        print("yt-dlp em uso:", YTDLP_VERSION, "|", yt_dlp.__file__)
        print("resultado:", update_ytdlp())
    elif len(sys.argv) > 2 and sys.argv[1] == "--cli":
        t, labels = fetch_qualities(sys.argv[2])
        print(t)
        print(labels)
        if len(sys.argv) > 3:
            print(download(sys.argv[2], sys.argv[3], lambda d: None))
    else:
        run_gui()
