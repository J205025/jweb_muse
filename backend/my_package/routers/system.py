import os, json
from fastapi import HTTPException, UploadFile, File, Depends
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from typing import Optional
from sqlalchemy.orm import Session
from pathlib import Path
import my_package.cron_service as cron_service
from my_package.podcast_service import parse_rss_feed
from my_package.database import get_db
from fastapi import Form
import re
from fastapi import APIRouter
from my_package.globals import *
from my_package.auth import get_current_user, verify_password
from my_package.models import User


router = APIRouter()

@router.get("/favicon.ico")
async def favicon():
    return FileResponse(os.path.join("static", "favicon.ico"))

@router.get("/")
async def root():
    index_file = NUXT_DIST_PATH / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    else:
        return HTMLResponse(
            "<h1>Welcome! Nuxt app not found (Build frontend first).</h1>"
        )

@router.get("/_payload.json")
async def serve_payload():
    payload_file = NUXT_DIST_PATH / "_payload.json"
    if payload_file.exists():
        return FileResponse(payload_file, media_type="application/json")
    return JSONResponse({})

@router.get("/{path:path}/_payload.json")
async def serve_dynamic_payload(path: str):
    payload_file = NUXT_DIST_PATH / path / "_payload.json"
    if payload_file.exists():
        return FileResponse(payload_file, media_type="application/json")
    main_payload = NUXT_DIST_PATH / "_payload.json"
    if main_payload.exists():
        return FileResponse(main_payload, media_type="application/json")
    return JSONResponse({})

def _require_cron_permission(current_user: User, task_name: Optional[str] = None, allow_mpd_user: bool = True):
    if getattr(current_user, "is_admin", False):
        return
    if allow_mpd_user and task_name == "cron_mpd_task.py":
        return
    raise HTTPException(status_code=403, detail="僅限管理員存取此排程功能")


@router.get("/api/cron")
async def get_cron_jobs(
    task_name: Optional[str] = None,
    current_user: User = Depends(get_current_user),
):
    _require_cron_permission(current_user, task_name, allow_mpd_user=True)
    return cron_service.get_cron_jobs(task_name)

@router.post("/api/cron")
async def add_cron_job(
    payload: CronJobPayload,
    current_user: User = Depends(get_current_user),
):
    _require_cron_permission(current_user, payload.task_name, allow_mpd_user=True)
    try:
        return cron_service.add_cron_job(
            payload.task_name, payload.hour, payload.minute, payload.day_of_week
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/api/cron")
async def remove_cron_job(
    task_name: str,
    current_user: User = Depends(get_current_user),
):
    _require_cron_permission(current_user, task_name, allow_mpd_user=True)
    try:
        return cron_service.remove_cron_job(task_name)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/api/cron/trigger")
async def trigger_cron_job(
    task_name: str,
    current_user: User = Depends(get_current_user),
):
    _require_cron_permission(current_user, task_name, allow_mpd_user=False)
    try:
        return cron_service.run_cron_job_now(task_name)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


_CRON_LOG_FILES = {
    "cron_podcast_channels_task.py": "cron_podcast_channels_task.log",
    "cron_twstockjsonlist1.py": "cron_twstockjsonlist1.log",
    "cron_twstockjsonlist2.py": "cron_twstockjsonlist2.log",
    "cron_twstocktrandata.py": "cron_twstocktrandata.log",
    "cron_twstock_sync_db.py": "cron_twstock_sync_db.log",
    "cron_twstocktrandata_predict.py": "cron_twstockpredict.log",
}


@router.get("/api/cron/logs")
async def get_cron_job_logs(
    task_name: str,
    lines: int = 80,
    current_user: User = Depends(get_current_user),
):
    _require_cron_permission(current_user, task_name, allow_mpd_user=False)
    log_name = _CRON_LOG_FILES.get(task_name)
    if not log_name:
        return {"task_name": task_name, "log_file": "", "content": "此任務目前未設定獨立 Log 檔案。"}

    log_path = Path(cron_service.backend_dir) / log_name
    if not log_path.is_file():
        return {"task_name": task_name, "log_file": log_name, "content": f"尚無 Log 紀錄（{log_name} 尚未產生）。"}

    try:
        with open(log_path, "r", encoding="utf-8", errors="replace") as f:
            all_lines = f.readlines()
        tail = "".join(all_lines[-max(1, min(lines, 500)):])
        return {"task_name": task_name, "log_file": log_name, "content": tail or "(Log 檔案為空)"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"讀取 Log 失敗: {e}")

@router.get("/api/wallpaper-images")
async def get_wallpaper_images():
    image_dir = NUXT_DIST_PATH / "images" / "home_picture"
    if not image_dir.is_dir():
        # Fallback to local dev path if dist doesn't exist
        image_dir = Path("../frontend/public/images/home_picture/")
        if not image_dir.is_dir():
            return []

    images = [
        f"/images/home_picture/{p.name}" for p in image_dir.iterdir() if p.is_file()
    ]
    return images

@router.post("/api/twstock/update_obv_state_batch")
async def update_obv_state_batch(request: StockCodeList, db: Session = Depends(get_db)):
    from twstockobvstate_task import get_or_update_global_state
    from datetime import datetime

    today_str = datetime.now().strftime("%Y-%m-%d")
    results = {}
    for code in request.stock_codes:
        gs = get_or_update_global_state(code, db, today_str)
        if gs:
            results[code] = {
                "state1": gs.state1 or "",
                "state2": gs.state2 or "",
                "state3": gs.state3 or "",
                "state4": gs.state4 or "",
                "state5": gs.state5 or "",
                "state6": gs.state6 or "",
            }
        else:
            results[code] = {
                "state1": "",
                "state2": "",
                "state3": "",
                "state4": "",
                "state5": "",
                "state6": "",
            }
    return results

@router.post("/api/upload_gpx")
async def upload_gpx(title: str = Form(...), file: UploadFile = File(...)):
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    gpx_dir = project_root / "backend" / "static" / "assets" / "cycling" / "cyclegps"
    gpx_dir.mkdir(parents=True, exist_ok=True)

    existing_gpx = list(gpx_dir.glob("cyclegps[0-9][0-9][0-9].gpx"))
    if not existing_gpx:
        next_num = 1
    else:
        nums = [
            int(p.stem.replace("cyclegps", ""))
            for p in existing_gpx
            if p.stem.replace("cyclegps", "").isdigit()
        ]
        next_num = max(nums) + 1 if nums else 1

    gpx_filename = f"cyclegps{next_num:03d}.gpx"
    gpx_path = gpx_dir / gpx_filename

    # Save GPX file
    with open(gpx_path, "wb") as f:
        f.write(await file.read())

    # Save title to meta json
    meta_path = gpx_dir / "gpx_meta.json"
    meta = {}
    if meta_path.exists():
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
    meta[gpx_filename] = title
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False)

    return {"message": "Success", "page_name": gpx_filename, "title": title}

@router.get("/api/list_gpx_routes")
async def list_gpx_routes():
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    gpx_dir = project_root / "backend" / "static" / "assets" / "cycling" / "cyclegps"
    pages_dir = project_root / "frontend" / "pages"

    existing_gpx = list(gpx_dir.glob("cyclegps[0-9][0-9][0-9].gpx"))
    routes = []

    meta_path = gpx_dir / "gpx_meta.json"
    meta = {}
    if meta_path.exists():
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)

    for gpx in existing_gpx:
        stem = gpx.stem
        title = meta.get(gpx.name)

        if not title:
            # Fallback to older .vue files
            vue_file = pages_dir / f"{stem}.vue"
            if vue_file.exists():
                with open(vue_file, "r", encoding="utf-8") as f:
                    content = f.read()
                    m = re.search(r"title:\s*'([^']+)'", content)
                    if m:
                        title = m.group(1)

            # Fallback to <name> tag in GPX
            if not title:
                try:
                    with open(gpx, "r", encoding="utf-8") as f:
                        content = f.read(2048)
                        m = re.search(r"<name>([^<]+)</name>", content)
                        if m:
                            title = m.group(1)
                except Exception:
                    pass

            if not title:
                title = stem

        routes.append({"name": stem, "title": title, "path": f"/{stem}"})

    routes.sort(key=lambda x: x["name"])

    order_path = gpx_dir / "gpx_order.json"
    if order_path.exists():
        try:
            with open(order_path, "r", encoding="utf-8") as f:
                saved_order = json.load(f)

            def get_order_index(name):
                try:
                    return saved_order.index(name)
                except ValueError:
                    return 999999

            routes.sort(key=lambda x: get_order_index(x["name"]))
        except Exception:
            pass

    return routes

@router.post("/api/update_gpx_order")
async def update_gpx_order(req: GpxOrderRequest):
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    gpx_dir = project_root / "backend" / "static" / "assets" / "cycling" / "cyclegps"
    order_path = gpx_dir / "gpx_order.json"
    try:
        with open(order_path, "w", encoding="utf-8") as f:
            json.dump(req.order, f, ensure_ascii=False)
        return {"message": "Success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def _normalize_gpx_categories(categories: list[str]) -> list[str]:
    return [c for c in categories if c != "其它"] + ["其它"]

class GpxCategoryRenameRequest(BaseModel):
    old_name: str
    new_name: str

@router.get("/api/get_gpx_categories")
async def get_gpx_categories():
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    gpx_dir = project_root / "backend" / "static" / "assets" / "cycling" / "cyclegps"
    cat_path = gpx_dir / "gpx_categories.json"
    if cat_path.exists():
        try:
            with open(cat_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                data["categories"] = _normalize_gpx_categories(data.get("categories", []))
                return data
        except Exception:
            pass
    return {
        "categories": ["台灣", "日本", "韓國", "英國", "法國", "歐洲", "其它"],
        "mapping": {}
    }

@router.post("/api/update_gpx_categories")
async def update_gpx_categories(req: GpxCategoriesUpdate):
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    gpx_dir = project_root / "backend" / "static" / "assets" / "cycling" / "cyclegps"
    cat_path = gpx_dir / "gpx_categories.json"
    normalized = _normalize_gpx_categories(req.categories)
    try:
        with open(cat_path, "w", encoding="utf-8") as f:
            json.dump({"categories": normalized, "mapping": req.mapping}, f, ensure_ascii=False)
        return {"message": "Success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/api/rename_gpx_category")
async def rename_gpx_category(req: GpxCategoryRenameRequest):
    old_name = req.old_name.strip()
    new_name = req.new_name.strip()
    if not old_name or not new_name:
        raise HTTPException(status_code=400, detail="Category name cannot be empty")
    if old_name == "其它":
        raise HTTPException(status_code=400, detail="Default category '其它' cannot be renamed")
    if old_name == new_name:
        return {"message": "No change"}

    project_root = Path(__file__).resolve().parent.parent.parent.parent
    gpx_dir = project_root / "backend" / "static" / "assets" / "cycling" / "cyclegps"
    cat_path = gpx_dir / "gpx_categories.json"

    data = {
        "categories": ["台灣", "日本", "韓國", "英國", "法國", "歐洲", "其它"],
        "mapping": {}
    }
    if cat_path.exists():
        try:
            with open(cat_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            pass

    categories = _normalize_gpx_categories(data.get("categories", []))
    mapping = data.get("mapping", {})

    if new_name in categories:
        raise HTTPException(status_code=400, detail=f"Category '{new_name}' already exists")
    if old_name not in categories:
        raise HTTPException(status_code=404, detail=f"Category '{old_name}' not found")

    categories = _normalize_gpx_categories([new_name if c == old_name else c for c in categories])
    mapping = {k: (new_name if v == old_name else v) for k, v in mapping.items()}

    try:
        with open(cat_path, "w", encoding="utf-8") as f:
            json.dump({"categories": categories, "mapping": mapping}, f, ensure_ascii=False)
        return {"message": "Success", "categories": categories, "mapping": mapping}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/update_gpx_title")
async def update_gpx_title(req: GpxTitleRequest):
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    gpx_dir = project_root / "backend" / "static" / "assets" / "cycling" / "cyclegps"
    meta_path = gpx_dir / "gpx_meta.json"

    meta = {}
    if meta_path.exists():
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)

    file_key = f"{req.name}.gpx"
    meta[file_key] = req.title

    try:
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False)
        return {"message": "Success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/delete_gpx")
async def delete_gpx(req: GpxDeleteRequest, current_user: User = Depends(get_current_user)):
    if not verify_password(req.password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect password")
    
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    gpx_dir = project_root / "backend" / "static" / "assets" / "cycling" / "cyclegps"
    
    file_key = f"{req.name}.gpx"
    gpx_path = gpx_dir / file_key
    
    if gpx_path.exists():
        gpx_path.unlink()
        
    meta_path = gpx_dir / "gpx_meta.json"
    if meta_path.exists():
        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            if file_key in meta:
                del meta[file_key]
                with open(meta_path, "w", encoding="utf-8") as f:
                    json.dump(meta, f, ensure_ascii=False)
        except Exception:
            pass

    order_path = gpx_dir / "gpx_order.json"
    if order_path.exists():
        try:
            with open(order_path, "r", encoding="utf-8") as f:
                order = json.load(f)
            if req.name in order:
                order.remove(req.name)
                with open(order_path, "w", encoding="utf-8") as f:
                    json.dump(order, f, ensure_ascii=False)
        except Exception:
            pass
            
    return {"message": "Success"}


@router.post("/api/delete_weblink")
async def delete_weblink(req: WeblinkDeleteRequest, current_user: User = Depends(get_current_user)):
    if not verify_password(req.password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect password")
        
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    file_path = project_root / "backend" / "static" / "assets" / "cycling" / "websites.json"
    
    if file_path.exists():
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                websites = json.load(f)
            
            if 0 <= req.index < len(websites):
                websites.pop(req.index)
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(websites, f, ensure_ascii=False)
                return {"message": "Success"}
            else:
                raise HTTPException(status_code=400, detail="Index out of bounds")
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    else:
        raise HTTPException(status_code=404, detail="File not found")

@router.get("/api/get_weblinks")
async def get_weblinks():
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    cycling_dir = project_root / "backend" / "static" / "assets" / "cycling"
    file_path = cycling_dir / "websites.json"
    yt_path = cycling_dir / "youtubes.json"

    websites = []
    if file_path.exists():
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                websites = json.load(f)
        except Exception:
            websites = []
    else:
        websites = [
            { "name": "Japan 九州自行車路線", "url": "https://www.welcomekyushu.jp/cycle-in-kyushu/tw/cyclemap/", "domain": "www.welcomekyushu.jp", "category": "自行車網站" },
            { "name": "Japan-National Cycle Route", "url": "https://www.mlit.go.jp/road/bicycleuse/good-cycle-japan/national_cycle_route/index.html", "domain": "www.mlit.go.jp", "category": "自行車網站" },
            { "name": "Eurovelo", "url": "https://en.eurovelo.com/", "domain": "en.eurovelo.com", "category": "自行車網站" },
            { "name": "UK-National Cycle Network (NCN)", "url": "https://www.walkwheelcycletrust.org.uk/", "domain": "www.walkwheelcycletrust.org.uk", "category": "自行車網站" },
            { "name": "UK-Great Divide", "url": "https://bikepacking.com/routes/gb-divide/", "domain": "bikepacking.com", "category": "自行車網站" },
            { "name": "Northcape4000", "url": "https://northcape4000.com/", "domain": "northcape4000.com", "category": "自行車網站" },
            { "name": "Japan-太平洋自行車道", "url": "https://www.kkr.mlit.go.jp/road/pcr/en/route_map.html", "domain": "www.kkr.mlit.go.jp", "category": "自行車網站" },
            { "name": "Norway", "url": "https://cyclenorway.com/en/routes/", "domain": "cyclenorway.com", "category": "自行車網站" },
            { "name": "Norway-National Gravel Route", "url": "https://cyclenorway.com/en/national-gravel-routes/", "domain": "cyclenorway.com", "category": "自行車網站" },
            { "name": "Korea-國土縱走路線", "url": "https://koreabiketrail.com/zh-tw/cross-country/", "domain": "koreabiketrail.com", "category": "自行車網站" }
        ]

    migrated = False
    for w in websites:
        if not w.get("category"):
            w["category"] = "自行車網站"
            migrated = True

    if yt_path.exists():
        try:
            with open(yt_path, "r", encoding="utf-8") as f:
                yt_items = json.load(f)
            existing_urls = {w.get("url") for w in websites}
            for yt in yt_items:
                if yt.get("url") not in existing_urls:
                    websites.append({**yt, "category": "自行車 YouTube 頻道"})
                    existing_urls.add(yt.get("url"))
            yt_path.rename(cycling_dir / "youtubes.json.migrated")
            migrated = True
        except Exception:
            pass

    if migrated:
        cycling_dir.mkdir(parents=True, exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(websites, f, ensure_ascii=False)

    return websites

@router.get("/api/get_website_categories")
async def get_website_categories():
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    cat_path = project_root / "backend" / "static" / "assets" / "cycling" / "website_categories.json"
    if cat_path.exists():
        try:
            with open(cat_path, "r", encoding="utf-8") as f:
                cats = json.load(f)
                if isinstance(cats, list):
                    return _normalize_gpx_categories(cats)
        except Exception:
            pass
    return ["自行車網站", "自行車 YouTube 頻道", "其它"]

@router.post("/api/update_website_categories")
async def update_website_categories(categories: list[str]):
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    cycling_dir = project_root / "backend" / "static" / "assets" / "cycling"
    cycling_dir.mkdir(parents=True, exist_ok=True)
    cat_path = cycling_dir / "website_categories.json"
    normalized = _normalize_gpx_categories(categories)
    try:
        with open(cat_path, "w", encoding="utf-8") as f:
            json.dump(normalized, f, ensure_ascii=False)
        return {"message": "Success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/api/rename_website_category")
async def rename_website_category(req: GpxCategoryRenameRequest):
    old_name = req.old_name.strip()
    new_name = req.new_name.strip()
    if not old_name or not new_name:
        raise HTTPException(status_code=400, detail="Category name cannot be empty")
    if old_name == "其它":
        raise HTTPException(status_code=400, detail="Default category '其它' cannot be renamed")
    if old_name == new_name:
        return {"message": "No change"}

    project_root = Path(__file__).resolve().parent.parent.parent.parent
    cycling_dir = project_root / "backend" / "static" / "assets" / "cycling"
    cat_path = cycling_dir / "website_categories.json"
    file_path = cycling_dir / "websites.json"

    categories = ["自行車網站", "自行車 YouTube 頻道", "其它"]
    if cat_path.exists():
        try:
            with open(cat_path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                if isinstance(loaded, list):
                    categories = _normalize_gpx_categories(loaded)
        except Exception:
            pass

    if new_name in categories:
        raise HTTPException(status_code=400, detail=f"Category '{new_name}' already exists")
    if old_name not in categories:
        raise HTTPException(status_code=404, detail=f"Category '{old_name}' not found")

    categories = _normalize_gpx_categories([new_name if c == old_name else c for c in categories])
    cycling_dir.mkdir(parents=True, exist_ok=True)
    with open(cat_path, "w", encoding="utf-8") as f:
        json.dump(categories, f, ensure_ascii=False)

    if file_path.exists():
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                websites = json.load(f)
            updated = False
            for w in websites:
                if (w.get("category") or "自行車網站") == old_name:
                    w["category"] = new_name
                    updated = True
            if updated:
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(websites, f, ensure_ascii=False)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    return {"message": "Success", "categories": categories}

@router.post("/api/update_weblinks")
async def update_weblinks(req: WeblinksUpdate):
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    dir_path = project_root / "backend" / "static" / "assets" / "cycling"
    dir_path.mkdir(parents=True, exist_ok=True)
    file_path = dir_path / "websites.json"
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump([dict(item) for item in req.websites], f, ensure_ascii=False)
        return {"message": "Success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/api/delete_youtube")
async def delete_youtube(req: WeblinkDeleteRequest, current_user: User = Depends(get_current_user)):
    if not verify_password(req.password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect password")
        
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    file_path = project_root / "backend" / "static" / "assets" / "cycling" / "youtubes.json"
    
    if file_path.exists():
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                websites = json.load(f)
            
            if 0 <= req.index < len(websites):
                websites.pop(req.index)
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(websites, f, ensure_ascii=False)
                return {"message": "Success"}
            else:
                raise HTTPException(status_code=400, detail="Index out of bounds")
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    else:
        raise HTTPException(status_code=404, detail="File not found")

@router.get("/api/get_youtubes")
async def get_youtubes():
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    file_path = project_root / "backend" / "static" / "assets" / "cycling" / "youtubes.json"
    if file_path.exists():
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    
    return [
        { "name": "GCN", "url": "https://www.youtube.com/@gcn", "domain": "www.youtube.com" }
    ]

@router.post("/api/update_youtubes")
async def update_youtubes(req: WeblinksUpdate):
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    dir_path = project_root / "backend" / "static" / "assets" / "cycling"
    dir_path.mkdir(parents=True, exist_ok=True)
    file_path = dir_path / "youtubes.json"
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump([dict(item) for item in req.websites], f, ensure_ascii=False)
        return {"message": "Success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{full_path:path}")
async def catch_all(full_path: str):
    if full_path.startswith(("api/", "_nuxt/", "music/", "static/", "app/")):
        raise HTTPException(status_code=404, detail="Not found")
    if full_path.endswith("_payload.json"):
        raise HTTPException(status_code=404, detail="Payload not found")
    if "." in full_path.split("/")[-1] and not full_path.endswith(".html"):
        raise HTTPException(status_code=404, detail="Not found")

    index_file = NUXT_DIST_PATH / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    else:
        raise HTTPException(status_code=404, detail="Frontend not found")
