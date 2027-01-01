import asyncio
from pathlib import Path

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)


async def download_torrent(url):
    process = await asyncio.create_subprocess_exec(
        "aria2c",
        "--dir=downloads",
        "--max-tries=5",
        "--retry-wait=5",
        url
    )

    code = await process.wait()

    if code != 0:
        raise RuntimeError("Torrent download failed")

    files = sorted(
        DOWNLOAD_DIR.iterdir(),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )

    if not files:
        raise RuntimeError("No downloaded file found")

    return str(files[0])
