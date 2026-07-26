import os
import sys
import logging
import asyncio
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes
)
import yt_dlp

# Logging configuration
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------
# BOT CONFIGURATION
# ---------------------------------------------------------
BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN environment variable is not set. Please set it before running the bot.")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = (
        "👋 *YouTube Downloader Bot Active!*\n\n"
        "Send me any YouTube video link, and I will send:\n"
        "🖼️ *Thumbnail*\n"
        "🎵 *Audio Track*\n"
        "🎥 *MP4 Video*\n\n"
        "Directly into your Telegram chat!"
    )
    await update.message.reply_text(welcome_text, parse_mode="Markdown")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    
    if "youtube.com" not in url and "youtu.be" not in url:
        await update.message.reply_text("❌ Please send a valid YouTube link.")
        return

    status_msg = await update.message.reply_text("⏳ Processing YouTube link...")
    msg_id = update.message.message_id

    # Temporary paths
    audio_path = f"temp_audio_{msg_id}.m4a"
    video_path = f"temp_video_{msg_id}.mp4"

    try:
        common_opts = {
            'quiet': True,
            'no_warnings': True,
            'noplaylist': True,
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        }

        # 1. Extract Info & Send Thumbnail
        loop = asyncio.get_event_loop()
        
        def extract_info():
            with yt_dlp.YoutubeDL(common_opts) as ydl:
                return ydl.extract_info(url, download=False)

        info = await loop.run_in_executor(None, extract_info)
        thumbnail_url = info.get('thumbnail')
        title = info.get('title', 'YouTube Media')

        if thumbnail_url:
            await status_msg.edit_text("🖼️ Sending Thumbnail...")
            await update.message.reply_photo(
                photo=thumbnail_url,
                caption=f"🖼️ *Thumbnail:* {title}",
                parse_mode="Markdown"
            )

        # 2. Process & Send Audio
        await status_msg.edit_text("🎵 Processing Audio...")
        ydl_audio_opts = {
            **common_opts,
            'format': 'bestaudio[ext=m4a]/bestaudio/best',
            'outtmpl': audio_path,
        }

        await loop.run_in_executor(None, lambda: yt_dlp.YoutubeDL(ydl_audio_opts).download([url]))

        if os.path.exists(audio_path):
            await status_msg.edit_text("📤 Uploading Audio to Telegram...")
            with open(audio_path, 'rb') as f:
                await update.message.reply_audio(
                    audio=f,
                    caption=f"🎵 *Audio:* {title}",
                    title=title,
                    parse_mode="Markdown"
                )
            os.remove(audio_path)

        # 3. Process & Send Video
        await status_msg.edit_text("🎥 Processing Video...")
        ydl_video_opts = {
            **common_opts,
            'format': 'best[ext=mp4][filesize<50M]/worst[ext=mp4]',
            'outtmpl': video_path,
        }

        await loop.run_in_executor(None, lambda: yt_dlp.YoutubeDL(ydl_video_opts).download([url]))

        if os.path.exists(video_path):
            await status_msg.edit_text("📤 Uploading Video to Telegram...")
            with open(video_path, 'rb') as f:
                await update.message.reply_video(
                    video=f,
                    caption=f"🎥 *Video:* {title}",
                    supports_streaming=True,
                    parse_mode="Markdown"
                )
            os.remove(video_path)

        await status_msg.delete()

    except Exception as e:
        logger.error(f"Error processing URL {url}: {e}")
        await status_msg.edit_text(f"❌ Error: `{str(e)}`", parse_mode="Markdown")
        
        # Cleanup if files were left behind
        for path in [audio_path, video_path]:
            if os.path.exists(path):
                try:
                    os.remove(path)
                except Exception:
                    pass


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 Bot started successfully! Send a link in Telegram.")
    app.run_polling()


if __name__ == '__main__':
    main()
