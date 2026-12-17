import os
import json
import requests
from twstock_rank_filter import extract_data_with_volume_filter

# 目標基礎資料夾
BASE_DIR = "static/assets/twstock/mylist"

# 定義抓取任務清單
TASKS = [
    # 1. 漲停 (Uplimit)
    {
        "url": "https://fubon-ebrokerdj.fbs.com.tw/Z/ZG/ZG_AB.djhtm",
        "folder": "uplimit",
        "prefix": "twstocklist_uplimit_twse_"
    },
    {
        "url": "https://fubon-ebrokerdj.fbs.com.tw/z/zg/zg_AB_1_0.djhtm",
        "folder": "uplimit",
        "prefix": "twstocklist_uplimit_tpex_"
    },
    # 2. 週轉率 (Turnover rate)
    {
        "url": "https://fubon-ebrokerdj.fbs.com.tw/Z/ZG/ZG_BD.djhtm",
        "folder": "trrate",
        "prefix": "twstocklist_trrate_twse_"
    },
    {
        "url": "https://fubon-ebrokerdj.fbs.com.tw/z/zg/zg_BD_1_0.djhtm",
        "folder": "trrate",
        "prefix": "twstocklist_trrate_tpex_"
    },
    # 3. 成交量 (Volume)
    {
        "url": "https://fubon-ebrokerdj.fbs.com.tw/Z/ZG/ZG_BE.djhtm",
        "folder": "volume",
        "prefix": "twstocklist_volume_twse_"
    },
    {
        "url": "https://fubon-ebrokerdj.fbs.com.tw/z/zg/zg_BE_1_1.djhtm",
        "folder": "volume",
        "prefix": "twstocklist_volume_tpex_"
    }
]

def fetch_html(url):
    """取得網頁的 HTML 原始碼，並使用 Big5 解碼"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36'
    }
    response = requests.get(url, headers=headers)
    response.encoding = 'big5'
    return response.text

def main():
    # 獲取當前腳本所在的目錄以確保使用絕對路徑建立資料夾
    script_dir = os.path.dirname(os.path.abspath(__file__))
    dailydata_dir = os.path.join(script_dir, "static", "assets", "twstock", "dailydata")
    live_cache = {}
    
    for task in TASKS:
        print(f"Fetching {task['url']}...")
        try:
            html = fetch_html(task["url"])
            date_str, stock_ids, raw_count = extract_data_with_volume_filter(
                html,
                min_volume=1000,
                dailydata_dir=dailydata_dir,
                live_cache=live_cache,
            )
            
            # 建立目標資料夾 (若不存在的話)
            folder_path = os.path.join(script_dir, BASE_DIR, task["folder"])
            os.makedirs(folder_path, exist_ok=True)
            
            # 組合檔案名稱並寫入 JSON
            filename = f"{task['prefix']}{date_str}.json"
            file_path = os.path.join(folder_path, filename)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(stock_ids, f, ensure_ascii=False, indent=4)
                
            print(f"成功儲存 {len(stock_ids)}/{raw_count} 筆股票代號 (過濾 <1000張) 至 {file_path}")
        except Exception as e:
            print(f"處理 {task['url']} 時發生錯誤: {e}")

if __name__ == "__main__":
    main()
