async def show_status(message, text):
    try:
        await message.edit_text(text)
    except Exception:
        pass


async def download_started(message, name="Download"):
    await show_status(message, f"⏳ {name} started...")


async def download_completed(message):
    await show_status(message, "✅ Download completed!")


async def download_failed(message, error):
    await show_status(
        message,
        f"❌ Download failed:\n{str(error)[:500]}"
    )
