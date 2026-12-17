import os
import json
import datetime
import requests
from sqlalchemy.orm import Session

# Import database configurations and models
# Need to set up correct sys.path if this is run directly, but since it's in backend, we can just import from my_package
import sys
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from my_package.database import SessionLocal, engine, Base
from my_package.models import StockTransactionData

def to_float(val):
    try:
        if val is None:
            return 0.0
        val_str = str(val).replace(',', '').strip()
        if val_str in ('', '--', '----', '---'):
            return 0.0
        return float(val_str)
    except Exception:
        return 0.0

def to_int(val):
    try:
        if val is None:
            return 0
        val_str = str(val).replace(',', '').strip()
        if val_str in ('', '--', '----', '---'):
            return 0
        return int(float(val_str))
    except Exception:
        return 0

def get_gregorian_date(tw_date_str):
    if not tw_date_str: return None
    try:
        tw_date_str = str(tw_date_str).strip()
        if len(tw_date_str) == 7:
            year = int(tw_date_str[:3]) + 1911
            return f"{year}{tw_date_str[3:]}"
        elif len(tw_date_str) == 8:
            return tw_date_str
    except Exception:
        pass
    return None

def fetch_and_save_data(dailydata_dir):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    twse_new = False
    tpex_new = False
    
    twse_date_str = None
    tpex_date_str = None
    
    twse_file = None
    tpex_file = None
    
    # 1. Fetch TWSE Data
    twse_url = "https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL"
    try:
        print("Fetching TWSE data...")
        res = requests.get(twse_url, headers=headers, timeout=30, stream=False)
        res.raise_for_status()
        twse_data = res.json()
        if twse_data and len(twse_data) > 0:
            raw_date = twse_data[0].get("Date")
            twse_date_str = get_gregorian_date(raw_date)
            if twse_date_str:
                twse_file = os.path.join(dailydata_dir, f"STOCK_DAY_ALL_{twse_date_str}.json")
                if not os.path.exists(twse_file):
                    print(f"Saving new TWSE data to {twse_file}")
                    with open(twse_file, "w", encoding="utf-8") as f:
                        json.dump(twse_data, f, ensure_ascii=False, indent=2)
                    twse_new = True
                else:
                    print(f"TWSE data for {twse_date_str} already exists.")
    except Exception as e:
        print(f"Error fetching TWSE data: {e}")

    # 2. Fetch TPEx Data
    tpex_url = "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_daily_close_quotes"
    try:
        print("Fetching TPEx data...")
        res = requests.get(tpex_url, headers=headers, timeout=30, stream=False)
        res.raise_for_status()
        tpex_data = res.json()
        if tpex_data and len(tpex_data) > 0:
            raw_date = tpex_data[0].get("Date")
            tpex_date_str = get_gregorian_date(raw_date)
            if tpex_date_str:
                tpex_file = os.path.join(dailydata_dir, f"tpex_mainboard_daily_close_quotes_{tpex_date_str}.json")
                if not os.path.exists(tpex_file):
                    print(f"Saving new TPEx data to {tpex_file}")
                    with open(tpex_file, "w", encoding="utf-8") as f:
                        json.dump(tpex_data, f, ensure_ascii=False, indent=2)
                    tpex_new = True
                else:
                    print(f"TPEx data for {tpex_date_str} already exists.")
    except Exception as e:
        print(f"Error fetching TPEx data: {e}")

    return twse_new, twse_file, twse_date_str, tpex_new, tpex_file, tpex_date_str

def clean_old_files(dailydata_dir, days=80):
    now = datetime.datetime.now()
    cutoff = now - datetime.timedelta(days=days)
    
    if not os.path.exists(dailydata_dir):
        return
        
    for filename in os.listdir(dailydata_dir):
        if not filename.endswith(".json"):
            continue
            
        filepath = os.path.join(dailydata_dir, filename)
        try:
            date_part = filename.split("_")[-1].replace(".json", "")
            if len(date_part) == 8 and date_part.isdigit():
                file_date = datetime.datetime.strptime(date_part, "%Y%m%d")
                if file_date < cutoff:
                    os.remove(filepath)
                    print(f"Removed old file: {filename}")
        except Exception as e:
            print(f"Error checking file {filename} for deletion: {e}")

def update_db(db, my_list, data_json, trade_date, market_type):
    data_map = {}
    if market_type == "twse":
        for item in data_json:
            code = item.get("Code")
            if not code: continue
            data_map[code] = {
                "open": to_float(item.get("OpeningPrice")),
                "close": to_float(item.get("ClosingPrice")),
                "high": to_float(item.get("HighestPrice")),
                "low": to_float(item.get("LowestPrice")),
                "volume": round(to_int(item.get("TradeVolume")) / 1000)
            }
    elif market_type == "tpex":
        for item in data_json:
            code = item.get("SecuritiesCompanyCode")
            if not code: continue
            data_map[code] = {
                "open": to_float(item.get("Open")),
                "close": to_float(item.get("Close")),
                "high": to_float(item.get("High")),
                "low": to_float(item.get("Low")),
                "volume": round(to_int(item.get("TradingShares")) / 1000)
            }

    saved_count = 0
    for code in my_list:
        if code in data_map:
            d = data_map[code]
            # Check if already exists for the trade_date
            existing = db.query(StockTransactionData).filter(
                StockTransactionData.stock_code == code,
                StockTransactionData.trade_date == trade_date
            ).first()
            
            if existing:
                existing.open_price = d["open"]
                existing.close_price = d["close"]
                existing.high_price = d["high"]
                existing.low_price = d["low"]
                existing.volume = d["volume"]
            else:
                new_record = StockTransactionData(
                    stock_code=code,
                    trade_date=trade_date,
                    open_price=d["open"],
                    close_price=d["close"],
                    high_price=d["high"],
                    low_price=d["low"],
                    volume=d["volume"]
                )
                db.add(new_record)
            saved_count += 1
            
    print(f"Successfully saved/updated {saved_count} {market_type.upper()} records for {trade_date}.")

def run_task():
    # Make sure DB schema is up to date
    Base.metadata.create_all(bind=engine)
    
    backend_dir = os.path.dirname(os.path.abspath(__file__))
    list_path = os.path.join(backend_dir, "static", "assets", "twstock", "mylist", "mytwstocklist.json")
    dailydata_dir = os.path.join(backend_dir, "static", "assets", "twstock", "dailydata")
    
    os.makedirs(dailydata_dir, exist_ok=True)
    
    if not os.path.exists(list_path):
        print(f"List file not found at {list_path}")
        return
        
    with open(list_path, 'r', encoding='utf-8') as f:
        my_list = json.load(f)
        
    print(f"Loaded {len(my_list)} stocks from mytwstocklist.json.")
        
    twse_new, twse_file, twse_date_str, tpex_new, tpex_file, tpex_date_str = fetch_and_save_data(dailydata_dir)
    
    clean_old_files(dailydata_dir, days=60)
    
    if not twse_new and not tpex_new:
        print("No new data downloaded. Skipping database update.")
    else:
        db: Session = SessionLocal()
        try:
            if twse_new and twse_file and os.path.exists(twse_file) and twse_date_str:
                with open(twse_file, 'r', encoding='utf-8') as f:
                    twse_data = json.load(f)
                update_db(db, my_list, twse_data, twse_date_str, "twse")
                
            if tpex_new and tpex_file and os.path.exists(tpex_file) and tpex_date_str:
                with open(tpex_file, 'r', encoding='utf-8') as f:
                    tpex_data = json.load(f)
                update_db(db, my_list, tpex_data, tpex_date_str, "tpex")
                
            # Delete old data from DB (keep only latest 90 days of data). 
            ninety_days_ago = (datetime.datetime.now() - datetime.timedelta(days=90)).strftime("%Y%m%d")
            deleted_count = db.query(StockTransactionData).filter(StockTransactionData.trade_date < ninety_days_ago).delete()
            
            db.commit()
            print(f"Deleted {deleted_count} old DB records (before {ninety_days_ago}).")
            
        except Exception as e:
            db.rollback()
            print(f"Database error: {e}")
        finally:
            db.close()

if __name__ == "__main__":
    run_task()
