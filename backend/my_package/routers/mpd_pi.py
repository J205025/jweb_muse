import asyncio
from fastapi import HTTPException, Depends
from typing import Optional
from my_package.models import User
from my_package.schemas import SongRequest
from my_package.auth import get_current_user
from fastapi import APIRouter
from my_package.globals import *

router = APIRouter()

@router.post("/pi_mpd_connect")
async def pi_mpd_connect(current_user: User = Depends(get_current_user)):
    """Forces a reconnection attempt."""
    try:
        mpd_player.connect()
        if mpd_player.is_connected:
            return {"message": "Successfully connected to MPD."}
        else:
            raise HTTPException(
                status_code=503, detail="Failed to connect to MPD server."
            )
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Could not connect to MPD: {e}")

@router.post("/pi_mpd_update")
async def pi_mpd_update(current_user: User = Depends(get_current_user)):
    """Triggers an update of the MPD database."""
    try:
        mpd_player.update()
        return {"message": "MPD database update initiated."}
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to update MPD database: {e}"
        )

@router.get("/pi_mpd_status")
async def get_pi_status(current_user: User = Depends(get_current_user)):
    """Returns the current status of the MPD player."""
    # get_status() handles reconnection internally now
    status = mpd_player.get_status()
    if status is None:
        # If still None after auto-reconnect, then MPD is truly down
        raise HTTPException(
            status_code=503, detail="MPD is not connected or unavailable"
        )
    return status

@router.get("/pi_get_current_song_duration")
async def get_pi_current_song_duration(current_user: User = Depends(get_current_user)):
    """Returns the total duration of the currently playing song."""
    duration = mpd_player.get_current_song_duration()
    if duration is None:
        raise HTTPException(status_code=404, detail="Could not retrieve song duration.")
    return {"duration": duration}

@router.get("/pi_get_current_song_elapsed_time")
async def get_pi_current_song_elapsed_time(
    current_user: User = Depends(get_current_user),
):
    """Returns the elapsed time of the currently playing song."""
    elapsed = mpd_player.get_current_song_elapsed_time()
    if elapsed is None:
        raise HTTPException(status_code=404, detail="Could not retrieve elapsed time.")
    return {"elapsed": elapsed}

@router.post("/pi_play")
async def pi_play(current_user: User = Depends(get_current_user)):
    mpd_player.play()
    return {"message": "Playback started."}

@router.post("/pi_playid/{song_id}")
async def pi_playid(song_id: str, current_user: User = Depends(get_current_user)):
    try:
        mpd_player.client.playid(song_id)
        return {"message": f"Playing song with id {song_id}."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {e}")

@router.post("/pi_pause")
async def pi_pause(current_user: User = Depends(get_current_user)):
    mpd_player.pause()
    return {"message": "Playback paused/unpaused."}

@router.post("/pi_stop")
async def pi_stop(current_user: User = Depends(get_current_user)):
    mpd_player.stop()
    return {"message": "Playback stopped."}

@router.post("/pi_next")
async def pi_next(current_user: User = Depends(get_current_user)):
    mpd_player.next()
    return {"message": "Skipped to the next song."}

@router.post("/pi_prev")
async def pi_prev(current_user: User = Depends(get_current_user)):
    mpd_player.prev()
    return {"message": "Skipped to the previous song."}

@router.put("/pi_setvol/{volume}")
async def pi_setvol(volume: int, current_user: User = Depends(get_current_user)):
    mpd_player.setvol(volume)
    return {"message": f"Volume set to {volume}."}

@router.put("/pi_seekcur/{time}")
async def pi_seekcur(time: float, current_user: User = Depends(get_current_user)):
    mpd_player.seekcur(time)
    return {"message": f"Seeking to {time}s in current song."}

@router.put("/pi_playmode")
async def pi_playmode(
    repeat: Optional[bool] = None,
    random: Optional[bool] = None,
    single: Optional[bool] = None,
    consume: Optional[bool] = None,
    current_user: User = Depends(get_current_user),
):
    # We can rely on the controller or direct client access (which is wrapped in controller now ideally)
    if repeat is not None:
        mpd_player.repeat(1 if repeat else 0)
    if random is not None:
        mpd_player.random(1 if random else 0)
    if single is not None:
        mpd_player.single(1 if single else 0)
    if consume is not None:
        mpd_player.consume(1 if consume else 0)
    return {"message": "Play mode updated."}

@router.post("/pi_add_and_play_stream")
async def pi_add_and_play_stream(
    payload: StreamRequest, current_user: User = Depends(get_current_user)
):
    try:
        mpd_player.queue_clearsongs()
        song_id = mpd_player.queue_add_songid(payload.stream_url)
        if song_id:
            mpd_player.add_tagid(song_id, "title", payload.title)
            mpd_player.add_tagid(song_id, "artist", payload.artist)
        mpd_player.play()
        return {"status": "success", "message": "Stream added and is now playing."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to play stream: {e}")

@router.get("/pi_mpd_browse/")
@router.get("/pi_mpd_browse/{path:path}")
async def pi_mpd_browse(
    path: Optional[str] = None, current_user: User = Depends(get_current_user)
):
    """Browses the MPD music directory."""
    browse_path = path if path else ""
    try:
        return mpd_player.browse_directory(browse_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to browse directory: {e}")

@router.get("/pi_queue_songs")
async def pi_queue_files(current_user: User = Depends(get_current_user)):
    return mpd_player.queue_get_songs()

@router.get("/pi_queue_songsid")
async def pi_queue_filesid(current_user: User = Depends(get_current_user)):
    return mpd_player.queue_get_songsid()

@router.delete("/pi_queue_clearsongs")
async def pi_queue_clearsongs(current_user: User = Depends(get_current_user)):
    return mpd_player.queue_clearsongs()

@router.post("/pi_queue_add_song")
async def pi_queue_add_song(
    song: SongRequest, current_user: User = Depends(get_current_user)
):
    mpd_player.queue_add_song(song.path)
    return {"message": f"Song '{song.path}' added to the queue."}

@router.get("/pi_queue_add_folder/{foldername:path}")  # <--- Note the :path here
async def pi_gen_playlist(
    foldername: str, current_user: User = Depends(get_current_user)
):
    mpd_player.queue_add_folder(foldername)
    return {"message": f"Folder {foldername} added."}

@router.get("/pi_queue_current_song")
async def pi_queue_current_song(current_user: User = Depends(get_current_user)):
    current_song = mpd_player.queue_current_song()
    if current_song is None:
        return {"message": "No song is currently playing."}
    return current_song

@router.get("/pi_queue_loadfrom_playlist/{pi_plname}")
async def pi_load_playlist_to_queue(
    pi_plname: str, current_user: User = Depends(get_current_user)
):
    mpd_player.queue_loadfrom_playlist(pi_plname)
    return {"message": f"Loading '{pi_plname}'."}

@router.get("/pi_queue_saveto_playlist/{pi_plname}")
async def pi_queue_save_to_playlist(
    pi_plname: str, current_user: User = Depends(get_current_user)
):
    mpd_player.queue_saveto_playlist(pi_plname)
    return {"message": "Playlist saved."}

@router.get("/pi_get_playlists_List")
async def pi_get_playlist_List(current_user: User = Depends(get_current_user)):
    return mpd_player.get_playlist_List()

@router.put("/pi_playlist_renamepl/{old_name}/{new_name}")
async def pi_playlist_renamepl(
    old_name: str, new_name: str, current_user: User = Depends(get_current_user)
):
    try:
        mpd_player.playlist_renamepl(old_name, new_name)
        return {
            "message": f"Playlist '{old_name}' renamed to '{new_name}' successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error renaming playlist: {e}")

@router.delete("/pi_playlist_rmpl/{pi_plname}")
async def pi_playlist_rmpl(
    pi_plname: str, current_user: User = Depends(get_current_user)
):
    try:
        mpd_player.playlist_rmpl(pi_plname)
        return {"message": f"Playlist '{pi_plname}' deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting playlist: {e}")

@router.get("/pi_playlist_songs/{pi_plname}")
async def pi_playlist_songs(
    pi_plname: str, current_user: User = Depends(get_current_user)
):
    return mpd_player.playlist_songs(pi_plname)

@router.get("/pi_playlist_songsinfo/{pi_plname}")
async def pi_playlist_songsinfo(
    pi_plname: str, current_user: User = Depends(get_current_user)
):
    return mpd_player.playlist_songsinfo(pi_plname)

@router.delete("/pi_playlist_deletesong/{pi_plname}/{songpos}")
async def pi_playlist_deletesong(
    pi_plname: str, songpos: int, current_user: User = Depends(get_current_user)
):
    try:
        # MPD is 0-indexed, so we might need to adjust if the user provides a 1-based index.
        # Assuming the user provides a 0-based index for now.
        mpd_player.playlist_deletesong(pi_plname, songpos)
        return {
            "message": f"Song at position {songpos} deleted from playlist '{pi_plname}'."
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error deleting song from playlist: {e}"
        )

@router.post("/pi_playlistdeletesong")
async def pi_playlistdeletesong_post(
    payload: PlaylistDeleteSongPayload, current_user: User = Depends(get_current_user)
):
    try:
        mpd_player.playlist_deletesong(payload.pi_plname, payload.songpos)
        return {
            "message": f"Song at position {payload.songpos} deleted from playlist '{payload.pi_plname}'."
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error deleting song from playlist: {e}"
        )

@router.delete("/pi_playlist_clearsongs/{pi_plname}")
async def pi_playlist_clearsongs(
    pi_plname: str, current_user: User = Depends(get_current_user)
):
    try:
        mpd_player.playlist_clearsongs(pi_plname)
        return {"message": f"Playlist '{pi_plname}' cleared."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing playlist: {e}")

@router.post("/pi_playlist_adduri/{pi_plname}/{uri:path}")
async def pi_playlist_adduri(
    pi_plname: str, uri: str, current_user: User = Depends(get_current_user)
):
    try:
        mpd_player.playlist_add_song(pi_plname, uri)
        return {"message": f"URI '{uri}' added to playlist '{pi_plname}'."}
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error adding URI to playlist: {e}"
        )

@router.post("/pi_playlist_add_folder/{pi_plname}/{foldername:path}")
async def pi_playlist_add_folder(
    pi_plname: str, foldername: str, current_user: User = Depends(get_current_user)
):
    try:
        folder_for_mpd = foldername
        if foldername == "ALL_FILES":
            folder_for_mpd = "."
        result = mpd_player.playlist_add_folder(pi_plname, folder_for_mpd)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error adding folder to playlist: {e}"
        )

@router.post("/playlist/add_youtube_song")
async def add_youtube_song(payload: YouTubeAddPayload):
    try:
        # Use yt-dlp to get the direct audio URL
        process = await asyncio.create_subprocess_exec(
            "yt-dlp",
            "-f",
            "bestaudio/best",
            "--get-url",
            "--no-playlist",  # <--- ADD THIS LINE HERE
            payload.youtube_url,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await process.communicate()

        if process.returncode != 0:
            raise HTTPException(
                status_code=500, detail=f"yt-dlp error: {stderr.decode()}"
            )

        stream_url = stdout.decode().strip()

        # Add the stream URL to the playlist
        mpd_player.playlist_add_song(payload.playlist_name, stream_url)

        return {
            "message": f"Successfully added video from {payload.youtube_url} to playlist {payload.playlist_name}."
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=500, detail="yt-dlp is not installed or not in PATH."
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error processing YouTube URL: {e}"
        )

@router.post("/pi_playlist/save_selection")
async def pi_playlist_save_selection(
    payload: SaveSelectionPayload, current_user: User = Depends(get_current_user)
):
    try:
        result = mpd_player.pi_save_selection_to_playlist(
            payload.playlist_name, payload.songs
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error saving selection to playlist: {e}"
        )
