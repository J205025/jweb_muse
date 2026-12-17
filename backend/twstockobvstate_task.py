import os
import sys
import requests
from datetime import datetime, timedelta
import yfinance as yf
import pandas as pd
from sqlalchemy.orm import Session

# Add the project's backend directory to the Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)

from my_package.database import SessionLocal, Base, engine
from my_package.models import (
    ObserveStock, ObservePriceHistory,
    Grup1Stock, Grup1PriceHistory,
    Grup2Stock, Grup2PriceHistory,
    Grup3Stock, Grup3PriceHistory,
    Grup4Stock, Grup4PriceHistory,
    Grup5Stock, Grup5PriceHistory,
    Grup6Stock, Grup6PriceHistory,
    Grup7Stock, Grup7PriceHistory,
    Grup8Stock, Grup8PriceHistory,
    Grup9Stock, Grup9PriceHistory,
    Grup10Stock, Grup10PriceHistory,
    Grup11Stock, Grup11PriceHistory,
    GlobalStockState, GlobalPriceHistory
)

def twse_date_to_gregorian(twse_date):
    if not twse_date or len(twse_date) != 7:
        return None
    try:
        year = int(twse_date[:3]) + 1911
        month = twse_date[3:5]
        day = twse_date[5:]
        return f"{year}-{month}-{day}"
    except ValueError:
        return None

twse_data_cache = None
tpex_data_cache = None

def fetch_latest_closing_price(stock_code):
    global twse_data_cache, tpex_data_cache
    # Returns (close, high, low, trade_date_str)
    
    # Fetch TWSE if not cached
    if twse_data_cache is None:
        twse_url = "https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL"
        try:
            response = requests.get(twse_url)
            if response.status_code == 200:
                data = response.json()
                twse_data_cache = {item.get("Code", "").strip(): item for item in data if item.get("Code")}
            else:
                twse_data_cache = {}
        except Exception as e:
            print(f"Error fetching TWSE: {e}")
            twse_data_cache = {}

    item = twse_data_cache.get(stock_code.strip())
    if item:
        price_str = item.get("ClosingPrice", "0")
        high_str = item.get("HighestPrice", "0")
        low_str = item.get("LowestPrice", "0")
        date_str = twse_date_to_gregorian(item.get("Date", ""))
        if price_str in ['--', '---', '----', '']:
            return 0.0, 0.0, 0.0, None
        c = float(price_str.replace(",", ""))
        h = float(high_str.replace(",", "")) if high_str not in ['--', '---', '----', ''] else c
        l = float(low_str.replace(",", "")) if low_str not in ['--', '---', '----', ''] else c
        return c, h, l, date_str

    # Fetch TPEX if not cached
    if tpex_data_cache is None:
        tpex_url = "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_quotes"
        try:
            response = requests.get(tpex_url)
            if response.status_code == 200:
                data = response.json()
                tpex_data_cache = {item.get("SecuritiesCompanyCode", "").strip(): item for item in data if item.get("SecuritiesCompanyCode")}
            else:
                tpex_data_cache = {}
        except Exception as e:
            print(f"Error fetching TPEX: {e}")
            tpex_data_cache = {}

    item = tpex_data_cache.get(stock_code.strip())
    if item:
        price_str = item.get("Close", "0")
        high_str = item.get("High", "0")
        low_str = item.get("Low", "0")
        date_str = twse_date_to_gregorian(item.get("Date", ""))
        if price_str in ['--', '---', '----', '']:
            return 0.0, 0.0, 0.0, None
        c = float(price_str.replace(",", ""))
        h = float(high_str.replace(",", "")) if high_str not in ['--', '---', '----', ''] else c
        l = float(low_str.replace(",", "")) if low_str not in ['--', '---', '----', ''] else c
        return c, h, l, date_str

    return 0.0, 0.0, 0.0, None


def fetch_global_historical_data(stock_code, db):
    end_date = datetime.now()
    start_date = end_date - timedelta(days=40)
    
    ticker_tw = f"{stock_code}.TW"
    try:
        hist_data = yf.download(ticker_tw, start=start_date.strftime("%Y-%m-%d"), end=end_date.strftime("%Y-%m-%d"), progress=False, timeout=10)
    except Exception as e:
        print(f"Error fetching TW yfinance for {stock_code}: {e}")
        hist_data = pd.DataFrame()
        
    if hist_data.empty:
        ticker_two = f"{stock_code}.TWO"
        try:
            hist_data = yf.download(ticker_two, start=start_date.strftime("%Y-%m-%d"), end=end_date.strftime("%Y-%m-%d"), progress=False, timeout=10)
        except Exception as e:
            print(f"Error fetching TWO yfinance for {stock_code}: {e}")
            hist_data = pd.DataFrame()
            
    if hist_data.empty:
        return
        
    close_series = None
    if isinstance(hist_data, pd.Series):
        close_series = hist_data
    else:
        if isinstance(hist_data.columns, pd.MultiIndex):
            if 'Close' in hist_data.columns.get_level_values(0):
                close_series = hist_data['Close'].iloc[:, 0]
        elif 'Close' in hist_data.columns:
            close_series = hist_data['Close']
            
    if close_series is None or close_series.empty:
        return
        
    for date, price in close_series.items():
        if pd.isna(price) or price <= 0:
            continue
            
        date_str = date.strftime("%Y-%m-%d")
        existing = db.query(GlobalPriceHistory).filter(
            GlobalPriceHistory.stock_code == stock_code,
            GlobalPriceHistory.trade_date == date_str
        ).first()
        
        if not existing:
            new_hist = GlobalPriceHistory(
                stock_code=stock_code,
                trade_date=date_str,
                closing_price=float(price)
            )
            db.add(new_hist)
    db.commit()


def get_or_update_global_state(stock_code, db, today_str):
    """
    Checks if GlobalStockState is up-to-date for today.
    If yes, returns the state.
    If no, updates GlobalPriceHistory, calculates state, saves to GlobalStockState, and returns it.
    """
    global_state = db.query(GlobalStockState).filter(GlobalStockState.stock_code == stock_code).first()
    
    if global_state and global_state.update_date == today_str:
        return global_state
        
    # Needs update
    existing_count = db.query(GlobalPriceHistory).filter(GlobalPriceHistory.stock_code == stock_code).count()
    if existing_count < 20:
        print(f"Fetching global historical data for {stock_code}")
        fetch_global_historical_data(stock_code, db)
        
    closing_price, highest_price, lowest_price, trade_date_str = fetch_latest_closing_price(stock_code)
    
    # Use API provided trade date if available, otherwise fallback to today_str
    actual_trade_date = trade_date_str if trade_date_str else today_str
    
    if closing_price > 0:
        existing_history = db.query(GlobalPriceHistory).filter(
            GlobalPriceHistory.stock_code == stock_code,
            GlobalPriceHistory.trade_date == actual_trade_date
        ).first()
        
        if existing_history:
            existing_history.closing_price = closing_price
            existing_history.highest_price = highest_price
            existing_history.lowest_price = lowest_price
        else:
            new_history = GlobalPriceHistory(
                stock_code=stock_code,
                trade_date=actual_trade_date,
                closing_price=closing_price,
                highest_price=highest_price,
                lowest_price=lowest_price
            )
            db.add(new_history)
        db.commit()
        
        # Keep only last 20 days
        all_history = db.query(GlobalPriceHistory).filter(
            GlobalPriceHistory.stock_code == stock_code
        ).order_by(GlobalPriceHistory.trade_date.desc()).all()
        
        if len(all_history) > 20:
            for old_price in all_history[20:]:
                db.delete(old_price)
            db.commit()
            all_history = all_history[:20]
            
        # Calculate states
        s1, s2, s3, s4, s5, s6 = "", "", "", "", "", ""
        
        # State 1: Consecutive days up or down (3-up/3-down or 2-up/2-down)
        if len(all_history) >= 4:
            p1 = all_history[0].closing_price
            p2 = all_history[1].closing_price
            p3 = all_history[2].closing_price
            p4 = all_history[3].closing_price
            if p1 > p2 and p2 > p3 and p3 > p4:
                s1 = "3-up"
            elif p1 < p2 and p2 < p3 and p3 < p4:
                s1 = "3-down"
            elif p1 > p2 and p2 > p3:
                s1 = "2-up"
            elif p1 < p2 and p2 < p3:
                s1 = "2-down"
        elif len(all_history) >= 3:
            p1 = all_history[0].closing_price
            p2 = all_history[1].closing_price
            p3 = all_history[2].closing_price
            if p1 > p2 and p2 > p3:
                s1 = "2-up"
            elif p1 < p2 and p2 < p3:
                s1 = "2-down"

        # State 2: 20-Day MA
        if len(all_history) >= 20:
            avg_20 = sum([h.closing_price for h in all_history[:20]]) / 20
            latest_price = all_history[0].closing_price
            if latest_price > avg_20:
                s2 = "up-m20"
            elif latest_price < avg_20:
                s2 = "dn-m20"
            else:
                s2 = "eq-m20"

        if len(all_history) >= 10:
            avg_10 = sum([h.closing_price for h in all_history[:10]]) / 10
            latest_price = all_history[0].closing_price
            if latest_price > avg_10:
                s3 = "up-m10"
            elif latest_price < avg_10:
                s3 = "dn-m10"
            else:
                s3 = "eq-m10"
        elif len(all_history) > 0:
            avg_10 = sum([h.closing_price for h in all_history]) / len(all_history)
            latest_price = all_history[0].closing_price
            if latest_price > avg_10:
                s3 = "up-m10"
            elif latest_price < avg_10:
                s3 = "dn-m10"
            else:
                s3 = "eq-m10"

        # State 4: 5-Day vs 10-Day MA Crossover
        if len(all_history) >= 10:
            avg_5 = sum([h.closing_price for h in all_history[:5]]) / 5
            avg_10 = sum([h.closing_price for h in all_history[:10]]) / 10
            if avg_5 > avg_10:
                s4 = "golden-cross"
            elif avg_5 < avg_10:
                s4 = "death-cross"

        # State 5: 5-Day Breakout
        if len(all_history) >= 5:
            past_4_closes = [h.closing_price for h in all_history[1:5]]
            if all_history[0].closing_price > max(past_4_closes):
                s5 = "break-high"
            elif all_history[0].closing_price < min(past_4_closes):
                s5 = "break-low"
            else:
                s5 = "ranging"

        # State 6: Price Gap
        if len(all_history) >= 2:
            today_h = all_history[0].highest_price
            today_l = all_history[0].lowest_price
            yest_h = all_history[1].highest_price
            yest_l = all_history[1].lowest_price
            if today_h and today_l and yest_h and yest_l:
                if today_l > yest_h:
                    s6 = "gap-up"
                elif today_h < yest_l:
                    s6 = "gap-down"
                else:
                    s6 = "no-gap"
                
        if not global_state:
            global_state = GlobalStockState(stock_code=stock_code)
            db.add(global_state)
            
        global_state.update_date = today_str
        global_state.state1 = s1
        global_state.state2 = s2
        global_state.state3 = s3
        global_state.state4 = s4
        global_state.state5 = s5
        global_state.state6 = s6
        db.commit()
        
    return global_state


def update_observe_stocks(target_group: str = None):
    db = SessionLocal()
    try:
        Base.metadata.create_all(bind=engine)

        model_dict = {
            "ObserveStock": ObserveStock,
            "Grup8Stock": Grup8Stock,
            "Grup1Stock": Grup1Stock,
            "Grup2Stock": Grup2Stock,
            "Grup3Stock": Grup3Stock,
            "Grup4Stock": Grup4Stock,
            "Grup5Stock": Grup5Stock,
            "Grup6Stock": Grup6Stock,
            "Grup7Stock": Grup7Stock,
            "Grup10Stock": Grup10Stock,
            "Grup11Stock": Grup11Stock,
            "Grup9Stock": Grup9Stock,
        }
        
        if target_group and target_group in model_dict:
            models_to_process = [model_dict[target_group]]
        else:
            models_to_process = list(model_dict.values())

        today_str = datetime.now().strftime("%Y-%m-%d")

        for StockModel in models_to_process:
            print(f"--- Processing {StockModel.__name__} ---")
            stocks = db.query(StockModel).all()
            for stock in stocks:
                global_state = get_or_update_global_state(stock.stock_code, db, today_str)
                
                if global_state:
                    stock.state1 = global_state.state1
                    stock.state2 = global_state.state2
                    stock.state3 = global_state.state3
                    stock.state4 = global_state.state4
                    stock.state5 = global_state.state5
                    stock.state6 = global_state.state6
                    db.commit()
                    print(f"Updated {stock.stock_code}: State1={stock.state1}, State2={stock.state2}, State3={stock.state3}, State4={stock.state4}, State5={stock.state5}, State6={stock.state6}")
                    
        print("Finished updating all stock groups.")
    finally:
        db.close()

if __name__ == "__main__":
    update_observe_stocks()
