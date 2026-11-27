import os
import sys
import csv
import io
import json
import sqlite3
import urllib.parse
from pathlib import Path
from datetime import datetime

# Stabilize Chromium GPU/Sandbox across Windows, Linux & macOS
os.environ.setdefault(
    "QTWEBENGINE_CHROMIUM_FLAGS",
    "--disable-gpu-driver-bug-workarounds --enable-smooth-scrolling --autoplay-policy=no-user-gesture-required"
)

from PyQt6.QtCore import (
    Qt, QUrl, QSize, QTimer, pyqtSignal, QObject
)
from PyQt6.QtGui import (
    QIcon, QAction, QKeySequence, QShortcut, QColor
)
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QToolButton, QPushButton, QListWidget, QListWidgetItem,
    QSplitter, QStackedWidget, QLabel, QDialog, QFileDialog,
    QMenu, QProgressBar, QComboBox, QCheckBox, QTextEdit, QFrame,
    QMessageBox, QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import (
    QWebEngineProfile, QWebEnginePage, QWebEngineSettings,
    QWebEngineUrlRequestInterceptor, QWebEngineDownloadRequest,
    QWebEngineScript
)
from PyQt6.QtNetwork import QNetworkProxy


# ============================================================================
# 1. ASSET MANAGER & FALLBACK LUCIDE VECTOR BOOTSTRAPPER
# ============================================================================
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"
WALLPAPERS_DIR = ASSETS_DIR / "wallpapers"
LOGO_DIR = ASSETS_DIR / "logo"
CACHE_DIR = ASSETS_DIR / ".cache"
DB_PATH = BASE_DIR / "argonite_v2.db"

LUCIDE_SVGS = {
    "arrow-left.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#e4e4e7" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="m12 19-7-7 7-7"/><path d="M19 12H5"/></svg>',
    "arrow-right.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#e4e4e7" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>',
    "rotate-cw.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#e4e4e7" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/></svg>',
    "home.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#e4e4e7" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>',
    "shield-check.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#34d399" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/></svg>',
    "shield-off.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#71717a" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="m2 2 20 20"/><path d="M5 5a1 1 0 0 0-1 1v7c0 5 3.5 7.5 7.67 8.94a1 1 0 0 0 .67.01c2.35-.82 4.48-1.97 5.9-3.71"/><path d="M9.309 3.652A12.252 12.252 0 0 0 11.24 2.28a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1v7a9.784 9.784 0 0 1-.08 1.264"/></svg>',
    "star.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#e4e4e7" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>',
    "star-filled.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="#f59e0b" stroke="#f59e0b" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>',
    "columns.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#e4e4e7" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M12 3v18"/></svg>',
    "sidebar.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#e4e4e7" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M9 3v18"/></svg>',
    "eye-off.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#e4e4e7" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M10.733 5.076a10.744 10.744 0 0 1 11.205 6.575 1 1 0 0 1 0 .696 10.747 10.747 0 0 1-1.444 2.49"/><path d="M14.084 14.158a3 3 0 0 1-4.242-4.242"/><path d="M17.479 17.499a10.75 10.75 0 0 1-15.417-5.151 1 1 0 0 1 0-.696 10.75 10.75 0 0 1 4.446-5.143"/><path d="m2 2 20 20"/></svg>',
    "terminal.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#e4e4e7" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polyline points="4 17 10 11 4 5"/><line x1="12" x2="20" y1="19" y2="19"/></svg>',
    "settings.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#e4e4e7" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/></svg>',
    "database.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#38bdf8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5V19A9 3 0 0 0 21 19V5"/><path d="M3 12A9 3 0 0 0 21 12"/></svg>',
    "arrow-left-right.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#a78bfa" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M8 3 4 7l4 4"/><path d="M4 7h16"/><path d="m16 21 4-4-4-4"/><path d="M20 17H4"/></svg>',
}

ARGONITE_MARK_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" '
    'fill="none" stroke="#f4f4f5" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
    '<polygon points="12 2 21 7 21 17 12 22 3 17 3 7 12 2"/>'
    '<polyline points="12 22 12 12 21 7"/>'
    '<polyline points="3 7 12 12"/>'
    '</svg>'
)


def ensure_assets() -> None:
    for folder in (ICONS_DIR, WALLPAPERS_DIR, LOGO_DIR, CACHE_DIR):
        folder.mkdir(parents=True, exist_ok=True)
    for filename, svg_content in LUCIDE_SVGS.items():
        target = ICONS_DIR / filename
        if not target.exists():
            target.write_text(svg_content, encoding="utf-8")
    logo_svg = LOGO_DIR / "argonite_mark.svg"
    if not logo_svg.exists():
        logo_svg.write_text(ARGONITE_MARK_SVG, encoding="utf-8")


def load_icon(name: str) -> QIcon:
    png_path = ICONS_DIR / f"{name}.png"
    svg_path = ICONS_DIR / f"{name}.svg"
    if png_path.exists():
        return QIcon(str(png_path))
    if svg_path.exists():
        return QIcon(str(svg_path))
    return QIcon()


def get_wallpaper_file_url() -> str:
    """Returns a file:// URL to ./assets/wallpapers/newtab_bg.* so 4K images load with zero buffer limit."""
    for ext in ("jpg", "jpeg", "png", "webp"):
        candidate = WALLPAPERS_DIR / f"newtab_bg.{ext}"
        if candidate.exists():
            return QUrl.fromLocalFile(str(candidate)).toString()
    return ""


# ============================================================================
# 2. PERSISTENT SQLITE DATABASE & ARGONITE DATASTORE ENGINE
# ============================================================================
class DatabaseManager:
    def __init__(self, db_path: Path):
        self.conn = sqlite3.connect(str(db_path), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS bookmarks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    url TEXT UNIQUE NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    visited_at TEXT NOT NULL
                )
            """)
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS speed_dial (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL
                )
            """)
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            """)
            # NEW: ARGONITE PERSISTENT DATASTORE (Multi-Collection Key-Value & Web Data Store)
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS datastore (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    collection TEXT NOT NULL,
                    record_key TEXT NOT NULL,
                    json_value TEXT NOT NULL,
                    source_url TEXT DEFAULT '',
                    updated_at TEXT NOT NULL,
                    UNIQUE(collection, record_key)
                )
            """)
            # Custom User Blocklist Rules for Argonite Shield
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS custom_blocklist (
                    domain TEXT PRIMARY KEY,
                    added_at TEXT NOT NULL
                )
            """)

            cur = self.conn.execute("SELECT COUNT(*) as c FROM speed_dial")
            if cur.fetchone()["c"] == 0:
                defaults = [
                    ("GitHub", "https://github.com"),
                    ("DuckDuckGo", "https://duckduckgo.com"),
                    ("Wikipedia", "https://en.wikipedia.org"),
                    ("Hacker News", "https://news.ycombinator.com"),
                    ("YouTube", "https://www.youtube.com"),
                    ("Reddit", "https://www.reddit.com"),
                    ("ArchWiki", "https://wiki.archlinux.org"),
                    ("MDN Docs", "https://developer.mozilla.org"),
                ]
                self.conn.executemany(
                    "INSERT INTO speed_dial (title, url) VALUES (?, ?)", defaults
                )

            # Seed sample DataStore entry if empty
            cur_ds = self.conn.execute("SELECT COUNT(*) as c FROM datastore")
            if cur_ds.fetchone()["c"] == 0:
                self.ds_set(
                    "system_config",
                    "welcome_record",
                    {
                        "engine": "Argonite DataStore v2.5",
                        "capabilities": ["Web App LocalStorage Transfer", "Table Scraper", "Cookie/Form Pipe", "JSON/CSV Export"],
                        "status": "ONLINE"
                    },
                    "argonite://datastore"
                )

    # --- DataStore CRUD Operations ---
    def ds_set(self, collection: str, record_key: str, value_obj, source_url: str = "") -> None:
        if isinstance(value_obj, str):
            try:
                json.loads(value_obj)
                json_str = value_obj
            except Exception:
                json_str = json.dumps({"value": value_obj}, ensure_ascii=False, indent=2)
        else:
            json_str = json.dumps(value_obj, ensure_ascii=False, indent=2)

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.conn:
            self.conn.execute("""
                INSERT INTO datastore (collection, record_key, json_value, source_url, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(collection, record_key) DO UPDATE SET
                    json_value = excluded.json_value,
                    source_url = excluded.source_url,
                    updated_at = excluded.updated_at
            """, (collection.strip() or "default", record_key.strip(), json_str, source_url, now))

    def ds_get(self, collection: str, record_key: str) -> dict | None:
        cur = self.conn.execute(
            "SELECT * FROM datastore WHERE collection = ? AND record_key = ?",
            (collection, record_key)
        )
        row = cur.fetchone()
        return dict(row) if row else None

    def ds_list(self, collection_filter: str = "", search_query: str = "") -> list[dict]:
        sql = "SELECT * FROM datastore WHERE 1=1"
        params: list[str] = []
        if collection_filter and collection_filter != "ALL":
            sql += " AND collection = ?"
            params.append(collection_filter)
        if search_query:
            sql += " AND (record_key LIKE ? OR json_value LIKE ? OR source_url LIKE ?)"
            q = f"%{search_query}%"
            params.extend([q, q, q])
        sql += " ORDER BY updated_at DESC"
        cur = self.conn.execute(sql, params)
        return [dict(r) for r in cur.fetchall()]

    def ds_collections(self) -> list[str]:
        cur = self.conn.execute("SELECT DISTINCT collection FROM datastore ORDER BY collection ASC")
        return [r["collection"] for r in cur.fetchall()]

    def ds_delete(self, collection: str, record_key: str) -> None:
        with self.conn:
            self.conn.execute(
                "DELETE FROM datastore WHERE collection = ? AND record_key = ?",
                (collection, record_key)
            )

    # --- Custom Blocklist Operations ---
    def get_custom_blocked_domains(self) -> set[str]:
        cur = self.conn.execute("SELECT domain FROM custom_blocklist")
        return {r["domain"].lower() for r in cur.fetchall()}

    def add_blocked_domain(self, domain: str) -> None:
        d = domain.lower().strip().replace("https://", "").replace("http://", "").split("/")[0]
        if not d:
            return
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO custom_blocklist (domain, added_at) VALUES (?, ?)",
                (d, datetime.now().strftime("%Y-%m-%d %H:%M"))
            )

    def remove_blocked_domain(self, domain: str) -> None:
        with self.conn:
            self.conn.execute("DELETE FROM custom_blocklist WHERE domain = ?", (domain.lower().strip(),))

    # --- Standard Browser Persistence ---
    def add_history(self, title: str, url: str) -> None:
        if url.startswith("argonite://") or url.startswith("file://") or url.startswith("data:"):
            return
        with self.conn:
            self.conn.execute(
                "INSERT INTO history (title, url, visited_at) VALUES (?, ?, ?)",
                (title or url, url, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            )

    def get_history(self, limit: int = 150) -> list[dict]:
        cur = self.conn.execute(
            "SELECT title, url, visited_at FROM history ORDER BY id DESC LIMIT ?", (limit,)
        )
        return [dict(r) for r in cur.fetchall()]

    def clear_history(self) -> None:
        with self.conn:
            self.conn.execute("DELETE FROM history")

    def is_bookmarked(self, url: str) -> bool:
        cur = self.conn.execute("SELECT 1 FROM bookmarks WHERE url = ?", (url,))
        return cur.fetchone() is not None

    def toggle_bookmark(self, title: str, url: str) -> bool:
        if self.is_bookmarked(url):
            with self.conn:
                self.conn.execute("DELETE FROM bookmarks WHERE url = ?", (url,))
            return False
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO bookmarks (title, url, created_at) VALUES (?, ?, ?)",
                (title or url, url, datetime.now().strftime("%Y-%m-%d %H:%M"))
            )
        return True

    def get_bookmarks(self) -> list[dict]:
        cur = self.conn.execute("SELECT title, url, created_at FROM bookmarks ORDER BY id DESC")
        return [dict(r) for r in cur.fetchall()]

    def get_speed_dial(self) -> list[dict]:
        cur = self.conn.execute("SELECT id, title, url FROM speed_dial ORDER BY id ASC")
        return [dict(r) for r in cur.fetchall()]

    def get_setting(self, key: str, default: str = "") -> str:
        cur = self.conn.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = cur.fetchone()
        return row["value"] if row else default

    def set_setting(self, key: str, value: str) -> None:
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value)
            )


# ============================================================================
# 3. THREAD-SAFE 3-LAYER BUILT-IN ADBLOCKER (ARGONITE SHIELD v2.5)
# ============================================================================
DEFAULT_AD_DOMAINS = {
    "doubleclick.net", "googlesyndication.com", "googleadservices.com",
    "google-analytics.com", "adservice.google.com", "googletagmanager.com",
    "pagead2.googlesyndication.com", "tpc.googlesyndication.com",
    "connect.facebook.net", "an.facebook.com", "analytics.tiktok.com",
    "ads-api.twitter.com", "ads.twitter.com", "scorecardresearch.com",
    "outbrain.com", "taboola.com", "criteo.com", "criteo.net",
    "rubiconproject.com", "pubmatic.com", "adnxs.com", "moatads.com",
    "quantserve.com", "hotjar.com", "mouseflow.com", "clarity.ms",
    "popads.net", "popcash.net", "propellerads.com", "adsterra.com",
    "exoclick.com", "juicyads.com", "trafficjunky.net", "revcontent.com",
    "mgid.com", "zedo.com", "advertising.com", "bidswitch.net",
    "casalemedia.com", "openx.net", "smartadserver.com", "teads.tv",
    "yieldmo.com", "sharethrough.com", "3lift.com", "indexww.com",
    "amazon-adsystem.com", "aax.amazon-adsystem.com", "fls-na.amazon.com",
    "sentry.io", "bugsnag.com", "fullstory.com", "mixpanel.com",
    "segment.io", "amplitude.com", "braze.com", "onesignal.com"
}

AD_URL_KEYWORDS = (
    "/pagead/", "/adserver", "/adframe", "/adbanner", "/adsense",
    "/doubleclick/", "/prebid", "/tracking/ads", "banner_ads", "popunder"
)

# Layer 2: Cosmetic DOM Ad-Remover + YouTube Video Ad Auto-Skipper + In-Page DataStore Bridge
COSMETIC_ADBLOCK_AND_BRIDGE_JS = """
(function() {
    if (window.__argoniteShieldInjected) return;
    window.__argoniteShieldInjected = true;

    // 1. In-Page Argonite DataStore & DataTransfer Bridge
    window.ArgoniteDB = {
        _cache: {},
        set: function(collection, key, value) {
            const payload = { collection: collection || 'web_app', key: key, value: value, ts: Date.now() };
            localStorage.setItem('__argonite_ds_' + collection + '_' + key, JSON.stringify(payload));
            return true;
        },
        get: function(collection, key) {
            const raw = localStorage.getItem('__argonite_ds_' + (collection || 'web_app') + '_' + key);
            if (!raw) return null;
            try { return JSON.parse(raw).value; } catch(e) { return raw; }
        }
    };

    // 2. Cosmetic Ad & Banner Hiding Stylesheet
    const style = document.createElement('style');
    style.id = 'argonite-cosmetic-shield';
    style.textContent = `
        ins.adsbygoogle,
        [id^="google_ads_"],
        [id*="div-gpt-ad"],
        [class*="ad-container"],
        [class*="ad-banner"],
        [class*="ad-slot"],
        [class*="sponsored-content"],
        [data-ad-client],
        [data-ad-slot],
        iframe[src*="doubleclick.net"],
        iframe[src*="googlesyndication.com"],
        iframe[src*="amazon-adsystem.com"],
        .ytp-ad-overlay-container,
        .ytp-ad-message-container,
        ytd-promoted-sparkles-web-renderer,
        ytd-display-ad-renderer,
        ytd-statement-banner-renderer,
        ytd-in-feed-ad-layout-renderer,
        ytd-ad-slot-renderer,
        #masthead-ad,
        #player-ads {
            display: none !important;
            visibility: hidden !important;
            height: 0 !important;
            max-height: 0 !important;
            overflow: hidden !important;
            pointer-events: none !important;
        }
    `;
    if (document.head) {
        document.head.appendChild(style);
    } else {
        document.addEventListener('DOMContentLoaded', () => {
            if (document.head) document.head.appendChild(style);
        });
    }

    // 3. Active YouTube Video Ad Skipper & Mute Controller
    function sweepDynamicAds() {
        // Click any YouTube skip button immediately
        const skipBtns = document.querySelectorAll(
            '.ytp-ad-skip-button, .ytp-ad-skip-button-modern, .ytp-skip-ad-button'
        );
        skipBtns.forEach(btn => { try { btn.click(); } catch(e) {} });

        // Fast-forward unskippable video ads
        const player = document.querySelector('.html5-video-player.ad-showing video');
        if (player && !isNaN(player.duration) && player.duration > 0 && player.duration < 180) {
            player.muted = true;
            player.playbackRate = 16.0;
            player.currentTime = player.duration;
        }
    }

    setInterval(sweepDynamicAds, 600);
})();
"""


class ArgoniteShieldInterceptor(QWebEngineUrlRequestInterceptor):
    # Thread-safe Qt signal emitted from Network IO thread -> Main GUI thread
    request_blocked = pyqtSignal(str, str)

    def __init__(self, custom_domains: set[str], parent: QObject | None = None):
        super().__init__(parent)
        self.enabled = True
        self.blocked_domains = set(DEFAULT_AD_DOMAINS) | set(custom_domains)

    def update_custom_domains(self, custom_domains: set[str]) -> None:
        self.blocked_domains = set(DEFAULT_AD_DOMAINS) | set(custom_domains)

    def interceptRequest(self, info) -> None:
        if not self.enabled:
            return
        qurl = info.requestUrl()
        host = qurl.host().lower()
        if not host:
            return

        url_str = qurl.toString()
        lower_url = url_str.lower()

        # 1. Check domain & parent domain match
        for domain in self.blocked_domains:
            if host == domain or host.endswith("." + domain):
                info.block(True)
                self.request_blocked.emit(host, url_str[:160])
                return

        # 2. Check URL path ad signatures
        for kw in AD_URL_KEYWORDS:
            if kw in lower_url:
                info.block(True)
                self.request_blocked.emit(host, url_str[:160])
                return


# ============================================================================
# 4. UNIVERSAL WEB DATATRANSFER EXTRACTOR & INJECTOR ENGINE
# ============================================================================
WEB_EXTRACTOR_JS = """
(function() {
    const result = {
        meta: {
            title: document.title || '',
            url: window.location.href,
            domain: window.location.hostname,
            captured_at: new Date().toISOString(),
            description: (document.querySelector('meta[name="description"]') || {}).content || ''
        },
        local_storage: {},
        session_storage: {},
        cookies: document.cookie || '',
        forms: {},
        tables: [],
        links: [],
        media: []
    };

    // 1. Capture localStorage & sessionStorage
    try {
        for (let i = 0; i < localStorage.length; i++) {
            const k = localStorage.key(i);
            result.local_storage[k] = localStorage.getItem(k);
        }
    } catch(e) {}

    try {
        for (let i = 0; i < sessionStorage.length; i++) {
            const k = sessionStorage.key(i);
            result.session_storage[k] = sessionStorage.getItem(k);
        }
    } catch(e) {}

    // 2. Capture Form Inputs
    document.querySelectorAll('input, textarea, select').forEach((el, idx) => {
        if (el.type === 'password') return;
        const key = el.name || el.id || el.placeholder || ('field_' + idx);
        if (el.value) result.forms[key] = el.value;
    });

    // 3. Capture HTML Tables as structured 2D arrays
    document.querySelectorAll('table').forEach((tbl, tIdx) => {
        const rows = [];
        tbl.querySelectorAll('tr').forEach(tr => {
            const cells = [];
            tr.querySelectorAll('th, td').forEach(td => cells.push(td.innerText.trim()));
            if (cells.length > 0) rows.push(cells);
        });
        if (rows.length > 0) {
            result.tables.push({ table_index: tIdx + 1, row_count: rows.length, rows: rows });
        }
    });

    // 4. Capture Links (Top 100 unique)
    const seenLinks = new Set();
    document.querySelectorAll('a[href]').forEach(a => {
        const href = a.href;
        if (href && href.startsWith('http') && !seenLinks.has(href) && seenLinks.size < 100) {
            seenLinks.add(href);
            result.links.push({ text: (a.innerText || '').trim().slice(0, 80), url: href });
        }
    });

    // 5. Capture Images & Media sources
    const seenMedia = new Set();
    document.querySelectorAll('img[src], video[src], source[src]').forEach(m => {
        const src = m.src;
        if (src && src.startsWith('http') && !seenMedia.has(src) && seenMedia.size < 80) {
            seenMedia.add(src);
            result.media.push({ tag: m.tagName.toLowerCase(), alt: m.alt || '', src: src });
        }
    });

    return JSON.stringify(result, null, 2);
})();
"""


class DataTransferDialog(QDialog):
    """Universal Web DataTransfer Studio: Extract data from any website, save to DataStore, or inject into any web app."""
    def __init__(self, browser):
        super().__init__(browser)
        self.browser = browser
        self.db: DatabaseManager = browser.db
        self.last_extracted_data: dict = {}

        self.setWindowTitle("Argonite Universal Web DataTransfer Hub")
        self.resize(840, 580)
        self.setStyleSheet("""
            QDialog { background-color: #0e0e12; color: #f4f4f5; }
            QLabel { color: #d4d4d8; font-size: 12px; }
            QLineEdit, QComboBox, QTextEdit {
                background-color: #16161c;
                border: 1px solid #2a2a35;
                border-radius: 6px;
                padding: 7px;
                color: #f4f4f5;
                font-family: "JetBrains Mono", "Consolas", monospace;
                font-size: 12px;
            }
            QPushButton {
                background-color: #20202a;
                border: 1px solid #323240;
                border-radius: 6px;
                padding: 8px 14px;
                color: #f4f4f5;
                font-weight: 500;
            }
            QPushButton:hover { background-color: #2b2b38; border-color: #4b4b60; }
        """)

        layout = QVBoxLayout(self)

        header = QLabel(
            "EXTRACT & TRANSFER DATA ACROSS ANY WEBSITE OR WEB APP\n"
            "Capture Tables, Web App LocalStorage/SessionStorage, Form State, Links & Media from the current tab, "
            "save to Argonite DataStore, or inject state directly into another website."
        )
        header.setStyleSheet("color: #a1a1aa; padding-bottom: 6px;")
        layout.addWidget(header)

        # Top Action Bar
        top_bar = QHBoxLayout()
        btn_extract = QPushButton("1. Extract All Data from Current Tab")
        btn_extract.setStyleSheet("background-color: #1e3a5f; border-color: #38bdf8; color: #ffffff;")
        btn_extract.clicked.connect(self.extract_from_current_tab)

        self.filter_combo = QComboBox()
        self.filter_combo.addItems([
            "Full Extracted Payload (JSON)",
            "Web App LocalStorage & SessionStorage",
            "HTML Tables (JSON / CSV Ready)",
            "Form Input Fields",
            "Extracted Links & Endpoints",
            "Media & Image Assets"
        ])
        self.filter_combo.currentIndexChanged.connect(self.refresh_preview)

        top_bar.addWidget(btn_extract)
        top_bar.addWidget(QLabel("View Section:"))
        top_bar.addWidget(self.filter_combo, stretch=1)
        layout.addLayout(top_bar)

        # JSON / Data Preview Editor
        self.payload_editor = QTextEdit()
        self.payload_editor.setPlaceholderText("Click 'Extract All Data from Current Tab' or load a record from DataStore...")
        layout.addWidget(self.payload_editor, stretch=1)

        # Save to DataStore Row
        ds_bar = QHBoxLayout()
        self.collection_input = QLineEdit("web_transfers")
        self.collection_input.setPlaceholderText("Collection (e.g. web_transfers)")
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("Record Key (e.g. github_session_state)")

        btn_save_ds = QPushButton("2. Save Payload to DataStore")
        btn_save_ds.setStyleSheet("background-color: #144336; border-color: #34d399; color: #ffffff;")
        btn_save_ds.clicked.connect(self.save_to_datastore)

        ds_bar.addWidget(QLabel("Collection:"))
        ds_bar.addWidget(self.collection_input)
        ds_bar.addWidget(QLabel("Key:"))
        ds_bar.addWidget(self.key_input, stretch=1)
        ds_bar.addWidget(btn_save_ds)
        layout.addLayout(ds_bar)

        # Inject / Export Row
        bottom_bar = QHBoxLayout()
        btn_load_ds = QPushButton("Load From DataStore...")
        btn_load_ds.clicked.connect(self.open_datastore_picker)

        btn_inject = QPushButton("3. Inject Data Into Active Website (LocalStorage / Forms / Global)")
        btn_inject.setStyleSheet("background-color: #3b235a; border-color: #a78bfa; color: #ffffff;")
        btn_inject.clicked.connect(self.inject_into_active_tab)

        btn_export_json = QPushButton("Export .JSON")
        btn_export_json.clicked.connect(self.export_json_file)

        btn_export_csv = QPushButton("Export Tables .CSV")
        btn_export_csv.clicked.connect(self.export_tables_csv)

        bottom_bar.addWidget(btn_load_ds)
        bottom_bar.addWidget(btn_inject, stretch=1)
        bottom_bar.addWidget(btn_export_json)
        bottom_bar.addWidget(btn_export_csv)
        layout.addLayout(bottom_bar)

        # Auto-extract on open
        QTimer.singleShot(100, self.extract_from_current_tab)

    def extract_from_current_tab(self) -> None:
        view = self.browser.current_web_view()
        if not view:
            return
        view.page().runJavaScript(WEB_EXTRACTOR_JS, self._on_extracted_callback)

    def _on_extracted_callback(self, raw_json: str) -> None:
        if not raw_json:
            return
        try:
            self.last_extracted_data = json.loads(raw_json)
            domain = self.last_extracted_data.get("meta", {}).get("domain", "page") or "local"
            ts = datetime.now().strftime("%H%M%S")
            self.key_input.setText(f"{domain}_{ts}")
            self.refresh_preview()
        except Exception as e:
            self.payload_editor.setPlainText(f"Extraction error: {e}")

    def refresh_preview(self) -> None:
        if not self.last_extracted_data:
            return
        idx = self.filter_combo.currentIndex()
        data = self.last_extracted_data
        if idx == 0:
            sub = data
        elif idx == 1:
            sub = {
                "local_storage": data.get("local_storage", {}),
                "session_storage": data.get("session_storage", {}),
                "cookies": data.get("cookies", "")
            }
        elif idx == 2:
            sub = data.get("tables", [])
        elif idx == 3:
            sub = data.get("forms", {})
        elif idx == 4:
            sub = data.get("links", [])
        else:
            sub = data.get("media", [])

        self.payload_editor.setPlainText(json.dumps(sub, indent=2, ensure_ascii=False))

    def save_to_datastore(self) -> None:
        col = self.collection_input.text().strip() or "web_transfers"
        key = self.key_input.text().strip() or f"capture_{int(datetime.now().timestamp())}"
        raw_text = self.payload_editor.toPlainText().strip()
        if not raw_text:
            return
        url = self.browser.current_url()
        self.db.ds_set(col, key, raw_text, url)
        QMessageBox.information(
            self, "Saved to Argonite DataStore",
            f"Record saved under:\nCollection: {col}\nKey: {key}"
        )

    def open_datastore_picker(self) -> None:
        records = self.db.ds_list()
        if not records:
            QMessageBox.information(self, "DataStore Empty", "No records in DataStore yet.")
            return

        picker = QDialog(self)
        picker.setWindowTitle("Select DataStore Record to Load / Transfer")
        picker.resize(560, 360)
        v = QVBoxLayout(picker)
        lw = QListWidget()
        for r in records:
            item = QListWidgetItem(f"[{r['collection']}] {r['record_key']}  ({r['updated_at']}) — {r['source_url']}")
            item.setData(Qt.ItemDataRole.UserRole, r)
            lw.addItem(item)
        v.addWidget(lw)

        btn_select = QPushButton("Load Selected Record into Transfer Buffer")
        def on_pick():
            cur = lw.currentItem()
            if cur:
                rec = cur.data(Qt.ItemDataRole.UserRole)
                self.collection_input.setText(rec["collection"])
                self.key_input.setText(rec["record_key"])
                self.payload_editor.setPlainText(rec["json_value"])
                try:
                    self.last_extracted_data = json.loads(rec["json_value"])
                except Exception:
                    pass
                picker.accept()
        btn_select.clicked.connect(on_pick)
        lw.itemDoubleClicked.connect(lambda _: on_pick())
        v.addWidget(btn_select)
        picker.exec()

    def inject_into_active_tab(self) -> None:
        view = self.browser.current_web_view()
        if not view:
            return
        raw_text = self.payload_editor.toPlainText().strip()
        if not raw_text:
            return

        try:
            payload_obj = json.loads(raw_text)
        except Exception as e:
            QMessageBox.warning(self, "Invalid JSON", f"Payload must be valid JSON to inject:\n{e}")
            return

        escaped_json = json.dumps(payload_obj)
        inject_js = f"""
        (function() {{
            const data = {escaped_json};
            window.__ARGONITE_TRANSFERRED_DATA__ = data;
            let injectedCount = 0;

            // 1. Inject local_storage keys if present
            const ls = data.local_storage || (typeof data === 'object' && !Array.isArray(data) ? data : null);
            if (ls && typeof ls === 'object') {{
                for (const [k, v] of Object.entries(ls)) {{
                    if (typeof v === 'string' || typeof v === 'number') {{
                        try {{ localStorage.setItem(k, String(v)); injectedCount++; }} catch(e) {{}}
                    }}
                }}
            }}

            // 2. Inject session_storage keys if present
            if (data.session_storage && typeof data.session_storage === 'object') {{
                for (const [k, v] of Object.entries(data.session_storage)) {{
                    try {{ sessionStorage.setItem(k, String(v)); injectedCount++; }} catch(e) {{}}
                }}
            }}

            // 3. Populate matching form fields if present
            const forms = data.forms || ls || {{}};
            if (forms && typeof forms === 'object') {{
                document.querySelectorAll('input, textarea, select').forEach(el => {{
                    const key = el.name || el.id || el.placeholder;
                    if (key && forms[key] !== undefined && typeof forms[key] !== 'object') {{
                        el.value = String(forms[key]);
                        el.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        el.dispatchEvent(new Event('change', {{ bubbles: true }}));
                        injectedCount++;
                    }}
                }});
            }}
            return injectedCount;
        }})();
        """
        view.page().runJavaScript(
            inject_js,
            lambda count: QMessageBox.information(
                self, "DataTransfer Injection Complete",
                f"Successfully transferred payload into active page!\n"
                f"• Storage / Form keys populated: {count or 0}\n"
                f"• Full object available in page console at: window.__ARGONITE_TRANSFERRED_DATA__"
            )
        )

    def export_json_file(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Export JSON", "argonite_transfer.json", "JSON (*.json)")
        if path:
            Path(path).write_text(self.payload_editor.toPlainText(), encoding="utf-8")

    def export_tables_csv(self) -> None:
        tables = self.last_extracted_data.get("tables", [])
        if not tables:
            QMessageBox.information(self, "No HTML Tables", "No <table> elements were found on the current page.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export Tables to CSV", "extracted_tables.csv", "CSV (*.csv)")
        if not path:
            return
        output = io.StringIO()
        writer = csv.writer(output)
        for tbl in tables:
            writer.writerow([f"--- TABLE #{tbl.get('table_index')} ---"])
            for row in tbl.get("rows", []):
                writer.writerow(row)
            writer.writerow([])
        Path(path).write_text(output.getvalue(), encoding="utf-8")


# ============================================================================
# 5. ARGONITE DATASTORE STUDIO DIALOG (Ctrl+Shift+D)
# ============================================================================
class DataStoreStudioDialog(QDialog):
    """Full Key-Value & Document Store Explorer with CRUD, Collection Filtering, Import & Export."""
    def __init__(self, browser):
        super().__init__(browser)
        self.browser = browser
        self.db: DatabaseManager = browser.db

        self.setWindowTitle("Argonite DataStore Studio — Persistent Key-Value & Document Database")
        self.resize(920, 600)
        self.setStyleSheet("""
            QDialog { background-color: #0e0e12; color: #f4f4f5; }
            QTableWidget {
                background-color: #14141a;
                border: 1px solid #262630;
                color: #e4e4e7;
                gridline-color: #22222a;
                font-size: 12px;
            }
            QHeaderView::section {
                background-color: #1b1b22;
                color: #a1a1aa;
                padding: 6px;
                border: 1px solid #262630;
                font-weight: 600;
            }
            QLineEdit, QComboBox, QTextEdit {
                background-color: #16161c;
                border: 1px solid #2a2a35;
                border-radius: 6px;
                padding: 7px;
                color: #f4f4f5;
                font-family: "JetBrains Mono", "Consolas", monospace;
                font-size: 12px;
            }
            QPushButton {
                background-color: #20202a;
                border: 1px solid #323240;
                border-radius: 6px;
                padding: 7px 14px;
                color: #f4f4f5;
            }
            QPushButton:hover { background-color: #2b2b38; }
        """)

        layout = QVBoxLayout(self)

        # Filter & Search Bar
        filter_bar = QHBoxLayout()
        self.col_combo = QComboBox()
        self.col_combo.currentIndexChanged.connect(self.refresh_records)

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Search keys, JSON values, or source URLs...")
        self.search_box.textChanged.connect(self.refresh_records)

        btn_import = QPushButton("Import JSON File...")
        btn_import.clicked.connect(self.import_json_file)
        btn_export = QPushButton("Export All to JSON...")
        btn_export.clicked.connect(self.export_all_json)

        filter_bar.addWidget(QLabel("Collection:"))
        filter_bar.addWidget(self.col_combo)
        filter_bar.addWidget(self.search_box, stretch=1)
        filter_bar.addWidget(btn_import)
        filter_bar.addWidget(btn_export)
        layout.addLayout(filter_bar)

        # Main Split: Table on Left, Record Inspector/Editor on Right
        splitter = QSplitter(Qt.Orientation.Horizontal)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Collection", "Record Key", "Source URL", "Updated At"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self.on_row_selected)
        splitter.addWidget(self.table)

        # Right Editor Panel
        editor_widget = QWidget()
        ed_layout = QVBoxLayout(editor_widget)
        ed_layout.setContentsMargins(8, 0, 0, 0)

        self.edit_col = QLineEdit("default")
        self.edit_col.setPlaceholderText("Collection Name")
        self.edit_key = QLineEdit()
        self.edit_key.setPlaceholderText("Record Key")
        self.edit_source = QLineEdit()
        self.edit_source.setPlaceholderText("Source URL (optional)")
        self.edit_json = QTextEdit()
        self.edit_json.setPlaceholderText('{\n  "key": "value"\n}')

        ed_layout.addWidget(QLabel("Collection:"))
        ed_layout.addWidget(self.edit_col)
        ed_layout.addWidget(QLabel("Record Key:"))
        ed_layout.addWidget(self.edit_key)
        ed_layout.addWidget(QLabel("Source URL:"))
        ed_layout.addWidget(self.edit_source)
        ed_layout.addWidget(QLabel("JSON Document / Value:"))
        ed_layout.addWidget(self.edit_json, stretch=1)

        btn_row = QHBoxLayout()
        btn_save = QPushButton("Save / Upsert Record")
        btn_save.setStyleSheet("background-color: #144336; border-color: #34d399; color: #ffffff;")
        btn_save.clicked.connect(self.save_record)

        btn_delete = QPushButton("Delete Record")
        btn_delete.setStyleSheet("background-color: #4c1d24; border-color: #f87171; color: #ffffff;")
        btn_delete.clicked.connect(self.delete_record)

        btn_row.addWidget(btn_save)
        btn_row.addWidget(btn_delete)
        ed_layout.addLayout(btn_row)

        splitter.addWidget(editor_widget)
        splitter.setSizes([480, 420])
        layout.addWidget(splitter, stretch=1)

        self.reload_collections()
        self.refresh_records()

    def reload_collections(self) -> None:
        self.col_combo.blockSignals(True)
        cur_text = self.col_combo.currentText()
        self.col_combo.clear()
        self.col_combo.addItem("ALL")
        for c in self.db.ds_collections():
            self.col_combo.addItem(c)
        idx = self.col_combo.findText(cur_text)
        if idx >= 0:
            self.col_combo.setCurrentIndex(idx)
        self.col_combo.blockSignals(False)

    def refresh_records(self) -> None:
        col = self.col_combo.currentText()
        q = self.search_box.text().strip()
        records = self.db.ds_list(col, q)

        self.table.setRowCount(0)
        for row_idx, rec in enumerate(records):
            self.table.insertRow(row_idx)
            for col_idx, field in enumerate(("collection", "record_key", "source_url", "updated_at")):
                item = QTableWidgetItem(str(rec.get(field, "")))
                if col_idx == 0:
                    item.setData(Qt.ItemDataRole.UserRole, rec)
                self.table.setItem(row_idx, col_idx, item)

    def on_row_selected(self) -> None:
        items = self.table.selectedItems()
        if not items:
            return
        row = items[0].row()
        rec = self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        if not rec:
            return
        self.edit_col.setText(rec["collection"])
        self.edit_key.setText(rec["record_key"])
        self.edit_source.setText(rec.get("source_url", ""))
        self.edit_json.setPlainText(rec["json_value"])

    def save_record(self) -> None:
        col = self.edit_col.text().strip() or "default"
        key = self.edit_key.text().strip()
        if not key:
            QMessageBox.warning(self, "Missing Key", "Please provide a Record Key.")
            return
        val = self.edit_json.toPlainText().strip() or "{}"
        src = self.edit_source.text().strip()
        self.db.ds_set(col, key, val, src)
        self.reload_collections()
        self.refresh_records()

    def delete_record(self) -> None:
        col = self.edit_col.text().strip()
        key = self.edit_key.text().strip()
        if not col or not key:
            return
        self.db.ds_delete(col, key)
        self.edit_key.clear()
        self.edit_json.clear()
        self.reload_collections()
        self.refresh_records()

    def import_json_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Import JSON into DataStore", "", "JSON (*.json)")
        if not path:
            return
        try:
            content = Path(path).read_text(encoding="utf-8")
            data = json.loads(content)
            stem = Path(path).stem
            if isinstance(data, list):
                for idx, entry in enumerate(data):
                    if isinstance(entry, dict) and "collection" in entry and "record_key" in entry:
                        self.db.ds_set(entry["collection"], entry["record_key"], entry.get("json_value", entry), entry.get("source_url", "import"))
                    else:
                        self.db.ds_set("imported", f"{stem}_{idx}", entry, path)
            else:
                self.db.ds_set("imported", stem, data, path)
            self.reload_collections()
            self.refresh_records()
        except Exception as e:
            QMessageBox.warning(self, "Import Failed", str(e))

    def export_all_json(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Export DataStore", "argonite_datastore_backup.json", "JSON (*.json)")
        if path:
            records = self.db.ds_list()
            Path(path).write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")


# ============================================================================
# 6. ARGONITE SHIELD CONSOLE DIALOG (LIVE BLOCKED LOG & CUSTOM RULES)
# ============================================================================
class ShieldConsoleDialog(QDialog):
    def __init__(self, browser):
        super().__init__(browser)
        self.browser = browser
        self.db: DatabaseManager = browser.db
        self.setWindowTitle("Argonite Shield v2.5 — AdBlocker & Tracker Console")
        self.resize(680, 480)
        self.setStyleSheet("""
            QDialog { background-color: #0e0e12; color: #f4f4f5; }
            QListWidget, QLineEdit {
                background-color: #15151b;
                border: 1px solid #282832;
                border-radius: 6px;
                color: #e4e4e7;
                font-family: "JetBrains Mono", "Consolas", monospace;
                font-size: 12px;
                padding: 6px;
            }
            QPushButton {
                background-color: #20202a;
                border: 1px solid #323240;
                border-radius: 6px;
                padding: 7px 14px;
                color: #f4f4f5;
            }
            QPushButton:hover { background-color: #2b2b38; }
        """)

        layout = QVBoxLayout(self)

        top_row = QHBoxLayout()
        self.chk_enabled = QCheckBox("Enable Argonite Network & Cosmetic AdBlocker")
        self.chk_enabled.setChecked(self.browser.shield.enabled)
        self.chk_enabled.toggled.connect(self.browser.set_shield_enabled)
        top_row.addWidget(self.chk_enabled)
        top_row.addStretch()
        top_row.addWidget(QLabel(f"Total Blocked in Session: {self.browser.blocked_total}"))
        layout.addLayout(top_row)

        tabs = QTabWidget()
        tabs.setStyleSheet("QTabBar::tab { background:#181820; color:#d4d4d8; padding:8px 16px; } QTabBar::tab:selected { background:#272732; color:#fff; }")

        # Tab 1: Live Blocked Traffic Feed
        log_tab = QWidget()
        l1 = QVBoxLayout(log_tab)
        self.log_list = QListWidget()
        for entry in reversed(self.browser.blocked_log[-150:]):
            self.log_list.addItem(entry)
        l1.addWidget(self.log_list)
        tabs.addTab(log_tab, "Live Blocked Requests Feed")

        # Tab 2: Custom Blocked Domains
        rules_tab = QWidget()
        l2 = QVBoxLayout(rules_tab)
        add_row = QHBoxLayout()
        self.domain_input = QLineEdit()
        self.domain_input.setPlaceholderText("Enter domain to block (e.g. ads.example.com)")
        btn_add = QPushButton("Add Domain to Blocklist")
        btn_add.clicked.connect(self.add_custom_domain)
        add_row.addWidget(self.domain_input, stretch=1)
        add_row.addWidget(btn_add)
        l2.addLayout(add_row)

        self.custom_list = QListWidget()
        l2.addWidget(self.custom_list)
        btn_rem = QPushButton("Remove Selected Domain")
        btn_rem.clicked.connect(self.remove_custom_domain)
        l2.addWidget(btn_rem)
        tabs.addTab(rules_tab, "Custom Blocklist Rules")

        layout.addWidget(tabs)
        self.refresh_custom_domains()

    def refresh_custom_domains(self) -> None:
        self.custom_list.clear()
        for d in sorted(self.db.get_custom_blocked_domains()):
            self.custom_list.addItem(d)
        self.browser.shield.update_custom_domains(self.db.get_custom_blocked_domains())

    def add_custom_domain(self) -> None:
        d = self.domain_input.text().strip()
        if d:
            self.db.add_blocked_domain(d)
            self.domain_input.clear()
            self.refresh_custom_domains()

    def remove_custom_domain(self) -> None:
        cur = self.custom_list.currentItem()
        if cur:
            self.db.remove_blocked_domain(cur.text())
            self.refresh_custom_domains()


# ============================================================================
# 7. INTERNAL PAGES BUILDER (FILE-CACHED SO 4K WALLPAPERS NEVER OVERFLOW)
# ============================================================================
def render_internal_page_to_file(
    page_type: str,
    db: DatabaseManager,
    shield_count: int,
    search_engine_url: str
) -> QUrl:
    wallpaper_url = get_wallpaper_file_url()
    bg_css = (
        f"background: linear-gradient(180deg, rgba(11,11,13,0.76) 0%, rgba(11,11,13,0.93) 100%), "
        f"url('{wallpaper_url}') center/cover no-repeat fixed;"
        if wallpaper_url
        else "background-color: #0b0b0d;"
    )

    logo_path = LOGO_DIR / "argonite_mark.svg"
    logo_svg = logo_path.read_text(encoding="utf-8") if logo_path.exists() else ARGONITE_MARK_SVG
    ds_count = len(db.ds_list())

    if page_type == "home":
        dials_html = ""
        for item in db.get_speed_dial():
            parsed = urllib.parse.urlparse(item["url"])
            domain = parsed.netloc or "duckduckgo.com"
            favicon = f"https://icons.duckduckgo.com/ip3/{domain}.ico"
            dials_html += f"""
            <a class="dial-card" href="{item['url']}">
                <div class="dial-icon">
                    <img src="{favicon}" onerror="this.style.display='none'" alt="">
                </div>
                <span class="dial-title">{item['title']}</span>
                <span class="dial-domain">{domain.replace('www.', '')}</span>
            </a>
            """

        scratchpad_notes = db.get_setting("scratchpad", "Quick session notes, URLs, or JSON snippets...")
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Argonite v2.5</title>
<style>
    :root {{
        --bg: #0b0b0d;
        --surface: rgba(20, 20, 25, 0.84);
        --surface-hover: rgba(30, 30, 38, 0.96);
        --border: rgba(255, 255, 255, 0.08);
        --border-focus: rgba(255, 255, 255, 0.24);
        --text: #f4f4f5;
        --muted: #71717a;
        --emerald: #34d399;
        --cyan: #38bdf8;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
        {bg_css}
        color: var(--text);
        font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
        min-height: 100vh;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 48px 24px;
    }}
    .container {{ width: 100%; max-width: 840px; }}
    .header {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 32px;
    }}
    .brand {{ display: flex; align-items: center; gap: 14px; }}
    .brand svg {{ width: 32px; height: 32px; }}
    .brand-title {{ font-size: 18px; font-weight: 600; letter-spacing: 0.08em; }}
    .brand-badge {{
        font-size: 11px;
        font-family: "JetBrains Mono", "Consolas", monospace;
        padding: 2px 8px;
        background: rgba(255,255,255,0.06);
        border: 1px solid var(--border);
        border-radius: 4px;
        color: var(--muted);
    }}
    .telemetry {{
        display: flex;
        gap: 18px;
        font-family: "JetBrains Mono", "Consolas", monospace;
        font-size: 12px;
        color: var(--muted);
    }}
    .telemetry .em {{ color: var(--emerald); font-weight: 600; }}
    .telemetry .cy {{ color: var(--cyan); font-weight: 600; }}
    .search-box {{ width: 100%; margin-bottom: 34px; }}
    .search-input {{
        width: 100%;
        background: var(--surface);
        backdrop-filter: blur(16px);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 16px 20px;
        font-size: 15px;
        color: var(--text);
        outline: none;
        transition: border-color 0.15s ease, background 0.15s ease;
    }}
    .search-input:focus {{
        border-color: var(--border-focus);
        background: var(--surface-hover);
    }}
    .section-label {{
        font-size: 11px;
        font-family: "JetBrains Mono", "Consolas", monospace;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: var(--muted);
        margin-bottom: 14px;
    }}
    .dial-grid {{
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 12px;
        margin-bottom: 32px;
    }}
    .dial-card {{
        background: var(--surface);
        backdrop-filter: blur(12px);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 16px;
        text-decoration: none;
        color: var(--text);
        display: flex;
        flex-direction: column;
        gap: 6px;
        transition: transform 0.12s ease, border-color 0.12s ease, background 0.12s ease;
    }}
    .dial-card:hover {{
        background: var(--surface-hover);
        border-color: var(--border-focus);
        transform: translateY(-1px);
    }}
    .dial-icon {{ width: 24px; height: 24px; display: flex; align-items: center; margin-bottom: 4px; }}
    .dial-icon img {{ width: 20px; height: 20px; border-radius: 4px; }}
    .dial-title {{ font-size: 13px; font-weight: 500; }}
    .dial-domain {{ font-size: 11px; color: var(--muted); font-family: "JetBrains Mono", monospace; }}
    .bottom-row {{
        display: grid;
        grid-template-columns: 1fr 270px;
        gap: 12px;
    }}
    .card {{
        background: var(--surface);
        backdrop-filter: blur(12px);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 16px;
    }}
    .scratchpad {{
        width: 100%;
        height: 82px;
        background: transparent;
        border: none;
        color: #d4d4d8;
        font-family: "JetBrains Mono", "Consolas", monospace;
        font-size: 12px;
        resize: none;
        outline: none;
        line-height: 1.5;
    }}
    .shortcuts-list {{
        font-family: "JetBrains Mono", "Consolas", monospace;
        font-size: 11px;
        color: var(--muted);
        display: flex;
        flex-direction: column;
        gap: 7px;
    }}
    .shortcuts-list div {{ display: flex; justify-content: space-between; }}
    .shortcuts-list kbd {{
        color: var(--text);
        background: rgba(255,255,255,0.07);
        padding: 1px 6px;
        border-radius: 3px;
    }}
</style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="brand">
                {logo_svg}
                <span class="brand-title">ARGONITE</span>
                <span class="brand-badge">v2.5 STUDIO</span>
            </div>
            <div class="telemetry">
                <span>SHIELD BLOCKED: <span class="em">{shield_count}</span></span>
                <span>DATASTORE RECORDS: <span class="cy">{ds_count}</span></span>
                <span id="clock">--:--</span>
            </div>
        </div>

        <form class="search-box" onsubmit="handleSearch(event)">
            <input id="q" class="search-input" type="text" placeholder="Search the web or enter URL... (Ctrl+K Command Bar | Ctrl+Shift+E Web DataTransfer)" autofocus autocomplete="off">
        </form>

        <div class="section-label">Workspace Speed Dial</div>
        <div class="dial-grid">
            {dials_html}
        </div>

        <div class="bottom-row">
            <div class="card">
                <div class="section-label">Persistent Scratchpad</div>
                <textarea class="scratchpad" spellcheck="false">{scratchpad_notes}</textarea>
            </div>
            <div class="card">
                <div class="section-label">Studio Shortcuts</div>
                <div class="shortcuts-list">
                    <div><span>Command Palette</span><kbd>Ctrl+K</kbd></div>
                    <div><span>Web DataTransfer</span><kbd>Ctrl+Shift+E</kbd></div>
                    <div><span>DataStore Studio</span><kbd>Ctrl+Shift+D</kbd></div>
                    <div><span>Dual Split View</span><kbd>Ctrl+Shift+S</kbd></div>
                    <div><span>Panic Cloak</span><kbd>F9</kbd></div>
                </div>
            </div>
        </div>
    </div>
    <script>
        function updateClock() {{
            const now = new Date();
            document.getElementById('clock').textContent = now.toLocaleTimeString([], {{hour: '2-digit', minute:'2-digit'}});
        }}
        updateClock();
        setInterval(updateClock, 10000);

        function handleSearch(e) {{
            e.preventDefault();
            const val = document.getElementById('q').value.trim();
            if (!val) return;
            if (val.includes('.') && !val.includes(' ')) {{
                window.location.href = val.startsWith('http') ? val : 'https://' + val;
            }} else {{
                window.location.href = '{search_engine_url}' + encodeURIComponent(val);
            }}
        }}
    </script>
</body>
</html>"""

    elif page_type == "datastore":
        rows = ""
        for r in db.ds_list():
            preview = r["json_value"][:180].replace("<", "&lt;").replace(">", "&gt;")
            rows += f"""
            <div class="list-row">
                <div class="row-main">
                    <span class="row-title">[{r['collection']}] {r['record_key']}</span>
                    <span class="row-url">{preview}</span>
                </div>
                <span class="row-date">{r['updated_at']}</span>
            </div>"""
        if not rows:
            rows = '<div class="empty">No records stored yet. Press Ctrl+Shift+D or click the Database icon to open DataStore Studio.</div>'
        html = _build_list_page_template("Argonite Persistent DataStore", rows)

    elif page_type == "history":
        rows = ""
        for item in db.get_history():
            rows += f"""
            <a class="list-row" href="{item['url']}">
                <div class="row-main">
                    <span class="row-title">{item['title']}</span>
                    <span class="row-url">{item['url']}</span>
                </div>
                <span class="row-date">{item['visited_at']}</span>
            </a>"""
        if not rows:
            rows = '<div class="empty">No browsing history recorded in this workspace.</div>'
        html = _build_list_page_template("Browsing History", rows)

    elif page_type == "bookmarks":
        rows = ""
        for item in db.get_bookmarks():
            rows += f"""
            <a class="list-row" href="{item['url']}">
                <div class="row-main">
                    <span class="row-title">{item['title']}</span>
                    <span class="row-url">{item['url']}</span>
                </div>
                <span class="row-date">{item['created_at']}</span>
            </a>"""
        if not rows:
            rows = '<div class="empty">No saved bookmarks yet. Click the Star icon in the toolbar to bookmark any page.</div>'
        html = _build_list_page_template("Saved Bookmarks", rows)

    else:
        html = _build_list_page_template("Argonite v2.5", '<div class="empty">Page not found.</div>')

    target_file = CACHE_DIR / f"argonite_{page_type}.html"
    target_file.write_text(html, encoding="utf-8")
    return QUrl.fromLocalFile(str(target_file))


def _build_list_page_template(heading: str, rows_html: str) -> str:
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>{heading} — Argonite v2.5</title>
<style>
    body {{
        background: #0b0b0d;
        color: #f4f4f5;
        font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif;
        padding: 48px 24px;
        display: flex;
        justify-content: center;
    }}
    .wrap {{ width: 100%; max-width: 840px; }}
    h1 {{ font-size: 20px; font-weight: 600; margin-bottom: 24px; letter-spacing: 0.03em; }}
    .list-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 14px 16px;
        background: #131317;
        border: 1px solid #222228;
        border-radius: 6px;
        margin-bottom: 8px;
        text-decoration: none;
        color: #f4f4f5;
    }}
    .list-row:hover {{ border-color: #3f3f46; background: #18181d; }}
    .row-main {{ display: flex; flex-direction: column; gap: 4px; overflow: hidden; max-width: 75%; }}
    .row-title {{ font-size: 13px; font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .row-url {{ font-size: 11px; color: #71717a; font-family: "JetBrains Mono", monospace; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .row-date {{ font-size: 11px; color: #71717a; font-family: "JetBrains Mono", monospace; }}
    .empty {{ color: #71717a; font-size: 13px; padding: 24px 0; }}
</style>
</head>
<body>
    <div class="wrap">
        <h1>{heading}</h1>
        {rows_html}
    </div>
</body>
</html>"""


# ============================================================================
# 8. COMMAND PALETTE DIALOG (Ctrl+K)
# ============================================================================
class CommandPaletteDialog(QDialog):
    def __init__(self, parent_browser):
        super().__init__(parent_browser)
        self.browser = parent_browser
        self.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        self.setFixedSize(580, 360)
        self.setStyleSheet("""
            QDialog { background-color: #121216; border: 1px solid #2e2e36; border-radius: 10px; }
            QLineEdit {
                background-color: #18181d;
                border: 1px solid #27272f;
                border-radius: 6px;
                padding: 10px 14px;
                color: #f4f4f5;
                font-size: 14px;
            }
            QListWidget { background: transparent; border: none; color: #d4d4d8; font-size: 13px; outline: none; }
            QListWidget::item { padding: 9px 12px; border-radius: 5px; }
            QListWidget::item:selected { background-color: #27272f; color: #ffffff; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Type a command, tab title, DataStore action, or URL...")
        self.search_input.textChanged.connect(self.populate_items)
        self.search_input.returnPressed.connect(self.execute_selected)
        layout.addWidget(self.search_input)

        self.list_widget = QListWidget()
        self.list_widget.itemActivated.connect(self.execute_selected)
        layout.addWidget(self.list_widget)

        self.commands = [
            ("Open Universal Web DataTransfer Hub (Ctrl+Shift+E)", self.browser.open_datatransfer_dialog),
            ("Open Argonite DataStore Studio (Ctrl+Shift+D)", self.browser.open_datastore_dialog),
            ("Open Argonite Shield AdBlocker Console", self.browser.open_shield_console),
            ("New Workspace Tab (Ctrl+T)", lambda: self.browser.add_new_tab("argonite://home")),
            ("Toggle Side-by-Side Split View (Ctrl+Shift+S)", self.browser.toggle_split_view),
            ("Toggle Vertical Sidebar Tabs (Ctrl+B)", self.browser.toggle_sidebar),
            ("View DataStore Dashboard (argonite://datastore)", lambda: self.browser.navigate_to("argonite://datastore")),
            ("View Browsing History (argonite://history)", lambda: self.browser.navigate_to("argonite://history")),
            ("View Saved Bookmarks (argonite://bookmarks)", lambda: self.browser.navigate_to("argonite://bookmarks")),
            ("Open Userscript / Custom CSS Injector", self.browser.open_injector_dialog),
            ("Open Network Proxy & User-Agent Spoofer", self.browser.open_settings_dialog),
            ("Activate Panic / Boss Cloak (F9)", self.browser.toggle_panic_mode),
            ("Clear Browsing History & Cookies", self.browser.clear_browsing_data),
        ]
        self.populate_items("")

    def populate_items(self, query: str) -> None:
        self.list_widget.clear()
        q = query.lower().strip()

        for idx, tab in enumerate(self.browser.tabs):
            title = tab["view"].title() or "Untitled Tab"
            url = tab["url"]
            label = f"[Tab {idx + 1}] {title} — {url}"
            if not q or q in label.lower():
                item = QListWidgetItem(label)
                item.setData(Qt.ItemDataRole.UserRole, ("switch_tab", idx))
                self.list_widget.addItem(item)

        for name, callback in self.commands:
            if not q or q in name.lower():
                item = QListWidgetItem(f"Command: {name}")
                item.setData(Qt.ItemDataRole.UserRole, ("cmd", callback))
                self.list_widget.addItem(item)

        if q:
            item = QListWidgetItem(f"Navigate / Search: {query}")
            item.setData(Qt.ItemDataRole.UserRole, ("nav", query))
            self.list_widget.addItem(item)

        if self.list_widget.count() > 0:
            self.list_widget.setCurrentRow(0)

    def execute_selected(self) -> None:
        item = self.list_widget.currentItem()
        if not item:
            return
        action_type, payload = item.data(Qt.ItemDataRole.UserRole)
        self.accept()
        if action_type == "switch_tab":
            self.browser.switch_to_tab(payload)
        elif action_type == "cmd":
            payload()
        elif action_type == "nav":
            self.browser.navigate_to(payload)


# ============================================================================
# 9. MAIN ARGONITE v2.5 BROWSER WINDOW
# ============================================================================
class ArgoniteBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        ensure_assets()
        self.db = DatabaseManager(DB_PATH)

        self.setWindowTitle("Argonite v2.5")
        self.resize(1420, 880)
        logo_file = LOGO_DIR / "argonite_mark.png"
        if logo_file.exists():
            self.setWindowIcon(QIcon(str(logo_file)))
        elif (LOGO_DIR / "argonite_mark.svg").exists():
            self.setWindowIcon(QIcon(str(LOGO_DIR / "argonite_mark.svg")))

        self.search_engine_url = self.db.get_setting(
            "search_engine", "https://duckduckgo.com/?q="
        )
        self.custom_css = self.db.get_setting("custom_css", "")
        self.custom_js = self.db.get_setting("custom_js", "")

        # Use default profile to avoid C++ destructor race conditions on exit
        self.profile = QWebEngineProfile.defaultProfile()
        self.profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.DiskHttpCache)
        self.profile.setPersistentCookiesPolicy(
            QWebEngineProfile.PersistentCookiesPolicy.AllowPersistentCookies
        )
        self.profile.downloadRequested.connect(self.handle_download)

        # Install Layer 2 Cosmetic AdBlocker + In-Page DataStore Bridge script
        cosmetic_script = QWebEngineScript()
        cosmetic_script.setName("ArgoniteCosmeticShieldAndBridge")
        cosmetic_script.setSourceCode(COSMETIC_ADBLOCK_AND_BRIDGE_JS)
        cosmetic_script.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentReady)
        cosmetic_script.setWorldId(QWebEngineScript.ScriptWorldId.MainWorld)
        cosmetic_script.setRunsOnSubFrames(True)
        self.profile.scripts().insert(cosmetic_script)

        # Install Layer 1 Thread-Safe Network Ad/Tracker Interceptor
        self.blocked_total = 0
        self.blocked_log: list[str] = []
        self.shield = ArgoniteShieldInterceptor(
            self.db.get_custom_blocked_domains(), self
        )
        self.shield.request_blocked.connect(
            self._on_shield_request_blocked, Qt.ConnectionType.QueuedConnection
        )
        self.profile.setUrlRequestInterceptor(self.shield)

        self.tabs: list[dict] = []
        self.current_tab_index: int = -1
        self.closed_tab_urls: list[str] = []
        self.split_view_active: bool = False
        self.panic_mode_active: bool = False

        self._apply_theme_stylesheet()
        self._build_ui()
        self._register_shortcuts()

        self.add_new_tab("argonite://home")

    def _apply_theme_stylesheet(self) -> None:
        self.setStyleSheet("""
            QMainWindow, QWidget#MainContainer {
                background-color: #0b0b0d;
                color: #f4f4f5;
            }
            QFrame#TopToolbar {
                background-color: #111114;
                border-bottom: 1px solid #222228;
            }
            QFrame#SidebarFrame {
                background-color: #111114;
                border-right: 1px solid #222228;
            }
            QToolButton, QPushButton#ActionBtn {
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 6px;
                padding: 6px;
                color: #e4e4e7;
                font-size: 12px;
            }
            QToolButton:hover, QPushButton#ActionBtn:hover {
                background-color: #1e1e24;
                border-color: #2e2e36;
            }
            QLineEdit#UrlBar {
                background-color: #17171c;
                border: 1px solid #26262e;
                border-radius: 7px;
                padding: 7px 14px;
                color: #f4f4f5;
                font-size: 13px;
                selection-background-color: #3f3f46;
            }
            QLineEdit#UrlBar:focus {
                border-color: #52525b;
                background-color: #1c1c22;
            }
            QListWidget#TabList {
                background-color: transparent;
                border: none;
                outline: none;
                padding: 6px;
            }
            QListWidget#TabList::item {
                padding: 9px 10px;
                margin-bottom: 3px;
                border-radius: 6px;
                color: #a1a1aa;
                font-size: 12px;
            }
            QListWidget#TabList::item:hover {
                background-color: #18181d;
                color: #e4e4e7;
            }
            QListWidget#TabList::item:selected {
                background-color: #202027;
                color: #ffffff;
                border: 1px solid #2e2e38;
            }
            QPushButton#ShieldBadge {
                background-color: #18181d;
                border: 1px solid #272730;
                border-radius: 5px;
                padding: 4px 8px;
                color: #34d399;
                font-family: "JetBrains Mono", "Consolas", monospace;
                font-size: 11px;
            }
            QPushButton#ShieldBadge:hover {
                border-color: #34d399;
            }
            QProgressBar {
                border: none;
                background-color: transparent;
                max-height: 2px;
            }
            QProgressBar::chunk {
                background-color: #e4e4e7;
            }
        """)

    def _build_ui(self) -> None:
        self.root_stack = QStackedWidget()
        self.setCentralWidget(self.root_stack)

        main_container = QWidget()
        main_container.setObjectName("MainContainer")
        root_layout = QVBoxLayout(main_container)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Top Navigation Bar
        toolbar = QFrame()
        toolbar.setObjectName("TopToolbar")
        tb_layout = QHBoxLayout(toolbar)
        tb_layout.setContentsMargins(10, 7, 10, 7)
        tb_layout.setSpacing(5)

        self.btn_sidebar = self._make_tool_btn("sidebar", "Toggle Vertical Sidebar Tabs (Ctrl+B)", self.toggle_sidebar)
        self.btn_back = self._make_tool_btn("arrow-left", "Back (Alt+Left)", self.go_back)
        self.btn_forward = self._make_tool_btn("arrow-right", "Forward (Alt+Right)", self.go_forward)
        self.btn_reload = self._make_tool_btn("rotate-cw", "Reload (Ctrl+R)", self.reload_page)
        self.btn_home = self._make_tool_btn("home", "Argonite Workspace Home", lambda: self.navigate_to("argonite://home"))

        tb_layout.addWidget(self.btn_sidebar)
        tb_layout.addWidget(self.btn_back)
        tb_layout.addWidget(self.btn_forward)
        tb_layout.addWidget(self.btn_reload)
        tb_layout.addWidget(self.btn_home)

        # Address / Command Bar
        self.url_bar = QLineEdit()
        self.url_bar.setObjectName("UrlBar")
        self.url_bar.setPlaceholderText("Search or enter address... (Ctrl+K commands | Ctrl+Shift+E Web DataTransfer)")
        self.url_bar.returnPressed.connect(lambda: self.navigate_to(self.url_bar.text()))
        tb_layout.addWidget(self.url_bar, stretch=1)

        # Bookmark Star
        self.btn_star = self._make_tool_btn("star", "Bookmark this page (Ctrl+D)", self.toggle_current_bookmark)
        tb_layout.addWidget(self.btn_star)

        # Argonite Shield Icon + Clickable Live Counter Badge
        self.btn_shield = self._make_tool_btn("shield-check", "Open Argonite Shield AdBlocker Console", self.open_shield_console)
        self.shield_badge = QPushButton("0")
        self.shield_badge.setObjectName("ShieldBadge")
        self.shield_badge.setCursor(Qt.CursorShape.PointingHandCursor)
        self.shield_badge.setToolTip("Ads & Trackers Blocked — Click to open Shield Console")
        self.shield_badge.clicked.connect(self.open_shield_console)
        tb_layout.addWidget(self.btn_shield)
        tb_layout.addWidget(self.shield_badge)

        # Universal Web DataTransfer Button
        self.btn_transfer = self._make_tool_btn(
            "arrow-left-right",
            "Universal Web DataTransfer Hub — Extract & Inject Data Across Any Web App (Ctrl+Shift+E)",
            self.open_datatransfer_dialog
        )
        tb_layout.addWidget(self.btn_transfer)

        # Argonite DataStore Studio Button
        self.btn_datastore = self._make_tool_btn(
            "database",
            "Argonite DataStore Studio — Persistent Key-Value & Document Database (Ctrl+Shift+D)",
            self.open_datastore_dialog
        )
        tb_layout.addWidget(self.btn_datastore)

        # Split View Toggle
        self.btn_split = self._make_tool_btn("columns", "Toggle Side-by-Side Split View (Ctrl+Shift+S)", self.toggle_split_view)
        tb_layout.addWidget(self.btn_split)

        # Userscript / CSS Injector
        self.btn_injector = self._make_tool_btn("terminal", "Custom CSS & JS Injector", self.open_injector_dialog)
        tb_layout.addWidget(self.btn_injector)

        # Panic / Boss Key Button
        self.btn_panic = self._make_tool_btn("eye-off", "Panic Cloak Mode (F9)", self.toggle_panic_mode)
        tb_layout.addWidget(self.btn_panic)

        # Settings Button
        self.btn_settings = self._make_tool_btn("settings", "Proxy, User-Agent & Browser Settings", self.open_settings_dialog)
        tb_layout.addWidget(self.btn_settings)

        root_layout.addWidget(toolbar)

        # Thin Loading Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setValue(0)
        self.progress_bar.hide()
        root_layout.addWidget(self.progress_bar)

        # Body Area: Collapsible Vertical Sidebar + Dual WebEngine Splitter
        body_layout = QHBoxLayout()
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        self.sidebar_frame = QFrame()
        self.sidebar_frame.setObjectName("SidebarFrame")
        self.sidebar_frame.setFixedWidth(235)
        sb_layout = QVBoxLayout(self.sidebar_frame)
        sb_layout.setContentsMargins(8, 8, 8, 8)
        sb_layout.setSpacing(6)

        new_tab_btn = QPushButton(" +  New Workspace Tab")
        new_tab_btn.setObjectName("ActionBtn")
        new_tab_btn.setStyleSheet("""
            QPushButton {
                background-color: #1b1b22;
                border: 1px solid #2c2c36;
                border-radius: 6px;
                padding: 8px 10px;
                color: #f4f4f5;
                text-align: left;
                font-weight: 500;
            }
            QPushButton:hover { background-color: #24242e; }
        """)
        new_tab_btn.clicked.connect(lambda: self.add_new_tab("argonite://home"))
        sb_layout.addWidget(new_tab_btn)

        self.tab_list = QListWidget()
        self.tab_list.setObjectName("TabList")
        self.tab_list.currentRowChanged.connect(self.switch_to_tab)
        self.tab_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tab_list.customContextMenuRequested.connect(self.show_tab_context_menu)
        sb_layout.addWidget(self.tab_list, stretch=1)

        # Sidebar Quick Footer Buttons
        sb_footer = QHBoxLayout()
        btn_ds = QPushButton("DataStore")
        btn_ds.setObjectName("ActionBtn")
        btn_ds.clicked.connect(self.open_datastore_dialog)
        btn_hist = QPushButton("History")
        btn_hist.setObjectName("ActionBtn")
        btn_hist.clicked.connect(lambda: self.navigate_to("argonite://history"))
        btn_bm = QPushButton("Bookmarks")
        btn_bm.setObjectName("ActionBtn")
        btn_bm.clicked.connect(lambda: self.navigate_to("argonite://bookmarks"))
        sb_footer.addWidget(btn_ds)
        sb_footer.addWidget(btn_hist)
        sb_footer.addWidget(btn_bm)
        sb_layout.addLayout(sb_footer)

        body_layout.addWidget(self.sidebar_frame)

        # Central Web Viewport Splitter
        self.web_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.primary_stack = QStackedWidget()
        self.web_splitter.addWidget(self.primary_stack)

        # Secondary Split-Screen WebView
        self.split_container = QWidget()
        split_layout = QVBoxLayout(self.split_container)
        split_layout.setContentsMargins(0, 0, 0, 0)
        split_layout.setSpacing(0)

        self.split_url_bar = QLineEdit()
        self.split_url_bar.setObjectName("UrlBar")
        self.split_url_bar.setPlaceholderText("Split View URL or search...")
        self.split_url_bar.returnPressed.connect(self.navigate_split_view)
        split_layout.addWidget(self.split_url_bar)

        self.split_web_view = self._create_web_view()
        self.split_web_view.urlChanged.connect(
            lambda qurl: self.split_url_bar.setText(qurl.toString())
        )
        split_layout.addWidget(self.split_web_view, stretch=1)

        self.web_splitter.addWidget(self.split_container)
        self.split_container.hide()

        body_layout.addWidget(self.web_splitter, stretch=1)
        root_layout.addLayout(body_layout, stretch=1)

        # Download Status Bar
        self.download_bar = QFrame()
        self.download_bar.setObjectName("TopToolbar")
        dl_layout = QHBoxLayout(self.download_bar)
        dl_layout.setContentsMargins(12, 6, 12, 6)
        self.download_label = QLabel("Downloading...")
        self.download_progress = QProgressBar()
        self.download_progress.setFixedHeight(6)
        btn_close_dl = QPushButton("Dismiss")
        btn_close_dl.setObjectName("ActionBtn")
        btn_close_dl.clicked.connect(self.download_bar.hide)
        dl_layout.addWidget(self.download_label)
        dl_layout.addWidget(self.download_progress, stretch=1)
        dl_layout.addWidget(btn_close_dl)
        self.download_bar.hide()
        root_layout.addWidget(self.download_bar)

        self.root_stack.addWidget(main_container)

        # Panic / Cloak Decoy Workspace (F9)
        self.panic_widget = QTextEdit()
        self.panic_widget.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                font-family: "Consolas", "Courier New", monospace;
                font-size: 13px;
                padding: 24px;
                border: none;
            }
        """)
        self.panic_widget.setPlainText(
            "# Q4 System Architecture & Data Pipeline Notes\n\n"
            "## 1. Ingestion Layer Latency Metrics\n"
            "- Batch interval reduced from 500ms to 120ms across worker nodes.\n"
            "- Memory footprint stabilized at 1.42 GB under peak load.\n\n"
            "## 2. Schema Migration Checklist\n"
            "- [x] Verify foreign key indexes on primary replica\n"
            "- [x] Run dry-run migration script on staging cluster\n"
            "- [ ] Benchmark read-replica throughput post-vacuum\n\n"
            "(Press F9 to exit notes view)"
        )
        self.root_stack.addWidget(self.panic_widget)

    def _make_tool_btn(self, icon_name: str, tooltip: str, callback) -> QToolButton:
        btn = QToolButton()
        btn.setIcon(load_icon(icon_name))
        btn.setIconSize(QSize(18, 18))
        btn.setToolTip(tooltip)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(callback)
        return btn

    def _create_web_view(self) -> QWebEngineView:
        view = QWebEngineView(self)
        page = QWebEnginePage(self.profile, view)
        view.setPage(page)

        settings = view.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.ScrollAnimatorEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.PluginsEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.WebGLEnabled, True)
        return view

    def _register_shortcuts(self) -> None:
        QShortcut(QKeySequence("Ctrl+T"), self, activated=lambda: self.add_new_tab("argonite://home"))
        QShortcut(QKeySequence("Ctrl+W"), self, activated=self.close_current_tab)
        QShortcut(QKeySequence("Ctrl+Shift+T"), self, activated=self.restore_closed_tab)
        QShortcut(QKeySequence("Ctrl+L"), self, activated=self.focus_url_bar)
        QShortcut(QKeySequence("Ctrl+K"), self, activated=self.open_command_palette)
        QShortcut(QKeySequence("Ctrl+Shift+E"), self, activated=self.open_datatransfer_dialog)
        QShortcut(QKeySequence("Ctrl+Shift+D"), self, activated=self.open_datastore_dialog)
        QShortcut(QKeySequence("Ctrl+B"), self, activated=self.toggle_sidebar)
        QShortcut(QKeySequence("Ctrl+Shift+S"), self, activated=self.toggle_split_view)
        QShortcut(QKeySequence("Ctrl+D"), self, activated=self.toggle_current_bookmark)
        QShortcut(QKeySequence("Ctrl+R"), self, activated=self.reload_page)
        QShortcut(QKeySequence("F5"), self, activated=self.reload_page)
        QShortcut(QKeySequence("F9"), self, activated=self.toggle_panic_mode)
        QShortcut(QKeySequence("Alt+Left"), self, activated=self.go_back)
        QShortcut(QKeySequence("Alt+Right"), self, activated=self.go_forward)

    # ========================================================================
    # TAB & NAVIGATION ENGINE (SIGNAL-SAFE)
    # ========================================================================
    def current_web_view(self) -> QWebEngineView | None:
        if 0 <= self.current_tab_index < len(self.tabs):
            return self.tabs[self.current_tab_index]["view"]
        return None

    def current_url(self) -> str:
        if 0 <= self.current_tab_index < len(self.tabs):
            return self.tabs[self.current_tab_index]["url"]
        return ""

    def add_new_tab(self, target_url: str = "argonite://home") -> None:
        view = self._create_web_view()
        tab_record = {"view": view, "url": target_url}
        self.tabs.append(tab_record)
        self.primary_stack.addWidget(view)

        self.tab_list.blockSignals(True)
        list_item = QListWidgetItem(f"{len(self.tabs)}. New Tab")
        self.tab_list.addItem(list_item)
        new_idx = len(self.tabs) - 1
        self.tab_list.setCurrentRow(new_idx)
        self.tab_list.blockSignals(False)

        view.titleChanged.connect(lambda title, v=view: self._on_tab_title_changed(v, title))
        view.urlChanged.connect(lambda qurl, v=view: self._on_tab_url_changed(v, qurl))
        view.loadStarted.connect(self._on_load_started)
        view.loadProgress.connect(self._on_load_progress)
        view.loadFinished.connect(lambda ok, v=view: self._on_load_finished(v, ok))

        self.switch_to_tab(new_idx)
        self.navigate_to(target_url)

    def switch_to_tab(self, index: int) -> None:
        if index < 0 or index >= len(self.tabs):
            return
        self.current_tab_index = index
        tab = self.tabs[index]
        self.primary_stack.setCurrentWidget(tab["view"])
        self.tab_list.blockSignals(True)
        self.tab_list.setCurrentRow(index)
        self.tab_list.blockSignals(False)
        self.url_bar.setText(tab["url"])
        self._update_star_icon(tab["url"])

    def close_current_tab(self) -> None:
        self.close_tab_at(self.current_tab_index)

    def close_tab_at(self, index: int) -> None:
        if len(self.tabs) <= 1:
            self.navigate_to("argonite://home")
            return
        if index < 0 or index >= len(self.tabs):
            return
        removed = self.tabs.pop(index)
        if not removed["url"].startswith("argonite://"):
            self.closed_tab_urls.append(removed["url"])

        self.tab_list.blockSignals(True)
        self.tab_list.takeItem(index)
        self.tab_list.blockSignals(False)

        self.primary_stack.removeWidget(removed["view"])
        removed["view"].setPage(None)
        removed["view"].deleteLater()

        next_idx = min(index, len(self.tabs) - 1)
        self.switch_to_tab(next_idx)

    def restore_closed_tab(self) -> None:
        if self.closed_tab_urls:
            self.add_new_tab(self.closed_tab_urls.pop())

    def show_tab_context_menu(self, pos) -> None:
        item = self.tab_list.itemAt(pos)
        if not item:
            return
        idx = self.tab_list.row(item)
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: #16161b; border: 1px solid #2c2c35; color: #f4f4f5; padding: 4px; }
            QMenu::item { padding: 6px 18px; border-radius: 4px; }
            QMenu::item:selected { background-color: #272730; }
        """)
        act_dup = menu.addAction("Duplicate Tab")
        act_extract = menu.addAction("Extract Data from Tab (DataTransfer)")
        act_mute = menu.addAction("Toggle Audio Mute")
        menu.addSeparator()
        act_close = menu.addAction("Close Tab (Ctrl+W)")

        chosen = menu.exec(self.tab_list.mapToGlobal(pos))
        if chosen == act_dup:
            self.add_new_tab(self.tabs[idx]["url"])
        elif chosen == act_extract:
            self.switch_to_tab(idx)
            self.open_datatransfer_dialog()
        elif chosen == act_mute:
            page = self.tabs[idx]["view"].page()
            page.setAudioMuted(not page.isAudioMuted())
        elif chosen == act_close:
            self.close_tab_at(idx)

    def navigate_to(self, raw_input: str) -> None:
        if self.current_tab_index < 0:
            return
        text = raw_input.strip()
        if not text:
            return

        tab = self.tabs[self.current_tab_index]
        view: QWebEngineView = tab["view"]

        if text.startswith("argonite://"):
            page_key = text.replace("argonite://", "").strip("/") or "home"
            tab["url"] = f"argonite://{page_key}"
            self.url_bar.setText(tab["url"])
            local_qurl = render_internal_page_to_file(
                page_key, self.db, self.blocked_total, self.search_engine_url
            )
            view.setUrl(local_qurl)
            self._update_star_icon(tab["url"])
            return

        if "://" not in text:
            if "." in text and " " not in text:
                target_url = "https://" + text
            else:
                target_url = self.search_engine_url + urllib.parse.quote_plus(text)
        else:
            target_url = text

        tab["url"] = target_url
        self.url_bar.setText(target_url)
        view.setUrl(QUrl(target_url))
        self._update_star_icon(target_url)

    def _on_tab_title_changed(self, view: QWebEngineView, title: str) -> None:
        for idx, tab in enumerate(self.tabs):
            if tab["view"] == view:
                clean = (title or "Untitled")[:28]
                item = self.tab_list.item(idx)
                if item:
                    item.setText(f"{idx + 1}. {clean}")
                if idx == self.current_tab_index:
                    self.setWindowTitle(f"{title} — Argonite v2.5")
                self.db.add_history(title, tab["url"])
                break

    def _on_tab_url_changed(self, view: QWebEngineView, qurl: QUrl) -> None:
        url_str = qurl.toString()
        if url_str.startswith("data:") or "argonite_" in url_str:
            return
        for idx, tab in enumerate(self.tabs):
            if tab["view"] == view:
                tab["url"] = url_str
                if idx == self.current_tab_index:
                    self.url_bar.setText(url_str)
                    self._update_star_icon(url_str)
                break

    def _on_load_started(self) -> None:
        self.progress_bar.setValue(10)
        self.progress_bar.show()

    def _on_load_progress(self, val: int) -> None:
        self.progress_bar.setValue(val)

    def _on_load_finished(self, view: QWebEngineView, ok: bool) -> None:
        self.progress_bar.hide()
        if not ok:
            return
        if self.custom_css.strip():
            escaped_css = json.dumps(self.custom_css)
            js_code = f"""
            (function() {{
                const s = document.createElement('style');
                s.textContent = {escaped_css};
                if (document.head) document.head.appendChild(s);
            }})();
            """
            view.page().runJavaScript(js_code)
        if self.custom_js.strip():
            view.page().runJavaScript(self.custom_js)

    # ========================================================================
    # SHIELD, DATATRANSFER, DATASTORE & WORKSPACE ACTIONS
    # ========================================================================
    def _on_shield_request_blocked(self, domain: str, full_url: str) -> None:
        """Runs safely on the Main GUI Thread via Qt QueuedConnection."""
        self.blocked_total += 1
        self.shield_badge.setText(str(self.blocked_total))
        ts = datetime.now().strftime("%H:%M:%S")
        self.blocked_log.append(f"[{ts}] BLOCKED {domain}  ->  {full_url}")
        if len(self.blocked_log) > 400:
            self.blocked_log.pop(0)

    def set_shield_enabled(self, enabled: bool) -> None:
        self.shield.enabled = enabled
        icon_name = "shield-check" if enabled else "shield-off"
        self.btn_shield.setIcon(load_icon(icon_name))

    def open_shield_console(self) -> None:
        dlg = ShieldConsoleDialog(self)
        dlg.exec()

    def open_datatransfer_dialog(self) -> None:
        dlg = DataTransferDialog(self)
        dlg.exec()

    def open_datastore_dialog(self) -> None:
        dlg = DataStoreStudioDialog(self)
        dlg.exec()

    def go_back(self) -> None:
        view = self.current_web_view()
        if view:
            view.back()

    def go_forward(self) -> None:
        view = self.current_web_view()
        if view:
            view.forward()

    def reload_page(self) -> None:
        if self.current_tab_index >= 0:
            tab = self.tabs[self.current_tab_index]
            if tab["url"].startswith("argonite://"):
                self.navigate_to(tab["url"])
            else:
                tab["view"].reload()

    def focus_url_bar(self) -> None:
        self.url_bar.setFocus()
        self.url_bar.selectAll()

    def toggle_sidebar(self) -> None:
        self.sidebar_frame.setVisible(not self.sidebar_frame.isVisible())

    def toggle_split_view(self) -> None:
        self.split_view_active = not self.split_view_active
        if self.split_view_active:
            self.split_container.show()
            if self.split_web_view.url().isEmpty():
                self.split_web_view.setUrl(QUrl("https://duckduckgo.com"))
            self.web_splitter.setSizes([650, 650])
        else:
            self.split_container.hide()

    def navigate_split_view(self) -> None:
        raw = self.split_url_bar.text().strip()
        if not raw:
            return
        if "://" not in raw:
            url = "https://" + raw if ("." in raw and " " not in raw) else self.search_engine_url + urllib.parse.quote_plus(raw)
        else:
            url = raw
        self.split_web_view.setUrl(QUrl(url))

    def toggle_current_bookmark(self) -> None:
        if self.current_tab_index < 0:
            return
        tab = self.tabs[self.current_tab_index]
        title = tab["view"].title() or tab["url"]
        self.db.toggle_bookmark(title, tab["url"])
        self._update_star_icon(tab["url"])

    def _update_star_icon(self, url: str) -> None:
        is_bm = self.db.is_bookmarked(url)
        self.btn_star.setIcon(load_icon("star-filled" if is_bm else "star"))

    def toggle_panic_mode(self) -> None:
        self.panic_mode_active = not self.panic_mode_active
        if self.panic_mode_active:
            self.root_stack.setCurrentIndex(1)
            self.setWindowTitle("architecture_notes.md — Visual Studio Code")
            for tab in self.tabs:
                tab["view"].page().setAudioMuted(True)
        else:
            self.root_stack.setCurrentIndex(0)
            self.setWindowTitle("Argonite v2.5")
            for tab in self.tabs:
                tab["view"].page().setAudioMuted(False)

    def open_command_palette(self) -> None:
        dlg = CommandPaletteDialog(self)
        geo = self.geometry()
        dlg.move(geo.center().x() - dlg.width() // 2, geo.top() + 80)
        dlg.exec()

    def handle_download(self, download: QWebEngineDownloadRequest) -> None:
        default_dir = Path.home() / "Downloads"
        suggested = default_dir / download.downloadFileName()
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save File — Argonite v2.5", str(suggested)
        )
        if not save_path:
            download.cancel()
            return

        target = Path(save_path)
        download.setDownloadDirectory(str(target.parent))
        download.setDownloadFileName(target.name)
        download.accept()

        self.download_bar.show()
        self.download_label.setText(f"Downloading {target.name}...")
        download.receivedBytesChanged.connect(
            lambda: self._update_download_progress(download)
        )
        download.isFinishedChanged.connect(
            lambda: self.download_label.setText(f"Completed: {target.name}")
        )

    def _update_download_progress(self, download: QWebEngineDownloadRequest) -> None:
        total = download.totalBytes()
        received = download.receivedBytes()
        if total > 0:
            self.download_progress.setValue(int((received / total) * 100))

    def open_injector_dialog(self) -> None:
        dlg = QDialog(self)
        dlg.setWindowTitle("Userscript & Custom CSS Injector — Argonite v2.5")
        dlg.resize(540, 440)
        dlg.setStyleSheet("background-color: #121216; color: #f4f4f5;")
        layout = QVBoxLayout(dlg)

        layout.addWidget(QLabel("Custom CSS (Applied to every page on load):"))
        css_edit = QTextEdit()
        css_edit.setStyleSheet("background:#18181e; border:1px solid #2b2b36; font-family:monospace;")
        css_edit.setPlainText(self.custom_css)
        layout.addWidget(css_edit)

        layout.addWidget(QLabel("Custom JavaScript (Executed on page load):"))
        js_edit = QTextEdit()
        js_edit.setStyleSheet("background:#18181e; border:1px solid #2b2b36; font-family:monospace;")
        js_edit.setPlainText(self.custom_js)
        layout.addWidget(js_edit)

        btn_save = QPushButton("Save & Apply to Current Tab")
        btn_save.setStyleSheet("background:#272730; padding:8px; border-radius:6px;")
        def save_injector():
            self.custom_css = css_edit.toPlainText()
            self.custom_js = js_edit.toPlainText()
            self.db.set_setting("custom_css", self.custom_css)
            self.db.set_setting("custom_js", self.custom_js)
            dlg.accept()
            self.reload_page()
        btn_save.clicked.connect(save_injector)
        layout.addWidget(btn_save)
        dlg.exec()

    def open_settings_dialog(self) -> None:
        dlg = QDialog(self)
        dlg.setWindowTitle("Network, Privacy & User-Agent Settings — Argonite v2.5")
        dlg.resize(480, 320)
        dlg.setStyleSheet("background-color: #121216; color: #f4f4f5;")
        layout = QVBoxLayout(dlg)

        layout.addWidget(QLabel("Search Engine:"))
        engine_combo = QComboBox()
        engine_combo.setStyleSheet("background:#18181e; padding:6px; border:1px solid #2c2c35;")
        engines = [
            ("DuckDuckGo (Privacy Default)", "https://duckduckgo.com/?q="),
            ("Brave Search", "https://search.brave.com/search?q="),
            ("Google", "https://www.google.com/search?q="),
            ("Startpage", "https://www.startpage.com/do/dsearch?query="),
        ]
        for label, url in engines:
            engine_combo.addItem(label, url)
            if url == self.search_engine_url:
                engine_combo.setCurrentIndex(engine_combo.count() - 1)
        layout.addWidget(engine_combo)

        layout.addWidget(QLabel("User-Agent Spoofer Profile:"))
        ua_combo = QComboBox()
        ua_combo.setStyleSheet("background:#18181e; padding:6px; border:1px solid #2c2c35;")
        ua_profiles = [
            ("Default Chromium Desktop", ""),
            ("Windows 11 — Firefox 132", "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:132.0) Gecko/20100101 Firefox/132.0"),
            ("macOS Sequoia — Safari 18", "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15"),
            ("iOS 18 — iPhone Mobile", "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"),
        ]
        for label, ua in ua_profiles:
            ua_combo.addItem(label, ua)
        layout.addWidget(ua_combo)

        layout.addWidget(QLabel("Custom Proxy (format: host:port or leave blank for direct):"))
        proxy_input = QLineEdit(self.db.get_setting("proxy_addr", ""))
        proxy_input.setPlaceholderText("e.g. 127.0.0.1:8080 or 127.0.0.1:9050")
        proxy_input.setStyleSheet("background:#18181e; padding:6px; border:1px solid #2c2c35;")
        layout.addWidget(proxy_input)

        proxy_type_combo = QComboBox()
        proxy_type_combo.setStyleSheet("background:#18181e; padding:6px; border:1px solid #2c2c35;")
        proxy_type_combo.addItem("HTTP Proxy", "http")
        proxy_type_combo.addItem("SOCKS5 Proxy (Tor / SSH Tunnel)", "socks5")
        layout.addWidget(proxy_type_combo)

        btn_apply = QPushButton("Apply Configuration")
        btn_apply.setStyleSheet("background:#272730; padding:9px; border-radius:6px; margin-top:10px;")
        def apply_settings():
            self.search_engine_url = engine_combo.currentData()
            self.db.set_setting("search_engine", self.search_engine_url)

            chosen_ua = ua_combo.currentData()
            if chosen_ua:
                self.profile.setHttpUserAgent(chosen_ua)

            proxy_str = proxy_input.text().strip()
            self.db.set_setting("proxy_addr", proxy_str)
            if ":" in proxy_str:
                host, port_s = proxy_str.split(":", 1)
                if port_s.isdigit():
                    ptype = (
                        QNetworkProxy.ProxyType.Socks5Proxy
                        if proxy_type_combo.currentData() == "socks5"
                        else QNetworkProxy.ProxyType.HttpProxy
                    )
                    QNetworkProxy.setApplicationProxy(QNetworkProxy(ptype, host, int(port_s)))
            else:
                QNetworkProxy.setApplicationProxy(QNetworkProxy(QNetworkProxy.ProxyType.NoProxy))

            dlg.accept()
            self.reload_page()

        btn_apply.clicked.connect(apply_settings)
        layout.addWidget(btn_apply)
        dlg.exec()

    def clear_browsing_data(self) -> None:
        self.db.clear_history()
        self.profile.cookieStore().deleteAllCookies()
        self.profile.clearHttpCache()
        QMessageBox.information(
            self, "Argonite v2.5", "Browsing history, cookies, and cache cleared."
        )

    def closeEvent(self, event) -> None:
        """Cleanly detach interceptor and dispose all WebEngine pages before exit to prevent C++ crashes."""
        try:
            self.profile.setUrlRequestInterceptor(None)
            for tab in self.tabs:
                view = tab["view"]
                view.stop()
                view.setPage(None)
                view.deleteLater()
            self.tabs.clear()
            self.split_web_view.stop()
            self.split_web_view.setPage(None)
        except Exception:
            pass
        super().closeEvent(event)


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("Argonite v2.5")
    window = ArgoniteBrowser()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()