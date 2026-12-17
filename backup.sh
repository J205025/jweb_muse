#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP_DIR="${BACKUP_DIR:-$HOME/BB}"

DB_SRC="$PROJECT_DIR/backend/sql_app.db"
ASSETS_REL="./backend/static/assets/"
ASSETS_SRC="$PROJECT_DIR/backend/static/assets"
BACKEND_ENV_SRC="$PROJECT_DIR/backend/.env"

DB_BAK="$BACKUP_DIR/sql_app.db.bak"
ASSETS_BAK="$BACKUP_DIR/assets_bak.tar.gz"
BACKEND_ENV_BAK="$BACKUP_DIR/backend.env.bak"

if [ ! -f "$DB_SRC" ]; then
  echo "錯誤：找不到資料庫檔案 $DB_SRC" >&2
  exit 1
fi

if [ ! -d "$ASSETS_SRC" ]; then
  echo "錯誤：找不到靜態資源目錄 $ASSETS_SRC" >&2
  exit 1
fi

mkdir -p "$BACKUP_DIR"

echo "正在備份資料庫至 $DB_BAK ..."
if command -v sqlite3 >/dev/null 2>&1; then
  sqlite3 "$DB_SRC" ".backup '$DB_BAK'"
else
  cp "$DB_SRC" "$DB_BAK"
fi

echo "正在壓縮靜態資源至 $ASSETS_BAK ..."
tar -czf "$ASSETS_BAK" -C "$PROJECT_DIR" "$ASSETS_REL"

BACKUP_FILES=("$DB_BAK" "$ASSETS_BAK")

if [ -f "$BACKEND_ENV_SRC" ]; then
  echo "正在備份後端設定檔至 $BACKEND_ENV_BAK ..."
  cp "$BACKEND_ENV_SRC" "$BACKEND_ENV_BAK"
  chmod 600 "$BACKEND_ENV_BAK"
  BACKUP_FILES+=("$BACKEND_ENV_BAK")
else
  echo "略過：找不到 $BACKEND_ENV_SRC"
fi

echo "備份完成！"
ls -lh "${BACKUP_FILES[@]}"
