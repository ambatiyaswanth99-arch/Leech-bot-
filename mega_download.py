import asyncio
import uuid
from pathlib import Path
from mega import Mega

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


def _download(url):
    if not url.startswith("https://mega.nz/") and not url.startswith("https://mega.co.nz/"):
        raise ValueError("Invalid MEGA link")

    job_dir = DOWNLOAD_DIR / uuid.uuid4().hex
    job_dir.mkdir(parents=True, exist_ok=True)

    mega = Mega()
    account = mega.login()

    account.download_url(
        url,
        dest_path=str(job_dir)
    )

    files = [p for p in job_dir.rglob("*") if p.is_file()]

    if not files:
        raise RuntimeError("MEGA download file not found")

    if len(files) == 1:
        return str(files[0])

    return str(job_dir)


async def download_mega(url):
    return await asyncio.to_thread(_download, url)
