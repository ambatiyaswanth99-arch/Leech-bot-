import asyncio
import subprocess
import uuid
from pathlib import Path

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


async def download_media(
    url,
    audio_only=False,
    playlist=False,
    quality="best"
):
    if not url.startswith(("http://", "https://")):
        raise ValueError("Only HTTP/HTTPS URLs are supported")

    job_dir = DOWNLOAD_DIR / uuid.uuid4().hex
    job_dir.mkdir(parents=True, exist_ok=True)

    output = str(job_dir / "%(title).100s.%(ext)s")

    command = [
        "yt-dlp",
        "--no-progress",
        "--no-part",
        "-o", output,
    ]

    if not playlist:
        command.append("--no-playlist")

    if audio_only:
        command.extend([
            "-x",
            "--audio-format", "mp3"
        ])
    else:
        command.extend([
            "-f", quality
        ])

    command.append(url)

    process = await asyncio.create_subprocess_exec(
        *command,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE
    )

    _, error = await process.communicate()

    if process.returncode != 0:
        raise RuntimeError(
            error.decode(errors="replace")[-2000:]
        )

    files = [
        p for p in job_dir.iterdir()
        if p.is_file() and not p.name.endswith((".part", ".ytdl"))
    ]

    if not files:
        raise RuntimeError("Downloaded file not found")

    return str(max(files, key=lambda p: p.stat().st_mtime))
