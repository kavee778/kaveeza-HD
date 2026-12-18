
import os
import logging
import asyncio
import tempfile

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

import yt_dlp

TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to TikTok Downloader Bot!\n\n"
        "📥 Send me a TikTok video or photo link.\n"
        "I will download it and send it back to you!"
    )


async def download_tiktok(update: Update, context: ContextTypes.DEFAULT_TYPE):

    url = update.message.text.strip()

    if "tiktok.com" not in url:
        await update.message.reply_text("❌ Please send a valid TikTok link.")
        return

    msg = await update.message.reply_text(
        "⏳ Downloading your TikTok content..."
    )

    try:
        with tempfile.TemporaryDirectory() as temp_dir:

            output = os.path.join(temp_dir, "video.%(ext)s")

            ydl_opts = {
                "format": "best[ext=mp4]/best",
                "outtmpl": output,
                "noplaylist": True,
                "quiet": True,
                "no_warnings": True,
                "max_filesize": 49 * 1024 * 1024,
                "socket_timeout": 30,
            }

            loop = asyncio.get_running_loop()

            def download():
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=True)
                    return ydl.prepare_filename(info)

            file_path = await loop.run_in_executor(None, download)

            if not os.path.exists(file_path):
                raise Exception("Downloaded file not found")

            if file_path.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                with open(file_path, "rb") as photo:
                    await update.message.reply_photo(photo=photo)

            else:
                with open(file_path, "rb") as video:
                    await update.message.reply_video(
                        video=video,
                        supports_streaming=True,
                        caption="✅ Download completed!"
                    )

        await msg.delete()

    except Exception as e:
        logging.exception("Download failed")

        await msg.edit_text(
            "❌ Download failed!\n"
            "Please check the link and try again."
        )


def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN is missing!")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, download_tiktok)
    )

    print("Bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
