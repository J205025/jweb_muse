import os
import json
import datetime
import sys
import statistics

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from sqlalchemy.orm import Session
from sqlalchemy import desc
from my_package.database import SessionLocal
from my_package.models import StockTransactionData, MarketHoliday


def calc_wilder_rsi_series(closes: list[float], period: int) -> list[float]:
    if len(closes) <= period:
        return []
    gains = []
    losses = []
    for i in range(1, period + 1):
        diff = closes[i] - closes[i - 1]
        gains.append(diff if diff > 0 else 0.0)
        losses.append(-diff if diff < 0 else 0.0)

    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period

    def to_rsi(ag, al):
        if al == 0:
            return 100.0 if ag > 0 else 50.0
        rs = ag / al
        return 100.0 - (100.0 / (1.0 + rs))

    series = [to_rsi(avg_gain, avg_loss)]
    for i in range(period + 1, len(closes)):
        diff = closes[i] - closes[i - 1]
        g = diff if diff > 0 else 0.0
        l = -diff if diff < 0 else 0.0
        avg_gain = (avg_gain * (period - 1) + g) / period
        avg_loss = (avg_loss * (period - 1) + l) / period
        series.append(to_rsi(avg_gain, avg_loss))
    return series


def calc_kd(records, period: int = 9):
    if len(records) < period + 1:
        return None
    k_val = 50.0
    d_val = 50.0
    k_prev = 50.0
    d_prev = 50.0
    for i in range(period - 1, len(records)):
        window = records[i - period + 1 : i + 1]
        low_n = min(float(r.low_price) for r in window)
        high_n = max(float(r.high_price) for r in window)
        close_i = float(records[i].close_price)
        if high_n > low_n:
            rsv = (close_i - low_n) / (high_n - low_n) * 100.0
        else:
            rsv = 50.0
        k_prev, d_prev = k_val, d_val
        k_val = (2.0 / 3.0) * k_val + (1.0 / 3.0) * rsv
        d_val = (2.0 / 3.0) * d_val + (1.0 / 3.0) * k_val
    return k_val, d_val, k_prev, d_prev


def run_all_predicts():
    db: Session = SessionLocal()

    stock_codes = [r[0] for r in db.query(StockTransactionData.stock_code).distinct().all()]

    predicts = {k: [] for k in "abcdefghijklmn"}

    # Determine the next trading date for the filename
    latest_record = db.query(StockTransactionData.trade_date).order_by(desc(StockTransactionData.trade_date)).first()

    today_str = datetime.datetime.now().strftime("%Y%m%d")
    if latest_record:
        last_trade_date_str = latest_record[0]
        try:
            last_date = datetime.datetime.strptime(last_trade_date_str, "%Y%m%d").date()
            holidays = set(r[0] for r in db.query(MarketHoliday.date).all())

            next_date = last_date + datetime.timedelta(days=1)
            while True:
                is_weekend = next_date.weekday() >= 5
                is_holiday = next_date.strftime("%Y-%m-%d") in holidays
                if not is_weekend and not is_holiday:
                    break
                next_date += datetime.timedelta(days=1)

            today_str = next_date.strftime("%Y%m%d")
        except Exception as e:
            print(f"Error computing next trading date: {e}")

    for code in stock_codes:
        records = (
            db.query(StockTransactionData)
            .filter(StockTransactionData.stock_code == code)
            .order_by(desc(StockTransactionData.trade_date))
            .limit(30)
            .all()
        )

        if len(records) < 20:
            continue

        records.reverse()
        today = records[-1]
        yest = records[-2]

        today_close = float(today.close_price)
        today_open = float(today.open_price)
        today_high = float(today.high_price)
        today_low = float(today.low_price)
        today_vol = float(today.volume)
        yest_close = float(yest.close_price)

        if today_vol < 3000 or today_close <= 0 or yest_close <= 0:
            continue

        closes = [float(r.close_price) for r in records]
        vols = [float(r.volume) for r in records]

        avg_vol_5 = sum(vols[-6:-1]) / 5 if len(vols) >= 6 else sum(vols[:-1]) / max(len(vols) - 1, 1)
        avg_vol_10 = sum(vols[-11:-1]) / 10 if len(vols) >= 11 else sum(vols[:-1]) / max(len(vols) - 1, 1)
        avg_vol_19 = sum(vols[-20:-1]) / 19

        ma5_today = sum(closes[-5:]) / 5
        ma10_today = sum(closes[-10:]) / 10
        ma20_today = sum(closes[-20:]) / 20

        # -----------------------------
        # Predict A: 爆量長紅突破
        # -----------------------------
        past_19_closes = closes[-20:-1]
        is_gain = today_close >= yest_close * 1.035
        is_solid_red = today_close > today_open * 1.03
        body = today_close - today_open
        upper_shadow = today_high - today_close
        short_upper_shadow = body > 0 and upper_shadow <= body * 0.5
        is_breakout_20 = today_close > max(past_19_closes)
        is_vol_2x = avg_vol_19 > 0 and today_vol > 2.0 * avg_vol_19

        if is_gain and is_solid_red and short_upper_shadow and is_breakout_20 and is_vol_2x:
            predicts["a"].append(code)

        # -----------------------------
        # Predict B & J: 布林通道突破 / 跌破 (30 交易日內計算，盤整檢查過去 10 日)
        # -----------------------------
        if len(records) >= 30:
            def calc_bb(end_idx: int):
                if end_idx == -1:
                    cls = closes[-20:]
                else:
                    cls = closes[end_idx - 19 : end_idx + 1]
                sma = sum(cls) / 20.0
                std = statistics.stdev(cls) if len(set(cls)) > 1 else 0.0
                upper = sma + 2.0 * std
                lower = sma - 2.0 * std
                bw = (upper - lower) / sma if sma > 0 else 0.0
                return sma, upper, lower, bw

            _, upper_today, lower_today, bw_today = calc_bb(-1)
            _, upper_yest, lower_yest, bw_yest = calc_bb(-2)
            is_expanding = bw_today > bw_yest
            is_tight_band = bw_yest <= 0.18
            is_vol_confirm = avg_vol_10 > 0 and today_vol > 1.3 * avg_vol_10

            # Predict B: 布林通道突破
            if today_close > upper_today and yest_close <= upper_yest and is_expanding and is_tight_band and is_vol_confirm:
                is_consolidating = True
                for i in range(-11, -2):
                    _, up_i, _, _ = calc_bb(i)
                    if closes[i] > up_i:
                        is_consolidating = False
                        break
                if is_consolidating:
                    predicts["b"].append(code)

            # Predict J: 布林通道跌破
            if today_close < lower_today and yest_close >= lower_yest and is_expanding and is_vol_confirm:
                is_consolidating_j = True
                for i in range(-11, -2):
                    _, _, low_i, _ = calc_bb(i)
                    if closes[i] < low_i:
                        is_consolidating_j = False
                        break
                if is_consolidating_j:
                    predicts["j"].append(code)

        # -----------------------------
        # Predict C: 均線糾結發動
        # -----------------------------
        if len(records) >= 21:
            ma5_yest = sum(closes[-6:-1]) / 5
            ma10_yest = sum(closes[-11:-1]) / 10
            ma20_yest = sum(closes[-21:-1]) / 20
            mas_yest = [ma5_yest, ma10_yest, ma20_yest]
            min_ma_yest = min(mas_yest)

            if min_ma_yest > 0:
                is_entangled = (max(mas_yest) / min_ma_yest) <= 1.03
                is_ma20_ok = ma20_today >= ma20_yest
                is_up_candle = today_close >= yest_close * 1.02 and today_close > today_open
                is_above_all_ma = today_close > max(ma5_today, ma10_today, ma20_today)
                is_vol_c = avg_vol_5 > 0 and today_vol > 1.5 * avg_vol_5

                if is_entangled and is_ma20_ok and is_up_candle and is_above_all_ma and is_vol_c:
                    predicts["c"].append(code)

        # -----------------------------
        # Predict D & G: 價格通道創高 / 創低 (只抓第一天突破/跌破)
        # -----------------------------
        if len(records) >= 21:
            past_19_max_close = max(closes[-20:-1])
            prev_19_max_close = max(closes[-21:-2])
            if today_close > past_19_max_close and yest_close <= prev_19_max_close and today_vol > avg_vol_19:
                predicts["d"].append(code)

            past_19_min_close = min(closes[-20:-1])
            prev_19_min_close = min(closes[-21:-2])
            if today_close < past_19_min_close and yest_close >= prev_19_min_close:
                predicts["g"].append(code)

        # -----------------------------
        # Predict E, F, H, K: 標準 Wilder RSI
        # -----------------------------
        rsi14_series = calc_wilder_rsi_series(closes, 14)
        rsi6_series = calc_wilder_rsi_series(closes, 6)
        rsi12_series = calc_wilder_rsi_series(closes, 12)

        if rsi14_series:
            rsi14_today = rsi14_series[-1]
            if rsi14_today < 30:
                predicts["f"].append(code)
            if rsi14_today > 75:
                predicts["h"].append(code)

        if len(rsi6_series) >= 2 and len(rsi12_series) >= 2:
            r6_t, r6_y = rsi6_series[-1], rsi6_series[-2]
            r12_t, r12_y = rsi12_series[-1], rsi12_series[-2]
            if r6_y <= r12_y and r6_t > r12_t and r6_t < 70 and today_close > ma20_today and today_vol > avg_vol_5:
                predicts["e"].append(code)
            if r6_y >= r12_y and r6_t < r12_t and r6_t > 30 and today_close < ma20_today:
                predicts["k"].append(code)

        # -----------------------------
        # Predict I: 爆量長黑跌破
        # -----------------------------
        is_drop = today_close <= yest_close * 0.965
        is_solid_black = today_close < today_open * 0.97
        is_breakdown_20 = today_close < min(past_19_closes)
        is_vol_i = avg_vol_19 > 0 and today_vol > 1.8 * avg_vol_19
        if is_drop and is_solid_black and is_breakdown_20 and is_vol_i:
            predicts["i"].append(code)

        # -----------------------------
        # Predict L: 近前高多頭股
        # -----------------------------
        if len(records) >= 25:
            ma20_5d_ago = sum(closes[-25:-5]) / 20
            is_bull_alignment = (ma5_today > ma10_today > ma20_today) and (ma20_today > ma20_5d_ago) and (today_close > ma20_today)

            has_limit_up = False
            for i in range(-19, 0):
                if closes[i - 1] > 0 and (closes[i] - closes[i - 1]) / closes[i - 1] >= 0.09:
                    has_limit_up = True
                    break

            recent_high = max(float(r.high_price) for r in records[-20:])
            is_near_high = recent_high > 0 and (recent_high - today_close) / recent_high <= 0.10
            if is_bull_alignment and has_limit_up and is_near_high:
                predicts["l"].append(code)

            # -----------------------------
            # Predict M: 強勢股量縮回測支撐
            # -----------------------------
            is_uptrend = ma10_today > ma20_today and ma20_today >= ma20_5d_ago
            had_strong_surge = any(
                closes[i - 1] > 0 and (closes[i] - closes[i - 1]) / closes[i - 1] >= 0.05
                for i in range(-15, -1)
            )
            near_ma10 = (today_low <= ma10_today * 1.015) and (today_close >= ma10_today * 0.985)
            near_ma20 = (today_low <= ma20_today * 1.015) and (today_close >= ma20_today * 0.985)
            is_shrinking_vol = avg_vol_5 > 0 and today_vol < avg_vol_5 * 0.8
            is_stabilizing = today_close >= today_open

            if is_uptrend and had_strong_surge and (near_ma10 or near_ma20) and is_shrinking_vol and is_stabilizing:
                predicts["m"].append(code)

        # -----------------------------
        # Predict N: KD(9,3,3) 低檔黃金交叉
        # -----------------------------
        kd_res = calc_kd(records, 9)
        if kd_res:
            k_t, d_t, k_y, d_y = kd_res
            if k_y <= d_y and k_t > d_t and k_y < 30 and d_y < 35 and today_close > today_open:
                predicts["n"].append(code)

    db.close()

    output_dir = os.path.join(current_dir, "static", "assets", "twstock", "trandata_predict")
    os.makedirs(output_dir, exist_ok=True)

    for prefix, data in predicts.items():
        if len(data) == 0:
            print(f"Found 0 stocks for Predict {prefix.upper()}. Skipping save.")
            continue

        output_filename = f"predict{prefix}_{today_str}.json"
        output_path = os.path.join(output_dir, output_filename)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        print(f"Found {len(data)} stocks for Predict {prefix.upper()}. Saved to {output_path}")


if __name__ == "__main__":
    run_all_predicts()
