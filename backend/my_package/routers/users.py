import io, json, threading
from typing import Literal
from datetime import datetime, timedelta
from fastapi import HTTPException, UploadFile, File, Depends, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pathlib import Path
from PIL import Image
from my_package.models import (
    User,
    UserPlaylist,
    Grup8Stock,
    Grup1Stock,
    Grup2Stock,
    Grup3Stock,
    Grup4Stock,
    Grup5Stock,
    Grup6Stock,
    Grup7Stock,
    Grup10Stock,
    Grup11Stock,
    Grup9Stock,
    UserLoginLog,
)
from my_package.schemas import (
    UserCreate,
    UserResponse,
    Token,
    UserPasswordChange,
    Settings,
)
from my_package.auth import (
    get_password_hash,
    verify_password,
    create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    get_current_user,
)
from my_package.config import LEGACY_MIGRATION_USER, REGISTRATION_CODE_HASH
from my_package.database import get_db
from fastapi import APIRouter
from my_package.globals import *

router = APIRouter()

@router.post("/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    if not REGISTRATION_CODE_HASH:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Registration is not configured on this server",
        )
    if not verify_password(user.code, REGISTRATION_CODE_HASH):
        raise HTTPException(status_code=400, detail="Invalid registration code")

    username_capitalized = user.username.upper()
    db_user = db.query(User).filter(User.username == username_capitalized).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")

    hashed_password = get_password_hash(user.password)
    default_settings = {
        "show_lyrics": True,
        "show_radio_card": True,
        "sleeping_time": 20,
        "spare_setting1": False,
        "spare_setting2": True,
        "id3tagDisplaytype": False,
    }
    db_user = User(
        username=username_capitalized,
        hashed_password=hashed_password,
        settings=json.dumps(default_settings),
        cash=1000000.0,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    new_playlist = UserPlaylist(
        user_id=db_user.id, playlist_name="我的最愛", playlist_data=json.dumps([])
    )
    db.add(new_playlist)
    db.commit()

    # Add default stock lists for new user
    grup8_defaults = [
        "1504",
        "2059",
        "2308",
        "2312",
        "2317",
        "2330",
        "2353",
        "2356",
        "2357",
        "2368",
        "2376",
        "2377",
        "2379",
        "2382",
        "2383",
        "2395",
        "2439",
        "2449",
        "2453",
        "2454",
        "3029",
        "3037",
        "3044",
        "3078",
        "3163",
        "3169",
        "3227",
        "3231",
        "3324",
        "3443",
        "3653",
        "3661",
        "3665",
        "4966",
        "5269",
        "5274",
        "5289",
        "5351",
        "5439",
        "6104",
        "6166",
        "6214",
        "6274",
        "6414",
        "6451",
        "6515",
        "6526",
        "6643",
        "6669",
        "6689",
        "6811",
        "6841",
        "6902",
        "6933",
        "7735",
        "7737",
        "7749",
        "7781",
        "7825",
        "7875",
        "8210",
    ]
    grup1_defaults = [
        "1815",
        "2313",
        "2316",
        "2355",
        "2367",
        "2368",
        "2383",
        "2402",
        "2429",
        "3037",
        "3044",
        "3189",
        "3229",
        "3276",
        "3321",
        "3354",
        "3390",
        "3585",
        "3631",
        "3645",
        "3715",
        "4927",
        "4939",
        "4958",
        "4989",
        "5291",
        "5340",
        "5355",
        "5381",
        "5439",
        "5464",
        "5469",
        "5475",
        "6108",
        "6141",
        "6153",
        "6156",
        "6191",
        "6194",
        "6210",
        "6213",
        "6269",
        "6274",
        "6407",
        "6552",
        "6672",
        "6835",
        "6920",
        "6924",
        "7419",
        "8039",
        "8046",
        "8074",
        "8155",
        "8213",
        "8291",
        "8358",
        "8438",
    ]
    grup2_defaults = [
        "3624",
        "5328",
        "4760",
        "3191",
        "6127",
        "3090",
        "6862",
        "8043",
        "2478",
        "6173",
        "6224",
        "6834",
        "6207",
        "3026",
        "3117",
        "6449",
        "2375",
        "3236",
        "8042",
        "6204",
        "3357",
        "5228",
        "8121",
        "2492",
        "6432",
        "2472",
        "2428",
        "2327",
        "6597",
        "6155",
        "6284",
        "6175",
        "7912",
    ]
    grup3_defaults = [
        "1503",
        "1504",
        "1536",
        "1583",
        "1590",
        "1597",
        "2049",
        "2308",
        "2317",
        "2324",
        "2345",
        "2352",
        "2354",
        "2357",
        "2359",
        "2360",
        "2365",
        "2371",
        "2374",
        "2377",
        "2382",
        "2395",
        "2458",
        "2464",
        "2467",
        "3003",
        "3008",
        "3019",
        "3022",
        "3030",
        "3059",
        "3088",
        "3231",
        "3379",
        "3413",
        "3416",
        "3498",
        "3533",
        "3577",
        "3652",
        "4510",
        "4513",
        "4523",
        "4526",
        "4534",
        "4540",
        "4555",
        "4562",
        "4563",
        "4571",
        "4576",
        "4583",
        "4585",
        "5443",
        "5471",
        "5474",
        "5484",
        "5493",
        "6125",
        "6160",
        "6166",
        "6188",
        "6196",
        "6202",
        "6215",
        "6245",
        "6414",
        "6438",
        "6609",
        "6658",
        "7547",
        "7825",
        "7870",
        "8033",
        "8050",
        "8083",
        "8234",
        "8249",
        "8374",
        "8455",
        "9904",
        "9925",
    ]
    grup4_defaults = [
        "2059",
        "2301",
        "2308",
        "2317",
        "2324",
        "2330",
        "2345",
        "2353",
        "2356",
        "2357",
        "2359",
        "2362",
        "2376",
        "2377",
        "2382",
        "2383",
        "2392",
        "2395",
        "2417",
        "2449",
        "2454",
        "2465",
        "2474",
        "3015",
        "3017",
        "3037",
        "3231",
        "3324",
        "3338",
        "3443",
        "3533",
        "3653",
        "3661",
        "3665",
        "3693",
        "3706",
        "3711",
        "4571",
        "4958",
        "5439",
        "5474",
        "5484",
        "6125",
        "6166",
        "6269",
        "6290",
        "6584",
        "6669",
        "6805",
        "6922",
        "8210",
        "8234",
    ]
    grup5_defaults = [
        "1560",
        "1711",
        "1717",
        "1773",
        "1785",
        "2006",
        "2360",
        "2404",
        "2464",
        "2467",
        "2535",
        "3010",
        "3131",
        "3147",
        "3178",
        "3265",
        "3289",
        "3374",
        "3413",
        "3443",
        "3551",
        "3563",
        "3583",
        "3587",
        "3661",
        "3680",
        "3711",
        "4580",
        "4749",
        "4755",
        "4768",
        "4770",
        "4772",
        "5234",
        "5347",
        "5434",
        "5443",
        "5536",
        "6139",
        "6187",
        "6196",
        "6208",
        "6223",
        "6438",
        "6488",
        "6510",
        "6515",
        "6531",
        "6613",
        "6640",
        "6643",
        "6667",
        "6691",
        "6725",
        "6823",
        "6830",
        "7556",
        "7734",
        "8027",
        "8028",
        "8091",
        "8227",
    ]
    grup6_defaults = [
        "2312",
        "2313",
        "2314",
        "2317",
        "2327",
        "2355",
        "2367",
        "2368",
        "2383",
        "2392",
        "2419",
        "2453",
        "2454",
        "2485",
        "2634",
        "3017",
        "3062",
        "3105",
        "3138",
        "3178",
        "3227",
        "3305",
        "3380",
        "3481",
        "3491",
        "3501",
        "3701",
        "4906",
        "4909",
        "4912",
        "4916",
        "5222",
        "5243",
        "5309",
        "6152",
        "6190",
        "6271",
        "6274",
        "6282",
        "6285",
        "6412",
        "6443",
        "6510",
        "6568",
        "6672",
        "6928",
        "6980",
        "7915",
        "8103",
    ]
    grup7_defaults = [
        "2241",
        "2330",
        "2342",
        "2351",
        "2481",
        "3016",
        "3317",
        "3532",
        "3653",
        "3675",
        "3686",
        "3707",
        "4923",
        "5222",
        "5285",
        "5299",
        "5347",
        "5425",
        "5483",
        "6138",
        "6182",
        "6435",
        "6488",
        "6525",
        "6573",
        "6651",
        "6719",
        "7712",
        "8028",
        "8255",
        "8261",
    ]
    grup11_defaults = [
        "1504",
        "1513",
        "1519",
        "1525",
        "1536",
        "1563",
        "1583",
        "1586",
        "1723",
        "2002",
        "2066",
        "2201",
        "2228",
        "2308",
        "2317",
        "2330",
        "2351",
        "2360",
        "2379",
        "2382",
        "2392",
        "2402",
        "2415",
        "2421",
        "2428",
        "2458",
        "2460",
        "3003",
        "3004",
        "3019",
        "3023",
        "3178",
        "3481",
        "3484",
        "3501",
        "3537",
        "3552",
        "3665",
        "3673",
        "3715",
        "4528",
        "4551",
        "4583",
        "4721",
        "4739",
        "4915",
        "4938",
        "5243",
        "5439",
        "5457",
        "6121",
        "6205",
        "6235",
        "6271",
        "6275",
        "6279",
        "6282",
        "6411",
        "6642",
        "8038",
        "8255",
        "8349",
        "8996",
        "9924",
    ]
    grup10_defaults = [
        "3081",
        "2455",
        "4971",
        "3714",
        "3105",
        "4908",
        "3363",
        "3163",
        "4977",
        "4979",
        "6442",
        "3234",
        "6789",
        "3008",
        "3711",
        "3265",
        "6257",
        "3450",
        "6451",
        "2345",
        "3380",
        "2330",
        "6830",
        "3587",
        "3289",
        "6706",
        "6223",
        "6515",
    ]
    grup9_defaults = [
        "00980A",
        "00981A",
        "00982A",
        "00983A",
        "00984A",
        "00985A",
        "00986A",
        "00987A",
        "00990A",
        "00991A",
        "00992A",
        "00993A",
        "00994A",
        "00995A",
        "00996A",
        "00998A",
        "00400A",
        "00401A",
        "00402A",
        "00403A",
        "00404A",
        "00405A",
    ]

    for code in grup8_defaults:
        db.add(Grup8Stock(user_id=db_user.id, stock_code=code))
    for code in grup1_defaults:
        db.add(Grup1Stock(user_id=db_user.id, stock_code=code))
    for code in grup2_defaults:
        db.add(Grup2Stock(user_id=db_user.id, stock_code=code))
    for code in grup3_defaults:
        db.add(Grup3Stock(user_id=db_user.id, stock_code=code))
    for code in grup4_defaults:
        db.add(Grup4Stock(user_id=db_user.id, stock_code=code))
    for code in grup5_defaults:
        db.add(Grup5Stock(user_id=db_user.id, stock_code=code))
    for code in grup6_defaults:
        db.add(Grup6Stock(user_id=db_user.id, stock_code=code))
    for code in grup7_defaults:
        db.add(Grup7Stock(user_id=db_user.id, stock_code=code))
    for code in grup11_defaults:
        db.add(Grup11Stock(user_id=db_user.id, stock_code=code))
    for code in grup10_defaults:
        db.add(Grup10Stock(user_id=db_user.id, stock_code=code))
    for code in grup9_defaults:
        db.add(Grup9Stock(user_id=db_user.id, stock_code=code))
    db.commit()

    settings_dict = json.loads(db_user.settings) if db_user.settings else None
    return UserResponse(
        id=db_user.id,
        username=db_user.username,
        settings=settings_dict,
        cash=db_user.cash,
    )

@router.post("/token", response_model=Token)
async def login_for_access_token(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    username_capitalized = form_data.username.upper()
    user = db.query(User).filter(User.username == username_capitalized).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )

    # Record login time and IP
    login_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        ip_address = forwarded.split(",")[0]
    else:
        ip_address = request.client.host if request.client else "Unknown"

    login_log = UserLoginLog(
        user_id=user.id, login_time=login_time, ip_address=ip_address
    )
    db.add(login_log)
    db.commit()

    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/users/me/login_logs")
async def get_login_logs(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    six_months_ago = (datetime.now() - timedelta(days=180)).strftime(
        "%Y-%m-%d %H:%M:%S"
    )
    logs = (
        db.query(UserLoginLog)
        .filter(
            UserLoginLog.user_id == current_user.id,
            UserLoginLog.login_time >= six_months_ago,
        )
        .order_by(UserLoginLog.login_time.desc())
        .all()
    )
    return [
        {"login_time": log.login_time, "ip_address": log.ip_address} for log in logs
    ]

@router.get("/users/me/", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    settings_dict = json.loads(current_user.settings) if current_user.settings else None
    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        settings=settings_dict,
        cash=current_user.cash,
        is_admin=bool(getattr(current_user, "is_admin", False)),
    )

@router.put("/users/me/settings")
async def update_user_settings(
    settings: Settings,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    current_user.settings = json.dumps(settings.dict())
    db.commit()
    db.refresh(current_user)
    return {"message": "Settings updated successfully"}

@router.put("/users/password")
async def change_password(
    password_data: UserPasswordChange,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not verify_password(
        password_data.current_password, current_user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )
    if len(password_data.new_password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be at least 6 characters long",
        )

    current_user.hashed_password = get_password_hash(password_data.new_password)
    db.commit()
    db.refresh(current_user)
    return {"message": "Password changed successfully"}

@router.post("/upload_user_picture")
async def upload_user_picture(
    file: UploadFile = File(...), current_user: User = Depends(get_current_user)
):
    save_path = Path(
        f"../frontend/public/images/user_picture/{current_user.username}.jpg"
    )
    save_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        image_data = await file.read()
        with Image.open(io.BytesIO(image_data)) as img:
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            img.save(save_path, "jpeg")
        return {"message": "Picture uploaded successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading picture: {e}")

import uuid
from pydantic import BaseModel

NoteType = Literal["learning", "travel"]

class NoteModel(BaseModel):
    title: str
    body: str
    category: str = "其它"

class RenameCategoryModel(BaseModel):
    old_name: str
    new_name: str

class NoteShareCreateModel(BaseModel):
    target_user: str
    scope: Literal["category", "note"]
    note_type: NoteType = "learning"
    category: str | None = None
    note_id: str | None = None
    permission: Literal["read", "edit"] = "read"

class SharedNoteUpdateModel(BaseModel):
    title: str
    body: str

class NoteImportItem(BaseModel):
    title: str
    body: str = ""
    category: Optional[str] = None

class NoteImportRequest(BaseModel):
    notes: list[NoteImportItem]
    category_mode: Literal["from_json", "override"] = "from_json"
    target_category: str = "其它"

_SHARES_FILE = Path("../backend/static/assets/note_shares.json")
_SHARES_LOCK = threading.Lock()
_NOTES_LOCK = threading.Lock()

def _get_note_paths(username: str, note_type: NoteType = "learning") -> tuple[Path, Path]:
    base = Path(f"../backend/static/assets/users/{username}")
    if note_type == "travel":
        return base / "travel_notes.json", base / "travel_note_categories.json"
    return base / "notes.json", base / "note_categories.json"

def _default_categories(note_type: NoteType = "learning") -> list[str]:
    if note_type == "travel":
        return ["台灣", "日本", "其它"]
    return ["其它"]

def _read_shares_unlocked() -> list[dict]:
    if not _SHARES_FILE.exists():
        return []
    try:
        with open(_SHARES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []

def _write_shares_unlocked(shares: list[dict]) -> None:
    _SHARES_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(_SHARES_FILE, "w", encoding="utf-8") as f:
        json.dump(shares, f, ensure_ascii=False)

def _read_user_notes_unlocked(username: str, note_type: NoteType = "learning") -> list[dict]:
    notes_file, _ = _get_note_paths(username, note_type)
    if not notes_file.exists():
        return []
    try:
        with open(notes_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []

def _write_user_notes_unlocked(username: str, notes: list[dict], note_type: NoteType = "learning") -> None:
    notes_file, _ = _get_note_paths(username, note_type)
    notes_file.parent.mkdir(parents=True, exist_ok=True)
    with open(notes_file, "w", encoding="utf-8") as f:
        json.dump(notes, f, ensure_ascii=False)

def _normalize_categories(categories: list[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for c in categories:
        name = str(c).strip()
        if not name or name == "其它" or name in seen:
            continue
        seen.add(name)
        ordered.append(name)
    return ordered + ["其它"]

def _read_user_categories_unlocked(username: str, note_type: NoteType = "learning") -> list[str]:
    _, cat_file = _get_note_paths(username, note_type)
    if not cat_file.exists():
        return _default_categories(note_type)
    try:
        with open(cat_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            return _normalize_categories(data if isinstance(data, list) else [])
    except Exception:
        return _default_categories(note_type)

def _write_user_categories_unlocked(username: str, categories: list[str], note_type: NoteType = "learning") -> list[str]:
    normalized = _normalize_categories(categories)
    _, cat_file = _get_note_paths(username, note_type)
    cat_file.parent.mkdir(parents=True, exist_ok=True)
    with open(cat_file, "w", encoding="utf-8") as f:
        json.dump(normalized, f, ensure_ascii=False)
    return normalized

@router.get("/users/me/note_categories")
async def get_note_categories(note_type: NoteType = "learning", current_user: User = Depends(get_current_user)):
    _, cat_file = _get_note_paths(current_user.username, note_type)
    if not cat_file.exists():
        return _default_categories(note_type)
    try:
        with open(cat_file, "r", encoding="utf-8") as f:
            return _normalize_categories(json.load(f))
    except:
        return _default_categories(note_type)

@router.post("/users/me/note_categories")
async def update_note_categories(categories: list[str], note_type: NoteType = "learning", current_user: User = Depends(get_current_user)):
    normalized = _normalize_categories(categories)
    _, cat_file = _get_note_paths(current_user.username, note_type)
    cat_file.parent.mkdir(parents=True, exist_ok=True)
    with open(cat_file, "w", encoding="utf-8") as f:
        json.dump(normalized, f, ensure_ascii=False)
    return {"message": "Success"}

@router.put("/users/me/note_categories/rename")
async def rename_note_category(data: RenameCategoryModel, note_type: NoteType = "learning", current_user: User = Depends(get_current_user)):
    old_name = data.old_name.strip()
    new_name = data.new_name.strip()
    if not old_name or not new_name:
        raise HTTPException(status_code=400, detail="Category name cannot be empty")
    if old_name == "其它":
        raise HTTPException(status_code=400, detail="Default category '其它' cannot be renamed")
    if old_name == new_name:
        return {"message": "No change", "old_name": old_name, "new_name": new_name}

    notes_file, cat_file = _get_note_paths(current_user.username, note_type)
    categories = _default_categories(note_type)
    if cat_file.exists():
        try:
            with open(cat_file, "r", encoding="utf-8") as f:
                categories = _normalize_categories(json.load(f))
        except Exception:
            categories = _default_categories(note_type)

    if new_name in categories:
        raise HTTPException(status_code=400, detail=f"Category '{new_name}' already exists")
    if old_name not in categories:
        raise HTTPException(status_code=404, detail=f"Category '{old_name}' not found")

    categories = _normalize_categories([new_name if c == old_name else c for c in categories])
    cat_file.parent.mkdir(parents=True, exist_ok=True)
    with open(cat_file, "w", encoding="utf-8") as f:
        json.dump(categories, f, ensure_ascii=False)

    if notes_file.exists():
        try:
            with open(notes_file, "r", encoding="utf-8") as f:
                notes = json.load(f)
            updated = False
            now_iso = datetime.now().isoformat()
            for n in notes:
                if (n.get("category") or "其它") == old_name:
                    n["category"] = new_name
                    n["updated_at"] = now_iso
                    updated = True
            if updated:
                with open(notes_file, "w", encoding="utf-8") as f:
                    json.dump(notes, f, ensure_ascii=False)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error updating notes: {e}")

    with _SHARES_LOCK:
        shares = _read_shares_unlocked()
        shares_updated = False
        for s in shares:
            if (
                s.get("owner") == current_user.username
                and s.get("note_type", "learning") == note_type
                and s.get("scope") == "category"
                and s.get("category") == old_name
            ):
                s["category"] = new_name
                shares_updated = True
        if shares_updated:
            _write_shares_unlocked(shares)

    return {"message": "Success", "old_name": old_name, "new_name": new_name, "categories": categories}


@router.delete("/users/me/note_categories")
async def delete_note_category(
    category: str,
    note_type: NoteType = "learning",
    mode: Literal["move_to_other", "delete_notes"] = "move_to_other",
    current_user: User = Depends(get_current_user),
):
    cat_name = category.strip()
    if not cat_name:
        raise HTTPException(status_code=400, detail="Category name cannot be empty")
    if cat_name == "其它":
        raise HTTPException(status_code=400, detail="Default category '其它' cannot be deleted")

    username = current_user.username
    now_iso = datetime.now().isoformat()
    deleted_note_ids: set[str] = set()
    affected_notes = 0

    with _NOTES_LOCK:
        categories = _read_user_categories_unlocked(username, note_type)
        notes = _read_user_notes_unlocked(username, note_type)
        has_notes_in_cat = any((n.get("category") or "其它") == cat_name for n in notes)

        if cat_name not in categories and not has_notes_in_cat:
            raise HTTPException(status_code=404, detail=f"Category '{cat_name}' not found")

        remaining_categories = [c for c in categories if c != cat_name]
        normalized_cats = _write_user_categories_unlocked(username, remaining_categories, note_type)

        if mode == "delete_notes":
            remaining_notes: list[dict] = []
            for n in notes:
                if (n.get("category") or "其它") == cat_name:
                    affected_notes += 1
                    if n.get("id"):
                        deleted_note_ids.add(n["id"])
                else:
                    remaining_notes.append(n)
            _write_user_notes_unlocked(username, remaining_notes, note_type)
        else:
            for n in notes:
                if (n.get("category") or "其它") == cat_name:
                    n["category"] = "其它"
                    n["updated_at"] = now_iso
                    affected_notes += 1
            if affected_notes > 0:
                _write_user_notes_unlocked(username, notes, note_type)

    with _SHARES_LOCK:
        shares = _read_shares_unlocked()
        remaining_shares = []
        for s in shares:
            if s.get("owner") == username and s.get("note_type", "learning") == note_type:
                if s.get("scope") == "category" and s.get("category") == cat_name:
                    continue
                if mode == "delete_notes" and s.get("scope") == "note" and s.get("note_id") in deleted_note_ids:
                    continue
            remaining_shares.append(s)
        if len(remaining_shares) != len(shares):
            _write_shares_unlocked(remaining_shares)

    return {
        "message": "Success",
        "deleted_category": cat_name,
        "mode": mode,
        "affected_notes": affected_notes,
        "categories": normalized_cats,
    }

@router.get("/users/me/notes")
async def get_notes(note_type: NoteType = "learning", current_user: User = Depends(get_current_user)):
    notes_file, _ = _get_note_paths(current_user.username, note_type)
    if not notes_file.exists():
        return []
    try:
        with open(notes_file, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

@router.post("/users/me/notes")
async def create_note(note: NoteModel, note_type: NoteType = "learning", current_user: User = Depends(get_current_user)):
    notes_file, _ = _get_note_paths(current_user.username, note_type)
    notes_file.parent.mkdir(parents=True, exist_ok=True)
    
    notes = []
    if notes_file.exists():
        try:
            with open(notes_file, "r", encoding="utf-8") as f:
                notes = json.load(f)
        except:
            pass
            
    new_note = {
        "id": str(uuid.uuid4()),
        "title": note.title,
        "body": note.body,
        "category": note.category,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    notes.insert(0, new_note)
    
    with open(notes_file, "w", encoding="utf-8") as f:
        json.dump(notes, f, ensure_ascii=False)
        
    return new_note


class NoteReorderRequest(BaseModel):
    note_ids: list[str]


@router.post("/users/me/notes/reorder")
async def reorder_notes(
    payload: NoteReorderRequest,
    note_type: NoteType = "learning",
    current_user: User = Depends(get_current_user),
):
    """Reorder user's notes according to payload.note_ids while preserving any concurrently added notes."""
    with _NOTES_LOCK:
        notes = _read_user_notes_unlocked(current_user.username, note_type)
        if not notes:
            return {"message": "Success"}

        id_to_note = {n["id"]: n for n in notes if "id" in n}
        seen_ids: set[str] = set()
        reordered: list[dict] = []

        for nid in payload.note_ids:
            if nid in id_to_note and nid not in seen_ids:
                reordered.append(id_to_note[nid])
                seen_ids.add(nid)

        for n in notes:
            nid = n.get("id")
            if nid not in seen_ids:
                reordered.append(n)
                if nid:
                    seen_ids.add(nid)

        _write_user_notes_unlocked(current_user.username, reordered, note_type)

    return {"message": "Success"}


@router.get("/users/me/notes/export")
async def export_notes(
    note_type: NoteType = "learning",
    scope: Literal["all", "category", "note"] = "all",
    category: Optional[str] = None,
    note_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
):
    with _NOTES_LOCK:
        notes = _read_user_notes_unlocked(current_user.username, note_type)

    if scope == "note":
        nid = (note_id or "").strip()
        if not nid:
            raise HTTPException(status_code=400, detail="note_id is required when scope is 'note'")
        target = next((n for n in notes if n.get("id") == nid), None)
        if not target:
            raise HTTPException(status_code=404, detail="Note not found")
        selected_notes = [target]
        export_category = target.get("category") or "其它"
    elif scope == "category":
        cat_name = (category or "").strip()
        if not cat_name:
            raise HTTPException(status_code=400, detail="category is required when scope is 'category'")
        selected_notes = [n for n in notes if (n.get("category") or "其它") == cat_name]
        export_category = cat_name
    else:
        selected_notes = notes
        export_category = None

    exported_items = [
        {
            "title": n.get("title", ""),
            "body": n.get("body", ""),
            "category": n.get("category") or "其它",
            "created_at": n.get("created_at"),
            "updated_at": n.get("updated_at"),
        }
        for n in selected_notes
    ]

    return {
        "format": "pi_stock_notes_export",
        "version": 1,
        "note_type": note_type,
        "scope": scope,
        "category": export_category,
        "exported_at": datetime.now().isoformat(),
        "notes": exported_items,
    }


@router.post("/users/me/notes/import")
async def import_notes(
    payload: NoteImportRequest,
    note_type: NoteType = "learning",
    current_user: User = Depends(get_current_user),
):
    if not payload.notes:
        raise HTTPException(status_code=400, detail="匯入的筆記清單不可為空")

    fallback_cat = (payload.target_category or "其它").strip() or "其它"
    now_iso = datetime.now().isoformat()

    with _NOTES_LOCK:
        existing_notes = _read_user_notes_unlocked(current_user.username, note_type)
        existing_cats = _read_user_categories_unlocked(current_user.username, note_type)
        existing_cat_set = set(existing_cats)

        created_notes: list[dict] = []
        created_categories: list[str] = []

        for idx, item in enumerate(payload.notes):
            title = item.title.strip()
            if not title:
                raise HTTPException(status_code=400, detail=f"第 {idx + 1} 筆筆記的 title 不可為空")

            if payload.category_mode == "override":
                cat = fallback_cat
            else:
                cat = (item.category or "").strip() or fallback_cat

            if cat not in existing_cat_set:
                existing_cats.append(cat)
                existing_cat_set.add(cat)
                created_categories.append(cat)

            created_notes.append({
                "id": str(uuid.uuid4()),
                "title": title,
                "body": item.body or "",
                "category": cat,
                "created_at": now_iso,
                "updated_at": now_iso,
            })

        merged_notes = created_notes + existing_notes
        _write_user_notes_unlocked(current_user.username, merged_notes, note_type)
        normalized_cats = _write_user_categories_unlocked(current_user.username, existing_cats, note_type)

    return {
        "message": "Success",
        "imported_count": len(created_notes),
        "created_categories": created_categories,
        "notes": created_notes,
        "categories": normalized_cats,
    }


@router.put("/users/me/notes/{note_id}")
async def update_note(note_id: str, note: NoteModel, note_type: NoteType = "learning", current_user: User = Depends(get_current_user)):
    notes_file, _ = _get_note_paths(current_user.username, note_type)
    if not notes_file.exists():
        raise HTTPException(status_code=404, detail="Notes not found")
        
    try:
        with open(notes_file, "r", encoding="utf-8") as f:
            notes = json.load(f)
    except:
        raise HTTPException(status_code=500, detail="Error reading notes")
        
    for n in notes:
        if n["id"] == note_id:
            n["title"] = note.title
            n["body"] = note.body
            n["category"] = note.category
            n["updated_at"] = datetime.now().isoformat()
            
            with open(notes_file, "w", encoding="utf-8") as f:
                json.dump(notes, f, ensure_ascii=False)
            return n
            
    raise HTTPException(status_code=404, detail="Note not found")

@router.delete("/users/me/notes/{note_id}")
async def delete_note(note_id: str, note_type: NoteType = "learning", current_user: User = Depends(get_current_user)):
    notes_file, _ = _get_note_paths(current_user.username, note_type)
    if not notes_file.exists():
        raise HTTPException(status_code=404, detail="Notes not found")
        
    try:
        with open(notes_file, "r", encoding="utf-8") as f:
            notes = json.load(f)
    except:
        raise HTTPException(status_code=500, detail="Error reading notes")
        
    notes = [n for n in notes if n["id"] != note_id]
    
    with open(notes_file, "w", encoding="utf-8") as f:
        json.dump(notes, f, ensure_ascii=False)

    with _SHARES_LOCK:
        shares = _read_shares_unlocked()
        new_shares = [
            s for s in shares
            if not (
                s.get("owner") == current_user.username
                and s.get("note_type", "learning") == note_type
                and s.get("scope") == "note"
                and s.get("note_id") == note_id
            )
        ]
        if len(new_shares) != len(shares):
            _write_shares_unlocked(new_shares)
        
    return {"message": "Success"}


class NoteTransferRequest(BaseModel):
    scope: Literal["category", "note"]
    source_type: NoteType
    target_type: NoteType
    category: Optional[str] = None
    note_id: Optional[str] = None
    target_category: Optional[str] = None


@router.post("/users/me/notes/transfer")
async def transfer_notes(
    payload: NoteTransferRequest,
    current_user: User = Depends(get_current_user),
):
    if payload.source_type == payload.target_type:
        raise HTTPException(status_code=400, detail="來源與目標筆記本不可相同")

    username = current_user.username
    src_notes_file, src_cat_file = _get_note_paths(username, payload.source_type)
    dst_notes_file, dst_cat_file = _get_note_paths(username, payload.target_type)

    src_notes = _read_user_notes_unlocked(username, payload.source_type)
    dst_notes = _read_user_notes_unlocked(username, payload.target_type)

    def _read_cats(cat_file: Path, nt: NoteType) -> list[str]:
        if cat_file.exists():
            try:
                with open(cat_file, "r", encoding="utf-8") as f:
                    return _normalize_categories(json.load(f))
            except Exception:
                pass
        return _default_categories(nt)

    def _write_cats(cat_file: Path, cats: list[str]) -> None:
        cat_file.parent.mkdir(parents=True, exist_ok=True)
        with open(cat_file, "w", encoding="utf-8") as f:
            json.dump(_normalize_categories(cats), f, ensure_ascii=False)

    src_cats = _read_cats(src_cat_file, payload.source_type)
    dst_cats = _read_cats(dst_cat_file, payload.target_type)

    now_iso = datetime.now().isoformat()
    moved_ids: set[str] = set()

    if payload.scope == "category":
        cat_name = (payload.category or "").strip()
        if not cat_name:
            raise HTTPException(status_code=400, detail="請指定要轉移的分類")

        remaining_src = []
        to_move = []
        for n in src_notes:
            if (n.get("category") or "其它") == cat_name:
                n["updated_at"] = now_iso
                to_move.append(n)
                moved_ids.add(n["id"])
            else:
                remaining_src.append(n)

        dst_existing_ids = {n["id"] for n in dst_notes}
        for n in to_move:
            if n["id"] not in dst_existing_ids:
                dst_notes.append(n)

        if cat_name not in dst_cats:
            dst_cats.append(cat_name)
        if cat_name != "其它" and cat_name in src_cats:
            src_cats = [c for c in src_cats if c != cat_name]

        _write_user_notes_unlocked(username, remaining_src, payload.source_type)
        _write_user_notes_unlocked(username, dst_notes, payload.target_type)
        _write_cats(src_cat_file, src_cats)
        _write_cats(dst_cat_file, dst_cats)

    else:
        nid = (payload.note_id or "").strip()
        if not nid:
            raise HTTPException(status_code=400, detail="請指定要轉移的筆記")

        target_note = None
        remaining_src = []
        for n in src_notes:
            if n.get("id") == nid and target_note is None:
                target_note = dict(n)
            else:
                remaining_src.append(n)

        if target_note is None:
            raise HTTPException(status_code=404, detail="找不到要轉移的筆記")

        dest_cat = (payload.target_category or target_note.get("category") or "其它").strip() or "其它"
        target_note["category"] = dest_cat
        target_note["updated_at"] = now_iso
        moved_ids.add(nid)

        if not any(n.get("id") == nid for n in dst_notes):
            dst_notes.append(target_note)
        if dest_cat not in dst_cats:
            dst_cats.append(dest_cat)

        _write_user_notes_unlocked(username, remaining_src, payload.source_type)
        _write_user_notes_unlocked(username, dst_notes, payload.target_type)
        _write_cats(dst_cat_file, dst_cats)

    # Sync share records so existing shares remain valid in target notebook
    with _SHARES_LOCK:
        shares = _read_shares_unlocked()
        shares_updated = False
        for s in shares:
            if s.get("owner") != username or s.get("note_type", "learning") != payload.source_type:
                continue
            if payload.scope == "category" and s.get("scope") == "category" and s.get("category") == payload.category:
                s["note_type"] = payload.target_type
                shares_updated = True
            elif s.get("scope") == "note" and s.get("note_id") in moved_ids:
                s["note_type"] = payload.target_type
                shares_updated = True
        if shares_updated:
            _write_shares_unlocked(shares)

    return {"message": "Success", "moved_count": len(moved_ids)}

@router.post("/users/me/upload_note_image")
async def upload_note_image(file: UploadFile = File(...), current_user: User = Depends(get_current_user)):
    ext = file.filename.split('.')[-1].lower()
    if ext not in ['jpg', 'jpeg', 'png']:
        raise HTTPException(status_code=400, detail="Only JPG and PNG files are allowed")
        
    filename = f"{int(datetime.now().timestamp())}_{uuid.uuid4().hex[:8]}.{ext}"
    save_path = Path(f"../backend/static/assets/users/{current_user.username}/images/{filename}")
    save_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        image_data = await file.read()
        with open(save_path, "wb") as f:
            f.write(image_data)
        return {"url": f"/static/assets/users/{current_user.username}/images/{filename}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading image: {e}")

@router.get("/users/share_candidates")
async def get_share_candidates(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    users = db.query(User.username).filter(User.username != current_user.username).order_by(User.username).all()
    return [u[0] for u in users]

@router.get("/users/me/note_shares")
async def get_my_note_shares(current_user: User = Depends(get_current_user)):
    with _SHARES_LOCK:
        shares = _read_shares_unlocked()
    return {
        "shared_by_me": [s for s in shares if s.get("owner") == current_user.username],
        "shared_with_me": [s for s in shares if s.get("target_user") == current_user.username],
    }

@router.post("/users/me/note_shares")
async def upsert_note_share(
    data: NoteShareCreateModel,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    target_user = data.target_user.strip()
    if not target_user or target_user == current_user.username:
        raise HTTPException(status_code=400, detail="Invalid target user")

    exists = db.query(User.id).filter(User.username == target_user).first()
    if not exists:
        raise HTTPException(status_code=404, detail=f"User '{target_user}' not found")

    if data.scope == "category":
        if not data.category or not data.category.strip():
            raise HTTPException(status_code=400, detail="Category is required")
        cat_name = data.category.strip()
        note_id = None
    else:
        if not data.note_id or not data.note_id.strip():
            raise HTTPException(status_code=400, detail="note_id is required")
        cat_name = None
        note_id = data.note_id.strip()

    with _SHARES_LOCK:
        shares = _read_shares_unlocked()
        for s in shares:
            if (
                s.get("owner") == current_user.username
                and s.get("target_user") == target_user
                and s.get("note_type", "learning") == data.note_type
                and s.get("scope") == data.scope
                and s.get("category") == cat_name
                and s.get("note_id") == note_id
            ):
                s["permission"] = data.permission
                _write_shares_unlocked(shares)
                return s

        new_share = {
            "id": str(uuid.uuid4()),
            "owner": current_user.username,
            "target_user": target_user,
            "note_type": data.note_type,
            "scope": data.scope,
            "category": cat_name,
            "note_id": note_id,
            "permission": data.permission,
            "created_at": datetime.now().isoformat(),
        }
        shares.append(new_share)
        _write_shares_unlocked(shares)
        return new_share

@router.delete("/users/me/note_shares/{share_id}")
async def delete_note_share(share_id: str, current_user: User = Depends(get_current_user)):
    with _SHARES_LOCK:
        shares = _read_shares_unlocked()
        remaining = [
            s for s in shares
            if not (s.get("id") == share_id and s.get("owner") == current_user.username)
        ]
        if len(remaining) == len(shares):
            raise HTTPException(status_code=404, detail="Share record not found")
        _write_shares_unlocked(remaining)
    return {"message": "Success"}

@router.get("/users/me/shared_notes")
async def get_shared_notes(
    note_type: Optional[NoteType] = None,
    current_user: User = Depends(get_current_user),
):
    with _SHARES_LOCK:
        shares = _read_shares_unlocked()
    my_shares = [
        s for s in shares
        if s.get("target_user") == current_user.username
        and (note_type is None or s.get("note_type", "learning") == note_type)
    ]
    if not my_shares:
        return []

    owner_notes_cache: dict[tuple[str, str], list[dict]] = {}
    groups: list[dict] = []
    single_note_groups: dict[tuple[str, str], dict] = {}

    for s in my_shares:
        owner = s.get("owner")
        if not owner:
            continue
        ntype: NoteType = s.get("note_type", "learning")
        cache_key = (owner, ntype)
        if cache_key not in owner_notes_cache:
            owner_notes_cache[cache_key] = _read_user_notes_unlocked(owner, ntype)
        owner_notes = owner_notes_cache[cache_key]

        if s.get("scope") == "category":
            cat = s.get("category")
            perm = s.get("permission", "read")
            cat_notes = [
                {**n, "owner": owner, "note_type": ntype, "permission": perm}
                for n in owner_notes
                if (n.get("category") or "其它") == cat
            ]
            groups.append({
                "group_key": f"{owner}:{ntype}:cat:{cat}",
                "owner": owner,
                "note_type": ntype,
                "scope": "category",
                "title": cat,
                "category": cat,
                "permission": perm,
                "notes": cat_notes,
            })
        elif s.get("scope") == "note":
            nid = s.get("note_id")
            perm = s.get("permission", "read")
            matched = next((n for n in owner_notes if n.get("id") == nid), None)
            if matched:
                if cache_key not in single_note_groups:
                    single_note_groups[cache_key] = {
                        "group_key": f"{owner}:{ntype}:notes",
                        "owner": owner,
                        "note_type": ntype,
                        "scope": "note",
                        "title": "單篇分享",
                        "category": None,
                        "permission": None,
                        "notes": [],
                    }
                single_note_groups[cache_key]["notes"].append({**matched, "owner": owner, "note_type": ntype, "permission": perm})

    groups.extend(single_note_groups.values())
    return groups

def _check_shared_edit_access(viewer: str, owner: str, note_type: NoteType, note_id: str | None, note_category: str | None) -> bool:
    with _SHARES_LOCK:
        shares = _read_shares_unlocked()
    for s in shares:
        if (
            s.get("owner") != owner
            or s.get("target_user") != viewer
            or s.get("note_type", "learning") != note_type
            or s.get("permission") != "edit"
        ):
            continue
        if s.get("scope") == "category" and note_category and s.get("category") == note_category:
            return True
        if s.get("scope") == "note" and note_id and s.get("note_id") == note_id:
            return True
    return False

@router.put("/users/shared_notes/{owner}/{note_id}")
async def update_shared_note(
    owner: str,
    note_id: str,
    note: SharedNoteUpdateModel,
    note_type: NoteType = "learning",
    current_user: User = Depends(get_current_user),
):
    with _NOTES_LOCK:
        notes = _read_user_notes_unlocked(owner, note_type)
        target = next((n for n in notes if n.get("id") == note_id), None)
        if not target:
            raise HTTPException(status_code=404, detail="Note not found")

        note_cat = target.get("category") or "其它"
        if not _check_shared_edit_access(current_user.username, owner, note_type, note_id, note_cat):
            raise HTTPException(status_code=403, detail="No edit permission for this note")

        target["title"] = note.title
        target["body"] = note.body
        target["updated_at"] = datetime.now().isoformat()
        target["last_edited_by"] = current_user.username
        _write_user_notes_unlocked(owner, notes, note_type)
        return {**target, "owner": owner, "note_type": note_type, "permission": "edit"}

@router.post("/users/shared_notes/{owner}/notes")
async def create_shared_note(
    owner: str,
    note: NoteModel,
    note_type: NoteType = "learning",
    current_user: User = Depends(get_current_user),
):
    if not _check_shared_edit_access(current_user.username, owner, note_type, None, note.category):
        raise HTTPException(status_code=403, detail="No edit permission for this shared category")

    with _NOTES_LOCK:
        notes = _read_user_notes_unlocked(owner, note_type)
        now_iso = datetime.now().isoformat()
        new_note = {
            "id": str(uuid.uuid4()),
            "title": note.title,
            "body": note.body,
            "category": note.category,
            "created_at": now_iso,
            "updated_at": now_iso,
            "last_edited_by": current_user.username,
        }
        notes.insert(0, new_note)
        _write_user_notes_unlocked(owner, notes, note_type)
        return {**new_note, "owner": owner, "note_type": note_type, "permission": "edit"}


class CopySharedNotesRequest(BaseModel):
    owner: str
    note_type: NoteType = "learning"
    scope: Literal["category", "note"]
    category: Optional[str] = None
    note_id: Optional[str] = None
    target_category: Optional[str] = None


def _check_shared_read_access(
    viewer: str,
    owner: str,
    note_type: NoteType,
    note_id: str | None,
    note_category: str | None,
) -> bool:
    with _SHARES_LOCK:
        shares = _read_shares_unlocked()
    for s in shares:
        if (
            s.get("owner") != owner
            or s.get("target_user") != viewer
            or s.get("note_type", "learning") != note_type
        ):
            continue
        if s.get("scope") == "category" and note_category and s.get("category") == note_category:
            return True
        if s.get("scope") == "note" and note_id and s.get("note_id") == note_id:
            return True
    return False


@router.post("/users/me/shared_notes/copy")
async def copy_shared_notes_to_mine(
    payload: CopySharedNotesRequest,
    current_user: User = Depends(get_current_user),
):
    owner = payload.owner.strip()
    if not owner:
        raise HTTPException(status_code=400, detail="Owner is required")

    with _NOTES_LOCK:
        owner_notes = _read_user_notes_unlocked(owner, payload.note_type)
        if payload.scope == "category":
            src_cat = (payload.category or "").strip()
            if not src_cat:
                raise HTTPException(status_code=400, detail="Category is required")
            if not _check_shared_read_access(current_user.username, owner, payload.note_type, None, src_cat):
                raise HTTPException(status_code=403, detail="No access to this shared category")
            source_notes = [n for n in owner_notes if (n.get("category") or "其它") == src_cat]
            if not source_notes:
                raise HTTPException(status_code=404, detail="No notes found in this shared category")
            dest_cat = (payload.target_category or src_cat).strip() or src_cat
        else:
            nid = (payload.note_id or "").strip()
            if not nid:
                raise HTTPException(status_code=400, detail="note_id is required")
            target = next((n for n in owner_notes if n.get("id") == nid), None)
            if not target:
                raise HTTPException(status_code=404, detail="Shared note not found")
            src_cat = target.get("category") or "其它"
            if not _check_shared_read_access(current_user.username, owner, payload.note_type, nid, src_cat):
                raise HTTPException(status_code=403, detail="No access to this shared note")
            source_notes = [target]
            dest_cat = (payload.target_category or "其它").strip() or "其它"

        now_iso = datetime.now().isoformat()
        my_notes = _read_user_notes_unlocked(current_user.username, payload.note_type)
        my_cats = _read_user_categories_unlocked(current_user.username, payload.note_type)
        if dest_cat not in my_cats:
            my_cats.append(dest_cat)

        copied_notes: list[dict] = []
        for n in source_notes:
            copied_notes.append({
                "id": str(uuid.uuid4()),
                "title": n.get("title", ""),
                "body": n.get("body", ""),
                "category": dest_cat,
                "created_at": now_iso,
                "updated_at": now_iso,
            })

        merged_notes = copied_notes + my_notes
        _write_user_notes_unlocked(current_user.username, merged_notes, payload.note_type)
        normalized_cats = _write_user_categories_unlocked(current_user.username, my_cats, payload.note_type)

    return {
        "message": "Success",
        "copied_count": len(copied_notes),
        "target_category": dest_cat,
        "notes": copied_notes,
        "categories": normalized_cats,
    }


# --- Personal Learning Websites & Sharing ---
from urllib.parse import urlparse

SiteType = Literal["learning", "cycling"]

class LearningWebsiteModel(BaseModel):
    name: str
    url: str
    category: str = "其它"

class WebsiteReorderRequest(BaseModel):
    website_ids: list[str]

class WebsiteShareCreateModel(BaseModel):
    target_user: str
    scope: Literal["category", "website"]
    site_type: SiteType = "learning"
    category: str | None = None
    website_id: str | None = None
    permission: Literal["read", "edit"] = "read"

class SharedWebsiteUpdateModel(BaseModel):
    name: str
    url: str

class CopySharedWebsitesRequest(BaseModel):
    owner: str
    site_type: SiteType = "learning"
    scope: Literal["category", "website"]
    category: Optional[str] = None
    website_id: Optional[str] = None
    target_category: Optional[str] = None

_WEBSITE_SHARES_FILE = Path("../backend/static/assets/website_shares.json")
_WEBSITES_LOCK = threading.Lock()
_WEBSITE_SHARES_LOCK = threading.Lock()

def _get_website_paths(username: str, site_type: SiteType = "learning") -> tuple[Path, Path]:
    base = Path(f"../backend/static/assets/users/{username}")
    if site_type == "cycling":
        return base / "cycling_websites.json", base / "cycling_website_categories.json"
    return base / "learning_websites.json", base / "learning_website_categories.json"

def _default_website_categories(site_type: SiteType = "learning") -> list[str]:
    if site_type == "cycling":
        return ["自行車網站", "自行車 YouTube 頻道", "其它"]
    return ["技術文件", "線上課程", "其它"]

def _extract_domain(url_str: str) -> str:
    try:
        parsed = urlparse(url_str)
        return parsed.netloc or url_str
    except Exception:
        return url_str

def _maybe_migrate_global_cycling_websites_unlocked(username: str) -> None:
    if not LEGACY_MIGRATION_USER or username.upper() != LEGACY_MIGRATION_USER.upper():
        return
    sites_file, cat_file = _get_website_paths(username, "cycling")
    if sites_file.exists() or cat_file.exists():
        return
    global_dir = Path("../backend/static/assets/cycling")
    global_sites = global_dir / "websites.json"
    global_cats = global_dir / "website_categories.json"
    if not global_sites.exists() and not global_cats.exists():
        return

    sites_file.parent.mkdir(parents=True, exist_ok=True)
    now_iso = datetime.now().isoformat()
    if global_cats.exists():
        try:
            with open(global_cats, "r", encoding="utf-8") as f:
                cats = _normalize_categories(json.load(f))
            with open(cat_file, "w", encoding="utf-8") as f:
                json.dump(cats, f, ensure_ascii=False)
        except Exception:
            pass
    if global_sites.exists():
        try:
            with open(global_sites, "r", encoding="utf-8") as f:
                raw_sites = json.load(f)
            migrated = []
            for w in (raw_sites if isinstance(raw_sites, list) else []):
                if not isinstance(w, dict):
                    continue
                url = (w.get("url") or "").strip()
                migrated.append({
                    "id": w.get("id") or str(uuid.uuid4()),
                    "name": (w.get("name") or "").strip(),
                    "url": url,
                    "domain": w.get("domain") or _extract_domain(url),
                    "category": (w.get("category") or "自行車網站").strip() or "其它",
                    "created_at": w.get("created_at") or now_iso,
                    "updated_at": w.get("updated_at") or now_iso,
                })
            with open(sites_file, "w", encoding="utf-8") as f:
                json.dump(migrated, f, ensure_ascii=False)
        except Exception:
            pass

def _read_user_websites_unlocked(username: str, site_type: SiteType = "learning") -> list[dict]:
    if site_type == "cycling":
        _maybe_migrate_global_cycling_websites_unlocked(username)
    sites_file, _ = _get_website_paths(username, site_type)
    if not sites_file.exists():
        return []
    try:
        with open(sites_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []

def _write_user_websites_unlocked(username: str, websites: list[dict], site_type: SiteType = "learning") -> None:
    sites_file, _ = _get_website_paths(username, site_type)
    sites_file.parent.mkdir(parents=True, exist_ok=True)
    with open(sites_file, "w", encoding="utf-8") as f:
        json.dump(websites, f, ensure_ascii=False)

def _read_user_website_categories_unlocked(username: str, site_type: SiteType = "learning") -> list[str]:
    if site_type == "cycling":
        _maybe_migrate_global_cycling_websites_unlocked(username)
    _, cat_file = _get_website_paths(username, site_type)
    if not cat_file.exists():
        return _default_website_categories(site_type)
    try:
        with open(cat_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            return _normalize_categories(data if isinstance(data, list) else [])
    except Exception:
        return _default_website_categories(site_type)

def _write_user_website_categories_unlocked(username: str, categories: list[str], site_type: SiteType = "learning") -> list[str]:
    normalized = _normalize_categories(categories)
    _, cat_file = _get_website_paths(username, site_type)
    cat_file.parent.mkdir(parents=True, exist_ok=True)
    with open(cat_file, "w", encoding="utf-8") as f:
        json.dump(normalized, f, ensure_ascii=False)
    return normalized

def _read_website_shares_unlocked() -> list[dict]:
    if not _WEBSITE_SHARES_FILE.exists():
        return []
    try:
        with open(_WEBSITE_SHARES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []

def _write_website_shares_unlocked(shares: list[dict]) -> None:
    _WEBSITE_SHARES_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(_WEBSITE_SHARES_FILE, "w", encoding="utf-8") as f:
        json.dump(shares, f, ensure_ascii=False)


@router.get("/users/me/learning_website_categories")
async def get_learning_website_categories(
    site_type: SiteType = "learning",
    current_user: User = Depends(get_current_user),
):
    with _WEBSITES_LOCK:
        return _read_user_website_categories_unlocked(current_user.username, site_type)


@router.post("/users/me/learning_website_categories")
async def update_learning_website_categories(
    categories: list[str],
    site_type: SiteType = "learning",
    current_user: User = Depends(get_current_user),
):
    with _WEBSITES_LOCK:
        normalized = _write_user_website_categories_unlocked(current_user.username, categories, site_type)
    return {"message": "Success", "categories": normalized}


@router.put("/users/me/learning_website_categories/rename")
async def rename_learning_website_category(
    data: RenameCategoryModel,
    site_type: SiteType = "learning",
    current_user: User = Depends(get_current_user),
):
    old_name = data.old_name.strip()
    new_name = data.new_name.strip()
    if not old_name or not new_name:
        raise HTTPException(status_code=400, detail="Category name cannot be empty")
    if old_name == "其它":
        raise HTTPException(status_code=400, detail="Default category '其它' cannot be renamed")
    if old_name == new_name:
        return {"message": "No change", "old_name": old_name, "new_name": new_name}

    with _WEBSITES_LOCK:
        categories = _read_user_website_categories_unlocked(current_user.username, site_type)
        if new_name in categories:
            raise HTTPException(status_code=400, detail=f"Category '{new_name}' already exists")
        if old_name not in categories:
            raise HTTPException(status_code=404, detail=f"Category '{old_name}' not found")

        categories = _write_user_website_categories_unlocked(
            current_user.username,
            [new_name if c == old_name else c for c in categories],
            site_type,
        )

        websites = _read_user_websites_unlocked(current_user.username, site_type)
        now_iso = datetime.now().isoformat()
        updated = False
        for w in websites:
            if (w.get("category") or "其它") == old_name:
                w["category"] = new_name
                w["updated_at"] = now_iso
                updated = True
        if updated:
            _write_user_websites_unlocked(current_user.username, websites, site_type)

    with _WEBSITE_SHARES_LOCK:
        shares = _read_website_shares_unlocked()
        shares_updated = False
        for s in shares:
            if (
                s.get("owner") == current_user.username
                and s.get("site_type", "learning") == site_type
                and s.get("scope") == "category"
                and s.get("category") == old_name
            ):
                s["category"] = new_name
                shares_updated = True
        if shares_updated:
            _write_website_shares_unlocked(shares)

    return {"message": "Success", "old_name": old_name, "new_name": new_name, "categories": categories}


@router.delete("/users/me/learning_website_categories")
async def delete_learning_website_category(
    category: str,
    site_type: SiteType = "learning",
    mode: Literal["move_to_other", "delete_websites"] = "move_to_other",
    current_user: User = Depends(get_current_user),
):
    cat_name = category.strip()
    if not cat_name:
        raise HTTPException(status_code=400, detail="Category name cannot be empty")
    if cat_name == "其它":
        raise HTTPException(status_code=400, detail="Default category '其它' cannot be deleted")

    username = current_user.username
    now_iso = datetime.now().isoformat()
    deleted_ids: set[str] = set()
    affected = 0

    with _WEBSITES_LOCK:
        categories = _read_user_website_categories_unlocked(username, site_type)
        websites = _read_user_websites_unlocked(username, site_type)
        has_sites = any((w.get("category") or "其它") == cat_name for w in websites)
        if cat_name not in categories and not has_sites:
            raise HTTPException(status_code=404, detail=f"Category '{cat_name}' not found")

        normalized_cats = _write_user_website_categories_unlocked(
            username, [c for c in categories if c != cat_name], site_type
        )

        if mode == "delete_websites":
            remaining: list[dict] = []
            for w in websites:
                if (w.get("category") or "其它") == cat_name:
                    affected += 1
                    if w.get("id"):
                        deleted_ids.add(w["id"])
                else:
                    remaining.append(w)
            _write_user_websites_unlocked(username, remaining, site_type)
        else:
            for w in websites:
                if (w.get("category") or "其它") == cat_name:
                    w["category"] = "其它"
                    w["updated_at"] = now_iso
                    affected += 1
            if affected > 0:
                _write_user_websites_unlocked(username, websites, site_type)

    with _WEBSITE_SHARES_LOCK:
        shares = _read_website_shares_unlocked()
        remaining_shares = []
        for s in shares:
            if s.get("owner") == username and s.get("site_type", "learning") == site_type:
                if s.get("scope") == "category" and s.get("category") == cat_name:
                    continue
                if mode == "delete_websites" and s.get("scope") == "website" and s.get("website_id") in deleted_ids:
                    continue
            remaining_shares.append(s)
        if len(remaining_shares) != len(shares):
            _write_website_shares_unlocked(remaining_shares)

    return {
        "message": "Success",
        "deleted_category": cat_name,
        "mode": mode,
        "affected_websites": affected,
        "categories": normalized_cats,
    }


@router.get("/users/me/learning_websites")
async def get_learning_websites(
    site_type: SiteType = "learning",
    current_user: User = Depends(get_current_user),
):
    with _WEBSITES_LOCK:
        return _read_user_websites_unlocked(current_user.username, site_type)


@router.post("/users/me/learning_websites")
async def create_learning_website(
    site: LearningWebsiteModel,
    site_type: SiteType = "learning",
    current_user: User = Depends(get_current_user),
):
    name = site.name.strip()
    url = site.url.strip()
    cat = (site.category or "其它").strip() or "其它"
    if not name or not url:
        raise HTTPException(status_code=400, detail="Name and URL are required")

    now_iso = datetime.now().isoformat()
    new_site = {
        "id": str(uuid.uuid4()),
        "name": name,
        "url": url,
        "domain": _extract_domain(url),
        "category": cat,
        "created_at": now_iso,
        "updated_at": now_iso,
    }
    with _WEBSITES_LOCK:
        websites = _read_user_websites_unlocked(current_user.username, site_type)
        websites.insert(0, new_site)
        _write_user_websites_unlocked(current_user.username, websites, site_type)
    return new_site


@router.post("/users/me/learning_websites/reorder")
async def reorder_learning_websites(
    payload: WebsiteReorderRequest,
    site_type: SiteType = "learning",
    current_user: User = Depends(get_current_user),
):
    with _WEBSITES_LOCK:
        websites = _read_user_websites_unlocked(current_user.username, site_type)
        if not websites:
            return {"message": "Success"}
        id_to_site = {w["id"]: w for w in websites if "id" in w}
        seen_ids: set[str] = set()
        reordered: list[dict] = []
        for sid in payload.website_ids:
            if sid in id_to_site and sid not in seen_ids:
                reordered.append(id_to_site[sid])
                seen_ids.add(sid)
        for w in websites:
            sid = w.get("id")
            if sid not in seen_ids:
                reordered.append(w)
                if sid:
                    seen_ids.add(sid)
        _write_user_websites_unlocked(current_user.username, reordered, site_type)
    return {"message": "Success"}


@router.put("/users/me/learning_websites/{site_id}")
async def update_learning_website(
    site_id: str,
    site: LearningWebsiteModel,
    site_type: SiteType = "learning",
    current_user: User = Depends(get_current_user),
):
    name = site.name.strip()
    url = site.url.strip()
    cat = (site.category or "其它").strip() or "其它"
    if not name or not url:
        raise HTTPException(status_code=400, detail="Name and URL are required")

    with _WEBSITES_LOCK:
        websites = _read_user_websites_unlocked(current_user.username, site_type)
        for w in websites:
            if w.get("id") == site_id:
                w["name"] = name
                w["url"] = url
                w["domain"] = _extract_domain(url)
                w["category"] = cat
                w["updated_at"] = datetime.now().isoformat()
                _write_user_websites_unlocked(current_user.username, websites, site_type)
                return w
    raise HTTPException(status_code=404, detail="Website not found")


@router.delete("/users/me/learning_websites/{site_id}")
async def delete_learning_website(
    site_id: str,
    site_type: SiteType = "learning",
    current_user: User = Depends(get_current_user),
):
    with _WEBSITES_LOCK:
        websites = _read_user_websites_unlocked(current_user.username, site_type)
        remaining = [w for w in websites if w.get("id") != site_id]
        if len(remaining) == len(websites):
            raise HTTPException(status_code=404, detail="Website not found")
        _write_user_websites_unlocked(current_user.username, remaining, site_type)

    with _WEBSITE_SHARES_LOCK:
        shares = _read_website_shares_unlocked()
        new_shares = [
            s for s in shares
            if not (
                s.get("owner") == current_user.username
                and s.get("site_type", "learning") == site_type
                and s.get("scope") == "website"
                and s.get("website_id") == site_id
            )
        ]
        if len(new_shares) != len(shares):
            _write_website_shares_unlocked(new_shares)

    return {"message": "Success"}


@router.get("/users/me/website_shares")
async def get_my_website_shares(
    site_type: Optional[SiteType] = None,
    current_user: User = Depends(get_current_user),
):
    with _WEBSITE_SHARES_LOCK:
        shares = _read_website_shares_unlocked()
    return {
        "shared_by_me": [
            s for s in shares
            if s.get("owner") == current_user.username
            and (site_type is None or s.get("site_type", "learning") == site_type)
        ],
        "shared_with_me": [
            s for s in shares
            if s.get("target_user") == current_user.username
            and (site_type is None or s.get("site_type", "learning") == site_type)
        ],
    }


@router.post("/users/me/website_shares")
async def upsert_website_share(
    data: WebsiteShareCreateModel,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    target_user = data.target_user.strip()
    if not target_user or target_user == current_user.username:
        raise HTTPException(status_code=400, detail="Invalid target user")

    exists = db.query(User.id).filter(User.username == target_user).first()
    if not exists:
        raise HTTPException(status_code=404, detail=f"User '{target_user}' not found")

    if data.scope == "category":
        if not data.category or not data.category.strip():
            raise HTTPException(status_code=400, detail="Category is required")
        cat_name = data.category.strip()
        website_id = None
    else:
        if not data.website_id or not data.website_id.strip():
            raise HTTPException(status_code=400, detail="website_id is required")
        cat_name = None
        website_id = data.website_id.strip()

    with _WEBSITE_SHARES_LOCK:
        shares = _read_website_shares_unlocked()
        for s in shares:
            if (
                s.get("owner") == current_user.username
                and s.get("target_user") == target_user
                and s.get("site_type", "learning") == data.site_type
                and s.get("scope") == data.scope
                and s.get("category") == cat_name
                and s.get("website_id") == website_id
            ):
                s["permission"] = data.permission
                _write_website_shares_unlocked(shares)
                return s

        new_share = {
            "id": str(uuid.uuid4()),
            "owner": current_user.username,
            "target_user": target_user,
            "site_type": data.site_type,
            "scope": data.scope,
            "category": cat_name,
            "website_id": website_id,
            "permission": data.permission,
            "created_at": datetime.now().isoformat(),
        }
        shares.append(new_share)
        _write_website_shares_unlocked(shares)
        return new_share


@router.delete("/users/me/website_shares/{share_id}")
async def delete_website_share(share_id: str, current_user: User = Depends(get_current_user)):
    with _WEBSITE_SHARES_LOCK:
        shares = _read_website_shares_unlocked()
        remaining = [
            s for s in shares
            if not (s.get("id") == share_id and s.get("owner") == current_user.username)
        ]
        if len(remaining) == len(shares):
            raise HTTPException(status_code=404, detail="Share record not found")
        _write_website_shares_unlocked(remaining)
    return {"message": "Success"}


@router.get("/users/me/shared_websites")
async def get_shared_websites(
    site_type: Optional[SiteType] = None,
    current_user: User = Depends(get_current_user),
):
    with _WEBSITE_SHARES_LOCK:
        shares = _read_website_shares_unlocked()
    my_shares = [
        s for s in shares
        if s.get("target_user") == current_user.username
        and (site_type is None or s.get("site_type", "learning") == site_type)
    ]
    if not my_shares:
        return []

    owner_sites_cache: dict[tuple[str, str], list[dict]] = {}
    groups: list[dict] = []
    single_groups: dict[tuple[str, str], dict] = {}

    for s in my_shares:
        owner = s.get("owner")
        if not owner:
            continue
        stype: SiteType = s.get("site_type", "learning")
        cache_key = (owner, stype)
        if cache_key not in owner_sites_cache:
            owner_sites_cache[cache_key] = _read_user_websites_unlocked(owner, stype)
        owner_sites = owner_sites_cache[cache_key]
        perm = s.get("permission", "read")

        if s.get("scope") == "category":
            cat = s.get("category")
            cat_sites = [
                {**w, "owner": owner, "site_type": stype, "permission": perm}
                for w in owner_sites
                if (w.get("category") or "其它") == cat
            ]
            groups.append({
                "group_key": f"{owner}:{stype}:cat:{cat}",
                "owner": owner,
                "site_type": stype,
                "scope": "category",
                "title": cat,
                "category": cat,
                "permission": perm,
                "websites": cat_sites,
            })
        elif s.get("scope") == "website":
            wid = s.get("website_id")
            matched = next((w for w in owner_sites if w.get("id") == wid), None)
            if matched:
                if cache_key not in single_groups:
                    single_groups[cache_key] = {
                        "group_key": f"{owner}:{stype}:websites",
                        "owner": owner,
                        "site_type": stype,
                        "scope": "website",
                        "title": "單筆分享",
                        "category": None,
                        "permission": None,
                        "websites": [],
                    }
                single_groups[cache_key]["websites"].append({**matched, "owner": owner, "site_type": stype, "permission": perm})

    groups.extend(single_groups.values())
    return groups


def _check_shared_website_read_access(viewer: str, owner: str, site_type: SiteType, website_id: str | None, category: str | None) -> bool:
    with _WEBSITE_SHARES_LOCK:
        shares = _read_website_shares_unlocked()
    for s in shares:
        if (
            s.get("owner") != owner
            or s.get("target_user") != viewer
            or s.get("site_type", "learning") != site_type
        ):
            continue
        if s.get("scope") == "category" and category and s.get("category") == category:
            return True
        if s.get("scope") == "website" and website_id and s.get("website_id") == website_id:
            return True
    return False


def _check_shared_website_edit_access(viewer: str, owner: str, site_type: SiteType, website_id: str | None, category: str | None) -> bool:
    with _WEBSITE_SHARES_LOCK:
        shares = _read_website_shares_unlocked()
    for s in shares:
        if (
            s.get("owner") != owner
            or s.get("target_user") != viewer
            or s.get("site_type", "learning") != site_type
            or s.get("permission") != "edit"
        ):
            continue
        if s.get("scope") == "category" and category and s.get("category") == category:
            return True
        if s.get("scope") == "website" and website_id and s.get("website_id") == website_id:
            return True
    return False


@router.put("/users/shared_websites/{owner}/{site_id}")
async def update_shared_website(
    owner: str,
    site_id: str,
    site: SharedWebsiteUpdateModel,
    site_type: SiteType = "learning",
    current_user: User = Depends(get_current_user),
):
    name = site.name.strip()
    url = site.url.strip()
    if not name or not url:
        raise HTTPException(status_code=400, detail="Name and URL are required")

    with _WEBSITES_LOCK:
        websites = _read_user_websites_unlocked(owner, site_type)
        target = next((w for w in websites if w.get("id") == site_id), None)
        if not target:
            raise HTTPException(status_code=404, detail="Website not found")

        site_cat = target.get("category") or "其它"
        if not _check_shared_website_edit_access(current_user.username, owner, site_type, site_id, site_cat):
            raise HTTPException(status_code=403, detail="No edit permission for this website")

        target["name"] = name
        target["url"] = url
        target["domain"] = _extract_domain(url)
        target["updated_at"] = datetime.now().isoformat()
        target["last_edited_by"] = current_user.username
        _write_user_websites_unlocked(owner, websites, site_type)
        return {**target, "owner": owner, "site_type": site_type, "permission": "edit"}


@router.post("/users/shared_websites/{owner}/websites")
async def create_shared_website(
    owner: str,
    site: LearningWebsiteModel,
    site_type: SiteType = "learning",
    current_user: User = Depends(get_current_user),
):
    name = site.name.strip()
    url = site.url.strip()
    cat = (site.category or "其它").strip() or "其它"
    if not name or not url:
        raise HTTPException(status_code=400, detail="Name and URL are required")

    if not _check_shared_website_edit_access(current_user.username, owner, site_type, None, cat):
        raise HTTPException(status_code=403, detail="No edit permission for this shared category")

    with _WEBSITES_LOCK:
        websites = _read_user_websites_unlocked(owner, site_type)
        now_iso = datetime.now().isoformat()
        new_site = {
            "id": str(uuid.uuid4()),
            "name": name,
            "url": url,
            "domain": _extract_domain(url),
            "category": cat,
            "created_at": now_iso,
            "updated_at": now_iso,
            "last_edited_by": current_user.username,
        }
        websites.insert(0, new_site)
        _write_user_websites_unlocked(owner, websites, site_type)
        return {**new_site, "owner": owner, "site_type": site_type, "permission": "edit"}


@router.post("/users/me/shared_websites/copy")
async def copy_shared_websites_to_mine(
    payload: CopySharedWebsitesRequest,
    current_user: User = Depends(get_current_user),
):
    owner = payload.owner.strip()
    if not owner:
        raise HTTPException(status_code=400, detail="Owner is required")

    with _WEBSITES_LOCK:
        owner_sites = _read_user_websites_unlocked(owner, payload.site_type)
        if payload.scope == "category":
            src_cat = (payload.category or "").strip()
            if not src_cat:
                raise HTTPException(status_code=400, detail="Category is required")
            if not _check_shared_website_read_access(current_user.username, owner, payload.site_type, None, src_cat):
                raise HTTPException(status_code=403, detail="No access to this shared category")
            source_sites = [w for w in owner_sites if (w.get("category") or "其它") == src_cat]
            if not source_sites:
                raise HTTPException(status_code=404, detail="No websites found in this shared category")
            dest_cat = (payload.target_category or src_cat).strip() or src_cat
        else:
            wid = (payload.website_id or "").strip()
            if not wid:
                raise HTTPException(status_code=400, detail="website_id is required")
            target = next((w for w in owner_sites if w.get("id") == wid), None)
            if not target:
                raise HTTPException(status_code=404, detail="Shared website not found")
            src_cat = target.get("category") or "其它"
            if not _check_shared_website_read_access(current_user.username, owner, payload.site_type, wid, src_cat):
                raise HTTPException(status_code=403, detail="No access to this shared website")
            source_sites = [target]
            dest_cat = (payload.target_category or "其它").strip() or "其它"

        now_iso = datetime.now().isoformat()
        my_sites = _read_user_websites_unlocked(current_user.username, payload.site_type)
        my_cats = _read_user_website_categories_unlocked(current_user.username, payload.site_type)
        if dest_cat not in my_cats:
            my_cats.append(dest_cat)

        copied_sites: list[dict] = []
        for w in source_sites:
            url = w.get("url", "")
            copied_sites.append({
                "id": str(uuid.uuid4()),
                "name": w.get("name", ""),
                "url": url,
                "domain": w.get("domain") or _extract_domain(url),
                "category": dest_cat,
                "created_at": now_iso,
                "updated_at": now_iso,
            })

        _write_user_websites_unlocked(current_user.username, copied_sites + my_sites, payload.site_type)
        normalized_cats = _write_user_website_categories_unlocked(current_user.username, my_cats, payload.site_type)

    return {
        "message": "Success",
        "copied_count": len(copied_sites),
        "target_category": dest_cat,
        "websites": copied_sites,
        "categories": normalized_cats,
    }


# --- Personal Cycling Routes & Sharing ---
import shutil
import re
from fastapi import Form
from fastapi.responses import FileResponse

_ROUTE_SHARES_FILE = Path("../backend/static/assets/route_shares.json")
_ROUTES_LOCK = threading.Lock()
_ROUTE_SHARES_LOCK = threading.Lock()
_DEFAULT_ROUTE_CATEGORIES = ["台灣", "日本", "韓國", "英國", "法國", "歐洲", "其它"]

class RouteCategoriesUpdateModel(BaseModel):
    categories: list[str]
    mapping: dict[str, str]

class RouteTitleUpdateModel(BaseModel):
    title: str

class RouteReorderModel(BaseModel):
    order: list[str]

class RouteShareCreateModel(BaseModel):
    target_user: str
    scope: Literal["category", "route"]
    category: str | None = None
    route_name: str | None = None
    permission: Literal["read", "edit"] = "read"

class CopySharedRoutesRequest(BaseModel):
    owner: str
    scope: Literal["category", "route"]
    category: Optional[str] = None
    route_name: Optional[str] = None
    target_category: Optional[str] = None

def _get_user_gpx_dir(username: str) -> Path:
    return Path(f"../backend/static/assets/users/{username}/cyclegps")

def _maybe_migrate_global_cycling_routes_unlocked(username: str) -> None:
    if not LEGACY_MIGRATION_USER or username.upper() != LEGACY_MIGRATION_USER.upper():
        return
    user_gpx_dir = _get_user_gpx_dir(username)
    if user_gpx_dir.exists():
        return
    global_gpx_dir = Path("../backend/static/assets/cycling/cyclegps")
    if not global_gpx_dir.is_dir():
        return
    user_gpx_dir.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(global_gpx_dir, user_gpx_dir)

def _read_user_route_state_unlocked(username: str) -> tuple[list[dict], list[str], dict[str, str]]:
    _maybe_migrate_global_cycling_routes_unlocked(username)
    gpx_dir = _get_user_gpx_dir(username)
    if not gpx_dir.is_dir():
        return [], list(_DEFAULT_ROUTE_CATEGORIES), {}

    meta_path = gpx_dir / "gpx_meta.json"
    meta: dict[str, str] = {}
    if meta_path.exists():
        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
        except Exception:
            meta = {}

    routes: list[dict] = []
    for gpx in gpx_dir.glob("cyclegps[0-9][0-9][0-9].gpx"):
        stem = gpx.stem
        title = meta.get(gpx.name)
        if not title:
            try:
                with open(gpx, "r", encoding="utf-8") as f:
                    content = f.read(2048)
                    m = re.search(r"<name>([^<]+)</name>", content)
                    if m:
                        title = m.group(1)
            except Exception:
                pass
        routes.append({"name": stem, "title": title or stem})

    routes.sort(key=lambda x: x["name"])
    order_path = gpx_dir / "gpx_order.json"
    if order_path.exists():
        try:
            with open(order_path, "r", encoding="utf-8") as f:
                saved_order = json.load(f)
            routes.sort(key=lambda x: saved_order.index(x["name"]) if x["name"] in saved_order else 999999)
        except Exception:
            pass

    cat_path = gpx_dir / "gpx_categories.json"
    categories = list(_DEFAULT_ROUTE_CATEGORIES)
    mapping: dict[str, str] = {}
    if cat_path.exists():
        try:
            with open(cat_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                categories = _normalize_categories(data.get("categories", []))
                mapping = data.get("mapping", {}) or {}
        except Exception:
            pass

    return routes, categories, mapping

def _write_user_route_categories_unlocked(username: str, categories: list[str], mapping: dict[str, str]) -> list[str]:
    gpx_dir = _get_user_gpx_dir(username)
    gpx_dir.mkdir(parents=True, exist_ok=True)
    normalized = _normalize_categories(categories)
    with open(gpx_dir / "gpx_categories.json", "w", encoding="utf-8") as f:
        json.dump({"categories": normalized, "mapping": mapping}, f, ensure_ascii=False)
    return normalized

def _next_gpx_filename(gpx_dir: Path) -> str:
    existing = list(gpx_dir.glob("cyclegps[0-9][0-9][0-9].gpx"))
    nums = [
        int(p.stem.replace("cyclegps", ""))
        for p in existing
        if p.stem.replace("cyclegps", "").isdigit()
    ]
    next_num = max(nums) + 1 if nums else 1
    return f"cyclegps{next_num:03d}.gpx"

def _read_route_shares_unlocked() -> list[dict]:
    if not _ROUTE_SHARES_FILE.exists():
        return []
    try:
        with open(_ROUTE_SHARES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []

def _write_route_shares_unlocked(shares: list[dict]) -> None:
    _ROUTE_SHARES_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(_ROUTE_SHARES_FILE, "w", encoding="utf-8") as f:
        json.dump(shares, f, ensure_ascii=False)


@router.get("/users/me/cycling_routes")
async def get_my_cycling_routes(current_user: User = Depends(get_current_user)):
    with _ROUTES_LOCK:
        routes, categories, mapping = _read_user_route_state_unlocked(current_user.username)
    return {"routes": routes, "categories": categories, "mapping": mapping}


@router.post("/users/me/cycling_routes/upload")
async def upload_my_cycling_route(
    title: str = Form(...),
    category: str = Form("其它"),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    clean_title = title.strip()
    clean_cat = (category or "其它").strip() or "其它"
    if not clean_title:
        raise HTTPException(status_code=400, detail="Route title is required")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="GPX file is empty")

    with _ROUTES_LOCK:
        _maybe_migrate_global_cycling_routes_unlocked(current_user.username)
        gpx_dir = _get_user_gpx_dir(current_user.username)
        gpx_dir.mkdir(parents=True, exist_ok=True)
        gpx_filename = _next_gpx_filename(gpx_dir)
        with open(gpx_dir / gpx_filename, "wb") as f:
            f.write(content)

        meta_path = gpx_dir / "gpx_meta.json"
        meta: dict[str, str] = {}
        if meta_path.exists():
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
            except Exception:
                meta = {}
        meta[gpx_filename] = clean_title
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False)

        _, categories, mapping = _read_user_route_state_unlocked(current_user.username)
        stem = gpx_filename[:-4]
        mapping[stem] = clean_cat
        if clean_cat not in categories:
            categories.append(clean_cat)
        _write_user_route_categories_unlocked(current_user.username, categories, mapping)

        order_path = gpx_dir / "gpx_order.json"
        order: list[str] = []
        if order_path.exists():
            try:
                with open(order_path, "r", encoding="utf-8") as f:
                    order = json.load(f)
            except Exception:
                order = []
        if stem not in order:
            order.insert(0, stem)
            with open(order_path, "w", encoding="utf-8") as f:
                json.dump(order, f, ensure_ascii=False)

    return {"message": "Success", "name": stem, "title": clean_title, "category": clean_cat}


@router.post("/users/me/cycling_routes/reorder")
async def reorder_my_cycling_routes(
    payload: RouteReorderModel,
    current_user: User = Depends(get_current_user),
):
    with _ROUTES_LOCK:
        gpx_dir = _get_user_gpx_dir(current_user.username)
        gpx_dir.mkdir(parents=True, exist_ok=True)
        with open(gpx_dir / "gpx_order.json", "w", encoding="utf-8") as f:
            json.dump(payload.order, f, ensure_ascii=False)
    return {"message": "Success"}


@router.put("/users/me/cycling_routes/{route_name}")
async def update_my_cycling_route_title(
    route_name: str,
    payload: RouteTitleUpdateModel,
    current_user: User = Depends(get_current_user),
):
    clean_title = payload.title.strip()
    if not clean_title:
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    safe_name = Path(route_name).name

    with _ROUTES_LOCK:
        _maybe_migrate_global_cycling_routes_unlocked(current_user.username)
        gpx_dir = _get_user_gpx_dir(current_user.username)
        if not (gpx_dir / f"{safe_name}.gpx").is_file():
            raise HTTPException(status_code=404, detail="Route not found")
        meta_path = gpx_dir / "gpx_meta.json"
        meta: dict[str, str] = {}
        if meta_path.exists():
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
            except Exception:
                meta = {}
        meta[f"{safe_name}.gpx"] = clean_title
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False)
    return {"message": "Success", "name": safe_name, "title": clean_title}


@router.delete("/users/me/cycling_routes/{route_name}")
async def delete_my_cycling_route(
    route_name: str,
    current_user: User = Depends(get_current_user),
):
    safe_name = Path(route_name).name
    with _ROUTES_LOCK:
        gpx_dir = _get_user_gpx_dir(current_user.username)
        gpx_path = gpx_dir / f"{safe_name}.gpx"
        if not gpx_path.is_file():
            raise HTTPException(status_code=404, detail="Route not found")
        gpx_path.unlink()

        meta_path = gpx_dir / "gpx_meta.json"
        if meta_path.exists():
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                if f"{safe_name}.gpx" in meta:
                    del meta[f"{safe_name}.gpx"]
                    with open(meta_path, "w", encoding="utf-8") as f:
                        json.dump(meta, f, ensure_ascii=False)
            except Exception:
                pass

        order_path = gpx_dir / "gpx_order.json"
        if order_path.exists():
            try:
                with open(order_path, "r", encoding="utf-8") as f:
                    order = json.load(f)
                if safe_name in order:
                    order.remove(safe_name)
                    with open(order_path, "w", encoding="utf-8") as f:
                        json.dump(order, f, ensure_ascii=False)
            except Exception:
                pass

        cat_path = gpx_dir / "gpx_categories.json"
        if cat_path.exists():
            try:
                with open(cat_path, "r", encoding="utf-8") as f:
                    cdata = json.load(f)
                mapping = cdata.get("mapping", {}) or {}
                if safe_name in mapping:
                    del mapping[safe_name]
                    _write_user_route_categories_unlocked(current_user.username, cdata.get("categories", []), mapping)
            except Exception:
                pass

    with _ROUTE_SHARES_LOCK:
        shares = _read_route_shares_unlocked()
        new_shares = [
            s for s in shares
            if not (
                s.get("owner") == current_user.username
                and s.get("scope") == "route"
                and s.get("route_name") == safe_name
            )
        ]
        if len(new_shares) != len(shares):
            _write_route_shares_unlocked(new_shares)

    return {"message": "Success"}


@router.post("/users/me/cycling_routes/categories")
async def update_my_cycling_route_categories(
    req: RouteCategoriesUpdateModel,
    current_user: User = Depends(get_current_user),
):
    with _ROUTES_LOCK:
        normalized = _write_user_route_categories_unlocked(current_user.username, req.categories, req.mapping)
    return {"message": "Success", "categories": normalized}


@router.put("/users/me/cycling_routes/categories/rename")
async def rename_my_cycling_route_category(
    data: RenameCategoryModel,
    current_user: User = Depends(get_current_user),
):
    old_name = data.old_name.strip()
    new_name = data.new_name.strip()
    if not old_name or not new_name:
        raise HTTPException(status_code=400, detail="Category name cannot be empty")
    if old_name == "其它":
        raise HTTPException(status_code=400, detail="Default category '其它' cannot be renamed")
    if old_name == new_name:
        return {"message": "No change", "old_name": old_name, "new_name": new_name}

    with _ROUTES_LOCK:
        _, categories, mapping = _read_user_route_state_unlocked(current_user.username)
        if new_name in categories:
            raise HTTPException(status_code=400, detail=f"Category '{new_name}' already exists")
        if old_name not in categories:
            raise HTTPException(status_code=404, detail=f"Category '{old_name}' not found")
        new_cats = [new_name if c == old_name else c for c in categories]
        new_mapping = {k: (new_name if v == old_name else v) for k, v in mapping.items()}
        normalized = _write_user_route_categories_unlocked(current_user.username, new_cats, new_mapping)

    with _ROUTE_SHARES_LOCK:
        shares = _read_route_shares_unlocked()
        updated = False
        for s in shares:
            if s.get("owner") == current_user.username and s.get("scope") == "category" and s.get("category") == old_name:
                s["category"] = new_name
                updated = True
        if updated:
            _write_route_shares_unlocked(shares)

    return {"message": "Success", "categories": normalized, "mapping": new_mapping}


@router.delete("/users/me/cycling_routes/categories")
async def delete_my_cycling_route_category(
    category: str,
    mode: Literal["move_to_other", "delete_routes"] = "move_to_other",
    current_user: User = Depends(get_current_user),
):
    cat_name = category.strip()
    if not cat_name:
        raise HTTPException(status_code=400, detail="Category name cannot be empty")
    if cat_name == "其它":
        raise HTTPException(status_code=400, detail="Default category '其它' cannot be deleted")

    username = current_user.username
    deleted_route_names: set[str] = set()
    affected = 0

    with _ROUTES_LOCK:
        routes, categories, mapping = _read_user_route_state_unlocked(username)
        route_names_in_cat = [r["name"] for r in routes if (mapping.get(r["name"]) or "其它") == cat_name]
        if cat_name not in categories and not route_names_in_cat:
            raise HTTPException(status_code=404, detail=f"Category '{cat_name}' not found")

        remaining_cats = [c for c in categories if c != cat_name]
        gpx_dir = _get_user_gpx_dir(username)

        if mode == "delete_routes":
            for rname in route_names_in_cat:
                gpx_file = gpx_dir / f"{rname}.gpx"
                if gpx_file.is_file():
                    gpx_file.unlink()
                mapping.pop(rname, None)
                deleted_route_names.add(rname)
                affected += 1
        else:
            for rname in route_names_in_cat:
                mapping[rname] = "其它"
                affected += 1

        normalized = _write_user_route_categories_unlocked(username, remaining_cats, mapping)

    with _ROUTE_SHARES_LOCK:
        shares = _read_route_shares_unlocked()
        remaining_shares = []
        for s in shares:
            if s.get("owner") == username:
                if s.get("scope") == "category" and s.get("category") == cat_name:
                    continue
                if mode == "delete_routes" and s.get("scope") == "route" and s.get("route_name") in deleted_route_names:
                    continue
            remaining_shares.append(s)
        if len(remaining_shares) != len(shares):
            _write_route_shares_unlocked(remaining_shares)

    return {
        "message": "Success",
        "deleted_category": cat_name,
        "mode": mode,
        "affected_routes": affected,
        "categories": normalized,
        "mapping": mapping,
    }


@router.get("/users/me/route_shares")
async def get_my_route_shares(current_user: User = Depends(get_current_user)):
    with _ROUTE_SHARES_LOCK:
        shares = _read_route_shares_unlocked()
    return {
        "shared_by_me": [s for s in shares if s.get("owner") == current_user.username],
        "shared_with_me": [s for s in shares if s.get("target_user") == current_user.username],
    }


@router.post("/users/me/route_shares")
async def upsert_route_share(
    data: RouteShareCreateModel,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    target_user = data.target_user.strip()
    if not target_user or target_user == current_user.username:
        raise HTTPException(status_code=400, detail="Invalid target user")
    if not db.query(User.id).filter(User.username == target_user).first():
        raise HTTPException(status_code=404, detail=f"User '{target_user}' not found")

    if data.scope == "category":
        if not data.category or not data.category.strip():
            raise HTTPException(status_code=400, detail="Category is required")
        cat_name = data.category.strip()
        route_name = None
    else:
        if not data.route_name or not data.route_name.strip():
            raise HTTPException(status_code=400, detail="route_name is required")
        cat_name = None
        route_name = Path(data.route_name.strip()).name

    with _ROUTE_SHARES_LOCK:
        shares = _read_route_shares_unlocked()
        for s in shares:
            if (
                s.get("owner") == current_user.username
                and s.get("target_user") == target_user
                and s.get("scope") == data.scope
                and s.get("category") == cat_name
                and s.get("route_name") == route_name
            ):
                s["permission"] = data.permission
                _write_route_shares_unlocked(shares)
                return s

        new_share = {
            "id": str(uuid.uuid4()),
            "owner": current_user.username,
            "target_user": target_user,
            "scope": data.scope,
            "category": cat_name,
            "route_name": route_name,
            "permission": data.permission,
            "created_at": datetime.now().isoformat(),
        }
        shares.append(new_share)
        _write_route_shares_unlocked(shares)
        return new_share


@router.delete("/users/me/route_shares/{share_id}")
async def delete_route_share(share_id: str, current_user: User = Depends(get_current_user)):
    with _ROUTE_SHARES_LOCK:
        shares = _read_route_shares_unlocked()
        remaining = [
            s for s in shares
            if not (s.get("id") == share_id and s.get("owner") == current_user.username)
        ]
        if len(remaining) == len(shares):
            raise HTTPException(status_code=404, detail="Share record not found")
        _write_route_shares_unlocked(remaining)
    return {"message": "Success"}


@router.get("/users/me/shared_routes")
async def get_shared_routes(current_user: User = Depends(get_current_user)):
    with _ROUTE_SHARES_LOCK:
        shares = _read_route_shares_unlocked()
    my_shares = [s for s in shares if s.get("target_user") == current_user.username]
    if not my_shares:
        return []

    owner_cache: dict[str, tuple[list[dict], dict[str, str]]] = {}
    groups: list[dict] = []
    single_groups: dict[str, dict] = {}

    for s in my_shares:
        owner = s.get("owner")
        if not owner:
            continue
        if owner not in owner_cache:
            with _ROUTES_LOCK:
                routes, _, mapping = _read_user_route_state_unlocked(owner)
            owner_cache[owner] = (routes, mapping)
        owner_routes, owner_mapping = owner_cache[owner]
        perm = s.get("permission", "read")

        if s.get("scope") == "category":
            cat = s.get("category")
            cat_routes = [
                {**r, "owner": owner, "category": cat, "permission": perm}
                for r in owner_routes
                if (owner_mapping.get(r["name"]) or "其它") == cat
            ]
            groups.append({
                "group_key": f"{owner}:cat:{cat}",
                "owner": owner,
                "scope": "category",
                "title": cat,
                "category": cat,
                "permission": perm,
                "routes": cat_routes,
            })
        elif s.get("scope") == "route":
            rname = s.get("route_name")
            matched = next((r for r in owner_routes if r.get("name") == rname), None)
            if matched:
                if owner not in single_groups:
                    single_groups[owner] = {
                        "group_key": f"{owner}:routes",
                        "owner": owner,
                        "scope": "route",
                        "title": "單筆分享",
                        "category": None,
                        "permission": None,
                        "routes": [],
                    }
                single_groups[owner]["routes"].append({
                    **matched,
                    "owner": owner,
                    "category": owner_mapping.get(rname) or "其它",
                    "permission": perm,
                })

    groups.extend(single_groups.values())
    return groups


def _check_shared_route_access(viewer: str, owner: str, route_name: str | None, category: str | None, require_edit: bool = False) -> bool:
    with _ROUTE_SHARES_LOCK:
        shares = _read_route_shares_unlocked()
    for s in shares:
        if s.get("owner") != owner or s.get("target_user") != viewer:
            continue
        if require_edit and s.get("permission") != "edit":
            continue
        if s.get("scope") == "category" and category and s.get("category") == category:
            return True
        if s.get("scope") == "route" and route_name and s.get("route_name") == route_name:
            return True
    return False


@router.put("/users/shared_routes/{owner}/{route_name}")
async def update_shared_route_title(
    owner: str,
    route_name: str,
    payload: RouteTitleUpdateModel,
    current_user: User = Depends(get_current_user),
):
    clean_title = payload.title.strip()
    if not clean_title:
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    safe_name = Path(route_name).name

    with _ROUTES_LOCK:
        routes, _, mapping = _read_user_route_state_unlocked(owner)
        target = next((r for r in routes if r.get("name") == safe_name), None)
        if not target:
            raise HTTPException(status_code=404, detail="Route not found")
        rcat = mapping.get(safe_name) or "其它"
        if not _check_shared_route_access(current_user.username, owner, safe_name, rcat, require_edit=True):
            raise HTTPException(status_code=403, detail="No edit permission for this route")

        gpx_dir = _get_user_gpx_dir(owner)
        meta_path = gpx_dir / "gpx_meta.json"
        meta: dict[str, str] = {}
        if meta_path.exists():
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
            except Exception:
                meta = {}
        meta[f"{safe_name}.gpx"] = clean_title
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False)

    return {"message": "Success", "name": safe_name, "title": clean_title, "owner": owner, "permission": "edit"}


@router.post("/users/me/shared_routes/copy")
async def copy_shared_routes_to_mine(
    payload: CopySharedRoutesRequest,
    current_user: User = Depends(get_current_user),
):
    owner = payload.owner.strip()
    if not owner:
        raise HTTPException(status_code=400, detail="Owner is required")

    with _ROUTES_LOCK:
        owner_routes, _, owner_mapping = _read_user_route_state_unlocked(owner)
        owner_gpx_dir = _get_user_gpx_dir(owner)

        if payload.scope == "category":
            src_cat = (payload.category or "").strip()
            if not src_cat:
                raise HTTPException(status_code=400, detail="Category is required")
            if not _check_shared_route_access(current_user.username, owner, None, src_cat, require_edit=False):
                raise HTTPException(status_code=403, detail="No access to this shared category")
            source_routes = [r for r in owner_routes if (owner_mapping.get(r["name"]) or "其它") == src_cat]
            if not source_routes:
                raise HTTPException(status_code=404, detail="No routes found in this shared category")
            dest_cat = (payload.target_category or src_cat).strip() or src_cat
        else:
            rname = Path((payload.route_name or "").strip()).name
            if not rname:
                raise HTTPException(status_code=400, detail="route_name is required")
            target = next((r for r in owner_routes if r.get("name") == rname), None)
            if not target:
                raise HTTPException(status_code=404, detail="Shared route not found")
            src_cat = owner_mapping.get(rname) or "其它"
            if not _check_shared_route_access(current_user.username, owner, rname, src_cat, require_edit=False):
                raise HTTPException(status_code=403, detail="No access to this shared route")
            source_routes = [target]
            dest_cat = (payload.target_category or "其它").strip() or "其它"

        _maybe_migrate_global_cycling_routes_unlocked(current_user.username)
        my_gpx_dir = _get_user_gpx_dir(current_user.username)
        my_gpx_dir.mkdir(parents=True, exist_ok=True)
        _, my_cats, my_mapping = _read_user_route_state_unlocked(current_user.username)
        if dest_cat not in my_cats:
            my_cats.append(dest_cat)

        meta_path = my_gpx_dir / "gpx_meta.json"
        meta: dict[str, str] = {}
        if meta_path.exists():
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
            except Exception:
                meta = {}

        order_path = my_gpx_dir / "gpx_order.json"
        order: list[str] = []
        if order_path.exists():
            try:
                with open(order_path, "r", encoding="utf-8") as f:
                    order = json.load(f)
            except Exception:
                order = []

        copied_routes: list[dict] = []
        for r in source_routes:
            src_file = owner_gpx_dir / f"{r['name']}.gpx"
            if not src_file.is_file():
                continue
            new_filename = _next_gpx_filename(my_gpx_dir)
            shutil.copy2(src_file, my_gpx_dir / new_filename)
            new_stem = new_filename[:-4]
            meta[new_filename] = r.get("title") or new_stem
            my_mapping[new_stem] = dest_cat
            if new_stem not in order:
                order.insert(0, new_stem)
            copied_routes.append({"name": new_stem, "title": meta[new_filename], "category": dest_cat})

        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False)
        with open(order_path, "w", encoding="utf-8") as f:
            json.dump(order, f, ensure_ascii=False)
        normalized_cats = _write_user_route_categories_unlocked(current_user.username, my_cats, my_mapping)

    return {
        "message": "Success",
        "copied_count": len(copied_routes),
        "target_category": dest_cat,
        "routes": copied_routes,
        "categories": normalized_cats,
        "mapping": my_mapping,
    }


@router.get("/users/cycling_routes/gpx")
async def get_cycling_route_gpx(
    route: str,
    owner: Optional[str] = None,
    current_user: User = Depends(get_current_user),
):
    safe_name = Path(route).name
    target_owner = (owner or current_user.username).strip() or current_user.username

    with _ROUTES_LOCK:
        routes, _, mapping = _read_user_route_state_unlocked(target_owner)
        gpx_path = _get_user_gpx_dir(target_owner) / f"{safe_name}.gpx"
        if not gpx_path.is_file():
            raise HTTPException(status_code=404, detail="GPX file not found")
        if target_owner != current_user.username:
            rcat = mapping.get(safe_name) or "其它"
            if not _check_shared_route_access(current_user.username, target_owner, safe_name, rcat, require_edit=False):
                raise HTTPException(status_code=403, detail="No access to this GPX file")

    return FileResponse(gpx_path, media_type="application/gpx+xml", filename=f"{safe_name}.gpx")
