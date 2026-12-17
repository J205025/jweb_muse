import os
import sys
import json
import datetime
from collections import defaultdict
from sqlalchemy.orm import Session

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from my_package.database import SessionLocal, engine, Base
from my_package.models import StockTransactionData, MarketHoliday


def to_float(val):
    try:
        if val is None:
            return 0.0
        val_str = str(val).replace(",", "").strip()
        if val_str in ("", "--", "----", "---"):
            return 0.0
        return float(val_str)
    except Exception:
        return 0.0


def to_int(val):
    try:
        if val is None:
            return 0
        val_str = str(val).replace(",", "").strip()
        if val_str in ("", "--", "----", "---"):
            return 0
        return int(float(val_str))
    except Exception:
        return 0


def update_mytwstocklist_from_ranks(mylist_dir: str, days: int = 20) -> list[str]:
    """
    從 trrate, volume, uplimit 三個資料夾各自取最新 20 個交易日的 TWSE/TPEX 排行，
    彙整去重後覆寫更新 mytwstocklist.json。
    """
    folders = ["trrate", "volume", "uplimit"]
    merged_codes: list[str] = []
    seen: set[str] = set()

    for folder in folders:
        folder_path = os.path.join(mylist_dir, folder)
        if not os.path.isdir(folder_path):
            print(f"[Warn] Rank folder not found: {folder_path}")
            continue

        files_by_date: dict[str, list[str]] = defaultdict(list)
        for fname in os.listdir(folder_path):
            if not fname.endswith(".json"):
                continue
            date_part = fname.replace(".json", "").split("_")[-1]
            if len(date_part) == 8 and date_part.isdigit():
                files_by_date[date_part].append(os.path.join(folder_path, fname))

        latest_dates = sorted(files_by_date.keys(), reverse=True)[:days]
        for d in latest_dates:
            for fpath in sorted(files_by_date[d]):
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        codes = json.load(f)
                    if isinstance(codes, list):
                        for code in codes:
                            code_str = str(code).strip()
                            if code_str and code_str not in seen:
                                seen.add(code_str)
                                merged_codes.append(code_str)
                except Exception as e:
                    print(f"[Warn] Failed reading {fpath}: {e}")

    out_path = os.path.join(mylist_dir, "mytwstocklist.json")
    os.makedirs(mylist_dir, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(merged_codes, f, ensure_ascii=False, indent=4)

    print(f"Updated mytwstocklist.json with {len(merged_codes)} unique stocks from last {days} trading days.")
    return merged_codes


def is_trading_day(date_str: str, holidays: set[str]) -> bool:
    try:
        dt = datetime.datetime.strptime(date_str, "%Y%m%d").date()
        if dt.weekday() >= 5:
            return False
        if dt.strftime("%Y-%m-%d") in holidays:
            return False
        return True
    except Exception:
        return False


def parse_market_json(file_path: str, market_type: str) -> dict[str, dict]:
    data_map: dict[str, dict] = {}
    if not os.path.exists(file_path):
        return data_map
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data_json = json.load(f)
    except Exception as e:
        print(f"[Warn] Error reading {file_path}: {e}")
        return data_map

    if market_type == "twse":
        for item in data_json:
            code = item.get("Code")
            if not code:
                continue
            data_map[code] = {
                "open": to_float(item.get("OpeningPrice")),
                "close": to_float(item.get("ClosingPrice")),
                "high": to_float(item.get("HighestPrice")),
                "low": to_float(item.get("LowestPrice")),
                "volume": round(to_int(item.get("TradeVolume")) / 1000),
            }
    elif market_type == "tpex":
        for item in data_json:
            code = item.get("SecuritiesCompanyCode")
            if not code:
                continue
            data_map[code] = {
                "open": to_float(item.get("Open")),
                "close": to_float(item.get("Close")),
                "high": to_float(item.get("High")),
                "low": to_float(item.get("Low")),
                "volume": round(to_int(item.get("TradingShares")) / 1000),
            }
    return data_map


def sync_db_30_trading_days(dailydata_dir: str, my_list: list[str], max_trading_days: int = 30):
    """
    依 mytwstocklist.json 與 MarketHoliday，從 dailydata/ 回補並維持每支個股最多最近 30 個交易日資料。
    """
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()

    try:
        holidays = set(r[0] for r in db.query(MarketHoliday.date).all())

        # Collect available dates in dailydata/
        twse_files: dict[str, str] = {}
        tpex_files: dict[str, str] = {}
        if os.path.isdir(dailydata_dir):
            for fname in os.listdir(dailydata_dir):
                if fname.startswith("STOCK_DAY_ALL_") and fname.endswith(".json"):
                    d = fname.replace("STOCK_DAY_ALL_", "").replace(".json", "")
                    if len(d) == 8 and d.isdigit() and is_trading_day(d, holidays):
                        twse_files[d] = os.path.join(dailydata_dir, fname)
                elif fname.startswith("tpex_mainboard_daily_close_quotes_") and fname.endswith(".json"):
                    d = fname.replace("tpex_mainboard_daily_close_quotes_", "").replace(".json", "")
                    if len(d) == 8 and d.isdigit() and is_trading_day(d, holidays):
                        tpex_files[d] = os.path.join(dailydata_dir, fname)

        all_dates = sorted(set(twse_files.keys()) | set(tpex_files.keys()), reverse=True)
        target_dates = all_dates[:max_trading_days]
        if not target_dates:
            print("No valid trading day files found in dailydata/.")
            return

        target_date_set = set(target_dates)
        my_list_set = set(my_list)

        # 1. Remove stocks no longer in mytwstocklist.json
        if my_list_set:
            removed_stale = db.query(StockTransactionData).filter(
                ~StockTransactionData.stock_code.in_(my_list_set)
            ).delete(synchronize_session=False)
        else:
            removed_stale = db.query(StockTransactionData).delete(synchronize_session=False)

        # 2. Remove records outside latest 30 trading days
        removed_old = db.query(StockTransactionData).filter(
            ~StockTransactionData.trade_date.in_(target_date_set)
        ).delete(synchronize_session=False)

        # 3. Backfill missing (stock_code, trade_date) pairs from dailydata/
        existing_pairs = set(
            db.query(StockTransactionData.stock_code, StockTransactionData.trade_date)
            .filter(StockTransactionData.trade_date.in_(target_date_set))
            .all()
        )

        inserted_count = 0
        for d in sorted(target_dates):
            combined_map = {}
            if d in twse_files:
                combined_map.update(parse_market_json(twse_files[d], "twse"))
            if d in tpex_files:
                combined_map.update(parse_market_json(tpex_files[d], "tpex"))

            for code in my_list:
                if (code, d) in existing_pairs:
                    continue
                quote = combined_map.get(code)
                if not quote:
                    continue
                db.add(
                    StockTransactionData(
                        stock_code=code,
                        trade_date=d,
                        open_price=quote["open"],
                        close_price=quote["close"],
                        high_price=quote["high"],
                        low_price=quote["low"],
                        volume=quote["volume"],
                    )
                )
                existing_pairs.add((code, d))
                inserted_count += 1

        db.commit()
        print(
            f"DB sync complete: inserted {inserted_count} missing rows, "
            f"removed {removed_stale} non-watchlist rows, removed {removed_old} old-date rows "
            f"(kept {len(target_dates)} trading days: {target_dates[-1]}..{target_dates[0]})."
        )
    except Exception as e:
        db.rollback()
        print(f"Database sync error: {e}")
        raise
    finally:
        db.close()


def run_sync():
    backend_dir = os.path.dirname(os.path.abspath(__file__))
    mylist_dir = os.path.join(backend_dir, "static", "assets", "twstock", "mylist")
    dailydata_dir = os.path.join(backend_dir, "static", "assets", "twstock", "dailydata")

    my_list = update_mytwstocklist_from_ranks(mylist_dir, days=20)
    sync_db_30_trading_days(dailydata_dir, my_list, max_trading_days=30)


if __name__ == "__main__":
    run_sync()
