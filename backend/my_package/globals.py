import os, io, json, asyncio
from pathlib import Path
from my_package.mpd_controller import MPDClientController
import httpx
from cachetools import TTLCache
from my_package.config import MUSIC_BASE_FOLDER
from my_package.database import SessionLocal
from my_package.models import MarketHoliday
from datetime import datetime, timedelta

music_Basefolder = MUSIC_BASE_FOLDER
music_Type = []
mpd_player = MPDClientController(music_base_path=music_Basefolder)
http_client = httpx.AsyncClient(timeout=10.0)


def genFilelist(subfolder):
    global music_Basefolder
    songs = []
    for path, subdirs, files in os.walk(music_Basefolder + subfolder, followlinks=True):
        path = path[len(music_Basefolder) :]
        if path.startswith("/"):
            path = path[1:]
        path = path + "/"
        if path == "/":
            path = ""
        files = [path + file for file in files]
        songs = songs + files
    songs = [f for f in songs if f.lower().endswith((".mp3", ".flac"))]
    songs.sort()
    return songs


NUXT_DIST_PATH = Path("../frontend/.output/public")

holiday_cache = TTLCache(maxsize=1, ttl=86400)


async def get_holidays():
    if "holidays" in holiday_cache:
        return holiday_cache["holidays"]

    db = SessionLocal()
    try:
        db_holidays = db.query(MarketHoliday).all()
        holidays = {datetime.strptime(h.date, "%Y-%m-%d").date() for h in db_holidays}

        twstock_holiday_url = (
            "https://openapi.twse.com.tw/v1/holidaySchedule/holidaySchedule"
        )
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(twstock_holiday_url)
                response.raise_for_status()
                data = response.json()
                new_holidays_found = False
                for item in data:
                    if "交易日" not in item.get("Name", ""):
                        date_str = item["Date"]
                        try:
                            if len(date_str) == 7 and date_str.isdigit():
                                roc_year = int(date_str[:3])
                                gregorian_year = roc_year + 1911
                                gregorian_date_str = str(gregorian_year) + date_str[3:]
                                dt = datetime.strptime(gregorian_date_str, "%Y%m%d")
                                d_date = dt.date()
                            else:
                                dt = datetime.strptime(date_str, "%Y%m%d")
                                d_date = dt.date()

                            if d_date not in holidays:
                                holidays.add(d_date)
                                new_holidays_found = True
                                db.add(
                                    MarketHoliday(
                                        date=d_date.strftime("%Y-%m-%d"),
                                        name=item.get("Name", ""),
                                    )
                                )
                        except ValueError:
                            continue

                if new_holidays_found:
                    db.commit()

        except Exception as e:
            print(f"Error fetching holiday schedule: {e}")

        holiday_cache["holidays"] = holidays
        return holidays
    finally:
        db.close()


from pydantic import BaseModel
from typing import Optional, List


class CronJobPayload(BaseModel):
    task_name: str
    hour: int
    minute: int
    day_of_week: Optional[List[int]] = None


class StreamRequest(BaseModel):
    stream_url: str
    title: str
    artist: str


class PlaylistDeleteSongPayload(BaseModel):
    pi_plname: str
    songpos: int


class YouTubeAddPayload(BaseModel):
    playlist_name: str
    youtube_url: str


class SaveSelectionPayload(BaseModel):
    playlist_name: str
    songs: List[str]


async def get_previous_trading_day(start_date):
    """Finds the first valid trading day before a given date."""
    holidays = await get_holidays()
    current_date = start_date - timedelta(days=1)
    while True:
        if current_date.weekday() < 5 and current_date not in holidays:
            return current_date
        current_date -= timedelta(days=1)


class StockCodeList(BaseModel):
    stock_codes: List[str]


from typing import Any


class MyTWStockListUpdate(BaseModel):
    stock_list: list


class GpxOrderRequest(BaseModel):
    order: list


class GpxTitleRequest(BaseModel):
    name: str
    title: str

class GpxCategoriesUpdate(BaseModel):
    categories: list
    mapping: dict


podcast_cache = TTLCache(maxsize=100, ttl=3600)

from sqlalchemy.orm import Session
from my_package.models import GlobalStockState


def sync_global_states_to_list(db: Session, stocks, today_str: str):
    stock_codes = [s.stock_code for s in stocks]
    if not stock_codes:
        return
    global_states = (
        db.query(GlobalStockState)
        .filter(
            GlobalStockState.stock_code.in_(stock_codes),
            GlobalStockState.update_date == today_str,
        )
        .all()
    )
    gs_map = {gs.stock_code: gs for gs in global_states}

    dirty = False
    for stock in stocks:
        gs = gs_map.get(stock.stock_code)
        if gs:
            if (
                stock.state1 != gs.state1
                or stock.state2 != gs.state2
                or stock.state3 != gs.state3
                or stock.state4 != gs.state4
                or stock.state5 != gs.state5
                or stock.state6 != gs.state6
            ):
                stock.state1 = gs.state1
                stock.state2 = gs.state2
                stock.state3 = gs.state3
                stock.state4 = gs.state4
                stock.state5 = gs.state5
                stock.state6 = gs.state6
                dirty = True
    if dirty:
        db.commit()


import os


def genFilelist(subfolder):
    global music_Basefolder
    songs = []
    for path, subdirs, files in os.walk(music_Basefolder + subfolder, followlinks=True):
        path = path[len(music_Basefolder) :]
        if path.startswith("/"):
            path = path[1:]
        path = path + "/"
        if path == "/":
            path = ""
        files = [path + file for file in files]
        songs = songs + files
    songs = [f for f in songs if f.lower().endswith((".mp3", ".flac"))]
    songs.sort()
    return songs

class WeblinkItem(BaseModel):
    name: str
    url: str
    domain: str
    category: str = "自行車網站"

class WeblinksUpdate(BaseModel):
    websites: List[WeblinkItem]

class GpxDeleteRequest(BaseModel):
    name: str
    password: str

class WeblinkDeleteRequest(BaseModel):
    index: int
    password: str
