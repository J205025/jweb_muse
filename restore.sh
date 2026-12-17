#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP_DIR="${BACKUP_DIR:-$HOME/BB}"

DB_BAK="$BACKUP_DIR/sql_app.db.bak"
ASSETS_BAK="$BACKUP_DIR/assets_bak.tar.gz"
BACKEND_ENV_BAK="$BACKUP_DIR/backend.env.bak"

AUTO_CONFIRM=false
for arg in "$@"; do
  case "$arg" in
    -y|--yes)
      AUTO_CONFIRM=true
      ;;
  esac
done

if [ ! -f "$DB_BAK" ]; then
  echo "錯誤：找不到資料庫備份檔 $DB_BAK" >&2
  exit 1
fi

if [ ! -f "$ASSETS_BAK" ]; then
  echo "錯誤：找不到靜態資源備份檔 $ASSETS_BAK" >&2
  exit 1
fi

if [ "$AUTO_CONFIRM" = false ]; then
  read -r -p "確定要從 $BACKUP_DIR 還原並覆蓋 $PROJECT_DIR 的動態資料與 .env 設定嗎？(y/N): " REPLY
  case "$REPLY" in
    [yY]|[yY][eE][sS]) ;;
    *)
      echo "已取消還原。"
      exit 0
      ;;
  esac
fi

cd "$PROJECT_DIR"

echo "正在還原資料庫 ./backend/sql_app.db ..."
cp "$DB_BAK" ./backend/sql_app.db

echo "正在解壓縮靜態資源 ./backend/static/assets/ ..."
tar -xzf "$ASSETS_BAK" -C ./

if [ -f "$BACKEND_ENV_BAK" ]; then
  echo "正在還原後端設定檔 ./backend/.env ..."
  cp "$BACKEND_ENV_BAK" ./backend/.env
  chmod 600 ./backend/.env
elif [ ! -f ./backend/.env ]; then
  echo "提示：備份中未包含 $BACKEND_ENV_BAK，請依 backend/.env.example 建立 ./backend/.env"
fi

echo "還原完成！"
