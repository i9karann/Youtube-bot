import os
import sys
import logging
import asyncio
import threading
from flask import Flask, render_template_string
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

# Flask app
app = Flask(__name__)

# Bot configuration
BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN environment variable is not set.")

# Global state
bot_stats = {
    'status': 'Starting...',
    'downloads': 0,
    'errors': 0
}

# HTML template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>YouTube Bot Dashboard</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            padding: 40px;
            max-width: 600px;
            width: 100%;
        }
        .header {
            text-align: center;
            margin-bottom: 40px;
        }
        .logo {
            font-size: 48px;
            margin-bottom: 15px;
        }
        h1 {
            color: #333;
            font-size: 28px;
            margin-bottom: 10px;
        }
        .subtitle {
            color: #666;
            font-size: 14px;
        }
        .status-card {
            background: #f8f9fa;
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 20px;
            border-left: 5px solid #667eea;
        }
        .status-label {
            color: #666;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 8px;
        }
        .status-value {
            color: #333;
            font-size: 24px;
            font-weight: bold;
        }
        .status-active {
            color: #10b981;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            margin-bottom: 30px;
        }
        .stat-item {
            background: #f8f9fa;
            border-radius: 15px;
            padding: 20px;
            text-align: center;
            border-top: 3px solid #667eea;
        }
        .stat-number {
            font-size: 32px;
            font-weight: bold;
            color: #667eea;
            margin-bottom: 5px;
        }
        .stat-label {
            color: #666;
            font-size: 12px;
            text-transform: uppercase;
        }
        .info-section {
            background: #f0f4ff;
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 20px;
        }
        .info-title {
            color: #333;
            font-weight: 600;
            margin-bottom: 12px;
            font-size: 14px;
        }
        .info-text {
            color: #666;
            font-size: 13px;
            line-height: 1.6;
            margin-bottom: 8px;
        }
        .feature-list {
            list-style: none;
            padding: 0;
        }
        .feature-list li {
            color: #666;
            font-size: 13px;
            padding: 6px 0;
            padding-left: 24px;
            position: relative;
        }
        .feature-list li:before {
            content: "✓";
            position: absolute;
            left: 0;
            color: #10b981;
            font-weight: bold;
        }
        .footer {
            text-align: center;
            color: #999;
            font-size: 12px;
            margin-top: 30px;
        }
        .refresh-info {
            color: #667eea;
            font-size: 12px;
            margin-top: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="logo">🤖</div>
            <h1>YouTube Bot</h1>
            <p class="subtitle">Telegram Download Assistant</p>
        </div>
        
        <div class="status-card">
            <div class="status-label">Bot Status</div>
            <div class="status-value status-active">✓ Active</div>
            <div class="refresh-info">Running and listening for messages...</div>
        </div>
        
        <div class="stats-grid">
            <div class="stat-item">
                <div class="stat-number">{{ downloads }}</div>
                <div class="stat-label">Downloads</div>
            </div>
            <div class="stat-item">
                <div class="stat-number">{{ errors }}</div>
                <div class="stat-label">Errors</div>
            </div>
        </div>
        
        <div class="info-section">
            <div class="info-title">How to Use</div>
            <div class="info-text">
                Send any YouTube link to the bot on Telegram, and it will automatically:
            </div>
            <ul class="feature-list">
                <li>Extract and send the video thumbnail</li>
                <li>Download and send the audio track (M4A)</li>
                <li>Download and send the video (MP4)</li>
            </ul>
        </div>
        
        <div class="info-section">
            <div class="info-title">Supported Formats</div>
            <div class="info-text">
                ✓ YouTube videos<br>
                ✓ YouTube Shorts<br>
                ✓ Playlists (downloads first video)<br>
                ✓ Various video qualities
            </div>
        </div>
        
        <div class="footer">
            <p>Bot is running 24/7 • All downloads are processed securely</p>
        </div>
    </div>
</body>
</html>
'''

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

    audio_path = f"temp_audio_{msg_id}.m4a"
    video_path = f"temp_video_{msg_id}.mp4"

    try:
        common_opts = {
            'quiet': True,
            'no_warnings': True,
            'noplaylist': True,
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        }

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
        bot_stats['downloads'] += 1

    except Exception as e:
        logger.error(f"Error processing URL {url}: {e}")
        await status_msg.edit_text(f"❌ Error: `{str(e)}`", parse_mode="Markdown")
        bot_stats['errors'] += 1
        
        for path in [audio_path, video_path]:
            if os.path.exists(path):
                try:
                    os.remove(path)
                except Exception:
                    pass


def run_bot():
    """Run the Telegram bot in a background thread"""
    async def start_bot():
        bot_app = ApplicationBuilder().token(BOT_TOKEN).build()
        bot_app.add_handler(CommandHandler("start", start))
        bot_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        
        bot_stats['status'] = 'Active'
        logger.info("🤖 Bot started successfully!")
        await bot_app.run_polling()
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(start_bot())


@app.route('/')
def dashboard():
    return render_template_string(
        HTML_TEMPLATE,
        downloads=bot_stats['downloads'],
        errors=bot_stats['errors']
    )


if __name__ == '__main__':
    # Start bot in background thread
    bot_thread = threading.Thread(target=run_bot, daemon=True)
    bot_thread.start()
    
    # Run Flask app
    app.run(debug=False, host='0.0.0.0', port=int(os.getenv('PORT', 3000)))
