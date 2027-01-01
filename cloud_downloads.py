import asyncio
from downloader import download_media


async def download_cloud(url):
    return await download_media(url)


async def download_google_drive(url):
    return await download_cloud(url)


async def download_dropbox(url):
    return await download_cloud(url)


async def download_mediafire(url):
    return await download_cloud(url)
