"""Application configuration loaded from environment variables and backend/.env."""

from __future__ import annotations

import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BACKEND_DIR / ".env"


def _load_dotenv(env_path: Path) -> None:
    """Minimal zero-dependency .env loader (does not overwrite existing env vars)."""
    if not env_path.is_file():
        return
    try:
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                value = value[1:-1]
            if key and key not in os.environ:
                os.environ[key] = value
    except OSError as exc:
        print(f"Warning: failed to read {env_path}: {exc}")


_load_dotenv(ENV_FILE)


def _normalize_dir_path(raw_path: str) -> str:
    expanded = os.path.expanduser(raw_path.strip())
    return expanded if expanded.endswith("/") else f"{expanded}/"


JWT_SECRET_KEY: str = os.environ.get("JWT_SECRET_KEY", "").strip()
JWT_ALGORITHM: str = os.environ.get("JWT_ALGORITHM", "HS256").strip() or "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
    os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", "300")
)

REGISTRATION_CODE_HASH: str = os.environ.get("REGISTRATION_CODE_HASH", "").strip()

MUSIC_BASE_FOLDER: str = _normalize_dir_path(
    os.environ.get("MUSIC_BASE_FOLDER", "/home/ubuntu/Music/")
)

_raw_cors = os.environ.get(
    "CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000,*"
)
CORS_ORIGINS: list[str] = [
    origin.strip() for origin in _raw_cors.split(",") if origin.strip()
]

LEGACY_MIGRATION_USER: str = os.environ.get("LEGACY_MIGRATION_USER", "").strip()
