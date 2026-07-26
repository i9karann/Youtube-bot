# Telegram YouTube Video, Audio & Thumbnail Downloader Bot

A full-featured Telegram Bot built using Python (`python-telegram-bot` and `yt-dlp`) to extract thumbnails, high-quality MP3 audio, and MP4 video clips directly from YouTube URLs.

---

## 📁 File Structure
- `bot.py` - Main Python script containing the bot logic and `yt-dlp` integration.
- `requirements.txt` - Required Python dependencies.
- `README.md` - Setup and execution instructions.

---

## ⚙️ Quick Setup Guide

### 1. Requirements
- **Python 3.10+**
- **FFmpeg** (Required for audio processing/MP3 extraction)
  - **Windows**: Download FFmpeg binaries and add the `bin` folder to System PATH.
  - **macOS**: `brew install ffmpeg`
  - **Linux (Ubuntu/Debian)**: `sudo apt update && sudo apt install ffmpeg`

---

### 2. Installation
1. Extract this ZIP package.
2. Open your terminal / command prompt in the extracted folder.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

---

### 3. Configuration
Open `bot.py` in any code editor and replace:
```python
TOKEN = os.getenv("BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN_HERE")
```
with your actual Bot Token from `@BotFather`. Alternatively, set it as an environment variable:
- **Linux/macOS**: `export BOT_TOKEN="your_token_here"`
- **Windows (CMD)**: `set BOT_TOKEN="your_token_here"`
- **Windows (PowerShell)**: `$env:BOT_TOKEN="your_token_here"`

---

### 4. Running the Bot
Execute the script with:
```bash
python bot.py
```

---

## 💡 How to Use
1. Open your bot in Telegram.
2. Click **Start** or send `/start`.
3. Send any YouTube video URL.
4. The bot will automatically fetch:
   - High-Resolution Cover/Thumbnail image
   - MP3 Audio track (192kbps)
   - MP4 Video clip
