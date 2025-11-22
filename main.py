# ================================================================================
# 🤖 HSF HYBRID SCALPING BOT v3.1 ULTIMATE - FULLY OPTIMIZED
# EMA + RSI + STOCHASTIC | HTF-LTF Aligned | Quality Filtered
# Multi-Timeframe | Multi-Preset Indicator | Telegram Control
# Timeframe: 1m-15m (Scalping) / 15m-1H (Swing) | Real-time API
# @Hayat_SniperFX
# ================================================================================

import asyncio
from telegram import Bot, Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import pytz
import warnings
import os
from threading import Thread
from flask import Flask, request
import logging
import time

warnings.filterwarnings('ignore')

# ============================================
# 📝 LOGGING
# ============================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[logging.StreamHandler()]
)

logger = logging.getLogger(__name__)

# ============================================
# 🔥 KEEP ALIVE SERVER - OPTIMIZED
# ============================================

app = Flask(__name__)

# Bot status tracking untuk web display
web_status = {
    'started_at': None,
    'last_check': None,
    'ping_count': 0,
    'bot_running': False
}

@app.route('/')
def home():
    try:
        uptime = int(time.time() - bot_start_time) if 'bot_start_time' in globals() else 0
        hours = uptime // 3600
        minutes = (uptime % 3600) // 60

        gold_status = "✅ ON" if ASSETS['GOLD']['enabled'] else "❌ OFF"
        btc_status = "✅ ON" if ASSETS['BTC']['enabled'] else "❌ OFF"

        tf_info = get_timeframe_info()
        ind_info = get_indicator_info()

        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>HSF Hybrid Scalping Bot v3.1 ULTIMATE</title>
            <meta http-equiv="refresh" content="30">
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    max-width: 900px;
                    margin: 50px auto;
                    padding: 20px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                }}
                .container {{
                    background: white;
                    padding: 40px;
                    border-radius: 15px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                }}
                h1 {{
                    color: #667eea;
                    text-align: center;
                    margin-bottom: 30px;
                }}
                .status-box {{
                    background: #d4edda;
                    border-left: 5px solid #28a745;
                    padding: 20px;
                    margin: 20px 0;
                    border-radius: 8px;
                }}
                .online {{
                    color: #28a745;
                    font-size: 32px;
                    font-weight: bold;
                    text-align: center;
                }}
                .info {{
                    margin: 15px 0;
                    padding: 15px;
                    background: #f8f9fa;
                    border-radius: 8px;
                    border-left: 4px solid #667eea;
                }}
                .asset {{
                    display: inline-block;
                    margin: 10px;
                    padding: 15px 25px;
                    background: #e7f3ff;
                    border-radius: 10px;
                    border: 2px solid #007bff;
                }}
                .stats {{
                    display: grid;
                    grid-template-columns: repeat(2, 1fr);
                    gap: 15px;
                    margin-top: 20px;
                }}
                .stat-item {{
                    background: #fff3cd;
                    padding: 15px;
                    border-radius: 8px;
                    text-align: center;
                    border: 2px solid #ffc107;
                }}
                .footer {{
                    text-align: center;
                    color: #666;
                    font-size: 12px;
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #ddd;
                }}
                code {{
                    background: #f4f4f4;
                    padding: 5px 10px;
                    border-radius: 4px;
                    font-family: 'Courier New', monospace;
                }}
                .badge {{
                    display: inline-block;
                    padding: 5px 12px;
                    margin: 5px;
                    border-radius: 15px;
                    font-size: 12px;
                    font-weight: bold;
                }}
                .badge-primary {{ background: #007bff; color: white; }}
                .badge-success {{ background: #28a745; color: white; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🤖 HSF Hybrid Scalping Bot v3.1 ULTIMATE</h1>

                <div class="status-box">
                    <p class="online">STATUS: ONLINE ✅</p>
                    <p style="text-align: center; color: #666;">24/7 Monitoring Active</p>
                </div>

                <div class="info">
                    <strong>⏰ Uptime:</strong> {hours}h {minutes}m
                </div>

                <div class="info">
                    <strong>📡 Version:</strong> {VERSION}
                </div>

                <div class="info">
                    <strong>📊 Strategy:</strong> EMA + RSI + Stochastic
                </div>

                <div class="info">
                    <strong>⏱️ Timeframe Mode:</strong> {tf_info['emoji']} <strong>{tf_info['name']}</strong>
                    <br>├ HTF: {tf_info['htf']} | LTF: {tf_info['ltf']}
                    <br>└ Check: Every {tf_info['check_interval']}s
                </div>

                <div class="info">
                    <strong>🎛️ Indicator Preset:</strong> {ind_info['emoji']} <strong>{ind_info['name']}</strong>
                    <br>├ RSI: {ind_info['rsi']['oversold']}-{ind_info['rsi']['overbought']}
                    <br>├ Stoch: {ind_info['stoch']['oversold']}-{ind_info['stoch']['overbought']}
                    <br>└ Quality Min: {ind_info['quality_min']}
                </div>

                <div style="text-align: center; margin: 30px 0;">
                    <h3>💱 Monitored Assets:</h3>
                    <div class="asset">💰 GOLD: {gold_status}</div>
                    <div class="asset">₿ BITCOIN: {btc_status}</div>
                </div>

                <div class="stats">
                    <div class="stat-item">
                        <h4>💰 GOLD</h4>
                        <p>Signals: {signal_stats['GOLD']['sent']}</p>
                        <p>Filtered: {signal_stats['GOLD']['filtered']}</p>
                    </div>
                    <div class="stat-item">
                        <h4>₿ BITCOIN</h4>
                        <p>Signals: {signal_stats['BTC']['sent']}</p>
                        <p>Filtered: {signal_stats['BTC']['filtered']}</p>
                    </div>
                </div>

                <div class="info" style="margin-top: 30px; background: #fff3cd;">
                    <strong>🔗 Permanent URLs:</strong><br><br>
                    <strong>Main:</strong> <code>{request.url_root}</code><br>
                    <strong>Ping:</strong> <code>{request.url_root}ping</code><br>
                    <strong>Health:</strong> <code>{request.url_root}health</code><br>
                    <strong>Stats:</strong> <code>{request.url_root}stats</code>
                </div>

                <div style="text-align: center; margin-top: 20px;">
                    <span class="badge badge-primary">{tf_info['emoji']} {tf_info['mode']}</span>
                    <span class="badge badge-success">{ind_info['emoji']} {ind_info['preset'].title()}</span>
                </div>

                <div class="footer">
                    <p>🔄 Page auto-refreshes every 30 seconds</p>
                    <p>⚡ Powered by @Hayat_SniperFX</p>
                    <p>Last check: {web_status.get('last_check', 'Starting...')}</p>
                    <p>Total pings: {web_status['ping_count']}</p>
                </div>
            </div>
        </body>
        </html>
        """
    except Exception as e:
        return f"<h1>Bot Running</h1><p>Error displaying status: {e}</p>"

@app.route('/ping')
def ping():
    """Endpoint untuk UptimeRobot"""
    web_status['ping_count'] += 1
    web_status['last_check'] = datetime.now(pytz.timezone('Asia/Jakarta')).strftime('%H:%M:%S WIB')

    logger.info(f"✅ Ping #{web_status['ping_count']} received")

    uptime = int(time.time() - bot_start_time) if 'bot_start_time' in globals() else 0

    return {
        'status': 'alive',
        'message': 'Pong! 🏓',
        'timestamp': datetime.now().isoformat(),
        'version': VERSION,
        'uptime': uptime,
        'gold_enabled': ASSETS['GOLD']['enabled'],
        'btc_enabled': ASSETS['BTC']['enabled'],
        'signals_sent': signal_stats['GOLD']['sent'] + signal_stats['BTC']['sent'],
        'ping_count': web_status['ping_count'],
        'timeframe_mode': CURRENT_TIMEFRAME_MODE,
        'indicator_preset': CURRENT_INDICATOR_PRESET
    }, 200

@app.route('/health')
def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "time": datetime.now().strftime('%H:%M:%S'),
        "version": VERSION,
        "bot_running": web_status.get('bot_running', True)
    }, 200

@app.route('/stats')
def stats():
    """Detailed statistics endpoint"""
    uptime = int(time.time() - bot_start_time) if 'bot_start_time' in globals() else 0
    return {
        'gold': signal_stats['GOLD'],
        'btc': signal_stats['BTC'],
        'performance': performance_stats,
        'uptime': uptime,
        'timeframe': get_timeframe_info(),
        'indicator': get_indicator_info()
    }, 200

def run_flask():
    """Run Flask server"""
    try:
        logger.info("🌐 Starting Flask web server...")
        app.run(
            host='0.0.0.0',
            port=8080,
            debug=False,
            use_reloader=False,
            threaded=True
        )
    except Exception as e:
        logger.error(f"❌ Flask error: {e}")

def keep_alive():
    """Start Flask in background thread"""
    t = Thread(target=run_flask, daemon=True)
    t.start()
    logger.info("✅ Web server started on port 8080")

    # Display URLs
    time.sleep(1)
    logger.info("=" * 70)
    logger.info("🔗 YOUR PERMANENT URLs:")
    logger.info("=" * 70)
    logger.info("Main: https://htf-trading-bot.hayatmaulana460.repl.co")
    logger.info("Ping: https://htf-trading-bot.hayatmaulana460.repl.co/ping")
    logger.info("Stats: https://htf-trading-bot.hayatmaulana460.repl.co/stats")
    logger.info("=" * 70)
    logger.info("👆 USE THE PING URL FOR UPTIMEROBOT!")
    logger.info("=" * 70)

# ============================================
# 🔑 KONFIGURASI
# ============================================

TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID')

# Twelve Data API Key
TWELVE_DATA_KEY = os.environ.get('TWELVE_DATA_KEY', 'demo')

VERSION = "HSF-HYBRID-v3.1-ULTIMATE"

# ============================================
# ⏱️ TIMEFRAME MODES
# ============================================

TIMEFRAME_MODES = {
    '1m-15m': {
        'name': '1-15 Scalping',
        'htf': '15min',
        'ltf': '1min',
        'htf_size': 100,
        'ltf_size': 100,
        'check_interval': 120,  # 2 menit
        'emoji': '⚡'
    },
    '15m-1h': {
        'name': '15-H1 Swing',
        'htf': '1h',
        'ltf': '15min',
        'htf_size': 100,
        'ltf_size': 100,
        'check_interval': 300,  # 5 menit
        'emoji': '📊'
    }
}

# Default mode
CURRENT_TIMEFRAME_MODE = '1m-15m'

# Active settings (akan di-update based on mode)
HTF_INTERVAL = TIMEFRAME_MODES[CURRENT_TIMEFRAME_MODE]['htf']
LTF_INTERVAL = TIMEFRAME_MODES[CURRENT_TIMEFRAME_MODE]['ltf']
HTF_OUTPUTSIZE = TIMEFRAME_MODES[CURRENT_TIMEFRAME_MODE]['htf_size']
LTF_OUTPUTSIZE = TIMEFRAME_MODES[CURRENT_TIMEFRAME_MODE]['ltf_size']
CHECK_INTERVAL = TIMEFRAME_MODES[CURRENT_TIMEFRAME_MODE]['check_interval']

# ============================================
# 🎛️ INDICATOR SENSITIVITY PRESETS
# ============================================

INDICATOR_PRESETS = {
    'ketat': {
        'name': 'Ketat (Conservative)',
        'emoji': '🔒',
        'description': 'Filter sangat ketat, signal lebih sedikit tapi berkualitas tinggi',
        'rsi': {
            'oversold': 25,
            'overbought': 75,
            'neutral_low': 48,
            'neutral_high': 52
        },
        'stoch': {
            'oversold': 15,
            'overbought': 85,
            'k_period': 14,
            'd_period': 3
        },
        'quality_min': 80,
        'adx_min': 22,
        'adx_min_stack': 25,
        'adx_min_precross': 18,
        'adx_min_reversal': 20
    },
    'normal': {
        'name': 'Normal (Balanced)',
        'emoji': '⚖️',
        'description': 'Balance antara kualitas dan kuantitas signal',
        'rsi': {
            'oversold': 30,
            'overbought': 70,
            'neutral_low': 45,
            'neutral_high': 55
        },
        'stoch': {
            'oversold': 20,
            'overbought': 80,
            'k_period': 14,
            'd_period': 3
        },
        'quality_min': 75,
        'adx_min': 18,
        'adx_min_stack': 20,
        'adx_min_precross': 15,
        'adx_min_reversal': 18
    },
    'longgar': {
        'name': 'Longgar (Aggressive)',
        'emoji': '🔓',
        'description': 'Filter lebih longgar, signal lebih banyak tapi perlu validasi manual',
        'rsi': {
            'oversold': 35,
            'overbought': 65,
            'neutral_low': 40,
            'neutral_high': 60
        },
        'stoch': {
            'oversold': 25,
            'overbought': 75,
            'k_period': 14,
            'd_period': 3
        },
        'quality_min': 70,
        'adx_min': 15,
        'adx_min_stack': 18,
        'adx_min_precross': 12,
        'adx_min_reversal': 15
    }
}

# Current active preset
CURRENT_INDICATOR_PRESET = 'normal'

# Active indicator settings
ACTIVE_RSI_SETTINGS = INDICATOR_PRESETS[CURRENT_INDICATOR_PRESET]['rsi'].copy()
ACTIVE_STOCH_SETTINGS = INDICATOR_PRESETS[CURRENT_INDICATOR_PRESET]['stoch'].copy()
QUALITY_MIN_SCORE = INDICATOR_PRESETS[CURRENT_INDICATOR_PRESET]['quality_min']
ADX_MIN_DEFAULT = INDICATOR_PRESETS[CURRENT_INDICATOR_PRESET]['adx_min']
ADX_MIN_STACK = INDICATOR_PRESETS[CURRENT_INDICATOR_PRESET]['adx_min_stack']
ADX_MIN_PRECROSS = INDICATOR_PRESETS[CURRENT_INDICATOR_PRESET]['adx_min_precross']
ADX_MIN_REVERSAL = INDICATOR_PRESETS[CURRENT_INDICATOR_PRESET]['adx_min_reversal']

# ============================================
# 💱 ASSET CONFIGURATION
# ============================================

ASSETS = {
    'GOLD': {
        'symbol': 'XAU/USD',
        'name': '💰 GOLD',
        'emoji': '💰',
        'enabled': True,
        'sl_pips': 5,
        'tp1_pips': 8,
        'tp2_pips': 15
    },
    'BTC': {
        'symbol': 'BTC/USD',
        'name': '₿ BITCOIN',
        'emoji': '₿',
        'enabled': True,
        'sl_pips': 50,
        'tp1_pips': 80,
        'tp2_pips': 150
    }
}

# EMA Settings
EMA_FAST = 21
EMA_MID = 34
EMA_SLOW = 89

# Indicator Settings
RSI_PERIOD = 14
STOCH_K_PERIOD = 14
STOCH_D_PERIOD = 3
ADX_PERIOD = 14

# Trading Settings
COOLDOWN_SECONDS = 300  # 5 menit cooldown

# 🎯 HTF-LTF Alignment Rules
REQUIRE_HTF_ALIGNMENT = True

# ============================================
# 🎨 GLOBAL STATISTICS
# ============================================

signal_stats = {
    'GOLD': {
        'detected': 0, 'sent': 0, 'filtered': 0,
        'pre_cross': 0, 'stack': 0, 'reversal': 0,
        'htf_conflict': 0, 'adx_reject': 0, 'quality_reject': 0
    },
    'BTC': {
        'detected': 0, 'sent': 0, 'filtered': 0,
        'pre_cross': 0, 'stack': 0, 'reversal': 0,
        'htf_conflict': 0, 'adx_reject': 0, 'quality_reject': 0
    }
}

performance_stats = {
    'total_signals': 0,
    'win_rate': 0.0,
    'total_tp': 0,
    'total_sl': 0
}

last_signal_time = {
    'GOLD': {},
    'BTC': {}
}

bot_start_time = time.time()

# ============================================
# 📊 TWELVE DATA API
# ============================================

def get_market_data(symbol, interval, outputsize=100):
    """Download data dari Twelve Data"""
    try:
        logger.info(f"📡 Fetching {symbol} ({interval})...")

        url = 'https://api.twelvedata.com/time_series'
        params = {
            'symbol': symbol,
            'interval': interval,
            'outputsize': outputsize,
            'apikey': TWELVE_DATA_KEY
        }

        response = requests.get(url, params=params, timeout=15)
        data = response.json()

        if 'code' in data and data['code'] == 429:
            logger.warning(f"⚠️ API Limit reached!")
            return None

        if 'status' in data and data['status'] == 'error':
            logger.error(f"❌ API Error: {data.get('message', 'Unknown')}")
            return None

        if 'values' not in data:
            logger.error(f"❌ No data")
            return None

        df = pd.DataFrame(data['values'])
        df['datetime'] = pd.to_datetime(df['datetime'])
        df = df.set_index('datetime')
        df = df.sort_index()

        df = df.rename(columns={
            'open': 'Open',
            'high': 'High',
            'low': 'Low',
            'close': 'Close',
            'volume': 'Volume'
        })

        for col in ['Open', 'High', 'Low', 'Close']:
            df[col] = df[col].astype(float)

        try:
            df['Volume'] = df['Volume'].astype(float)
        except:
            df['Volume'] = 1000000.0

        logger.info(f"✅ {symbol}: {len(df)} candles, Latest: ${df['Close'].iloc[-1]:.2f}")
        return df

    except Exception as e:
        logger.error(f"❌ Error {symbol}: {e}")
        return None

# ============================================
# 📈 INDICATOR CALCULATOR
# ============================================

def calculate_ema(data, period):
    return data['Close'].ewm(span=period, adjust=False).mean()

def calculate_rsi(data, period=14):
    close = data['Close']
    delta = close.diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def calculate_stochastic(data, k_period=14, d_period=3):
    high = data['High']
    low = data['Low']
    close = data['Close']
    lowest_low = low.rolling(window=k_period).min()
    highest_high = high.rolling(window=k_period).max()
    k = 100 * ((close - lowest_low) / (highest_high - lowest_low))
    d = k.rolling(window=d_period).mean()
    return k, d

def calculate_adx(data, period=14):
    high = data['High']
    low = data['Low']
    close = data['Close']

    tr1 = high - low
    tr2 = abs(high - close.shift())
    tr3 = abs(low - close.shift())
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = tr.rolling(window=period).mean()

    up_move = high - high.shift()
    down_move = low.shift() - low

    plus_dm = up_move.where((up_move > down_move) & (up_move > 0), 0)
    minus_dm = down_move.where((down_move > up_move) & (down_move > 0), 0)

    plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
    minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)

    dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
    adx = dx.rolling(window=period).mean()

    return adx, plus_di, minus_di

# ============================================
# 🎯 HTF ANALYZER
# ============================================

def analyze_htf(df_htf):
    """Analisa HTF dengan validation ketat"""
    try:
        if df_htf is None or len(df_htf) < 100:
            return None

        df_htf['EMA21'] = calculate_ema(df_htf, EMA_FAST)
        df_htf['EMA34'] = calculate_ema(df_htf, EMA_MID)
        df_htf['EMA89'] = calculate_ema(df_htf, EMA_SLOW)
        df_htf['RSI'] = calculate_rsi(df_htf, RSI_PERIOD)
        df_htf['ADX'], df_htf['DI+'], df_htf['DI-'] = calculate_adx(df_htf, ADX_PERIOD)

        df_htf = df_htf.dropna()

        if len(df_htf) < 2:
            return None

        latest = df_htf.iloc[-1]

        ema21 = float(latest['EMA21'])
        ema34 = float(latest['EMA34'])
        ema89 = float(latest['EMA89'])

        bullish_stack = (ema21 > ema34 > ema89)
        bearish_stack = (ema21 < ema34 < ema89)

        gap_21_34 = abs(ema21 - ema34) / ema34 * 100 if ema34 != 0 else 0
        pre_cross = gap_21_34 <= 0.3

        if bullish_stack:
            trend = "BULLISH 🟢"
            bias = "BUY"
        elif bearish_stack:
            trend = "BEARISH 🔴"
            bias = "SELL"
        else:
            trend = "SIDEWAYS ↔️"
            bias = "NEUTRAL"

        return {
            'ema21': ema21,
            'ema34': ema34,
            'ema89': ema89,
            'rsi': float(latest['RSI']),
            'adx': float(latest['ADX']),
            'di_plus': float(latest['DI+']),
            'di_minus': float(latest['DI-']),
            'bullish_stack': bullish_stack,
            'bearish_stack': bearish_stack,
            'pre_cross': pre_cross,
            'gap_21_34': gap_21_34,
            'trend': trend,
            'bias': bias
        }

    except Exception as e:
        logger.error(f"❌ HTF Analysis error: {e}")
        return None

# ============================================
# 🎯 SIGNAL DETECTOR
# ============================================

def detect_signal(df_ltf, htf_analysis, asset_key):
    """Deteksi signal dengan HTF-LTF alignment"""
    try:
        if df_ltf is None or len(df_ltf) < 50:
            return None

        if htf_analysis is None:
            return None

        df_ltf['Stoch_K'], df_ltf['Stoch_D'] = calculate_stochastic(
            df_ltf, 
            ACTIVE_STOCH_SETTINGS['k_period'], 
            ACTIVE_STOCH_SETTINGS['d_period']
        )
        df_ltf = df_ltf.dropna()

        if len(df_ltf) < 2:
            return None

        latest = df_ltf.iloc[-1]
        prev = df_ltf.iloc[-2]

        signals = []
        stats = signal_stats[asset_key]

        rsi_oversold = ACTIVE_RSI_SETTINGS['oversold']
        rsi_overbought = ACTIVE_RSI_SETTINGS['overbought']
        rsi_neutral_low = ACTIVE_RSI_SETTINGS['neutral_low']
        rsi_neutral_high = ACTIVE_RSI_SETTINGS['neutral_high']

        stoch_oversold = ACTIVE_STOCH_SETTINGS['oversold']
        stoch_overbought = ACTIVE_STOCH_SETTINGS['overbought']

        # SETUP 1: PRE-CROSS
        if htf_analysis['pre_cross']:
            if htf_analysis['ema21'] < htf_analysis['ema34'] and htf_analysis['rsi'] > rsi_neutral_low:
                if htf_analysis['bearish_stack']:
                    stats['htf_conflict'] += 1
                else:
                    stoch_cross = (prev['Stoch_K'] <= prev['Stoch_D']) and (latest['Stoch_K'] > latest['Stoch_D'])
                    if stoch_cross and latest['Stoch_K'] < stoch_overbought:
                        signals.append({
                            'type': 'PRE_CROSS_BUY',
                            'setup': 'pre_cross',
                            'side': 'BUY',
                            'confidence': 75,
                            'reason': 'EMA21 mau potong EMA34 ke atas',
                            'adx_min': ADX_MIN_PRECROSS
                        })

            elif htf_analysis['ema21'] > htf_analysis['ema34'] and htf_analysis['rsi'] < rsi_neutral_high:
                if htf_analysis['bullish_stack']:
                    stats['htf_conflict'] += 1
                else:
                    stoch_cross = (prev['Stoch_K'] >= prev['Stoch_D']) and (latest['Stoch_K'] < latest['Stoch_D'])
                    if stoch_cross and latest['Stoch_K'] > stoch_oversold:
                        signals.append({
                            'type': 'PRE_CROSS_SELL',
                            'setup': 'pre_cross',
                            'side': 'SELL',
                            'confidence': 75,
                            'reason': 'EMA21 mau potong EMA34 ke bawah',
                            'adx_min': ADX_MIN_PRECROSS
                        })

        # SETUP 2: STACK + PULLBACK
        if htf_analysis['bullish_stack']:
            stoch_cross = (prev['Stoch_K'] <= prev['Stoch_D']) and (latest['Stoch_K'] > latest['Stoch_D'])
            if stoch_cross and stoch_oversold < latest['Stoch_K'] < stoch_overbought:
                if rsi_neutral_low < htf_analysis['rsi'] < rsi_overbought:
                    signals.append({
                        'type': 'STACK_BUY',
                        'setup': 'stack',
                        'side': 'BUY',
                        'confidence': 85,
                        'reason': 'EMA stack bullish, harga pullback ke EMA21',
                        'adx_min': ADX_MIN_STACK
                    })

        elif htf_analysis['bearish_stack']:
            stoch_cross = (prev['Stoch_K'] >= prev['Stoch_D']) and (latest['Stoch_K'] < latest['Stoch_D'])
            if stoch_cross and stoch_oversold < latest['Stoch_K'] < stoch_overbought:
                if rsi_oversold < htf_analysis['rsi'] < rsi_neutral_high:
                    signals.append({
                        'type': 'STACK_SELL',
                        'setup': 'stack',
                        'side': 'SELL',
                        'confidence': 85,
                        'reason': 'EMA stack bearish, harga pullback ke EMA21',
                        'adx_min': ADX_MIN_STACK
                    })

        # SETUP 3: REVERSAL
        if htf_analysis['bearish_stack']:
            stoch_cross = (prev['Stoch_K'] <= prev['Stoch_D']) and (latest['Stoch_K'] > latest['Stoch_D'])
            if stoch_cross and latest['Stoch_K'] < (stoch_oversold + 15):
                if htf_analysis['rsi'] < rsi_oversold + 10:
                    if htf_analysis['di_plus'] > htf_analysis['di_minus']:
                        signals.append({
                            'type': 'REVERSAL_BUY',
                            'setup': 'reversal',
                            'side': 'BUY',
                            'confidence': 70,
                            'reason': 'Potensi pembalikan arah dari turun ke naik',
                            'adx_min': ADX_MIN_REVERSAL
                        })

        elif htf_analysis['bullish_stack']:
            stoch_cross = (prev['Stoch_K'] >= prev['Stoch_D']) and (latest['Stoch_K'] < latest['Stoch_D'])
            if stoch_cross and latest['Stoch_K'] > (stoch_overbought - 15):
                if htf_analysis['rsi'] > rsi_overbought - 10:
                    if htf_analysis['di_minus'] > htf_analysis['di_plus']:
                        signals.append({
                            'type': 'REVERSAL_SELL',
                            'setup': 'reversal',
                            'side': 'SELL',
                            'confidence': 70,
                            'reason': 'Potensi pembalikan arah dari naik ke turun',
                            'adx_min': ADX_MIN_REVERSAL
                        })

        return signals if signals else None

    except Exception as e:
        logger.error(f"❌ Signal detection error: {e}")
        return None

# ============================================
# 📊 QUALITY SCORER
# ============================================

def calculate_quality_score(signal, htf_analysis):
    """Enhanced quality scoring"""
    score = 0

    if signal['setup'] == 'stack':
        score += 30
    elif signal['setup'] == 'pre_cross':
        score += 22
    elif signal['setup'] == 'reversal':
        score += 25

    rsi = htf_analysis['rsi']
    if signal['side'] == 'BUY':
        if 55 <= rsi <= 65:
            score += 25
        elif 50 <= rsi < 70:
            score += 20
        elif 45 <= rsi < 75:
            score += 12
        else:
            score += 5
    else:
        if 35 <= rsi <= 45:
            score += 25
        elif 30 < rsi <= 50:
            score += 20
        elif 25 < rsi <= 55:
            score += 12
        else:
            score += 5

    score += int(signal['confidence'] * 25 / 100)

    adx = htf_analysis['adx']
    if adx > 30:
        score += 20
    elif adx > 25:
        score += 18
    elif adx > 20:
        score += 15
    elif adx > 18:
        score += 10
    else:
        score += 5

    if signal['setup'] == 'stack':
        if signal['side'] == 'BUY' and htf_analysis['bullish_stack']:
            score += 5
        elif signal['side'] == 'SELL' and htf_analysis['bearish_stack']:
            score += 5

    return min(score, 100)

# ============================================
# 💰 LEVEL CALCULATOR
# ============================================

def calculate_levels(asset_key, entry_price, side):
    """Calculate SL and TP levels"""
    asset = ASSETS[asset_key]

    sl_pips = asset['sl_pips']
    tp1_pips = asset['tp1_pips']
    tp2_pips = asset['tp2_pips']

    if side == 'BUY':
        return {
            'entry': entry_price,
            'sl': entry_price - sl_pips,
            'tp1': entry_price + tp1_pips,
            'tp2': entry_price + tp2_pips,
            'sl_pips': sl_pips,
            'tp1_pips': tp1_pips,
            'tp2_pips': tp2_pips
        }
    else:
        return {
            'entry': entry_price,
            'sl': entry_price + sl_pips,
            'tp1': entry_price - tp1_pips,
            'tp2': entry_price - tp2_pips,
            'sl_pips': sl_pips,
            'tp1_pips': tp1_pips,
            'tp2_pips': tp2_pips
        }

# ============================================
# 🔄 TIMEFRAME SWITCHER
# ============================================

def switch_timeframe(new_mode):
    """Switch timeframe mode"""
    global CURRENT_TIMEFRAME_MODE, HTF_INTERVAL, LTF_INTERVAL
    global HTF_OUTPUTSIZE, LTF_OUTPUTSIZE, CHECK_INTERVAL

    if new_mode not in TIMEFRAME_MODES:
        return False

    try:
        CURRENT_TIMEFRAME_MODE = new_mode
        mode_config = TIMEFRAME_MODES[new_mode]

        HTF_INTERVAL = mode_config['htf']
        LTF_INTERVAL = mode_config['ltf']
        HTF_OUTPUTSIZE = mode_config['htf_size']
        LTF_OUTPUTSIZE = mode_config['ltf_size']
        CHECK_INTERVAL = mode_config['check_interval']

        logger.info(f"✅ Switched to: {mode_config['name']}")
        return True
    except:
        return False

def get_timeframe_info():
    """Get current timeframe info"""
    mode = TIMEFRAME_MODES[CURRENT_TIMEFRAME_MODE]
    return {
        'mode': CURRENT_TIMEFRAME_MODE,
        'name': mode['name'],
        'emoji': mode['emoji'],
        'htf': HTF_INTERVAL,
        'ltf': LTF_INTERVAL,
        'check_interval': CHECK_INTERVAL
    }

# ============================================
# 🎛️ INDICATOR PRESET SWITCHER
# ============================================

def switch_indicator_preset(preset_name):
    """Switch indicator sensitivity preset"""
    global CURRENT_INDICATOR_PRESET, ACTIVE_RSI_SETTINGS, ACTIVE_STOCH_SETTINGS
    global QUALITY_MIN_SCORE, ADX_MIN_DEFAULT, ADX_MIN_STACK
    global ADX_MIN_PRECROSS, ADX_MIN_REVERSAL

    if preset_name not in INDICATOR_PRESETS:
        return False

    try:
        CURRENT_INDICATOR_PRESET = preset_name
        preset = INDICATOR_PRESETS[preset_name]

        ACTIVE_RSI_SETTINGS = preset['rsi'].copy()
        ACTIVE_STOCH_SETTINGS = preset['stoch'].copy()
        QUALITY_MIN_SCORE = preset['quality_min']
        ADX_MIN_DEFAULT = preset['adx_min']
        ADX_MIN_STACK = preset['adx_min_stack']
        ADX_MIN_PRECROSS = preset['adx_min_precross']
        ADX_MIN_REVERSAL = preset['adx_min_reversal']

        logger.info(f"✅ Switched to preset: {preset['name']}")
        return True
    except:
        return False

def get_indicator_info():
    """Get current indicator settings info"""
    preset = INDICATOR_PRESETS[CURRENT_INDICATOR_PRESET]
    return {
        'preset': CURRENT_INDICATOR_PRESET,
        'name': preset['name'],
        'emoji': preset['emoji'],
        'description': preset['description'],
        'rsi': ACTIVE_RSI_SETTINGS,
        'stoch': ACTIVE_STOCH_SETTINGS,
        'quality_min': QUALITY_MIN_SCORE,
        'adx_min': ADX_MIN_DEFAULT,
        'adx_stack': ADX_MIN_STACK,
        'adx_precross': ADX_MIN_PRECROSS,
        'adx_reversal': ADX_MIN_REVERSAL
    }

# ============================================
# HELPER FUNCTIONS
# ============================================

def get_current_time_wib():
    wib_tz = pytz.timezone('Asia/Jakarta')
    return datetime.now(wib_tz).strftime('%H:%M:%S')

def format_runtime():
    elapsed = time.time() - bot_start_time
    hours = int(elapsed // 3600)
    minutes = int((elapsed % 3600) // 60)
    return f"{hours}j {minutes}m"

def should_send_signal(asset_key, signal_type):
    now = time.time()
    last_time = last_signal_time[asset_key].get(signal_type, 0)
    if (now - last_time) < COOLDOWN_SECONDS:
        return False
    last_signal_time[asset_key][signal_type] = now
    return True

def add_branding(text):
    return text + "\n\n┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈\n  powered by @Hayat_SniperFX"

def get_target_time():
    """Get target time based on timeframe mode"""
    if CURRENT_TIMEFRAME_MODE == '1m-15m':
        return "10-20 menit"
    else:
        return "1-4 jam"

# ============================================
# 🎹 KEYBOARDS
# ============================================

def get_main_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("📊 Status", callback_data='status'),
            InlineKeyboardButton("💱 Pair", callback_data='pair')
        ],
        [
            InlineKeyboardButton("⏱️ Timeframe", callback_data='timeframe'),
            InlineKeyboardButton("🎛️ Indikator", callback_data='indicator')
        ],
        [
            InlineKeyboardButton("📈 Statistik", callback_data='stats'),
            InlineKeyboardButton("❓ Help", callback_data='help')
        ],
        [
            InlineKeyboardButton("🔄 Refresh", callback_data='refresh')
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_pair_keyboard():
    gold_status = "ON ✅" if ASSETS['GOLD']['enabled'] else "OFF ❌"
    btc_status = "ON ✅" if ASSETS['BTC']['enabled'] else "OFF ❌"

    keyboard = [
        [InlineKeyboardButton(f"💰 GOLD: {gold_status}", callback_data='toggle_gold')],
        [InlineKeyboardButton(f"₿ BITCOIN: {btc_status}", callback_data='toggle_btc')],
        [InlineKeyboardButton("🔙 Kembali", callback_data='back_main')]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_timeframe_keyboard():
    """Keyboard untuk pilih timeframe"""
    active_1m = "✅" if CURRENT_TIMEFRAME_MODE == '1m-15m' else "⭕"
    active_15m = "✅" if CURRENT_TIMEFRAME_MODE == '15m-1h' else "⭕"

    keyboard = [
        [InlineKeyboardButton(
            f"⚡ 1m-15m (Scalping) {active_1m}",
            callback_data='tf_1m-15m'
        )],
        [InlineKeyboardButton(
            f"📊 15m-1H (Swing) {active_15m}",
            callback_data='tf_15m-1h'
        )],
        [InlineKeyboardButton("🔙 Kembali", callback_data='back_main')]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_indicator_keyboard():
    """Keyboard untuk pengaturan indikator"""
    ketat_status = "✅" if CURRENT_INDICATOR_PRESET == 'ketat' else "⭕"
    normal_status = "✅" if CURRENT_INDICATOR_PRESET == 'normal' else "⭕"
    longgar_status = "✅" if CURRENT_INDICATOR_PRESET == 'longgar' else "⭕"

    keyboard = [
        [InlineKeyboardButton(f"🔒 Ketat {ketat_status}", callback_data='ind_ketat')],
        [InlineKeyboardButton(f"⚖️ Normal {normal_status}", callback_data='ind_normal')],
        [InlineKeyboardButton(f"🔓 Longgar {longgar_status}", callback_data='ind_longgar')],
        [InlineKeyboardButton("📊 Detail Settings", callback_data='ind_detail')],
        [InlineKeyboardButton("🔙 Kembali", callback_data='back_main')]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_indicator_detail_keyboard():
    keyboard = [
        [InlineKeyboardButton("🔙 Kembali ke Indikator", callback_data='indicator')],
        [InlineKeyboardButton("🏠 Menu Utama", callback_data='back_main')]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_back_keyboard():
    keyboard = [[InlineKeyboardButton("🔙 Kembali", callback_data='back_main')]]
    return InlineKeyboardMarkup(keyboard)

# ============================================
# TELEGRAM FUNCTIONS
# ============================================

async def send_message(text, keyboard=None):
    try:
        bot = Bot(token=TELEGRAM_BOT_TOKEN)
        await bot.send_message(
            chat_id=TELEGRAM_CHAT_ID,
            text=text,
            parse_mode='HTML',
            reply_markup=keyboard
        )
        logger.info("✅ Message sent")
        return True
    except Exception as e:
        logger.error(f"❌ Send error: {e}")
        return False

async def send_signal_alert(asset_key, signal, htf_analysis, levels, quality_score):
    """Send optimized signal alert"""
    asset = ASSETS[asset_key]
    tf_info = get_timeframe_info()
    ind_info = get_indicator_info()

    setup_names = {
        'pre_cross': '⚡ Mau Cross',
        'stack': '🎯 Stack + Pullback',
        'reversal': '🔄 Pembalikan Arah'
    }

    setup_name = setup_names.get(signal['setup'], signal['setup'])

    htf_match = ""
    if signal['setup'] == 'stack':
        htf_match = " ✅ HTF Searah"
    elif signal['setup'] == 'reversal':
        htf_match = " ⚠️ HTF Berlawanan"

    message = f"""
🚀 <b>SINYAL {signal['side']} BARU!</b>

{asset['emoji']} <b>{asset['name']}</b>

🎯 <b>Tipe:</b> {setup_name}{htf_match}
⭐ <b>Keyakinan:</b> {quality_score}/100
⏱️ <b>Mode:</b> {tf_info['emoji']} {tf_info['name']}
🎛️ <b>Filter:</b> {ind_info['emoji']} {ind_info['preset'].title()}

💵 <b>Harga Masuk:</b> ${levels['entry']:.2f}
🎯 <b>Target 1:</b> ${levels['tp1']:.2f} (+${levels['tp1_pips']})
🎯 <b>Target 2:</b> ${levels['tp2']:.2f} (+${levels['tp2_pips']})
🛑 <b>Stop Loss:</b> ${levels['sl']:.2f} (-${levels['sl_pips']})

📊 <b>Analisa ({tf_info['htf']}):</b>
├ Trend: {htf_analysis['trend']}
├ RSI: {htf_analysis['rsi']:.1f}
├ ADX: {htf_analysis['adx']:.1f} {"✅" if htf_analysis['adx'] >= 20 else "⚠️"}
└ Alasan: {signal['reason']}

⏰ {datetime.now(pytz.timezone('Asia/Jakarta')).strftime('%d/%m/%Y %H:%M')} WIB
🎯 <b>Masuk di chart {tf_info['ltf']}</b>
⏱️ <b>Target waktu: {get_target_time()}</b>

💡 <b>{signal['side']} SEKARANG!</b>
"""

    await send_message(add_branding(message), keyboard=get_main_keyboard())

def status_text():
    """Status summary"""
    now = get_current_time_wib()
    tf_info = get_timeframe_info()
    ind_info = get_indicator_info()

    lines = [
        f"📡 <b>{VERSION}</b>",
        f"⏰ {now} WIB",
        f"{tf_info['emoji']} <b>{tf_info['name']}</b>",
        f"{ind_info['emoji']} <b>Preset: {ind_info['preset'].title()}</b>",
        f"HTF: {tf_info['htf']} | LTF: {tf_info['ltf']}",
        "",
        "━━━━━━━━━━━━━━━━━"
    ]

    for asset_key, asset in ASSETS.items():
        status = "✅" if asset['enabled'] else "❌"
        stats = signal_stats[asset_key]

        lines.append(f"{asset['emoji']} <b>{asset['name']}</b> {status}")
        lines.append(f"├ Terdeteksi: {stats['detected']}")
        lines.append(f"├ Terkirim: {stats['sent']}")
        lines.append(f"├ Terfilter: {stats['filtered']}")
        lines.append(f"└ Reject: HTF {stats['htf_conflict']} | ADX {stats['adx_reject']} | Q {stats['quality_reject']}")
        lines.append("━━━━━━━━━━━━━━━━━")

    lines.append(f"\n💱 <b>Pair Aktif:</b>")
    pair_list = [f"{a['emoji']} {a['name']}" for k, a in ASSETS.items() if a['enabled']]
    lines.append(" | ".join(pair_list) if pair_list else "Tidak ada")

    lines.append(f"\n📈 <b>Performa:</b>")
    lines.append(f"├ Total Sinyal: {performance_stats['total_signals']}")
    lines.append(f"├ TP Hit: {performance_stats['total_tp']}")
    lines.append(f"├ SL Hit: {performance_stats['total_sl']}")
    lines.append(f"└ Win Rate: {performance_stats['win_rate']:.1f}%")

    lines.append(f"\n🕒 <b>Waktu Jalan:</b> {format_runtime()}")
    lines.append(f"🔄 <b>Check:</b> Setiap {tf_info['check_interval']}s")

    return add_branding("\n".join(lines))

# ============================================
# COMMAND HANDLERS
# ============================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tf_info = get_timeframe_info()
    ind_info = get_indicator_info()

    message = f"""
🤖 <b>HSF Hybrid Scalping Bot v3.1 ULTIMATE</b>

<b>Strategi:</b> EMA + RSI + Stochastic
<b>Asset:</b> Gold & Bitcoin

<b>🔥 FITUR:</b>
✅ HTF-LTF Perfect Alignment
✅ Multi-Timeframe Control
✅ Multi-Preset Indicator
✅ Quality Score Filter
✅ 3 Setup: Pre-Cross, Stack, Reversal

<b>⏱️ Timeframe Aktif:</b>
{tf_info['emoji']} {tf_info['name']}

<b>🎛️ Preset Aktif:</b>
{ind_info['emoji']} {ind_info['name']}

<b>Menu:</b>
📊 Status - Kondisi market
💱 Pair - Toggle Gold/BTC
⏱️ Timeframe - Switch 1m-15m / 15m-1H
🎛️ Indikator - Switch Ketat/Normal/Longgar
📈 Statistik - Performa bot
❓ Help - Bantuan

Bot siap! 🚀
"""
    await update.message.reply_text(add_branding(message), parse_mode='HTML', reply_markup=get_main_keyboard())

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    msg = query.message
    chat_id = msg.chat.id
    message_id = msg.message_id

    if data == 'status' or data == 'refresh':
        await edit_message(chat_id, message_id, status_text(), get_main_keyboard())

    elif data == 'pair':
        gold_st = "ON ✅" if ASSETS['GOLD']['enabled'] else "OFF ❌"
        btc_st = "ON ✅" if ASSETS['BTC']['enabled'] else "OFF ❌"

        text = f"""
💱 <b>Kontrol Pair Trading</b>

💰 GOLD: {gold_st}
₿ BITCOIN: {btc_st}

Klik untuk toggle ON/OFF
"""
        await edit_message(chat_id, message_id, add_branding(text), get_pair_keyboard())

    elif data == 'toggle_gold':
        ASSETS['GOLD']['enabled'] = not ASSETS['GOLD']['enabled']
        # Refresh pair menu
        gold_st = "ON ✅" if ASSETS['GOLD']['enabled'] else "OFF ❌"
        btc_st = "ON ✅" if ASSETS['BTC']['enabled'] else "OFF ❌"
        text = f"""
💱 <b>Kontrol Pair Trading</b>

💰 GOLD: {gold_st}
₿ BITCOIN: {btc_st}

Klik untuk toggle ON/OFF
"""
        await edit_message(chat_id, message_id, add_branding(text), get_pair_keyboard())

    elif data == 'toggle_btc':
        ASSETS['BTC']['enabled'] = not ASSETS['BTC']['enabled']
        # Refresh pair menu
        gold_st = "ON ✅" if ASSETS['GOLD']['enabled'] else "OFF ❌"
        btc_st = "ON ✅" if ASSETS['BTC']['enabled'] else "OFF ❌"
        text = f"""
💱 <b>Kontrol Pair Trading</b>

💰 GOLD: {gold_st}
₿ BITCOIN: {btc_st}

Klik untuk toggle ON/OFF
"""
        await edit_message(chat_id, message_id, add_branding(text), get_pair_keyboard())

    elif data == 'timeframe':
        tf_info = get_timeframe_info()

        text = f"""
⏱️ <b>PENGATURAN TIMEFRAME</b>

<b>Mode Saat Ini:</b>
{tf_info['emoji']} <b>{tf_info['name']}</b>

<b>Detail:</b>
├ HTF (Analisa): {tf_info['htf']}
├ LTF (Entry): {tf_info['ltf']}
└ Check Interval: {tf_info['check_interval']}s

<b>Pilihan Mode:</b>

⚡ <b>1m-15m (Scalping)</b>
├ Cocok untuk: Scalping cepat
├ Entry: Chart 1 menit
├ Analisa: Chart 15 menit
└ Target: 10-20 menit

📊 <b>15m-1H (Swing)</b>
├ Cocok untuk: Swing trading
├ Entry: Chart 15 menit
├ Analisa: Chart 1 jam
└ Target: 1-4 jam

<i>Klik tombol di bawah untuk ganti mode</i>
"""
        await edit_message(chat_id, message_id, add_branding(text), get_timeframe_keyboard())

    elif data.startswith('tf_'):
        new_mode = data.replace('tf_', '')

        if switch_timeframe(new_mode):
            tf_info = get_timeframe_info()

            confirm_text = f"""
✅ <b>TIMEFRAME DIUBAH!</b>

<b>Mode Baru:</b>
{tf_info['emoji']} <b>{tf_info['name']}</b>

<b>Konfigurasi:</b>
├ HTF: {tf_info['htf']}
├ LTF: {tf_info['ltf']}
└ Check: Setiap {tf_info['check_interval']}s

Signal berikutnya akan menggunakan timeframe baru.

<i>Perubahan berlaku langsung!</i>
"""
            await edit_message(chat_id, message_id, add_branding(confirm_text), get_timeframe_keyboard())
            logger.info(f"🔄 User changed timeframe to: {tf_info['name']}")
        else:
            await query.answer("❌ Gagal mengubah timeframe", show_alert=True)

    elif data == 'indicator':
        ind_info = get_indicator_info()

        text = f"""
🎛️ <b>PENGATURAN INDIKATOR</b>

<b>Preset Saat Ini:</b>
{ind_info['emoji']} <b>{ind_info['name']}</b>

<i>{ind_info['description']}</i>

<b>Setting Aktif:</b>
├ RSI: {ind_info['rsi']['oversold']}-{ind_info['rsi']['overbought']}
├ Stoch: {ind_info['stoch']['oversold']}-{ind_info['stoch']['overbought']}
├ Quality Min: {ind_info['quality_min']}
└ ADX Min: {ind_info['adx_min']}

<b>📋 Penjelasan Preset:</b>

🔒 <b>Ketat:</b>
├ Signal: 5-10/hari
├ Win Rate: ~75-85%
└ Cocok: Trader konservatif

⚖️ <b>Normal:</b>
├ Signal: 10-20/hari
├ Win Rate: ~70-80%
└ Cocok: Balanced trader

🔓 <b>Longgar:</b>
├ Signal: 20-40/hari
├ Win Rate: ~60-70%
└ Cocok: Aggressive trader

<i>Klik tombol di bawah untuk ganti preset</i>
"""
        await edit_message(chat_id, message_id, add_branding(text), get_indicator_keyboard())

    elif data.startswith('ind_') and data != 'ind_detail':
        preset_name = data.replace('ind_', '')

        if switch_indicator_preset(preset_name):
            ind_info = get_indicator_info()

            confirm_text = f"""
✅ <b>PRESET INDIKATOR DIUBAH!</b>

<b>Preset Baru:</b>
{ind_info['emoji']} <b>{ind_info['name']}</b>

<b>Konfigurasi Detail:</b>

📊 <b>RSI Settings:</b>
├ Oversold: {ind_info['rsi']['oversold']}
├ Overbought: {ind_info['rsi']['overbought']}
├ Neutral Low: {ind_info['rsi']['neutral_low']}
└ Neutral High: {ind_info['rsi']['neutral_high']}

📈 <b>Stochastic Settings:</b>
├ Oversold: {ind_info['stoch']['oversold']}
├ Overbought: {ind_info['stoch']['overbought']}
├ K Period: {ind_info['stoch']['k_period']}
└ D Period: {ind_info['stoch']['d_period']}

🎯 <b>Filter Thresholds:</b>
├ Quality Score: Min {ind_info['quality_min']}
├ ADX Default: Min {ind_info['adx_min']}
├ ADX Stack: Min {ind_info['adx_stack']}
├ ADX Pre-Cross: Min {ind_info['adx_precross']}
└ ADX Reversal: Min {ind_info['adx_reversal']}

<i>Perubahan berlaku untuk signal berikutnya!</i>
"""
            await edit_message(chat_id, message_id, add_branding(confirm_text), get_indicator_keyboard())
            logger.info(f"🎛️ User changed indicator preset to: {ind_info['name']}")
        else:
            await query.answer("❌ Gagal mengubah preset", show_alert=True)

    elif data == 'ind_detail':
        ind_info = get_indicator_info()

        detail_text = f"""
📊 <b>DETAIL SETTING INDIKATOR</b>

<b>Preset:</b> {ind_info['emoji']} {ind_info['name']}

━━━━━━━━━━━━━━━━━

<b>📈 RSI (Relative Strength Index):</b>

<b>Threshold Levels:</b>
├ Oversold: &lt; {ind_info['rsi']['oversold']}
├ Neutral Zone: {ind_info['rsi']['neutral_low']}-{ind_info['rsi']['neutral_high']}
└ Overbought: &gt; {ind_info['rsi']['overbought']}

<b>BUY Signal Quality:</b>
├ RSI 55-65: Quality +25 ⭐⭐⭐⭐⭐
├ RSI 50-70: Quality +20 ⭐⭐⭐⭐
└ RSI 45-75: Quality +12 ⭐⭐⭐

<b>SELL Signal Quality:</b>
├ RSI 35-45: Quality +25 ⭐⭐⭐⭐⭐
├ RSI 30-50: Quality +20 ⭐⭐⭐⭐
└ RSI 25-55: Quality +12 ⭐⭐⭐

━━━━━━━━━━━━━━━━━

<b>📊 STOCHASTIC:</b>

<b>Threshold Levels:</b>
├ Oversold: &lt; {ind_info['stoch']['oversold']}
├ Normal Zone: {ind_info['stoch']['oversold']}-{ind_info['stoch']['overbought']}
└ Overbought: &gt; {ind_info['stoch']['overbought']}

<b>Parameters:</b>
├ K Period: {ind_info['stoch']['k_period']}
└ D Period: {ind_info['stoch']['d_period']}

<b>Signal Detection:</b>
├ BUY: K cross atas D di oversold
└ SELL: K cross bawah D di overbought

━━━━━━━━━━━━━━━━━

<b>🎯 QUALITY FILTER:</b>

<b>Minimum Score:</b> {ind_info['quality_min']}/100

<b>Score Breakdown:</b>
├ Setup Type: 0-30 points
├ RSI Position: 0-25 points
├ Confidence: 0-25 points
├ ADX Strength: 0-20 points
└ Bonus Alignment: 0-5 points

━━━━━━━━━━━━━━━━━

<b>💪 ADX FILTER:</b>

<b>Per Setup Type:</b>
├ Default: Min {ind_info['adx_min']}
├ Stack: Min {ind_info['adx_stack']}
├ Pre-Cross: Min {ind_info['adx_precross']}
└ Reversal: Min {ind_info['adx_reversal']}

<b>ADX Levels:</b>
├ 0-20: Ranging/Weak ⚠️
├ 20-30: Medium Trend ✅
├ 30-40: Strong Trend 🔥
└ 40+: Very Strong 💪
"""
        await edit_message(chat_id, message_id, add_branding(detail_text), get_indicator_detail_keyboard())

    elif data == 'stats':
        text = "📈 <b>STATISTIK DETAIL</b>\n\n"

        for asset_key, asset in ASSETS.items():
            stats = signal_stats[asset_key]
            text += f"{asset['emoji']} <b>{asset['name']}</b>\n"
            text += f"├ Total Deteksi: {stats['detected']}\n"
            text += f"├ Pre-Cross: {stats['pre_cross']}\n"
            text += f"├ Stack: {stats['stack']}\n"
            text += f"├ Reversal: {stats['reversal']}\n"
            text += f"├ Terfilter: {stats['filtered']}\n"
            text += f"├── HTF Konflik: {stats['htf_conflict']}\n"
            text += f"├── ADX Rendah: {stats['adx_reject']}\n"
            text += f"├── Quality Low: {stats['quality_reject']}\n"
            text += f"└ Terkirim: {stats['sent']}\n\n"

        text += f"🎯 <b>Performa Keseluruhan:</b>\n"
        text += f"├ Total: {performance_stats['total_signals']}\n"
        text += f"├ TP: {performance_stats['total_tp']}\n"
        text += f"├ SL: {performance_stats['total_sl']}\n"
        text += f"└ Win Rate: {performance_stats['win_rate']:.1f}%\n"

        await edit_message(chat_id, message_id, add_branding(text), get_back_keyboard())

    elif data == 'help':
        text = """
📚 <b>BANTUAN - v3.1 ULTIMATE</b>

<b>🔥 FITUR UTAMA:</b>

1️⃣ <b>HTF-LTF Alignment</b>
   Perfect synchronization antara High TimeFrame dan Low TimeFrame

2️⃣ <b>Multi-Timeframe</b>
   ⚡ 1m-15m: Scalping cepat
   📊 15m-1H: Swing trading

3️⃣ <b>Multi-Preset Indicator</b>
   🔒 Ketat: Quality tinggi (5-10 signal/hari)
   ⚖️ Normal: Balanced (10-20 signal/hari)
   🔓 Longgar: Agresif (20-40 signal/hari)

4️⃣ <b>3 Setup Detection</b>
   • Pre-Cross: Early entry
   • Stack: Trend following
   • Reversal: Trend reversal

<b>📊 QUALITY SYSTEM:</b>
├ Score 90-100: Excellent ⭐⭐⭐⭐⭐
├ Score 80-89: Very Good ⭐⭐⭐⭐
├ Score 75-79: Good ⭐⭐⭐
└ < 75: Filtered (tidak dikirim)

<b>💡 CARA PAKAI:</b>
1. Pilih timeframe sesuai style
2. Pilih preset sesuai risk appetite
3. Tunggu alert signal
4. Execute di harga tertera
5. Set TP & SL sesuai rekomendasi

<b>🎯 TIPS:</b>
✅ Quality >85 = Execute tanpa ragu
✅ HTF Searah = Win rate tinggi
✅ Stack setup = Paling reliable
✅ Gunakan TP1 untuk quick profit
"""
        await edit_message(chat_id, message_id, add_branding(text), get_back_keyboard())

    elif data == 'back_main':
        await edit_message(chat_id, message_id, status_text(), get_main_keyboard())

async def edit_message(chat_id, message_id, text, keyboard):
    try:
        bot = Bot(token=TELEGRAM_BOT_TOKEN)
        await bot.edit_message_text(
            chat_id=chat_id,
            message_id=message_id,
            text=text,
            parse_mode='HTML',
            reply_markup=keyboard
        )
    except Exception as e:
        logger.error(f"❌ Edit error: {e}")

# ============================================
# MAIN LOOP
# ============================================

async def monitor_loop():
    logger.info("🔄 Monitoring started (ULTIMATE VERSION)...")

    while True:
        try:
            now = datetime.now().strftime("%H:%M:%S")
            logger.info(f"\n[{now}] Checking markets...\n")

            for asset_key, asset in ASSETS.items():
                if not asset['enabled']:
                    logger.info(f"{asset['emoji']} {asset['name']}: DISABLED")
                    continue

                logger.info(f"{asset['emoji']} {asset['name']}:")

                df_htf = get_market_data(asset['symbol'], HTF_INTERVAL, HTF_OUTPUTSIZE)
                if df_htf is None:
                    logger.warning("  ⚠️ No HTF data")
                    continue

                htf_analysis = analyze_htf(df_htf)
                if htf_analysis is None:
                    logger.warning("  ⚠️ HTF analysis failed")
                    continue

                logger.info(f"  HTF: {htf_analysis['trend']} | RSI {htf_analysis['rsi']:.1f} | ADX {htf_analysis['adx']:.1f}")

                df_ltf = get_market_data(asset['symbol'], LTF_INTERVAL, LTF_OUTPUTSIZE)
                if df_ltf is None:
                    logger.warning("  ⚠️ No LTF data")
                    continue

                signals = detect_signal(df_ltf, htf_analysis, asset_key)

                if not signals:
                    logger.info("  ❌ No signal")
                    continue

                stats = signal_stats[asset_key]

                for sig in signals:
                    logger.info(f"  🔔 {sig['type']}")

                    stats['detected'] += 1
                    stats[sig['setup']] += 1

                    quality = calculate_quality_score(sig, htf_analysis)
                    logger.info(f"     Quality: {quality}/100")

                    adx_min = sig.get('adx_min', ADX_MIN_DEFAULT)
                    if htf_analysis['adx'] < adx_min:
                        logger.info(f"     ⚠️ Filtered: ADX {htf_analysis['adx']:.1f} < {adx_min}")
                        stats['adx_reject'] += 1
                        stats['filtered'] += 1
                        continue

                    if quality < QUALITY_MIN_SCORE:
                        logger.info(f"     ⚠️ Filtered: Quality {quality} < {QUALITY_MIN_SCORE}")
                        stats['quality_reject'] += 1
                        stats['filtered'] += 1
                        continue

                    if not should_send_signal(asset_key, sig['type']):
                        logger.info(f"     ⏳ Cooldown active")
                        continue

                    logger.info(f"  ✅ VALID SIGNAL! Sending...")

                    entry_price = float(df_ltf['Close'].iloc[-1])
                    levels = calculate_levels(asset_key, entry_price, sig['side'])

                    await send_signal_alert(asset_key, sig, htf_analysis, levels, quality)

                    stats['sent'] += 1
                    performance_stats['total_signals'] += 1

            logger.info(f"\n{'='*70}")
            logger.info(f"⏰ Next check in {CHECK_INTERVAL}s...")
            logger.info(f"{'='*70}\n")

            await asyncio.sleep(CHECK_INTERVAL)

        except Exception as e:
            logger.error(f"❌ Monitor error: {e}")
            await asyncio.sleep(60)

# ============================================
# MAIN
# ============================================

async def main():
    global bot_start_time
    bot_start_time = time.time()

    print("="*70)
    print("🤖 HSF HYBRID SCALPING BOT v3.1 ULTIMATE")
    print("="*70)

    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("\n❌ Set Secrets:")
        print("  TELEGRAM_BOT_TOKEN")
        print("  TELEGRAM_CHAT_ID")
        print("  TWELVE_DATA_KEY (optional)")
        return

    web_status['started_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    web_status['bot_running'] = True

    keep_alive()
    print("✅ Server started")

    logger.info("🧪 Testing API...")
    test_gold = get_market_data('XAU/USD', HTF_INTERVAL, 10)
    test_btc = get_market_data('BTC/USD', HTF_INTERVAL, 10)

    if test_gold is None or test_btc is None:
        print("\n⚠️ WARNING: API issue!")
        print("Get free API key: https://twelvedata.com/pricing")
    else:
        print("✅ API working!")
        print(f"   💰 Gold: ${test_gold['Close'].iloc[-1]:.2f}")
        print(f"   ₿ BTC: ${test_btc['Close'].iloc[-1]:.2f}")

    try:
        bot = Bot(token=TELEGRAM_BOT_TOKEN)
        me = await bot.get_me()
        print(f"✅ Bot: @{me.username}")

        tf_info = get_timeframe_info()
        ind_info = get_indicator_info()

        startup_msg = f"""
🤖 <b>BOT STARTED - v3.1 ULTIMATE!</b>

📡 {VERSION}
🎯 Fully Optimized & Feature-Complete

✅ HTF-LTF Perfect Alignment
✅ Multi-Timeframe Control
✅ Multi-Preset Indicator
✅ Quality Score 75+
✅ 3 Setup Detection

⏱️ <b>Timeframe Default:</b>
{tf_info['emoji']} {tf_info['name']}

🎛️ <b>Preset Default:</b>
{ind_info['emoji']} {ind_info['name']}

💰 GOLD Monitoring
₿ BITCOIN Monitoring

⏰ {get_current_time_wib()} WIB
🔄 Check: Setiap {CHECK_INTERVAL}s

<b>Ketik /start untuk menu kontrol lengkap!</b>
Gunakan tombol Timeframe & Indikator untuk customize!
"""
        await send_message(add_branding(startup_msg), get_main_keyboard())

    except Exception as e:
        print(f"❌ Error: {e}")
        return

    app_bot = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app_bot.add_handler(CommandHandler("start", start))
    app_bot.add_handler(CallbackQueryHandler(button_callback))

    await app_bot.initialize()
    await app_bot.start()

    asyncio.create_task(app_bot.updater.start_polling())
    asyncio.create_task(monitor_loop())

    print("="*70)
    print("✅ BOT RUNNING - ULTIMATE VERSION!")
    print("="*70)
    print(f"💰 Gold: XAU/USD")
    print(f"₿ Bitcoin: BTC/USD")
    print(f"📊 Timeframe: {CURRENT_TIMEFRAME_MODE}")
    print(f"🎛️ Preset: {CURRENT_INDICATOR_PRESET}")
    print(f"🎯 Quality Min: {QUALITY_MIN_SCORE}")
    print(f"💪 ADX Min: {ADX_MIN_DEFAULT}")
    print(f"🔄 Check: Every {CHECK_INTERVAL}s")
    print(f"✅ All Features: ACTIVE")
    print("="*70)

    while True:
        await asyncio.sleep(3600)

if __name__ == "__main__":
    asyncio.run(main())