import os, asyncio, re
from pathlib import Path
from fastapi import HTTPException, Depends, UploadFile, File, Query, BackgroundTasks
from fastapi.responses import FileResponse, StreamingResponse
from my_package.models import User
from my_package.auth import get_current_user
from fastapi import APIRouter
from my_package.globals import *
from my_package.podcast_service import (
    parse_rss_feed,
    get_podcast_feed_cached,
    load_podcast_channels,
    save_podcast_channels,
)

router = APIRouter()

from typing import Optional
from pydantic import BaseModel
from fastapi import Form


class CreateLyricsChannelRequest(BaseModel):
    channel_name: str


class RenameLyricsChannelRequest(BaseModel):
    new_name: str


_DEFAULT_LYRICS_CHANNELS = [
    {"folder": "Lyrics_Daily", "label": "Daily"},
    {"folder": "Lyrics_BBC", "label": "BBC"},
]
_DEFAULT_LYRICS_FOLDERS = {item["folder"] for item in _DEFAULT_LYRICS_CHANNELS}
_DEFAULT_LYRICS_LABELS = {item["label"].lower() for item in _DEFAULT_LYRICS_CHANNELS}
_ALLOWED_LYRICS_AUDIO_EXTS = (".mp3", ".flac", ".m4a", ".wav", ".ogg")


def _resolve_lyrics_folder(folder_name: str) -> Path:
    clean_name = (folder_name or "").strip()
    if (
        not clean_name
        or "/" in clean_name
        or "\\" in clean_name
        or ".." in clean_name
        or clean_name in (".", "..")
    ):
        raise HTTPException(status_code=400, detail="無效的頻道名稱")
    return Path("static") / "assets" / "english" / "Lyrics" / clean_name


@router.get("/english/lyrics/channels")
async def list_lyrics_channels():
    lyrics_root = Path("static") / "assets" / "english" / "Lyrics"
    channels = []
    if lyrics_root.is_dir():
        for item in _DEFAULT_LYRICS_CHANNELS:
            if (lyrics_root / item["folder"]).is_dir():
                channels.append(dict(item))
        extra_dirs = sorted(
            d.name
            for d in lyrics_root.iterdir()
            if d.is_dir()
            and d.name not in _DEFAULT_LYRICS_FOLDERS
            and d.name != "Lyrics_Podcasts"
        )
        for name in extra_dirs:
            channels.append({"folder": name, "label": name})
    return {"channels": channels}


@router.post("/english/lyrics/channels")
async def create_lyrics_channel(
    payload: CreateLyricsChannelRequest,
    current_user: User = Depends(get_current_user),
):
    channel_name = (payload.channel_name or "").strip()
    if not channel_name:
        raise HTTPException(status_code=400, detail="頻道名稱不可為空")
    folder_path = _resolve_lyrics_folder(channel_name)
    if folder_path.exists():
        raise HTTPException(status_code=400, detail="此頻道已存在")
    folder_path.mkdir(parents=True, exist_ok=True)
    result = await list_lyrics_channels()
    return {
        "channel": {"folder": channel_name, "label": channel_name},
        "channels": result["channels"],
    }


@router.put("/english/lyrics/channels/{folder_name}")
async def rename_lyrics_channel(
    folder_name: str,
    payload: RenameLyricsChannelRequest,
    current_user: User = Depends(get_current_user),
):
    new_name = (payload.new_name or "").strip()
    if not new_name:
        raise HTTPException(status_code=400, detail="新頻道名稱不可為空")
    old_path = _resolve_lyrics_folder(folder_name)
    if not old_path.is_dir():
        raise HTTPException(status_code=404, detail="找不到指定頻道")
    new_path = _resolve_lyrics_folder(new_name)
    if new_path.exists():
        raise HTTPException(status_code=400, detail="已有相同名稱的頻道")
    old_path.rename(new_path)
    result = await list_lyrics_channels()
    return {
        "channel": {"folder": new_name, "label": new_name},
        "channels": result["channels"],
    }


@router.delete("/english/lyrics/channels/{folder_name}")
async def delete_lyrics_channel(
    folder_name: str,
    current_user: User = Depends(get_current_user),
):
    import shutil

    folder_path = _resolve_lyrics_folder(folder_name)
    if not folder_path.is_dir():
        raise HTTPException(status_code=404, detail="找不到指定頻道")
    shutil.rmtree(folder_path)
    result = await list_lyrics_channels()
    return {"channels": result["channels"]}


@router.get("/english/lyrics/{folder_name}")
async def eng_learning_files(folder_name: str):
    folder_path = _resolve_lyrics_folder(folder_name)
    files = []
    if folder_path.is_dir():
        for entry in folder_path.iterdir():
            if entry.is_file() and entry.suffix.lower() in _ALLOWED_LYRICS_AUDIO_EXTS:
                files.append(entry.name)
    files.sort(reverse=True)
    return files


@router.post("/english/lyrics/{folder_name}/upload")
async def upload_lyrics_track(
    folder_name: str,
    audio: Optional[UploadFile] = File(None),
    eng_lrc: Optional[UploadFile] = File(None),
    ch_lrc: Optional[UploadFile] = File(None),
    existing_track: Optional[str] = Form(None),
    title: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
):
    folder_path = _resolve_lyrics_folder(folder_name)
    folder_path.mkdir(parents=True, exist_ok=True)

    target_track_name = ""
    stem = ""

    if audio and audio.filename:
        raw_audio_name = Path(audio.filename).name.strip()
        audio_ext = Path(raw_audio_name).suffix.lower()
        if audio_ext not in _ALLOWED_LYRICS_AUDIO_EXTS:
            raise HTTPException(
                status_code=400,
                detail="音檔格式僅支援 .mp3, .flac, .m4a, .wav, .ogg",
            )
        custom_stem = (title or "").strip()
        if custom_stem:
            if "/" in custom_stem or "\\" in custom_stem or ".." in custom_stem:
                raise HTTPException(status_code=400, detail="曲目名稱不可包含路徑字元")
            stem = Path(custom_stem).stem if custom_stem.lower().endswith(audio_ext) else custom_stem
        else:
            stem = Path(raw_audio_name).stem

        if not stem:
            raise HTTPException(status_code=400, detail="無效的音檔名稱")

        target_track_name = f"{stem}{audio_ext}"
        audio_dest = folder_path / target_track_name
        with open(audio_dest, "wb") as f:
            f.write(await audio.read())
    elif existing_track:
        safe_existing = Path(existing_track).name.strip()
        if not safe_existing or not (folder_path / safe_existing).is_file():
            raise HTTPException(status_code=404, detail="找不到指定的現有曲目")
        target_track_name = safe_existing
        stem = Path(safe_existing).stem
    else:
        raise HTTPException(status_code=400, detail="請選擇要上傳的音檔，或指定現有曲目補傳歌詞")

    if not audio and not (eng_lrc and eng_lrc.filename) and not (ch_lrc and ch_lrc.filename):
        raise HTTPException(status_code=400, detail="請至少選擇一個英文或中文 .lrc 歌詞檔")

    saved_files = []
    if target_track_name and audio and audio.filename:
        saved_files.append(target_track_name)

    if eng_lrc and eng_lrc.filename:
        if not eng_lrc.filename.lower().endswith(".lrc"):
            raise HTTPException(status_code=400, detail="英文歌詞檔案須為 .lrc 格式")
        eng_dest = folder_path / f"{stem}_eng.lrc"
        with open(eng_dest, "wb") as f:
            f.write(await eng_lrc.read())
        saved_files.append(eng_dest.name)

    if ch_lrc and ch_lrc.filename:
        if not ch_lrc.filename.lower().endswith(".lrc"):
            raise HTTPException(status_code=400, detail="中文歌詞檔案須為 .lrc 格式")
        ch_dest = folder_path / f"{stem}_ch.lrc"
        with open(ch_dest, "wb") as f:
            f.write(await ch_lrc.read())
        saved_files.append(ch_dest.name)

    return {
        "track": target_track_name,
        "saved_files": saved_files,
    }


@router.get("/english/lyrics/{folder_name}/download")
async def download_lyrics_file(folder_name: str, filename: str):
    folder_path = _resolve_lyrics_folder(folder_name)
    safe_name = Path(filename or "").name.strip()
    if (
        not safe_name
        or safe_name != filename
        or not (
            safe_name.lower().endswith(_ALLOWED_LYRICS_AUDIO_EXTS)
            or safe_name.lower().endswith(".lrc")
        )
    ):
        raise HTTPException(status_code=400, detail="無效的檔案名稱")

    file_path = folder_path / safe_name
    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="找不到指定的檔案")

    return FileResponse(path=str(file_path), filename=safe_name)

@router.get("/english/vocabulary/{vocab_type}/list")
async def get_vocabulary_list(vocab_type: str):
    import os

    allowed_types = [
        "TOEFL",
        "GRE",
        "SAT",
        "TOEIC",
        "LIFE",
    ]
    if vocab_type not in allowed_types:
        return {"files": []}
    folder_path = os.path.join(
        "static", "assets", "english", "Vocabulary", vocab_type
    )
    if not os.path.exists(folder_path):
        return {"files": []}
    files = [f for f in os.listdir(folder_path) if f.endswith(".json")]
    return {"files": files}

class CreatePodcastChannelRequest(BaseModel):
    label: str
    url: str


class RenamePodcastChannelRequest(BaseModel):
    label: str


@router.get("/api/podcast_channels")
def get_podcast_channels():
    return {"channels": load_podcast_channels()}


@router.post("/api/podcast_channels")
def create_podcast_channel(
    payload: CreatePodcastChannelRequest,
    current_user: User = Depends(get_current_user),
):
    import uuid

    label = (payload.label or "").strip()
    url = (payload.url or "").strip()
    if not label:
        raise HTTPException(status_code=400, detail="頻道名稱不可為空")
    if not url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Podcast URL 須以 http:// 或 https:// 開頭")

    channels = load_podcast_channels()
    if any(ch["label"].lower() == label.lower() for ch in channels):
        raise HTTPException(status_code=400, detail="此頻道名稱已存在")
    if any(ch["url"] == url for ch in channels):
        raise HTTPException(status_code=400, detail="此 Podcast URL 已存在")

    new_channel = {
        "id": uuid.uuid4().hex[:12],
        "label": label,
        "url": url,
    }
    channels.append(new_channel)
    save_podcast_channels(channels)
    return {"channel": new_channel, "channels": channels}


@router.put("/api/podcast_channels/{channel_id}")
def rename_podcast_channel(
    channel_id: str,
    payload: RenamePodcastChannelRequest,
    current_user: User = Depends(get_current_user),
):
    new_label = (payload.label or "").strip()
    if not new_label:
        raise HTTPException(status_code=400, detail="頻道名稱不可為空")

    channels = load_podcast_channels()
    target = next((ch for ch in channels if ch["id"] == channel_id), None)
    if not target:
        raise HTTPException(status_code=404, detail="找不到指定頻道")

    if any(ch["id"] != channel_id and ch["label"].lower() == new_label.lower() for ch in channels):
        raise HTTPException(status_code=400, detail="已有相同名稱的頻道")

    target["label"] = new_label
    save_podcast_channels(channels)
    return {"channel": target, "channels": channels}


@router.delete("/api/podcast_channels/{channel_id}")
def delete_podcast_channel(
    channel_id: str,
    current_user: User = Depends(get_current_user),
):
    channels = load_podcast_channels()
    new_channels = [ch for ch in channels if ch["id"] != channel_id]
    if len(new_channels) == len(channels):
        raise HTTPException(status_code=404, detail="找不到指定頻道")
    save_podcast_channels(new_channels)
    return {"channels": new_channels}


class SavePodcastToLyricsRequest(BaseModel):
    audio_url: str
    title: str
    target_folder: str = "Lyrics_Daily"
    published: str = ""


@router.get("/api/podcast_feed")
def get_podcast_feed(
    background_tasks: BackgroundTasks,
    feed_url: str,
    limit: Optional[int] = None,
    force_refresh: bool = False,
):
    """
    Fetches and parses an RSS feed from the given URL and returns structured data.
    Uses persistent stale-while-revalidate disk cache for instant responses.
    """
    try:
        return get_podcast_feed_cached(
            feed_url=feed_url,
            limit=limit,
            schedule_refresh=background_tasks.add_task,
            force_refresh=force_refresh,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing RSS feed: {e}")


@router.post("/api/podcast_save_to_lyrics")
async def save_podcast_to_lyrics(
    payload: SavePodcastToLyricsRequest,
    current_user: User = Depends(get_current_user),
):
    import httpx
    from datetime import datetime
    from email.utils import parsedate_to_datetime
    from urllib.parse import urlparse

    audio_url = (payload.audio_url or "").strip()
    if not audio_url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="無效的音檔網址")

    folder_path = _resolve_lyrics_folder(payload.target_folder)
    folder_path.mkdir(parents=True, exist_ok=True)

    raw_title = re.sub(r'[\\/:*?"<>|]+', " ", (payload.title or "").strip())
    raw_title = re.sub(r"\s+", " ", raw_title).strip()[:120]
    if not raw_title:
        raw_title = f"podcast_{int(datetime.now().timestamp())}"

    date_prefix = ""
    if payload.published:
        try:
            dt = parsedate_to_datetime(payload.published)
            date_prefix = dt.strftime("%Y-%m-%d")
        except Exception:
            date_prefix = ""

    stem = f"{date_prefix} - {raw_title}" if date_prefix and not raw_title.startswith(date_prefix) else raw_title

    url_path = urlparse(audio_url).path
    ext = Path(url_path).suffix.lower()
    if ext not in _ALLOWED_LYRICS_AUDIO_EXTS:
        ext = ".mp3"

    dest_path = folder_path / f"{stem}{ext}"

    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=120.0) as client:
            async with client.stream("GET", audio_url) as resp:
                resp.raise_for_status()
                with open(dest_path, "wb") as f:
                    async for chunk in resp.aiter_bytes(chunk_size=65536):
                        if chunk:
                            f.write(chunk)
    except Exception as e:
        if dest_path.exists():
            try:
                dest_path.unlink()
            except Exception:
                pass
        raise HTTPException(status_code=502, detail=f"下載音檔失敗: {e}")

    return {
        "folder": payload.target_folder,
        "filename": dest_path.name,
    }


@router.get("/api/podcast_download")
async def download_podcast_audio(
    audio_url: str,
    title: str = "Podcast Episode",
    published: str = "",
):
    import httpx
    from datetime import datetime
    from email.utils import parsedate_to_datetime
    from urllib.parse import urlparse, quote

    clean_url = (audio_url or "").strip()
    if not clean_url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="無效的音檔網址")

    raw_title = re.sub(r'[\\/:*?"<>|]+', " ", (title or "").strip())
    raw_title = re.sub(r"\s+", " ", raw_title).strip()[:120]
    if not raw_title:
        raw_title = f"podcast_{int(datetime.now().timestamp())}"

    date_prefix = ""
    if published:
        try:
            dt = parsedate_to_datetime(published)
            date_prefix = dt.strftime("%Y-%m-%d")
        except Exception:
            date_prefix = ""

    stem = (
        f"{date_prefix} - {raw_title}"
        if date_prefix and not raw_title.startswith(date_prefix)
        else raw_title
    )

    url_path = urlparse(clean_url).path
    ext = Path(url_path).suffix.lower()
    if ext not in _ALLOWED_LYRICS_AUDIO_EXTS:
        ext = ".mp3"
    download_name = f"{stem}{ext}"

    client = httpx.AsyncClient(follow_redirects=True, timeout=120.0)
    try:
        req = client.build_request("GET", clean_url)
        resp = await client.send(req, stream=True)
        resp.raise_for_status()
    except Exception as e:
        await client.aclose()
        raise HTTPException(status_code=502, detail=f"下載音檔失敗: {e}")

    media_type = resp.headers.get("content-type", "audio/mpeg")
    encoded_name = quote(download_name)
    headers = {
        "Content-Disposition": f"attachment; filename=\"podcast{ext}\"; filename*=UTF-8''{encoded_name}"
    }

    async def iter_stream():
        try:
            async for chunk in resp.aiter_bytes(chunk_size=65536):
                if chunk:
                    yield chunk
        finally:
            await resp.aclose()
            await client.aclose()

    return StreamingResponse(iter_stream(), media_type=media_type, headers=headers)

import json
from pydantic import BaseModel

class VocabularyItem(BaseModel):
    word: str
    dictionary_link: str = ""
    kk: str = ""
    part_of_speech: str = ""
    english_definition: str = ""
    chinese_meaning: str = ""
    synonyms: str | list = ""
    antonyms: str | list = ""
    example_sentence: str = ""
    example_translation: str = ""
    source_type: str = ""
    source_card: str = ""


def _get_user_vocab_file(username: str) -> Path:
    return Path("static") / "assets" / "users" / username.upper() / "myvocabulary.json"


def _resolve_user_word_audio_url(item: dict) -> str | None:
    raw_word = (item.get("word") or "").strip()
    if not raw_word:
        return None
    word_key = re.sub(r"[^a-zA-Z0-9_-]+", "_", raw_word.lower()).strip("_")
    if not word_key:
        return None

    source_type = (item.get("source_type") or "").strip()
    source_card = Path(item.get("source_card") or "").name
    if source_type in ALLOWED_VOCAB_TYPES and source_card.endswith(".json"):
        card_stem = source_card[:-5]
        words_dir = _get_vocab_folder(source_type) / "words" / card_stem
        audio_path = _find_card_audio(words_dir, word_key)
        if audio_path:
            return _build_audio_url(source_type, audio_path, subfolder=f"words/{card_stem}")

    for vtype in ("TOEFL", "GRE", "SAT", "TOEIC", "LIFE"):
        words_root = _get_vocab_folder(vtype) / "words"
        if not words_root.is_dir():
            continue
        for card_dir in sorted(words_root.iterdir()):
            if not card_dir.is_dir():
                continue
            audio_path = _find_card_audio(card_dir, word_key)
            if audio_path:
                return _build_audio_url(vtype, audio_path, subfolder=f"words/{card_dir.name}")
    return None


@router.post("/english/vocabulary/user")
async def toggle_user_vocabulary(vocab: VocabularyItem, current_user: User = Depends(get_current_user)):
    vocab_file = _get_user_vocab_file(current_user.username)
    vocab_file.parent.mkdir(parents=True, exist_ok=True)

    vocab_list = []
    if vocab_file.exists():
        try:
            with open(vocab_file, "r", encoding="utf-8") as f:
                vocab_list = json.load(f)
        except Exception:
            pass

    word = vocab.word
    existing = [v for v in vocab_list if v.get("word") == word]
    if existing:
        vocab_list = [v for v in vocab_list if v.get("word") != word]
        added = False
    else:
        vocab_list.append(vocab.dict())
        added = True

    with open(vocab_file, "w", encoding="utf-8") as f:
        json.dump(vocab_list, f, ensure_ascii=False, indent=2)

    return {"message": "Success", "added": added}

@router.get("/english/vocabulary/user")
async def get_user_vocabulary(current_user: User = Depends(get_current_user)):
    vocab_file = _get_user_vocab_file(current_user.username)
    if vocab_file.exists():
        try:
            with open(vocab_file, "r", encoding="utf-8") as f:
                vocab_list = json.load(f)
            if not isinstance(vocab_list, list):
                return []
            return [
                {**item, "audio_url": _resolve_user_word_audio_url(item)}
                if isinstance(item, dict) else item
                for item in vocab_list
            ]
        except Exception:
            return []
    return []


@router.post("/english/vocabulary/{vocab_type}/import")
async def import_vocabulary_card(
    vocab_type: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    allowed_types = {"TOEFL", "GRE", "SAT", "TOEIC", "LIFE"}
    if vocab_type not in allowed_types:
        raise HTTPException(status_code=400, detail="不支援的單字分類")

    try:
        raw_bytes = await file.read()
        data = json.loads(raw_bytes.decode("utf-8"))
    except Exception:
        raise HTTPException(status_code=400, detail="檔案必須為有效的 UTF-8 JSON 格式")

    if not isinstance(data, list) or len(data) == 0:
        raise HTTPException(status_code=400, detail="JSON 內容必須為非空的單字陣列")

    validated = []
    for idx, entry in enumerate(data, start=1):
        if not isinstance(entry, dict):
            raise HTTPException(status_code=400, detail=f"第 {idx} 筆資料格式錯誤，必須為物件")
        try:
            item = VocabularyItem(**entry)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"第 {idx} 筆單字格式不符: {e}")
        if not item.word.strip():
            raise HTTPException(status_code=400, detail=f"第 {idx} 筆單字缺少 word 欄位")
        validated.append(item.dict())

    folder_path = os.path.join("static", "assets", "english", "Vocabulary", vocab_type)
    os.makedirs(folder_path, exist_ok=True)

    pattern = re.compile(rf"^{re.escape(vocab_type)}(\d+)\.json$")
    max_num = 0
    for fname in os.listdir(folder_path):
        m = pattern.match(fname)
        if m:
            num = int(m.group(1))
            if num > max_num:
                max_num = num

    new_filename = f"{vocab_type}{max_num + 1:03d}.json"
    target_path = os.path.join(folder_path, new_filename)
    with open(target_path, "w", encoding="utf-8") as f:
        json.dump(validated, f, ensure_ascii=False, indent=4)

    return {"filename": new_filename, "count": len(validated)}


ALLOWED_VOCAB_TYPES = {"TOEFL", "GRE", "SAT", "TOEIC", "LIFE"}
ALLOWED_AUDIO_EXTS = {".mp3", ".m4a", ".wav", ".ogg", ".aac", ".webm", ".flac"}


def _get_vocab_folder(vocab_type: str) -> Path:
    return Path("static") / "assets" / "english" / "Vocabulary" / vocab_type


def _resolve_vocab_card(vocab_type: str, card_filename: str) -> tuple[Path, str]:
    if vocab_type not in ALLOWED_VOCAB_TYPES:
        raise HTTPException(status_code=400, detail="不支援的單字分類")
    safe_name = Path(card_filename or "").name
    if not safe_name.endswith(".json"):
        raise HTTPException(status_code=400, detail="無效的詞組檔名")
    folder = _get_vocab_folder(vocab_type)
    card_path = folder / safe_name
    if not card_path.is_file():
        raise HTTPException(status_code=404, detail="找不到指定的單字詞組")
    return folder, safe_name[:-5]


def _find_card_audio(folder: Path, card_stem: str) -> Path | None:
    if not folder.exists():
        return None
    for ext in ALLOWED_AUDIO_EXTS:
        candidate = folder / f"{card_stem}{ext}"
        if candidate.is_file():
            return candidate
    return None


def _build_audio_url(vocab_type: str, audio_path: Path, subfolder: str | None = None) -> str:
    mtime = int(audio_path.stat().st_mtime)
    if subfolder:
        return f"/static/assets/english/Vocabulary/{vocab_type}/{subfolder}/{audio_path.name}?t={mtime}"
    return f"/static/assets/english/Vocabulary/{vocab_type}/{audio_path.name}?t={mtime}"


def _to_word_key(word: str) -> str:
    key = re.sub(r"[^a-zA-Z0-9_-]+", "_", (word or "").strip().lower()).strip("_")
    if not key:
        raise HTTPException(status_code=400, detail="無效的單字名稱")
    return key


def _list_word_audios(folder: Path, vocab_type: str, card_stem: str) -> dict[str, str]:
    words_dir = folder / "words" / card_stem
    if not words_dir.is_dir():
        return {}
    result: dict[str, str] = {}
    for entry in words_dir.iterdir():
        if entry.is_file() and entry.suffix.lower() in ALLOWED_AUDIO_EXTS:
            result[entry.stem] = _build_audio_url(vocab_type, entry, subfolder=f"words/{card_stem}")
    return result


@router.get("/english/vocabulary/{vocab_type}/audio")
async def get_vocabulary_card_audio(
    vocab_type: str,
    card: str = Query(..., description="Card JSON filename, e.g. TOEFL001.json"),
):
    folder, card_stem = _resolve_vocab_card(vocab_type, card)
    audio_path = _find_card_audio(folder, card_stem)
    word_audios = _list_word_audios(folder, vocab_type, card_stem)
    if not audio_path:
        return {"has_audio": False, "audio_url": None, "filename": None, "word_audios": word_audios}
    return {
        "has_audio": True,
        "audio_url": _build_audio_url(vocab_type, audio_path),
        "filename": audio_path.name,
        "word_audios": word_audios,
    }


@router.post("/english/vocabulary/{vocab_type}/audio")
async def upload_vocabulary_card_audio(
    vocab_type: str,
    card: str = Query(..., description="Card JSON filename, e.g. TOEFL001.json"),
    word: Optional[str] = Query(None, description="Optional word for per-word audio"),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    folder, card_stem = _resolve_vocab_card(vocab_type, card)
    orig_name = file.filename or ""
    ext = Path(orig_name).suffix.lower()
    if ext not in ALLOWED_AUDIO_EXTS:
        raise HTTPException(
            status_code=400,
            detail=f"不支援的語音格式，僅支援：{', '.join(sorted(ALLOWED_AUDIO_EXTS))}",
        )

    audio_bytes = await file.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="上傳的語音檔不可為空")

    if word is not None and word.strip():
        word_key = _to_word_key(word)
        target_dir = folder / "words" / card_stem
        target_dir.mkdir(parents=True, exist_ok=True)
        for old_ext in ALLOWED_AUDIO_EXTS:
            old_path = target_dir / f"{word_key}{old_ext}"
            if old_path.is_file():
                old_path.unlink()
        target_path = target_dir / f"{word_key}{ext}"
        with open(target_path, "wb") as f:
            f.write(audio_bytes)
        return {
            "message": "Success",
            "word_key": word_key,
            "filename": target_path.name,
            "audio_url": _build_audio_url(vocab_type, target_path, subfolder=f"words/{card_stem}"),
        }

    # Remove any existing audio file for this card before saving the new one
    for old_ext in ALLOWED_AUDIO_EXTS:
        old_path = folder / f"{card_stem}{old_ext}"
        if old_path.is_file():
            old_path.unlink()

    target_path = folder / f"{card_stem}{ext}"
    with open(target_path, "wb") as f:
        f.write(audio_bytes)

    return {
        "message": "Success",
        "filename": target_path.name,
        "audio_url": _build_audio_url(vocab_type, target_path),
    }


@router.delete("/english/vocabulary/{vocab_type}/audio")
async def delete_vocabulary_card_audio(
    vocab_type: str,
    card: str = Query(..., description="Card JSON filename, e.g. TOEFL001.json"),
    word: Optional[str] = Query(None, description="Optional word for per-word audio"),
    current_user: User = Depends(get_current_user),
):
    folder, card_stem = _resolve_vocab_card(vocab_type, card)
    if word is not None and word.strip():
        word_key = _to_word_key(word)
        target_dir = folder / "words" / card_stem
        audio_path = _find_card_audio(target_dir, word_key)
        if not audio_path:
            raise HTTPException(status_code=404, detail="此單字目前沒有語音檔")
        audio_path.unlink()
        return {"message": "Success", "word_key": word_key}

    audio_path = _find_card_audio(folder, card_stem)
    if not audio_path:
        raise HTTPException(status_code=404, detail="此詞組目前沒有語音檔")
    audio_path.unlink()
    return {"message": "Success"}
