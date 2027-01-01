import asyncio
import uuid
from pathlib import Path

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


async def download_torrent(url):
    if not url.startswith(("http://", "https://", "magnet:")):
        raise ValueError("Invalid torrent URL")

    job_dir = DOWNLOAD_DIR / uuid.uuid4().hex
    job_dir.mkdir(parents=True, exist_ok=True)

    process = await asyncio.create_subprocess_exec(
        "aria2c",
        f"--dir={job_dir}",
        "--max-tries=5",
        "--retry-wait=5",
        "--summary-interval=0",
        "--continue=true",
        url,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.PIPE
    )

    _, error = await process.communicate()

    if process.returncode != 0:
        raise RuntimeError(
            error.decode(errors="replace")[-1500:]
        )

    files = [
        p for p in job_dir.rglob("*")
        if p.is_file()
    ]

    if not files:
        raise RuntimeError("No downloaded file found")

    if len(files) == 1:
        return str(files[0])

    return str(job_dir)
