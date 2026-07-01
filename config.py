"""
Configuration module for MultiAPI Dashboard.

Centralizes all API endpoints, timeouts, directory paths,
ANSI color codes, and application settings.
"""

import os

# ============================================================
# Application Info
# ============================================================
APP_NAME = "MultiAPI Dashboard"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Ashwa"

# ============================================================
# Directory Paths
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXPORTS_DIR = os.path.join(BASE_DIR, "exports")
LOGS_DIR = os.path.join(BASE_DIR, "logs")
DATA_DIR = os.path.join(BASE_DIR, "data")
SCREENSHOTS_DIR = os.path.join(BASE_DIR, "screenshots")

# Create required directories
for directory in [EXPORTS_DIR, LOGS_DIR, DATA_DIR, SCREENSHOTS_DIR]:
    os.makedirs(directory, exist_ok=True)

# ============================================================
# API Configuration
# ============================================================

# Weather API (wttr.in — no key required)
WEATHER_API_URL = "https://wttr.in/{city}?format=j1"

# Crypto API (CoinGecko — no key required)
CRYPTO_API_BASE = "https://api.coingecko.com/api/v3"
CRYPTO_COINS_LIST_URL = f"{CRYPTO_API_BASE}/coins/list"
CRYPTO_COIN_URL = f"{CRYPTO_API_BASE}/coins/{{coin_id}}"

# News API (NewsData.io — free key, no credit card)
# Register at https://newsdata.io to get your free API key
NEWS_API_KEY = ""  # <-- Paste your free NewsData.io API key here
NEWS_API_URL = "https://newsdata.io/api/1/latest"

# News Fallback (Google News RSS — no key required)
NEWS_RSS_URL = "https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"

# ============================================================
# Request Settings
# ============================================================
REQUEST_TIMEOUT = 10          # seconds
MAX_RETRIES = 3               # retry attempts on failure
RETRY_BACKOFF = 1.5           # exponential backoff multiplier
CACHE_TTL = 300               # cache time-to-live in seconds (5 min)

# ============================================================
# User Agent
# ============================================================
USER_AGENT = f"{APP_NAME}/{APP_VERSION} (Python CLI Dashboard)"

# ============================================================
# Display Settings
# ============================================================
NEWS_ARTICLE_COUNT = 5        # number of articles to display
MAX_DESCRIPTION_LENGTH = 200  # truncate long descriptions

# ============================================================
# ANSI Color Codes
# ============================================================
class Colors:
    """ANSI escape codes for terminal coloring."""

    # Reset
    RESET = "\033[0m"

    # Regular colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"

    # Bright colors
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"

    # Styles
    BOLD = "\033[1m"
    DIM = "\033[2m"
    UNDERLINE = "\033[4m"

    # Background colors
    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"
    BG_WHITE = "\033[47m"


# ============================================================
# Enable ANSI colors on Windows
# ============================================================
def enable_windows_ansi() -> None:
    """Enable ANSI escape code processing on Windows 10+."""
    if os.name == "nt":
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            # Enable ENABLE_VIRTUAL_TERMINAL_PROCESSING
            kernel32.SetConsoleMode(
                kernel32.GetStdHandle(-11), 7
            )
        except Exception:
            pass  # Silently fail on older Windows


enable_windows_ansi()
