# jweb

個人多媒體播放（MPD）、台股資訊、英文學習、單車路線與個人記事網站，採用 **Nuxt 4 (SPA)** + **FastAPI (SQLite)** 架構。

---

## 目錄結構

```text
jweb/
├── frontend/          # Nuxt 4 前端 (Tailwind CSS)
├── backend/           # FastAPI 後端、SQLite、排程腳本與動態資源
│   ├── main.py        # FastAPI 進入點 (port 8000)
│   ├── sql_app.db     # SQLite 資料庫（動態資料，未進 git）
│   └── static/assets/ # 上傳檔案、股票/單車/英文等動態資料（未進 git）
├── backup.sh          # 備份動態資料與後端設定檔
└── restore.sh         # 還原動態資料與後端設定檔
```

---

## 環境需求

- **Python**: `3.12`（可使用 `uv` 或 `pip`）
- **Node.js / npm**: 建議 Node.js 20+
- **MPD (Music Player Daemon)** & **sqlite3**（選用，分別用於音樂播放與資料庫熱備份）

---

## 部署步驟

### 1. 設定後端 (`backend/`)

1. 依範本建立環境設定檔 `backend/.env`（此檔包含密鑰，不會被 git 追蹤）：
   ```bash
   cp backend/.env.example backend/.env
   ```
   編輯 `backend/.env`，填入實際設定：
   - `JWT_SECRET_KEY`：JWT 簽章密鑰，可用以下指令產生：
     ```bash
     python3 -c "import secrets; print(secrets.token_hex(32))"
     ```
   - `REGISTRATION_CODE_HASH`：註冊邀請碼的 bcrypt hash（若需開放 `/register` 頁面），可用以下指令產生：
     ```bash
     backend/.venv/bin/python -c "from passlib.context import CryptContext; print(CryptContext(schemes=['bcrypt']).hash('YOUR_INVITE_CODE'))"
     ```
   - `MUSIC_BASE_FOLDER`：本機音樂資料夾路徑（預設 `/home/ubuntu/Music/`，將掛載於 `/music`）。
   - `CORS_ORIGINS`：允許的跨來源網域（以逗號分隔）。

2. 安裝 Python 套件（擇一）：
   ```bash
   cd backend
   # 方式 A：使用 uv（建議）
   uv sync

   # 方式 B：使用 venv + pip
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

### 2. 建置前端 (`frontend/`)

```bash
cd frontend
npm install

# 產生靜態前端檔案（輸出至 frontend/.output/public）
npm run generate
```

> 若為本機開發模式，可改跑 `npm run dev`（預設啟動於 `http://localhost:3000`）。

### 3. 啟動服務

[backend/main.py](backend/main.py) 會自動載入 `frontend/.output/public`（掛載於 `/_nuxt`、`/images`、`/app`）並提供 API 服務：

```bash
cd backend
uv run uvicorn main:app --host 0.0.0.0 --port 8000
# 或直接執行：
# .venv/bin/python main.py
```

啟動後可於 `http://<HOST>:8000/app/` 存取前端頁面，API 文件位於 `http://<HOST>:8000/docs`。

---

## 備份動態資料

專案根目錄提供 [backup.sh](backup.sh)，會備份以下三個項目：
1. `./backend/sql_app.db` → `sql_app.db.bak`（若系統有 `sqlite3` 會使用 `.backup` 安全備份，否則使用 `cp`）
2. `./backend/static/assets/` → `assets_bak.tar.gz`
3. `./backend/.env`（若存在）→ `backend.env.bak`（權限設為 `600`）

預設備份目錄為 `$HOME/BB`，也可透過 `BACKUP_DIR` 指定其他位置：

```bash
# 使用預設路徑 ($HOME/BB)
./backup.sh

# 指定自訂備份目錄
BACKUP_DIR=/path/to/backup ./backup.sh
```

---

## 回復資料

專案根目錄提供 [restore.sh](restore.sh)，可將備份檔還原至 `./backend/sql_app.db`、`./backend/static/assets/` 與 `./backend/.env`：

> [!IMPORTANT]
> 建議在執行還原前先停止後端服務（`uvicorn` / `main.py`），避免 SQLite 資料庫或靜態檔案正在寫入中；還原完成後再重新啟動後端。

```bash
# 互動確認後還原（預設從 $HOME/BB 讀取）
./restore.sh

# 指定備份目錄並跳過確認提示 (-y / --yes)
BACKUP_DIR=/path/to/backup ./restore.sh -y
```

若為全新環境且備份中不含 `backend.env.bak`，還原腳本會提示您依 [backend/.env.example](backend/.env.example) 手動建立 `backend/.env`。
