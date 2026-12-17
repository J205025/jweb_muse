import hashlib
import json
import logging
import threading
import time
from pathlib import Path
from typing import Dict, List, Optional
import uuid

import feedparser
import requests

PODCAST_CACHE_DIR = Path("static") / "assets" / "english" / "podcast_cache"
PODCAST_CHANNELS_FILE = Path("static") / "assets" / "english" / "podcast_channels.json"
PODCAST_CACHE_TTL_SECONDS = 1800  # 30 minutes
_refresh_lock = threading.Lock()
_refreshing_keys = set()

DEFAULT_PODCAST_CHANNELS = [
    {
        "id": "daily",
        "label": "Daily",
        "url": "https://feeds.simplecast.com/54nAGcIl",
    },
    {
        "id": "economist",
        "label": "Economist",
        "url": "https://access.acast.com/rss/ec380acc-fe13-46a0-991f-a1e508d126f8",
    },
    {
        "id": "cnn5",
        "label": "CNN 5 Things",
        "url": "https://feeds.megaphone.fm/WMHY2007701094",
    },
    {
        "id": "meetthepress",
        "label": "Meet the Press",
        "url": "https://podcastfeeds.nbcnews.com/nbc-meet-the-press",
    },
]


def save_podcast_channels(channels: List[Dict]) -> None:
    PODCAST_CHANNELS_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = PODCAST_CHANNELS_FILE.with_suffix(".tmp")
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(channels, f, ensure_ascii=False, indent=2)
    tmp_path.replace(PODCAST_CHANNELS_FILE)


def load_podcast_channels() -> List[Dict]:
    if not PODCAST_CHANNELS_FILE.is_file():
        save_podcast_channels(DEFAULT_PODCAST_CHANNELS)
        return [dict(item) for item in DEFAULT_PODCAST_CHANNELS]
    try:
        with open(PODCAST_CHANNELS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            normalized = []
            for item in data:
                if isinstance(item, dict) and item.get("label") and item.get("url"):
                    normalized.append(
                        {
                            "id": str(item.get("id") or uuid.uuid4().hex[:12]),
                            "label": str(item["label"]).strip(),
                            "url": str(item["url"]).strip(),
                        }
                    )
            return normalized
    except Exception as e:
        logging.warning("Failed to read podcast channels %s: %s", PODCAST_CHANNELS_FILE, e)
    return [dict(item) for item in DEFAULT_PODCAST_CHANNELS]


def _cache_file_for(feed_url: str, limit: Optional[int]) -> Path:
    raw_key = f"{feed_url}_{limit}"
    digest = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()[:24]
    return PODCAST_CACHE_DIR / f"{digest}.json"


def parse_rss_feed(feed_url: str, limit: int = None) -> Dict:
    """
    Fetches and parses an RSS feed from the given URL.
    Uses requests with a timeout to avoid hanging indefinitely on slow feeds.
    """
    try:
        resp = requests.get(
            feed_url,
            timeout=25,
            headers={"User-Agent": "Mozilla/5.0 (compatible; PiStockPodcast/1.0)"},
        )
        resp.raise_for_status()
        feed = feedparser.parse(resp.content)
    except Exception:
        feed = feedparser.parse(feed_url)

    feed_info = {
        "title": feed.feed.get("title"),
        "link": feed.feed.get("link"),
        "description": feed.feed.get("description"),
        "image": feed.feed.get("image", {}).get("href")
        or feed.feed.get("itunes_image")
        or (feed.feed.get("image") and feed.feed.image.get("href")),
    }

    episodes = []
    for entry in feed.entries:
        if limit is not None and len(episodes) >= limit:
            break

        episode = {
            "id": entry.get("id") or entry.get("guid"),
            "title": entry.get("title"),
            "published": entry.get("published"),
            "link": entry.get("link"),
            "description": entry.get("description"),
            "summary": entry.get("summary") or entry.get("itunes_summary"),
            "image": entry.get("image", {}).get("href")
            or entry.get("itunes_image")
            or (entry.get("image") and entry.image.get("href")),
            "audio_url": None,
            "audio_length": None,
            "audio_type": None,
            "duration": entry.get("itunes_duration"),
        }

        if "enclosures" in entry and len(entry.enclosures) > 0:
            enclosure = entry.enclosures[0]
            episode["audio_url"] = enclosure.get("href")
            episode["audio_length"] = enclosure.get("length")
            episode["audio_type"] = enclosure.get("type")

        episodes.append(episode)

    return {"feed_info": feed_info, "episodes": episodes}


def _write_disk_cache(cache_path: Path, data: Dict) -> None:
    PODCAST_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tmp_path = cache_path.with_suffix(".tmp")
    payload = {"updated_at": time.time(), "data": data}
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)
    tmp_path.replace(cache_path)


def _read_disk_cache(cache_path: Path) -> Optional[Dict]:
    if not cache_path.is_file():
        return None
    try:
        with open(cache_path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        if isinstance(payload, dict) and "data" in payload:
            return payload
    except Exception as e:
        logging.warning("Failed to read podcast cache %s: %s", cache_path, e)
    return None


def refresh_podcast_feed_cache(feed_url: str, limit: Optional[int]) -> Dict:
    cache_path = _cache_file_for(feed_url, limit)
    cache_key = cache_path.name
    with _refresh_lock:
        if cache_key in _refreshing_keys:
            existing = _read_disk_cache(cache_path)
            return existing["data"] if existing else {}
        _refreshing_keys.add(cache_key)
    try:
        data = parse_rss_feed(feed_url, limit=limit)
        if data and (data.get("episodes") or data.get("feed_info", {}).get("title")):
            _write_disk_cache(cache_path, data)
        return data
    finally:
        with _refresh_lock:
            _refreshing_keys.discard(cache_key)


def get_podcast_feed_cached(
    feed_url: str,
    limit: Optional[int] = None,
    schedule_refresh=None,
    force_refresh: bool = False,
) -> Dict:
    """
    Stale-while-revalidate disk cache for podcast RSS feeds.
    Returns cached JSON immediately if available, refreshing in background when stale.
    """
    if force_refresh:
        return refresh_podcast_feed_cache(feed_url, limit)

    cache_path = _cache_file_for(feed_url, limit)
    cached = _read_disk_cache(cache_path)
    if cached:
        updated_at = float(cached.get("updated_at") or 0)
        if time.time() - updated_at > PODCAST_CACHE_TTL_SECONDS and schedule_refresh:
            schedule_refresh(refresh_podcast_feed_cache, feed_url, limit)
        return cached["data"]

    return refresh_podcast_feed_cache(feed_url, limit)
