import json
from fastapi import HTTPException, Depends
from typing import Optional
from sqlalchemy.orm import Session
from pathlib import Path
from my_package.models import User, UserPlaylist
from my_package.schemas import PlaylistPayload, PlaylistsListResponse
from my_package.auth import get_current_user
from my_package.database import get_db
from fastapi import APIRouter
from my_package.globals import *

router = APIRouter()

@router.get("/pc_get_allfiles")
async def pc_get_allfiles(current_user: User = Depends(get_current_user)):
    fileslist = genFilelist("")
    return fileslist

@router.get("/pc_get_playlist_List", response_model=PlaylistsListResponse)
async def pc_get_playlists_list(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    playlist_names_tuples = (
        db.query(UserPlaylist.playlist_name)
        .filter(UserPlaylist.user_id == current_user.id)
        .all()
    )
    playlist_names = [name for (name,) in playlist_names_tuples]
    return {"names": playlist_names}

@router.get("/pc_playlist_files/{pc_plname}")
async def pc_playlist_files(
    pc_plname: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_playlist = (
        db.query(UserPlaylist)
        .filter(
            UserPlaylist.user_id == current_user.id,
            UserPlaylist.playlist_name == pc_plname,
        )
        .first()
    )

    if user_playlist:
        return json.loads(user_playlist.playlist_data)
    return []

@router.post("/pc_playlist_saveto_list/{pc_plname}")
async def pc_playlist_saveto_list(
    pc_plname: str,
    payload: PlaylistPayload,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_playlist = (
        db.query(UserPlaylist)
        .filter(
            UserPlaylist.user_id == current_user.id,
            UserPlaylist.playlist_name == pc_plname,
        )
        .first()
    )

    playlist_data_json = json.dumps(payload.songs)

    if user_playlist:
        user_playlist.playlist_data = playlist_data_json
        db.commit()
        db.refresh(user_playlist)
        return {"message": f"Playlist '{pc_plname}' updated successfully"}
    else:
        new_playlist = UserPlaylist(
            user_id=current_user.id,
            playlist_name=pc_plname,
            playlist_data=playlist_data_json,
        )
        db.add(new_playlist)
        db.commit()
        db.refresh(new_playlist)
        return {"message": f"Playlist '{pc_plname}' created successfully"}

@router.delete("/pc_playlist_rmpl/{pc_plname}")
async def pc_playlist_rmpl(
    pc_plname: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    playlist_to_delete = (
        db.query(UserPlaylist)
        .filter(
            UserPlaylist.user_id == current_user.id,
            UserPlaylist.playlist_name == pc_plname,
        )
        .first()
    )

    if not playlist_to_delete:
        raise HTTPException(status_code=404, detail=f"Playlist '{pc_plname}' not found")

    db.delete(playlist_to_delete)
    db.commit()
    return {"message": f"Playlist '{pc_plname}' deleted successfully"}

@router.get("/pc_browse/")
@router.get("/pc_browse/{path:path}")
async def pc_browse(
    path: Optional[str] = None, current_user: User = Depends(get_current_user)
):
    """Browses the PC music directory."""
    base_path = Path(music_Basefolder).resolve()
    browse_path = base_path

    if path:
        browse_path = (base_path / path).resolve()

    # Security check: Ensure the resolved path is within the base music folder.
    # This prevents directory traversal attacks (e.g., path = "../..")
    try:
        if not browse_path.is_relative_to(base_path):
            raise HTTPException(status_code=400, detail="Invalid path")
    except ValueError:
        # This can happen if the paths are on different drives in Windows,
        # or other complex scenarios. For our case, it's an invalid path.
        raise HTTPException(status_code=400, detail="Invalid path")

    if not browse_path.exists() or not browse_path.is_dir():
        raise HTTPException(status_code=404, detail="Directory not found")

    items = []
    for item in sorted(browse_path.iterdir()):
        try:
            item_path_str = str(item.relative_to(base_path))
        except ValueError:
            continue

        if item.is_dir():
            items.append(
                {"type": "directory", "path": item_path_str, "name": item.name}
            )
        else:
            if item.suffix.lower() in [".mp3", ".flac", ".wav", ".ogg", ".m4a", ".aac"]:
                items.append({"type": "file", "path": item_path_str, "name": item.name})
    return items

@router.get("/pc_gen_fileslist/{foldername}")
async def pc_gen_fileslist(
    foldername: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    path_to_scan = foldername
    if foldername == "ALL_FILES":
        path_to_scan = "."

    folderpath = path_to_scan.replace(" ", "/")
    fileslist = genFilelist(folderpath)
    return fileslist
