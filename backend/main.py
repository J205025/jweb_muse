# main.py
# This script creates a FastAPI application to expose API endpoints
# for controlling the Music Player Daemon (MPD).
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from contextlib import asynccontextmanager
from my_package.config import CORS_ORIGINS, JWT_SECRET_KEY, MUSIC_BASE_FOLDER
from my_package.database import engine, Base
from my_package.globals import *

# --- Application Lifespan Event Handler ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    global music_Type
    """
    Handles application startup and shutdown events.
    """
    print("Application startup...")

    # --- START: Dynamically find music types ---
    print(f"Scanning for music types in: {music_Basefolder}")
    base_path = Path(music_Basefolder)
    if base_path.is_dir():
        subfolders = [item.name for item in base_path.iterdir() if item.is_dir()]
        music_Type.extend(sorted(subfolders))
        print(f"✅ Found music types: {music_Type}")
    else:
        print(f"⚠️  Warning: Music base folder not found at '{music_Basefolder}'")

    # Create database tables
    Base.metadata.create_all(bind=engine)

    # Connect to MPD
    # Note: mpd_controller now handles connection errors gracefully,
    # so even if this initial connect fails, the app will continue.
    mpd_player.connect()

    if mpd_player.is_connected:
        print("MPD is connected Updating MPD database...")
        mpd_player.update()

        # Check for mandatory playlists: "我的最愛" and "定期播放"
        try:
            current_playlists = mpd_player.get_playlist_List()
            existing_names = [
                p["playlist"]
                for p in current_playlists
                if isinstance(p, dict) and "playlist" in p
            ]

            for pl_name in ["我的最愛", "定期播放"]:
                if pl_name not in existing_names:
                    print(f"Creating missing mandatory playlist: {pl_name}")
                    mpd_player.queue_saveto_playlist(pl_name)
        except Exception as e:
            print(f"Error checking/creating initial playlists: {e}")

    else:
        print(
            "⚠️  MPD not connected at startup. Features will activate when MPD becomes available."
        )

    try:
        yield
    finally:
        print("Application shutdown...")
        mpd_player.disconnect()
        # Ensure we close the HTTP client gracefully
        await http_client.aclose()

# --- FastAPI App Setup ---
origins = CORS_ORIGINS
if not JWT_SECRET_KEY or JWT_SECRET_KEY in {"your-secret-key", "replace-with-a-long-random-hex-string"}:
    print("⚠️  Warning: JWT_SECRET_KEY is not configured in backend/.env; authentication will fail until set.")
app = FastAPI(
    lifespan=lifespan,
    title="MPD Player API",
    description="A Player with Music Player Daemon (MPD).",
    version="1.0.0",
)

# Path to your built Nuxt.js application
NUXT_DIST_PATH = Path("../frontend/.output/public")

if not NUXT_DIST_PATH.exists():
    # You might want to make this a warning instead of a crash for dev purposes
    print(f"WARNING: Nuxt build not found at {NUXT_DIST_PATH}.")

# Mount static files
app.mount(
    "/static",
    StaticFiles(directory="static", follow_symlink=True),
    name="backend_static",
)
if NUXT_DIST_PATH.exists():
    app.mount(
        "/_nuxt",
        StaticFiles(directory=NUXT_DIST_PATH / "_nuxt", follow_symlink=True),
        name="nuxt_assets",
    )
    app.mount(
        "/images",
        StaticFiles(directory=NUXT_DIST_PATH / "images", follow_symlink=True),
        name="nuxt_images",
    )
    app.mount(
        "/app",
        StaticFiles(directory=NUXT_DIST_PATH, html=True, follow_symlink=True),
        name="nuxt_app",
    )

if Path(MUSIC_BASE_FOLDER).is_dir():
    app.mount(
        "/music",
        StaticFiles(directory=MUSIC_BASE_FOLDER, follow_symlink=True),
        name="music_files",
    )
else:
    print(f"⚠️  Warning: Music directory not found at '{MUSIC_BASE_FOLDER}'; skipping /music mount.")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- API Endpoints ---

from my_package.routers import users, stocks, mpd_pi, mpd_pc, system, english

app.include_router(users.router, tags=["Users"])
app.include_router(stocks.router, tags=["Stocks"])
app.include_router(mpd_pi.router, tags=["Pi MPD"])
app.include_router(mpd_pc.router, tags=["PC MPD"])
app.include_router(english.router, tags=["English & Podcast"])
app.include_router(system.router, tags=["System"])

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
