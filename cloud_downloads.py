from downloader import download_media


async def download_cloud(url):
    return await download_media(url)


async def download_google_drive(url):
    raise NotImplementedError(
        "Google Drive integration is not configured yet."
    )


async def download_dropbox(url):
    raise NotImplementedError(
        "Dropbox integration is not configured yet."
    )


async def download_mediafire(url):
    raise NotImplementedError(
        "MediaFire integration is not configured yet."
    )
