import logging
import time
import urllib.parse
import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

DEFAULT_PODCAST_FEEDS = [
    "https://feeds.simplecast.com/54nAGcIl",
    "https://access.acast.com/rss/ec380acc-fe13-46a0-991f-a1e508d126f8",
    "https://feeds.megaphone.fm/WMHY2007701094",
    "https://podcastfeeds.nbcnews.com/nbc-meet-the-press",
]


def fetch_channel_urls(base_url: str):
    try:
        resp = requests.get(f"{base_url}/api/podcast_channels", timeout=15.0)
        if resp.status_code == 200:
            data = resp.json()
            channels = data.get("channels") if isinstance(data, dict) else None
            if isinstance(channels, list):
                urls = [ch.get("url") for ch in channels if isinstance(ch, dict) and ch.get("url")]
                if urls:
                    return urls
    except Exception as e:
        logging.warning(f"Failed to fetch dynamic podcast channels, using defaults: {e}")
    return DEFAULT_PODCAST_FEEDS


def warm_up_podcast_cache():
    base_url = "http://127.0.0.1:8888"
    feed_urls = fetch_channel_urls(base_url)
    for feed_url in feed_urls:
        encoded_url = urllib.parse.quote(feed_url, safe="")
        url = f"{base_url}/api/podcast_feed?feed_url={encoded_url}&limit=3&force_refresh=true"
        logging.info(f"Refreshing {url}...")
        try:
            response = requests.get(url, timeout=90.0)
            if response.status_code == 200:
                logging.info(f"Successfully cached: {feed_url}")
            else:
                logging.error(f"Failed to cache {feed_url}: HTTP {response.status_code}")
        except Exception as e:
            logging.error(f"Error fetching {feed_url}: {e}")
        time.sleep(2)


if __name__ == "__main__":
    warm_up_podcast_cache()
