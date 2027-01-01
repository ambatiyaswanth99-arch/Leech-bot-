import asyncio
from pathlib import Path
from mega import Mega

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)


def _download(url):
    mega = Mega()
    account = mega.login()
    return account.download_url(
        url,
        dest_path=str(DOWNLOAD_DIR)
    )


async def download_mega(url):
    return await asyncio.to_thread(_download, url)
