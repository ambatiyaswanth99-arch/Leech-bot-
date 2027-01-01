import os
import asyncio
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

BOT_TOKEN = os.getenv("BOT_TOKEN")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to Vortex Leech Bot!\n"
        "Use /help to see commands."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "VORTEX LEECH BOT\n\n"
        "/leech URL - Download media\n"
        "/ytdlp URL - YouTube download\n"
        "/torrent URL - Torrent download\n"
        "/mega URL - MEGA download\n"
        "/extract - Extract replied ZIP file\n"
        "/help - Show commands"
    )


async def send_file(update, file_path):
    path = Path(file_path)

    if not path.is_file():
        await update.message.reply_text("Downloaded file not found.")
        return

    await update.message.reply_document(
        document=path.open("rb"),
        filename=path.name,
        read_timeout=300,
        write_timeout=300,
    )


async def run_download(update, context, function, label):
    if not context.args:
        await update.message.reply_text(
            f"Usage: /{label} URL"
        )
        return

    url = context.args[0]
    status = await update.message.reply_text(
        f"{label} download started..."
    )

    try:
        result = await function(url)

        if isinstance(result, (str, Path)):
            await send_file(update, result)
        else:
            await status.edit_text(
                "Download completed, but file path was not returned."
            )

        await status.delete()

    except Exception as error:
        await status.edit_text(
            f"Download failed: {str(error)[:700]}"
        )


async def leech(update, context):
    await run_download(
        update, context, download_media, "leech"
    )


async def ytdlp(update, context):
    await run_download(
        update, context, download_media, "ytdlp"
    )


async def torrent(update, context):
    await run_download(
        update, context, download_torrent, "torrent"
    )


async def mega(update, context):
    await run_download(
        update, context, download_mega, "mega"
    )


async def extract(update, context):
    message = update.message

    if not message.reply_to_message or not message.reply_to_message.document:
        await message.reply_text(
            "Reply to a ZIP document with /extract"
        )
        return

    status = await message.reply_text("Extracting ZIP...")

    try:
        document = message.reply_to_message.document
        file = await document.get_file()

        os.makedirs("downloads", exist_ok=True)
        zip_path = f"downloads/{document.file_unique_id}.zip"

        await file.download_to_drive(zip_path)

        output = await asyncio.to_thread(
            extract_zip, zip_path
        )

        await status.edit_text(
            f"ZIP extracted successfully!\nFolder: {output}"
        )

    except Exception as error:
        await status.edit_text(
            f"Extraction failed: {str(error)[:700]}"
        )


def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN is missing!")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("leech", leech))
    app.add_handler(CommandHandler("ytdlp", ytdlp))
    app.add_handler(CommandHandler("torrent", torrent))
    app.add_handler(CommandHandler("mega", mega))
    app.add_handler(CommandHandler("extract", extract))

    print("Vortex Leech Bot started!")
    app.run_polling()


if __name__ == "__main__":
    main()
