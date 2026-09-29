#!/usr/bin/env python3
"""Baixa vídeos públicos do YouTube listados em um arquivo de texto."""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError


YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}
MARKDOWN_LINK = re.compile(r"^\[.*?\]\((https?://[^)]+)\)$")


class QuietLogger:
    """Evita que o yt-dlp imprima o erro antes do tratamento do programa."""

    def debug(self, message: str) -> None:
        pass

    def warning(self, message: str) -> None:
        pass

    def error(self, message: str) -> None:
        pass


def normalize_url(value: str) -> str | None:
    """Limpa uma linha e retorna uma URL válida do YouTube."""
    value = value.strip().rstrip("\\")
    match = MARKDOWN_LINK.match(value)
    if match:
        value = match.group(1)

    parsed = urlparse(value)
    host = (parsed.hostname or "").lower()
    if host not in YOUTUBE_HOSTS:
        return None
    video_id = (parsed.path.strip("/") if host == "youtu.be"
                else parse_qs(parsed.query).get("v", [""])[0])
    return value if video_id else None


def load_urls(filename: Path) -> tuple[list[str], list[str]]:
    """Lê URLs, ignorando comentários, vazios e duplicatas."""
    urls: list[str] = []
    invalid: list[str] = []
    seen: set[str] = set()
    with filename.open(encoding="utf-8-sig") as file:
        for number, raw_line in enumerate(file, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            url = normalize_url(line)
            if url is None:
                invalid.append(f"linha {number}: {line}")
            elif url not in seen:
                seen.add(url)
                urls.append(url)
    return urls, invalid


class YouTubeDownloader:
    def __init__(self, output_folder: Path, quality: int = 720) -> None:
        self.output_folder = output_folder
        self.output_folder.mkdir(parents=True, exist_ok=True)
        self.quality = quality
        self.downloaded_count = 0
        self.failed_count = 0

    @staticmethod
    def _find_ffmpeg() -> str | None:
        """Encontra FFmpeg no PATH ou em uma pasta local ffmpeg-*/bin."""
        executable = shutil.which("ffmpeg")
        if executable:
            return str(Path(executable).parent)

        script_dir = Path(__file__).resolve().parent
        local_bins = sorted(script_dir.glob("ffmpeg-*/bin"), reverse=True)
        for bin_dir in local_bins:
            if (bin_dir / "ffmpeg.exe").is_file() and (bin_dir / "ffprobe.exe").is_file():
                return str(bin_dir)
        return None

    def _options(self) -> dict:
        height = self.quality
        options = {
            "format": (
                f"bestvideo[ext=mp4][height<={height}]+bestaudio[ext=m4a]/"
                f"bestvideo[height<={height}]+bestaudio/"
                f"best[ext=mp4][height<={height}]/"
                f"best[height<={height}]/best"
            ),
            "merge_output_format": "mp4",
            "outtmpl": str(
                self.output_folder / "%(title).170B [%(id)s] [%(height)sp].%(ext)s"
            ),
            "windowsfilenames": True,
            "noplaylist": True,
            "retries": 5,
            "fragment_retries": 5,
            "quiet": True,
            "no_warnings": True,
            "logger": QuietLogger(),
            # Node 22+ já resolve os desafios JavaScript recentes do YouTube.
            "js_runtimes": {"node": {}},
        }
        ffmpeg_location = self._find_ffmpeg()
        if ffmpeg_location:
            options["ffmpeg_location"] = ffmpeg_location
        return options

    def download_video(self, url: str) -> bool:
        print(f"Processando: {url}")
        try:
            with YoutubeDL(self._options()) as downloader:
                info = downloader.extract_info(url, download=True)
            title = info.get("title", info.get("id", "vídeo"))
            print(f"  ✅ Concluído: {title}")
            self.downloaded_count += 1
            return True
        except DownloadError as error:
            message = re.sub(r"^(?:ERROR:\s*)+", "", str(error))
            print(f"  ❌ Falha: {message}")
        except KeyboardInterrupt:
            print("\nDownload interrompido pelo usuário.")
            raise
        except Exception as error:
            print(f"  ❌ Erro inesperado ({type(error).__name__}): {error}")
        self.failed_count += 1
        return False

    def download_all(self, urls: list[str]) -> None:
        print(f"🎯 Iniciando download de {len(urls)} vídeo(s)...\n")
        if self.quality > 720 and self._find_ffmpeg() is None:
            print(
                "⚠️ FFmpeg não encontrado. Qualidades acima de 720p normalmente "
                "exigem a união de vídeo e áudio separados.\n"
            )
        for url in urls:
            self.download_video(url)
        print("\n" + "=" * 50)
        print(f"✅ Sucesso: {self.downloaded_count}")
        print(f"❌ Falhas: {self.failed_count}")
        print(f"📁 Pasta de saída: {self.output_folder.resolve()}")


def parse_args() -> argparse.Namespace:
    script_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Baixa vídeos públicos do YouTube.")
    parser.add_argument("-i", "--input", type=Path, default=script_dir / "links.txt")
    parser.add_argument("-o", "--output", type=Path, default=script_dir / "downloads")
    parser.add_argument("-q", "--quality", type=int, default=720,
                        help="altura máxima (padrão: 720)")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.quality <= 0:
        print("❌ A qualidade deve ser um número positivo.", file=sys.stderr)
        return 2
    try:
        urls, invalid = load_urls(args.input)
    except FileNotFoundError:
        print(f"❌ Arquivo não encontrado: {args.input}", file=sys.stderr)
        return 2
    for line in invalid:
        print(f"⚠️ Ignorando URL inválida ({line})")
    if not urls:
        print(f"❌ Nenhuma URL válida encontrada em {args.input}", file=sys.stderr)
        return 2

    downloader = YouTubeDownloader(args.output, args.quality)
    try:
        downloader.download_all(urls)
    except KeyboardInterrupt:
        return 130
    return 1 if downloader.failed_count else 0


if __name__ == "__main__":
    raise SystemExit(main())
