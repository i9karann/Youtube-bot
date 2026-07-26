import os
import logging
from flask import Flask, render_template_string
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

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
    logger.error("BOT_TOKEN environment variable is not set.")
    BOT_TOKEN = "NOT_SET"

# Global state
bot_stats = {
    'status': 'Active',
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
    <script>
        window.si = window.si || function () { (window.siq = window.siq || []).push(arguments); };
    </script>
    <script defer src="/_vercel/speed-insights/script.js"></script>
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
        .setup-warning {
            background: #fff3cd;
            border-left: 5px solid #ffc107;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
        }
        .setup-warning p {
            color: #856404;
            font-size: 12px;
            margin: 5px 0;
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
        
        {% if not_configured %}
        <div class="setup-warning">
            <p><strong>⚠️ Setup Required</strong></p>
            <p>The bot token is not configured. Please set the BOT_TOKEN environment variable.</p>
        </div>
        {% endif %}
        
        <div class="status-card">
            <div class="status-label">Bot Status</div>
            <div class="status-value status-active">✓ {{ status }}</div>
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


@app.route('/')
def dashboard():
    is_configured = BOT_TOKEN != "NOT_SET"
    return render_template_string(
        HTML_TEMPLATE,
        status=bot_stats['status'],
        downloads=bot_stats['downloads'],
        errors=bot_stats['errors'],
        not_configured=not is_configured
    )


@app.route('/health')
def health():
    return {'status': 'ok', 'bot_token': 'configured' if BOT_TOKEN != 'NOT_SET' else 'missing'}, 200


if __name__ == '__main__':
    port = int(os.getenv('PORT', 3000))
    logger.info(f"Starting Flask app on port {port}")
    app.run(debug=False, host='0.0.0.0', port=port)
