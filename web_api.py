import asyncio
import html
import os
import re
import secrets
import time
from contextlib import suppress
from pathlib import Path

from aiohttp import web

from config import (
    SERVER_PORT,
    STORAGE_DIR,
    STREAM_RANGE_CAP,
    STREAM_WRITE_SIZE,
    UPLOAD_CHUNK_LIMIT_MB,
)
from games_ui import GAME_ROOM_HTML, GAMES_LOBBY_HTML
from media import (
    download_http_to_storage,
    optimize_for_browser,
    switch_room_audio,
)
from models import (
    GameRoom,
    MovieRoom,
    create_game_room,
    delete_room,
    ensure_disk_space,
    format_size,
    free_disk_bytes,
    free_disk_gb,
    game_rooms,
    normalize_direct_url,
    rooms,
    safe_ext,
)
from ui import HOME_HTML, PLAYER_HTML


def _safe_int(value, default: int = 0) -> int:
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def _parse_required_int(value) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return int(value)
    except (ValueError, TypeError):
        return None


def _status_page_html(title: str, badge: str, heading: str, body: str, href: str, cta: str, refresh_sec: int = 0, pct: float | None = None) -> str:
    refresh_tag = f"<meta http-equiv='refresh' content='{refresh_sec}'>" if refresh_sec > 0 else ""
    bar_html = ""
    if pct is not None:
        safe_pct = max(0.0, min(100.0, float(pct)))
        bar_html = (
            "<div style='width:100%;height:14px;background:#FFF4BD;border:2.5px solid #141414;"
            "border-radius:999px;overflow:hidden;margin:12px 0 6px;'>"
            f"<div style='width:{safe_pct:.1f}%;height:100%;background:#FF85B3;border-right:2px solid #141414;'></div>"
            "</div>"
            f"<div style='font-size:12px;font-weight:800;color:#5C524A;'>{safe_pct:.1f}% ready</div>"
        )
    btn_html = (
        f"<a href='{html.escape(href)}' style='display:inline-flex;align-items:center;justify-content:center;"
        "margin-top:14px;padding:10px 18px;border-radius:13px;background:#FF85B3;color:#141414;"
        "border:2.5px solid #141414;box-shadow:3px 3px 0 #141414;text-decoration:none;"
        f"font-family:Fredoka,sans-serif;font-weight:700;font-size:14px;'>{html.escape(cta)}</a>"
        if href and cta
        else ""
    )
    return (
        "<!DOCTYPE html><html lang='en'><head>"
        "<meta charset='UTF-8' />"
        "<meta name='viewport' content='width=device-width,initial-scale=1' />"
        f"{refresh_tag}"
        f"<title>{html.escape(title)}</title>"
        "<link href='https://fonts.googleapis.com/css2?family=Fredoka:wght@600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap' rel='stylesheet' />"
        "<style>"
        "*{box-sizing:border-box}"
        "body{margin:0;min-height:100dvh;display:grid;place-items:center;padding:18px;"
        "background:#FFFDF5;background-image:radial-gradient(#E6DEC9 1.5px,transparent 1.5px);"
        "background-size:18px 18px;color:#141414;font-family:'Plus Jakarta Sans',sans-serif}"
        ".card{width:min(94vw,390px);background:#FFFFFF;border:2.5px solid #141414;"
        "border-radius:20px;box-shadow:4px 4px 0 #141414;padding:22px 18px;text-align:center}"
        ".pill{display:inline-block;background:#FFE169;border:2px solid #141414;border-radius:999px;"
        "box-shadow:2px 2px 0 #141414;padding:3px 11px;font-family:Fredoka,sans-serif;font-weight:700;font-size:11.5px}"
        "h2{font-family:Fredoka,sans-serif;font-size:22px;margin:12px 0 6px;overflow-wrap:anywhere}"
        "p{margin:0;font-size:13.5px;font-weight:700;color:#5C524A;line-height:1.45}"
        "</style></head><body><div class='card'>"
        f"<span class='pill'>{html.escape(badge)}</span>"
        f"<h2>{html.escape(heading)}</h2>"
        f"<p>{html.escape(body)}</p>"
        f"{bar_html}{btn_html}"
        "</div></body></html>"
    )


async def home_page_handler(_request: web.Request) -> web.Response:
    return web.Response(text=HOME_HTML, content_type="text/html", headers={"Cache-Control": "no-store"})


async def games_lobby_handler(_request: web.Request) -> web.Response:
    return web.Response(text=GAMES_LOBBY_HTML, content_type="text/html", headers={"Cache-Control": "no-store"})


async def game_room_page_handler(request: web.Request) -> web.Response:
    gid = request.match_info["game_id"]
    gr = game_rooms.get(gid)
    if not gr:
        return web.Response(
            status=404,
            content_type="text/html",
            text=_status_page_html(
                "Game Expired • Zubi",
                "GAME EXPIRED",
                "Game Room Expired",
                "Ye table band ho chuka hai ya server restart hua hai. Arcade se naya match start karo!",
                "/games",
                "Back to Zubi Games",
            ),
        )
    page = (
        GAME_ROOM_HTML.replace("__GAME_ID__", html.escape(gr.game_id))
        .replace("__GAME_TYPE__", html.escape(gr.gtype))
        .replace("__GAME_TITLE__", html.escape(f"{gr.emoji} {gr.title}"))
    )
    return web.Response(text=page, content_type="text/html", headers={"Cache-Control": "no-store"})


async def api_list_games(_request: web.Request) -> web.Response:
    return web.json_response(
        {"games": [g.summary() for g in reversed(list(game_rooms.values()))]},
        headers={"Cache-Control": "no-store"},
    )


async def api_create_game(request: web.Request) -> web.Response:
    try:
        data = await request.json()
    except Exception:
        data = {}
    if not isinstance(data, dict):
        data = {}
    gtype = str(data.get("type") or "ludo").strip().lower()
    gr = create_game_room(gtype)
    return web.json_response({"game_id": gr.game_id, "type": gr.gtype})


async def api_delete_game(request: web.Request) -> web.Response:
    gid = request.match_info["game_id"]
    if gid in game_rooms:
        game_rooms.pop(gid, None)
        return web.json_response({"ok": True})
    return web.Response(status=404, text="Game not found")


async def api_game_sync_get(request: web.Request) -> web.Response:
    gid = request.match_info["game_id"]
    gr = game_rooms.get(gid)
    if not gr:
        return web.Response(status=404, text="Game not found")
    cid = (request.query.get("cid") or "").strip()[:16]
    name = (request.query.get("name") or "Bestie").strip()[:18] or "Bestie"
    avatar = (request.query.get("avatar") or "mimi").strip()[:12]
    since_msg = _safe_int(request.query.get("since"), 0)
    since_react = _safe_int(request.query.get("since_react"), 0)
    if cid:
        gr.touch_player(cid, name, avatar)
    return web.json_response(
        gr.to_payload(since_msg, since_react), headers={"Cache-Control": "no-store"}
    )


def _apply_game_action(gr: GameRoom, action: str, data: dict, seat_idx: int, cid: str, name: str, avatar: str) -> bool:
    stale = False
    if action == "state" and isinstance(data.get("state"), dict):
        raw_base = data.get("base_seq")
        base_seq = _parse_required_int(raw_base) if raw_base is not None else gr.seq
        expected_turn = gr.state.get("turn") if isinstance(gr.state, dict) else None
        winner_now = gr.state.get("winner") if isinstance(gr.state, dict) else None
        if seat_idx < 0:
            stale = True
        elif base_seq is None or base_seq != gr.seq:
            stale = True
        elif winner_now is not None:
            stale = True
        elif expected_turn is not None and _safe_int(expected_turn, -1) != seat_idx:
            stale = True
        else:
            gr.stamp_state(data["state"])
    elif action == "resign":
        if seat_idx >= 0 and isinstance(gr.state, dict) and gr.state.get("winner") is None and gr.max_players == 2:
            new_state = dict(gr.state)
            new_state["winner"] = 1 - seat_idx
            new_state["drawOffer"] = None
            new_state["note"] = f"{name} resigned"
            gr.stamp_state(new_state)
            gr.add_chat("", f"{name} resigned", is_sys=True)
        else:
            stale = True
    elif action == "draw_offer":
        if seat_idx >= 0 and isinstance(gr.state, dict) and gr.state.get("winner") is None and gr.max_players == 2:
            new_state = dict(gr.state)
            new_state["drawOffer"] = seat_idx
            new_state["note"] = f"{name} offered a draw"
            gr.stamp_state(new_state)
            gr.add_chat("", f"{name} offered a draw", is_sys=True)
        else:
            stale = True
    elif action == "draw_accept":
        offer = gr.state.get("drawOffer") if isinstance(gr.state, dict) else None
        if seat_idx >= 0 and gr.state.get("winner") is None and offer is not None and offer != seat_idx:
            new_state = dict(gr.state)
            new_state["winner"] = -1
            new_state["drawOffer"] = None
            new_state["note"] = "Draw agreed!"
            gr.stamp_state(new_state)
            gr.add_chat("", f"{name} accepted the draw", is_sys=True)
        else:
            stale = True
    elif action == "draw_decline":
        offer = gr.state.get("drawOffer") if isinstance(gr.state, dict) else None
        if seat_idx >= 0 and offer is not None and offer != seat_idx:
            new_state = dict(gr.state)
            new_state["drawOffer"] = None
            new_state["note"] = f"{name} declined the draw"
            gr.stamp_state(new_state)
            gr.add_chat("", f"{name} declined the draw", is_sys=True)
        else:
            stale = True
    elif action == "reset":
        if seat_idx >= 0:
            gr.reset_game(name)
        else:
            stale = True
    elif action == "chat":
        txt = str(data.get("text") or "").strip()[:200]
        if txt:
            gr.add_chat(name, txt, avatar=avatar, is_sys=False)
    elif action == "react":
        stk = str(data.get("sticker") or "").strip()[:20]
        if stk:
            gr.add_reaction(stk, cid)
    return stale


async def api_game_sync_post(request: web.Request) -> web.Response:
    gid = request.match_info["game_id"]
    gr = game_rooms.get(gid)
    if not gr:
        return web.Response(status=404, text="Game not found")
    try:
        data = await request.json()
    except Exception:
        return web.Response(status=400, text="Invalid JSON")
    if not isinstance(data, dict):
        return web.Response(status=400, text="Invalid JSON object")

    cid = str(data.get("cid") or "").strip()[:16]
    name = str(data.get("name") or "Bestie").strip()[:18] or "Bestie"
    avatar = str(data.get("avatar") or "mimi").strip()[:12]
    action = str(data.get("action") or "").strip()
    since_msg = _safe_int(data.get("since"), 0)
    since_react = _safe_int(data.get("since_react"), 0)

    if action == "leave":
        if cid:
            gr.leave_player(cid)
        return web.json_response({"ok": True})

    seat_idx = -1
    if cid:
        seat_idx, added = gr.touch_player(cid, name, avatar)
        if action == "join" and added:
            gr.add_chat("", f"{name} joined the table", is_sys=True)

    stale = _apply_game_action(gr, action, data, seat_idx, cid, name, avatar)
    return web.json_response(
        gr.to_payload(since_msg, since_react, stale=stale), headers={"Cache-Control": "no-store"}
    )


async def api_audio_get(request: web.Request) -> web.Response:
    room = rooms.get(request.match_info["room_id"])
    if not room:
        return web.Response(status=404, text="Room not found")
    return web.json_response(
        {
            "audio_index": room.audio_index,
            "audio_ver": room.audio_ver,
            "label": room.current_audio_label(),
            "switching": room.switching_audio,
            "tracks": [{"index": t["index"], "label": t["label"]} for t in room.audio_tracks],
        },
        headers={"Cache-Control": "no-store"},
    )


async def api_audio_post(request: web.Request) -> web.Response:
    room = rooms.get(request.match_info["room_id"])
    if not room:
        return web.Response(status=404, text="Room not found")
    try:
        data = await request.json()
    except Exception:
        return web.json_response({"ok": False, "error": "Invalid JSON"}, status=400)
    if not isinstance(data, dict):
        return web.json_response({"ok": False, "error": "Invalid request"}, status=400)

    idx = _parse_required_int(data.get("index", 0))
    if idx is None:
        return web.json_response({"ok": False, "error": "Invalid track index"}, status=400)
    actor = str(data.get("actor") or "Bestie").strip()[:18] or "Bestie"

    ok, msg = await switch_room_audio(room, idx, actor=actor)
    if not ok:
        return web.json_response({"ok": False, "error": msg}, status=400)
    return web.json_response(
        {
            "ok": True,
            "audio_index": room.audio_index,
            "audio_ver": room.audio_ver,
            "label": msg,
            "seq": room.seq,
            "position": round(room.live_position(), 3),
            "playing": room.playing,
        }
    )


async def api_list_rooms(_request: web.Request) -> web.Response:
    return web.json_response(
        {"free_disk": free_disk_gb(), "rooms": [r.to_dict() for r in reversed(list(rooms.values()))]},
        headers={"Cache-Control": "no-store"},
    )


async def api_delete_room(request: web.Request) -> web.Response:
    ok = await delete_room(request.match_info["room_id"])
    return web.json_response({"ok": True}) if ok else web.Response(status=404, text="Room not found")


async def api_upload_init(request: web.Request) -> web.Response:
    try:
        data = await request.json()
    except Exception:
        return web.Response(status=400, text="Invalid JSON")
    if not isinstance(data, dict):
        return web.Response(status=400, text="Invalid JSON object")

    filename = str(data.get("filename") or "movie.mp4").strip()
    size = _parse_required_int(data.get("size"))
    if size is None or size <= 0:
        return web.Response(status=400, text="Invalid file size")

    room_id = secrets.token_hex(4)
    await ensure_disk_space(size, keep_room_id=room_id)
    if free_disk_bytes() < size + (300 * 1024 * 1024):
        return web.Response(status=507, text=f"SSD space low (Free: {free_disk_gb()}).")

    raw_path = STORAGE_DIR / f"{room_id}.raw{safe_ext(filename)}"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(raw_path, os.O_RDWR | os.O_CREAT, 0o644)
    try:
        os.ftruncate(fd, size)
    finally:
        os.close(fd)

    rooms[room_id] = MovieRoom(
        room_id=room_id,
        title=Path(filename).name[:70],
        raw_path=raw_path,
        total_bytes=size,
        status="uploading",
        status_text="Uploading 0%",
    )
    return web.json_response({"room_id": room_id})


def _pwrite_chunk_sync(path: Path, offset: int, data: bytes) -> None:
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
    try:
        written = 0
        mv = memoryview(data)
        while written < len(data):
            n = os.pwrite(fd, mv[written:], offset + written)
            if n <= 0:
                raise OSError("Short disk write")
            written += n
    finally:
        os.close(fd)


async def api_upload_chunk(request: web.Request) -> web.Response:
    room = rooms.get(request.match_info["room_id"])
    if not room or room.status != "uploading":
        return web.Response(status=404, text="Upload session not found")
    offset = _parse_required_int(request.query.get("offset", "0"))
    if offset is None or offset < 0 or offset > room.total_bytes:
        return web.Response(status=400, text="Invalid offset")

    cur_off = offset
    async for part in request.content.iter_chunked(512 * 1024):
        if not part:
            continue
        remaining = room.total_bytes - cur_off
        if remaining <= 0:
            break
        chunk = part if len(part) <= remaining else part[:remaining]
        await asyncio.to_thread(_pwrite_chunk_sync, room.raw_path, cur_off, chunk)
        cur_off += len(chunk)
        room.done_bytes = max(room.done_bytes, min(cur_off, room.total_bytes))
    room.last_activity = time.monotonic()
    room.status_text = f"Uploading {room.progress_pct():.0f}%"
    return web.json_response({"ok": True, "done": room.done_bytes})


async def api_upload_finish(request: web.Request) -> web.Response:
    room = rooms.get(request.match_info["room_id"])
    if not room:
        return web.Response(status=404, text="Room not found")
    if room.status != "uploading":
        return web.json_response({"ok": True, "room_id": room.room_id})
    room.done_bytes = room.total_bytes
    room.status = "optimizing"
    room.status_text = "Optimizing..."
    room.last_activity = time.monotonic()
    room.task = asyncio.create_task(optimize_for_browser(room))
    return web.json_response({"ok": True, "room_id": room.room_id})


async def api_import_url(request: web.Request) -> web.Response:
    try:
        data = await request.json()
    except Exception:
        return web.Response(status=400, text="Invalid JSON")
    if not isinstance(data, dict):
        return web.Response(status=400, text="Invalid JSON object")

    raw_url = str(data.get("url") or "").strip()
    if not raw_url.startswith(("http://", "https://")):
        return web.Response(status=400, text="Valid http/https URL required")
    clean_url = normalize_direct_url(raw_url)
    title = clean_url.split("/")[-1].split("?")[0] or "Direct Movie.mp4"
    room_id = secrets.token_hex(4)
    room = MovieRoom(
        room_id=room_id,
        title=title[:70],
        raw_path=STORAGE_DIR / f"{room_id}.raw{safe_ext(title)}",
        status="downloading",
        status_text="Starting download...",
    )
    rooms[room_id] = room
    room.task = asyncio.create_task(download_http_to_storage(room, clean_url))
    return web.json_response({"ok": True, "room_id": room_id})


async def room_page_handler(request: web.Request) -> web.Response:
    room = rooms.get(request.match_info["room_id"])
    if not room:
        return web.Response(
            status=404,
            content_type="text/html",
            text=_status_page_html(
                "Room Not Found • Zubi",
                "ROOM NOT FOUND",
                "Movie Room Missing",
                "Ye movie delete ho chuki hai ya Zubi server restart hua hai.",
                "/",
                "Back to Zubi Home",
            ),
        )
    if room.status != "ready":
        return web.Response(
            status=200,
            content_type="text/html",
            text=_status_page_html(
                f"Preparing {room.title} • Zubi",
                "PREPARING COZY ROOM",
                room.title,
                room.status_text,
                "/",
                "Back to Rooms",
                refresh_sec=3,
                pct=room.progress_pct(),
            ),
        )
    p = room.playable_path()
    size_str = format_size(p.stat().st_size if p and p.exists() else room.total_bytes)
    page = (
        PLAYER_HTML.replace("__TITLE__", html.escape(room.title))
        .replace("__SIZE__", html.escape(size_str))
        .replace("__ROOM_ID__", html.escape(room.room_id))
    )
    return web.Response(text=page, content_type="text/html", headers={"Cache-Control": "no-store"})


def _pread_fd_sync(fd: int, start: int, length: int) -> bytes:
    return os.pread(fd, length, start)


async def media_file_handler(request: web.Request) -> web.StreamResponse:
    room = rooms.get(request.match_info["room_id"])
    if not room:
        return web.Response(status=404, text="Movie not found")

    raw_a = request.query.get("a")
    track_idx = int(raw_a) if (raw_a and raw_a.isdigit()) else None
    path = room.playable_path(track_idx=track_idx)
    if not path or not path.exists():
        return web.Response(status=404, text="Movie not ready")

    file_size = path.stat().st_size
    mime = "video/webm" if path.suffix.lower() == ".webm" else "video/mp4"

    if request.method == "HEAD":
        return web.Response(
            status=200,
            headers={
                "Content-Type": mime,
                "Accept-Ranges": "bytes",
                "Content-Length": str(file_size),
                "Cache-Control": "public, max-age=3600",
            },
        )

    range_header = request.headers.get("Range")
    if not range_header:
        resp = web.StreamResponse(
            status=200,
            headers={
                "Content-Type": mime,
                "Accept-Ranges": "bytes",
                "Content-Length": str(file_size),
                "Cache-Control": "public, max-age=3600",
            },
        )
        start, total_len = 0, file_size
    else:
        m = re.match(r"bytes=(\d+)-(\d*)", range_header)
        if not m:
            return web.Response(status=416, headers={"Content-Range": f"bytes */{file_size}"})
        start = int(m.group(1))
        req_end = min(int(m.group(2)), file_size - 1) if m.group(2) else (file_size - 1)
        if start >= file_size or start > req_end:
            return web.Response(status=416, headers={"Content-Range": f"bytes */{file_size}"})
        end = min(req_end, start + STREAM_RANGE_CAP - 1)
        total_len = end - start + 1
        resp = web.StreamResponse(
            status=206,
            headers={
                "Content-Type": mime,
                "Accept-Ranges": "bytes",
                "Content-Range": f"bytes {start}-{end}/{file_size}",
                "Content-Length": str(total_len),
                "Cache-Control": "public, max-age=3600",
            },
        )

    await resp.prepare(request)
    fd = os.open(path, os.O_RDONLY)
    try:
        cur = start
        remaining = total_len
        while remaining > 0:
            to_read = min(STREAM_WRITE_SIZE, remaining)
            chunk = await asyncio.to_thread(_pread_fd_sync, fd, cur, to_read)
            if not chunk:
                break
            await resp.write(chunk)
            cur += len(chunk)
            remaining -= len(chunk)
    except Exception:
        pass
    finally:
        with suppress(OSError):
            os.close(fd)
    return resp


def _room_sync_payload(room: MovieRoom, since_msg: int = 0, since_react: int = 0) -> dict:
    return {
        "playing": room.playing,
        "position": round(room.live_position(), 3),
        "duration": round(room.duration, 2),
        "rate": room.rate,
        "seq": room.seq,
        "last_action": room.last_action,
        "last_actor": room.last_actor,
        "last_sender": room.last_sender,
        "audio_index": room.audio_index,
        "audio_ver": room.audio_ver,
        "audio_label": room.current_audio_label(),
        "switching_audio": room.switching_audio,
        "audio_tracks": [{"index": t["index"], "label": t["label"]} for t in room.audio_tracks],
        "viewers": room.viewer_objects(),
        "messages": [m for m in room.chat_history if m["id"] > since_msg],
        "reactions": [r for r in room.reactions if r["id"] > since_react],
    }


async def api_sync_get(request: web.Request) -> web.Response:
    room = rooms.get(request.match_info["room_id"])
    if not room:
        return web.Response(status=404, text="Room not found")
    cid = (request.query.get("cid") or "").strip()[:16]
    name = (request.query.get("name") or "Bestie").strip()[:18] or "Bestie"
    avatar = (request.query.get("avatar") or "mimi").strip()[:12]
    speaking = request.query.get("speaking", "0") == "1"
    since_msg = _safe_int(request.query.get("since"), 0)
    since_react = _safe_int(request.query.get("since_react"), 0)
    if cid:
        room.viewers[cid] = {
            "name": name,
            "avatar": avatar,
            "speaking": speaking,
            "seen": time.monotonic(),
        }
        room.last_activity = time.monotonic()
    return web.json_response(
        _room_sync_payload(room, since_msg, since_react), headers={"Cache-Control": "no-store"}
    )


async def api_sync_post(request: web.Request) -> web.Response:
    room = rooms.get(request.match_info["room_id"])
    if not room:
        return web.Response(status=404, text="Room not found")
    try:
        data = await request.json()
    except Exception:
        return web.Response(status=400, text="Invalid JSON")
    if not isinstance(data, dict):
        return web.Response(status=400, text="Invalid JSON object")

    cid = str(data.get("cid") or "").strip()[:16]
    name = str(data.get("name") or "Bestie").strip()[:18] or "Bestie"
    avatar = str(data.get("avatar") or "mimi").strip()[:12]
    speaking = bool(data.get("speaking", False))
    action = str(data.get("action") or "").strip()
    since_msg = _safe_int(data.get("since"), 0)
    since_react = _safe_int(data.get("since_react"), 0)

    if action == "leave":
        if cid in room.viewers:
            left = room.viewers.pop(cid)["name"]
            room.add_chat("", f"{left} left the cozy room", is_sys=True)
            if room.playing and not room.viewers:
                room.position = room.live_position()
                room.playing = False
                room.updated_at = time.monotonic()
        return web.json_response({"ok": True})

    if cid:
        was_here = cid in room.viewers
        room.viewers[cid] = {
            "name": name,
            "avatar": avatar,
            "speaking": speaking,
            "seen": time.monotonic(),
        }
        room.last_activity = time.monotonic()
        if action == "join" and not was_here:
            room.add_chat("", f"{name} joined the cozy room", is_sys=True)

    if action in ("play", "pause", "seek"):
        try:
            raw_pos = float(data.get("position", room.live_position()))
        except (ValueError, TypeError):
            raw_pos = room.live_position()
        room.position = room.clamp_pos(raw_pos)
        room.updated_at = time.monotonic()
        if action == "play":
            room.playing = True
        elif action == "pause":
            room.playing = False
        elif "playing" in data:
            room.playing = bool(data["playing"])
        room.seq += 1
        room.last_action = action
        room.last_actor = name
        room.last_sender = cid
    elif action == "chat":
        txt = str(data.get("text") or "").strip()[:250]
        if txt:
            room.add_chat(name, txt, avatar=avatar, is_sys=False)
    elif action == "react":
        stk = str(data.get("sticker") or "").strip()[:20]
        if stk:
            room.add_reaction(stk, cid)

    return web.json_response(
        _room_sync_payload(room, since_msg, since_react), headers={"Cache-Control": "no-store"}
    )


async def start_web_server() -> web.AppRunner:
    app = web.Application(client_max_size=UPLOAD_CHUNK_LIMIT_MB * 1024 * 1024)
    app.router.add_get("/", home_page_handler)
    app.router.add_get("/room/{room_id}", room_page_handler)
    app.router.add_get("/media/{room_id}", media_file_handler)
    app.router.add_get("/api/rooms", api_list_rooms)
    app.router.add_delete("/api/rooms/{room_id}", api_delete_room)
    app.router.add_post("/api/upload/init", api_upload_init)
    app.router.add_post("/api/upload/chunk/{room_id}", api_upload_chunk)
    app.router.add_post("/api/upload/finish/{room_id}", api_upload_finish)
    app.router.add_post("/api/import_url", api_import_url)
    app.router.add_get("/api/sync/{room_id}", api_sync_get)
    app.router.add_post("/api/sync/{room_id}", api_sync_post)
    app.router.add_get("/api/audio/{room_id}", api_audio_get)
    app.router.add_post("/api/audio/{room_id}", api_audio_post)
    app.router.add_get("/games", games_lobby_handler)
    app.router.add_get("/game/{game_id}", game_room_page_handler)
    app.router.add_get("/api/games", api_list_games)
    app.router.add_post("/api/games/create", api_create_game)
    app.router.add_delete("/api/games/{game_id}", api_delete_game)
    app.router.add_get("/api/games/{game_id}/sync", api_game_sync_get)
    app.router.add_post("/api/games/{game_id}/sync", api_game_sync_post)

    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", SERVER_PORT)
    await site.start()
    return runner