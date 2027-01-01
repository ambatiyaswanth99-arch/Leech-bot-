import os
import asyncio
import subprocess
import uuid
from pathlib import Path

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)


async def download_direct(url: str):
    filename = f"{uuid.uuid4().hex}.download"
    output = DOWNLOAD_DIR / filename

    process = await asyncio.create_subprocess_exec(
        "yt-dlp",
        "--no-playlist",
        "-o", str(output),
        url,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE
    )

    _, error = await process.communicate()

    if process.returncode != 0:
        raise RuntimeError(error.decode(errors="replace"))

    return str(output)


async def download_youtube(url: str, quality="best"):
    filename = str(DOWNLOAD_DIR / "%(title).100s.%(ext)s")

    process = await asyncio.create_subprocess_exec(
        "yt-dlp",
        "-f", quality,
        "-o", filename,
        url,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE
    )

    _, error = await process.communicate()

    if process.returncode != 0:
        raise RuntimeError(error.decode(errors="replace"))

    return True


def get_downloaded_files():
    return [
        str(file)
        for file in DOWNLOAD_DIR.iterdir()
        if file.is_file()
    ]
