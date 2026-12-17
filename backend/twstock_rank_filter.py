import os
import re
import json
import requests
from datetime import datetime


def _strip_html(text: str) -> str:
    cleaned = re.sub(r"<[^>]+>", "", text)
    cleaned = cleaned.replace("&nbsp;", " ").strip()
    return cleaned


def _parse_int_vol(val_str: str):
    try:
        s = val_str.replace(",", "").strip()
        if s in ("", "--", "---", "----", "None"):
            return None
        return int(float(s))
    except Exception:
        return None


def _get_gregorian_date(tw_date_str: str):
    if not tw_date_str:
        return None
    s = str(tw_date_str).strip()
    if len(s) == 7 and s.isdigit():
        return f"{int(s[:3]) + 1911}{s[3:]}"
    if len(s) == 8 and s.isdigit():
        return s
    return None


def load_volume_map_from_dailydata(dailydata_dir: str, date_str: str) -> dict[str, int]:
    """Load {stock_code: volume_in_lots} for date_str from local dailydata/ JSON files."""
    vol_map: dict[str, int] = {}
    if not dailydata_dir or not os.path.isdir(dailydata_dir):
        return vol_map

    twse_file = os.path.join(dailydata_dir, f"STOCK_DAY_ALL_{date_str}.json")
    if os.path.isfile(twse_file):
        try:
            with open(twse_file, "r", encoding="utf-8") as f:
                for item in json.load(f):
                    code = str(item.get("Code", "")).strip()
                    raw_vol = _parse_int_vol(str(item.get("TradeVolume", "")))
                    if code and raw_vol is not None:
                        vol_map[code] = round(raw_vol / 1000)
        except Exception as e:
            print(f"[Warn] Failed reading {twse_file}: {e}")

    tpex_file = os.path.join(dailydata_dir, f"tpex_mainboard_daily_close_quotes_{date_str}.json")
    if os.path.isfile(tpex_file):
        try:
            with open(tpex_file, "r", encoding="utf-8") as f:
                for item in json.load(f):
                    code = str(item.get("SecuritiesCompanyCode", "")).strip()
                    raw_vol = _parse_int_vol(str(item.get("TradingShares", "")))
                    if code and raw_vol is not None and code not in vol_map:
                        vol_map[code] = round(raw_vol / 1000)
        except Exception as e:
            print(f"[Warn] Failed reading {tpex_file}: {e}")

    return vol_map


def fetch_live_volume_map(target_date_str: str, cache: dict) -> dict[str, int]:
    """Fetch TWSE/TPEX OpenAPI daily close quotes once (cached) when dailydata/ file is not yet saved."""
    if "live_dates" not in cache:
        vol_map: dict[str, int] = {}
        dates_found = set()
        headers = {"User-Agent": "Mozilla/5.0"}

        try:
            res = requests.get("https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL", headers=headers, timeout=20)
            if res.ok:
                data = res.json()
                if data:
                    d = _get_gregorian_date(data[0].get("Date"))
                    if d:
                        dates_found.add(d)
                    for item in data:
                        code = str(item.get("Code", "")).strip()
                        raw_vol = _parse_int_vol(str(item.get("TradeVolume", "")))
                        if code and raw_vol is not None:
                            vol_map[code] = round(raw_vol / 1000)
        except Exception as e:
            print(f"[Warn] Live TWSE volume fetch failed: {e}")

        try:
            res = requests.get("https://www.tpex.org.tw/openapi/v1/tpex_mainboard_daily_close_quotes", headers=headers, timeout=20)
            if res.ok:
                data = res.json()
                if data:
                    d = _get_gregorian_date(data[0].get("Date"))
                    if d:
                        dates_found.add(d)
                    for item in data:
                        code = str(item.get("SecuritiesCompanyCode", "")).strip()
                        raw_vol = _parse_int_vol(str(item.get("TradingShares", "")))
                        if code and raw_vol is not None and code not in vol_map:
                            vol_map[code] = round(raw_vol / 1000)
        except Exception as e:
            print(f"[Warn] Live TPEx volume fetch failed: {e}")

        cache["live_dates"] = dates_found
        cache["live_map"] = vol_map

    if target_date_str in cache.get("live_dates", set()):
        return cache.get("live_map", {})
    return {}


def extract_data_with_volume_filter(
    html: str,
    min_volume: int = 1000,
    dailydata_dir: str | None = None,
    live_cache: dict | None = None,
):
    """
    解析富邦排行 HTML，取得日期並過濾成交量低於 min_volume 張的個股。
    回傳: (date_str, filtered_unique_ids, raw_count)
    """
    date_match = re.search(r"日期：(\d{2})/(\d{2})", html)
    if date_match:
        month = date_match.group(1)
        day = date_match.group(2)
        year = datetime.now().year
        date_str = f"{year}{month}{day}"
    else:
        date_str = datetime.now().strftime("%Y%m%d")

    # Find column index of 成交量 in <tr id="oScrollMenu">
    vol_col_idx = None
    hdr_match = re.search(r'<tr[^>]*id=["\']?oScrollMenu["\']?[^>]*>(.*?)</tr>', html, re.S | re.I)
    if hdr_match:
        hdr_cells = re.findall(r"<td[^>]*>(.*?)</td>", hdr_match.group(1), re.S | re.I)
        headers = [_strip_html(c) for c in hdr_cells]
        for idx, h in enumerate(headers):
            if "成交量" in h:
                vol_col_idx = idx
                break

    fallback_vol_map = None
    filtered_ids: list[str] = []
    seen: set[str] = set()
    raw_count = 0

    for row_html in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S | re.I):
        stk_match = re.search(r"javascript:Link2Stk\('([^']+)'\)", row_html)
        if not stk_match:
            continue
        sid = stk_match.group(1).strip()
        if not sid or sid in seen:
            continue
        seen.add(sid)
        raw_count += 1

        vol = None
        if vol_col_idx is not None:
            cells = re.findall(r"<td[^>]*>(.*?)</td>", row_html, re.S | re.I)
            if vol_col_idx < len(cells):
                vol = _parse_int_vol(_strip_html(cells[vol_col_idx]))

        if vol is None:
            if fallback_vol_map is None:
                fallback_vol_map = load_volume_map_from_dailydata(dailydata_dir, date_str)
                if not fallback_vol_map and live_cache is not None:
                    fallback_vol_map = fetch_live_volume_map(date_str, live_cache)
            if sid in fallback_vol_map:
                vol = fallback_vol_map[sid]

        if vol is not None and vol < min_volume:
            continue
        filtered_ids.append(sid)

    return date_str, filtered_ids, raw_count
