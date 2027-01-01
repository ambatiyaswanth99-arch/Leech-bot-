import asyncio
import subprocess
from pathlib import Path

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)


async def download_media(url):
    process = await asyncio.create_subprocess_exec(
        "yt-dlp",
        "--no-playlist",
        "--no-progress",
        "-o", "downloads/%(title).100s.%(ext)s",
        url,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE
    )

    _, error = await process.communicate()

    if process.returncode != 0:
        raise RuntimeError(error.decode(errors="replace"))

    files = sorted(
        DOWNLOAD_DIR.iterdir(),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )

    if not files:
        raise RuntimeError("Downloaded file not found")

    return str(files[0])
