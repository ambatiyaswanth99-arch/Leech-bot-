
import os
import asyncio
import uuid
from pathlib import Path

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

from downloader import download_media
from torrent import download_torrent
from mega_download import download_mega
from archive import extract_zip

from plugins.audio import (
    get_audio_tracks,
    remove_audio_tracks,
    reorder_audio_tracks,
)
from plugins.watermark import add_video_text_watermark
from plugins.thumbwatermark import add_thumbnail_watermark
from plugins.metadata import set_all_metadata
from plugins.rename import rename_file
from plugins.settings import get_settings, update_setting

BOT_TOKEN = os.getenv("BOT_TOKEN")
DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


async def reply(update, text):
    await update.effective_message.reply_text(text)


async def get_media(update):
    message = update.effective_message
    target = message.reply_to_message

    if not target:
        raise ValueError("Please reply to a media file.")

    media = (
        target.document
        or target.video
        or target.audio
        or target.animation
    )

    if not media:
        raise ValueError("Reply to a video, audio or document.")

    tg_file = await media.get_file()
    suffix = Path(media.file_name or "media.bin").suffix
    path = DOWNLOAD_DIR / f"{uuid.uuid4().hex}{suffix}"

    await tg_file.download_to_drive(path)
    return path


async def upload_file(update, file_path):
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError("Output file not found.")

    with path.open("rb") as file:
        await update.effective_message.reply_document(
            document=file,
            filename=path.name,
            read_timeout=300,
            write_timeout=300,
        )


async def upload_result(update, result):
    path = Path(result)

    if path.is_file():
        await upload_file(update, path)
        return

    if path.is_dir():
        files = sorted(p for p in path.rglob("*") if p.is_file())

        if not files:
            raise ValueError("No files found.")

        for file_path in files:
            await upload_file(update, file_path)
        return

    raise FileNotFoundError("Result not found.")


async def start(update, context):
    await reply(
        update,
        "Welcome to Vortex Leech Bot!\nUse /help to see commands."
    )


async def help_command(update, context):
    await reply(
        update,
        "VORTEX LEECH BOT\n\n"
        "/leech URL\n"
        "/ytdlp URL\n"
        "/torrent URL\n"
        "/mega URL\n"
        "/extract\n\n"
        "AUDIO COMMANDS\n"
        "/audiolist\n"
        "/audioremove 2\n"
        "/audioswap 2 1\n\n"
        "MEDIA COMMANDS\n"
        "/watermark Your Text\n"
        "/thumbwatermark Your Text\n"
        "/metadata title=My Video\n"
        "/rename New Name\n\n"
        "SETTINGS\n"
        "/settings\n"
        "/setsetting key value\n"
    )


async def run_download(update, context, function, label):
    if not context.args:
        await reply(update, f"Usage: /{label} URL")
        return

    url = context.args[0]
    status = await reply(update, f"{label} started...")

    try:
        result = await function(url)
        await upload_result(update, result)
        await status.edit_text("Download and upload completed!")

    except Exception as error:
        await status.edit_text(
            f"Download failed: {str(error)[:500]}"
        )


async def leech(update, context):
    await run_download(update, context, download_media, "leech")


async def ytdlp(update, context):
    await run_download(update, context, download_media, "ytdlp")


async def torrent(update, context):
    await run_download(update, context, download_torrent, "torrent")


async def mega(update, context):
    await run_download(update, context, download_mega, "mega")


async def extract(update, context):
    target = update.effective_message.reply_to_message

    if not target or not target.document:
        await reply(update, "Reply to a ZIP document with /extract.")
        return

    status = await reply(update, "Extracting ZIP...")

    try:
        tg_file = await target.document.get_file()
        zip_path = DOWNLOAD_DIR / f"{uuid.uuid4().hex}.zip"
        await tg_file.download_to_drive(zip_path)

        output = await asyncio.to_thread(extract_zip, zip_path)
        await upload_result(update, output)
        await status.edit_text("ZIP extraction and upload completed!")

    except Exception as error:
        await status.edit_text(f"Extraction failed: {str(error)[:500]}")


async def audiolist(update, context):
    try:
        source = await get_media(update)
        tracks = await asyncio.to_thread(get_audio_tracks, source)

        if not tracks:
            await reply(update, "No audio tracks found.")
            return

        lines = ["Audio tracks:"]
        for track in tracks:
            lines.append(
                f"{track['position']}. "
                f"{track['language']} - {track['title']} "
                f"({track['codec']})"
            )

        await reply(update, "\n".join(lines))

    except Exception as error:
        await reply(update, f"Audio list failed: {str(error)[:400]}")


async def audioremove(update, context):
    if not context.args:
        await reply(update, "Usage: /audioremove 2")
        return

    try:
        position = int(context.args[0])
        source = await get_media(update)
        tracks = await asyncio.to_thread(get_audio_tracks, source)

        if position < 1 or position > len(tracks):
            raise ValueError("Invalid audio track position.")

        stream_index = tracks[position - 1]["index"]
        output = source.with_name(source.stem + "_audio_removed" + source.suffix)

        await asyncio.to_thread(
            remove_audio_tracks,
            source,
            output,
            [stream_index],
        )

        await upload_file(update, output)

    except Exception as error:
        await reply(update, f"Audio removal failed: {str(error)[:400]}")


async def audioswap(update, context):
    if len(context.args) != 2:
        await reply(update, "Usage: /audioswap 2 1")
        return

    try:
        first = int(context.args[0])
        second = int(context.args[1])

        source = await get_media(update)
        tracks = await asyncio.to_thread(get_audio_tracks, source)

        if not (1 <= first <= len(tracks) and 1 <= second <= len(tracks)):
            raise ValueError("Invalid audio track position.")

        order = [track["index"] for track in tracks]
        order[first - 1], order[second - 1] = (
            order[second - 1],
            order[first - 1],
        )

        output = source.with_name(source.stem + "_audio_swapped" + source.suffix)

        await asyncio.to_thread(
            reorder_audio_tracks,
            source,
            output,
            order,
        )

        await upload_file(update, output)

    except Exception as error:
        await reply(update, f"Audio swap failed: {str(error)[:400]}")


async def watermark(update, context):
    if not context.args:
        await reply(update, "Usage: /watermark Your Text")
        return

    try:
        source = await get_media(update)
        text = " ".join(context.args)
        output = source.with_name(source.stem + "_watermarked" + source.suffix)

        await asyncio.to_thread(
            add_video_text_watermark,
            source,
            output,
            text,
        )

        await upload_file(update, output)

    except Exception as error:
        await reply(update, f"Watermark failed: {str(error)[:400]}")


async def thumbwatermark(update, context):
    if not context.args:
        await reply(update, "Usage: /thumbwatermark Your Text")
        return

    try:
        source = await get_media(update)
        output = source.with_name(source.stem + "_thumbmarked.jpg")

        await asyncio.to_thread(
            add_thumbnail_watermark,
            source,
            output,
            " ".join(context.args),
        )

        await upload_file(update, output)

    except Exception as error:
        await reply(update, f"Thumbnail watermark failed: {str(error)[:400]}")


async def metadata(update, context):
    if not context.args:
        await reply(update, "Usage: /metadata title=My Video")
        return

    try:
        source = await get_media(update)
        values = {}

        for item in context.args:
            if "=" not in item:
                raise ValueError("Use key=value format.")

            key, value = item.split("=", 1)
            values[key.lower()] = value

        output = source.with_name(source.stem + "_metadata" + source.suffix)

        await asyncio.to_thread(
            set_all_metadata,
            source,
            output,
            values,
        )

        await upload_file(update, output)

    except Exception as error:
        await reply(update, f"Metadata failed: {str(error)[:400]}")


async def rename(update, context):
    if not context.args:
        await reply(update, "Usage: /rename New_Name")
        return

    try:
        source = await get_media(update)
        output = await asyncio.to_thread(
            rename_file,
            source,
            " ".join(context.args),
        )
        await upload_file(update, output)

    except Exception as error:
        await reply(update, f"Rename failed: {str(error)[:400]}")


async def settings(update, context):
    user_id = update.effective_user.id
    values = get_settings(user_id)

    lines = ["YOUR SETTINGS"]
    for key, value in values.items():
        lines.append(f"{key}: {value}")

    await reply(update, "\n".join(lines))


async def setsetting(update, context):
    if len(context.args) < 2:
        await reply(update, "Usage: /setsetting key value")
        return

    user_id = update.effective_user.id
    key = context.args[0]
    raw = " ".join(context.args[1:])

    try:
        current = get_settings(user_id).get(key)

        if isinstance(current, bool):
            value = raw.lower()
            if value not in ("true", "false"):
                raise ValueError("Use true or false.")
            value = value == "true"

        elif isinstance(current, int):
            value = int(raw)

        else:
            value = raw

        update_setting(user_id, key, value)
        await reply(update, f"Updated {key} successfully.")

    except Exception as error:
        await reply(update, f"Settings update failed: {str(error)[:300]}")


def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN is missing from private .env")

    app = Application.builder().token(BOT_TOKEN).build()

    commands = {
        "start": start,
        "help": help_command,
        "leech": leech,
        "ytdlp": ytdlp,
        "torrent": torrent,
        "mega": mega,
        "extract": extract,
        "audiolist": audiolist,
        "audioremove": audioremove,
        "audioswap": audioswap,
        "watermark": watermark,
        "thumbwatermark": thumbwatermark,
        "metadata": metadata,
        "rename": rename,
        "settings": settings,
        "setsetting": setsetting,
    }

    for name, callback in commands.items():
        app.add_handler(CommandHandler(name, callback))

    print("Vortex Leech Bot started!")
    app.run_polling()


if __name__ == "__main__":
    main()
