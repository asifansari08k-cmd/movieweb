import asyncio
import json
import math
import os
import traceback
from collections.abc import Callable
from contextlib import suppress
from pathlib import Path

import aiohttp
from pyrogram import Client
from pyrogram.errors import FloodWait
from pyrogram.types import Message

from config import CHUNK_TIMEOUT, STORAGE_DIR
from models import MovieRoom, ensure_disk_space, format_size, free_disk_bytes

LANG_MAP = {
    "hin": "Hindi", "hi": "Hindi",
    "eng": "English", "en": "English",
    "tam": "Tamil", "ta": "Tamil",
    "tel": "Telugu", "te": "Telugu",
    "mal": "Malayalam", "ml": "Malayalam",
    "kan": "Kannada", "kn": "Kannada",
    "ben": "Bengali", "bn": "Bengali",
    "mar": "Marathi", "mr": "Marathi",
    "pun": "Punjabi", "pa": "Punjabi",
    "urd": "Urdu", "ur": "Urdu",
    "jpn": "Japanese", "ja": "Japanese",
    "kor": "Korean", "ko": "Korean",
    "spa": "Spanish", "es": "Spanish",
    "fre": "French", "fra": "French", "fr": "French",
    "und": "Audio",
}


def _safe_escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


async def probe_media_info(path: Path) -> dict:
    proc = await asyncio.create_subprocess_exec(
        "ffprobe", "-v", "quiet", "-print_format", "json",
        "-show_streams", "-show_format", str(path),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=20.0)
    except asyncio.TimeoutError:
        with suppress(ProcessLookupError):
            proc.kill()
        with suppress(Exception):
            await proc.wait()
        return {"v_codec": "", "pix_fmt": "", "duration": 0.0, "audio_tracks": []}
    except asyncio.CancelledError:
        with suppress(ProcessLookupError):
            proc.kill()
        with suppress(Exception):
            await proc.wait()
        raise

    if proc.returncode != 0 or not stdout:
        return {"v_codec": "", "pix_fmt": "", "duration": 0.0, "audio_tracks": []}
    try:
        data = json.loads(stdout.decode("utf-8", errors="ignore"))
    except json.JSONDecodeError:
        return {"v_codec": "", "pix_fmt": "", "duration": 0.0, "audio_tracks": []}

    streams = data.get("streams", [])
    fmt = data.get("format") or {}
    dur = 0.0
    if fmt.get("duration"):
        with suppress(ValueError, TypeError):
            d_val = float(fmt["duration"])
            if math.isfinite(d_val) and d_val > 0:
                dur = d_val

    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]

    tracks = []
    for idx, s in enumerate(a_streams):
        tags = s.get("tags") or {}
        raw_lang = (tags.get("language") or "").strip().lower()
        lang_name = LANG_MAP.get(raw_lang, raw_lang.upper() if raw_lang else "")
        title = (tags.get("title") or "").strip()
        codec = (s.get("codec_name") or "").lower()
        ch = int(s.get("channels") or 2)
        ch_lbl = "5.1" if ch >= 6 else ("Stereo" if ch == 2 else f"{ch}ch")

        if title and lang_name and lang_name.lower() not in title.lower():
            base_lbl = f"{lang_name} • {title[:18]}"
        elif title:
            base_lbl = title[:24]
        elif lang_name and lang_name != "Audio":
            base_lbl = lang_name
        else:
            base_lbl = f"Track {idx + 1}"

        tracks.append(
            {"index": idx, "label": f"{base_lbl} ({ch_lbl})", "codec": codec, "channels": ch}
        )

    return {
        "v_codec": (v or {}).get("codec_name", ""),
        "pix_fmt": (v or {}).get("pix_fmt", ""),
        "duration": dur,
        "audio_tracks": tracks,
    }


async def build_track_mp4(room: MovieRoom, track_idx: int) -> Path:
    existing = room.track_paths.get(track_idx)
    if existing and existing.exists():
        return existing

    if not room.raw_path.exists():
        if room.ready_path and room.ready_path.exists():
            return room.ready_path
        raise FileNotFoundError("Original source file disk par nahi hai.")

    ext = room.raw_path.suffix.lower()
    is_h264 = room.v_codec == "h264" and room.pix_fmt in ("yuv420p", "yuvj420p", "")
    track_meta = room.audio_tracks[track_idx] if track_idx < len(room.audio_tracks) else {}
    a_codec = track_meta.get("codec", "")
    a_ch = int(track_meta.get("channels") or 2)
    is_stereo_ok = a_codec in ("aac", "mp3", "") and a_ch <= 2

    if len(room.audio_tracks) <= 1 and ext in (".mp4", ".m4v") and is_h264 and is_stereo_ok:
        room.track_paths[track_idx] = room.raw_path
        return room.raw_path

    raw_size = room.raw_path.stat().st_size
    if free_disk_bytes() < raw_size + (400 * 1024 * 1024):
        await ensure_disk_space(raw_size + (400 * 1024 * 1024), keep_room_id=room.room_id)
    if free_disk_bytes() < raw_size + (300 * 1024 * 1024):
        room.track_paths[track_idx] = room.raw_path
        return room.raw_path

    tmp_out = STORAGE_DIR / f"{room.room_id}.t{track_idx}.tmp.mp4"
    final_out = STORAGE_DIR / f"{room.room_id}.t{track_idx}.mp4"
    audio_map = f"0:a:{track_idx}?"

    if is_h264:
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-fflags", "+genpts+discardcorrupt",
            "-err_detect", "ignore_err",
            "-i", str(room.raw_path),
            "-map", "0:v:0", "-map", audio_map,
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000",
            "-af", "aresample=async=1:first_pts=0",
            "-avoid_negative_ts", "make_zero",
            "-video_track_timescale", "90000",
            "-max_muxing_queue_size", "4096",
            "-movflags", "+faststart",
            str(tmp_out),
        ]
    else:
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-fflags", "+genpts+discardcorrupt",
            "-err_detect", "ignore_err",
            "-i", str(room.raw_path),
            "-map", "0:v:0", "-map", audio_map,
            "-vf", "scale=-2:'min(1080,trunc(ih/2)*2)'",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
            "-pix_fmt", "yuv420p", "-threads", "4",
            "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-ar", "48000",
            "-af", "aresample=async=1:first_pts=0",
            "-avoid_negative_ts", "make_zero",
            "-max_muxing_queue_size", "4096",
            "-movflags", "+faststart",
            str(tmp_out),
        ]

    proc = await asyncio.create_subprocess_exec(
        *cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE
    )
    try:
        await proc.communicate()
    except asyncio.CancelledError:
        with suppress(ProcessLookupError):
            proc.kill()
        with suppress(Exception):
            await proc.wait()
        with suppress(FileNotFoundError, OSError):
            tmp_out.unlink()
        raise

    if proc.returncode == 0 and tmp_out.exists() and tmp_out.stat().st_size > 0:
        os.replace(tmp_out, final_out)
        room.track_paths[track_idx] = final_out
        return final_out

    with suppress(FileNotFoundError, OSError):
        tmp_out.unlink()
    room.track_paths[track_idx] = room.raw_path
    return room.raw_path


async def optimize_for_browser(
    room: MovieRoom,
    notify_msg: Message | None = None,
    on_ready_cb: Callable[[MovieRoom], tuple] | None = None,
) -> None:
    try:
        if not room.raw_path.exists():
            room.status = "error"
            room.status_text = "File save nahi hui."
            return

        room.status = "optimizing"
        room.status_text = "Detecting video & audio tracks..."
        info = await probe_media_info(room.raw_path)
        room.v_codec = info["v_codec"]
        room.pix_fmt = info["pix_fmt"]
        room.duration = info["duration"]
        room.audio_tracks = info["audio_tracks"]
        room.audio_index = 0

        track_cnt = len(room.audio_tracks)
        room.status_text = (
            f"Fixing MP4 ({track_cnt} audio tracks found)..."
            if track_cnt > 1
            else "Preparing browser MP4..."
        )

        async with room.audio_lock:
            out_path = await build_track_mp4(room, 0)
            room.ready_path = out_path
            room.total_bytes = out_path.stat().st_size
            room.done_bytes = room.total_bytes
            room.last_activity = asyncio.get_running_loop().time()

            if track_cnt <= 1 and out_path != room.raw_path:
                with suppress(FileNotFoundError, OSError):
                    room.raw_path.unlink()

            room.status = "ready"
            room.status_text = "Ready"

        if notify_msg and on_ready_cb:
            text, kb = on_ready_cb(room)
            with suppress(Exception):
                await notify_msg.edit(text, reply_markup=kb)
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        traceback.print_exc()
        room.status = "error"
        room.status_text = f"Error: {str(exc)[:80]}"
        if notify_msg:
            with suppress(Exception):
                await notify_msg.edit(
                    f"<b>▸ ᴇʀʀᴏʀ</b>\n<blockquote><code>{_safe_escape(room.status_text)}</code></blockquote>"
                )


async def switch_room_audio(
    room: MovieRoom, target_idx: int, actor: str = "Host"
) -> tuple[bool, str]:
    if not room.audio_tracks:
        return False, "Is movie me switch karne ke liye extra audio track nahi hai."
    if target_idx < 0 or target_idx >= len(room.audio_tracks):
        return False, f"1 se {len(room.audio_tracks)} ke beech track select karo."
    if target_idx == room.audio_index and target_idx in room.track_paths:
        return True, f"Already on {room.current_audio_label()}"

    async with room.audio_lock:
        room.switching_audio = True
        saved_pos = room.live_position()
        was_playing = room.playing
        room.position = saved_pos
        now_t = asyncio.get_running_loop().time()
        room.updated_at = now_t
        try:
            out_path = await build_track_mp4(room, target_idx)
            room.audio_index = target_idx
            room.ready_path = out_path
            room.audio_ver += 1
            room.position = saved_pos
            room.playing = was_playing
            room.updated_at = asyncio.get_running_loop().time()
            room.seq += 1
            room.last_action = "audio"
            room.last_actor = actor
            room.last_sender = ""
            room.add_chat(
                "", f"🔊 {actor} switched audio to {room.current_audio_label()}", is_sys=True
            )
            return True, room.current_audio_label()
        except Exception as exc:
            return False, str(exc)[:100]
        finally:
            room.switching_audio = False


async def download_tg_to_storage(
    bot: Client,
    room: MovieRoom,
    target_msg: Message,
    notify_msg: Message | None = None,
    on_ready_cb: Callable[[MovieRoom], tuple] | None = None,
) -> None:
    try:
        room.status = "downloading"
        room.status_text = "Downloading..."
        room.raw_path.parent.mkdir(parents=True, exist_ok=True)
        loop_time = asyncio.get_running_loop().time
        written, t0, last_edit = 0, loop_time(), loop_time()
        chunk_offset = 0
        with open(room.raw_path, "wb") as f:
            while True:
                gen = bot.stream_media(target_msg, offset=chunk_offset)
                ait = gen.__aiter__()
                finished = False
                try:
                    while True:
                        try:
                            chunk = await asyncio.wait_for(ait.__anext__(), timeout=CHUNK_TIMEOUT)
                        except StopAsyncIteration:
                            finished = True
                            break
                        if not chunk:
                            finished = True
                            break
                        await asyncio.to_thread(f.write, chunk)
                        written += len(chunk)
                        chunk_offset += 1
                        room.done_bytes = written
                        now = loop_time()
                        room.last_activity = now

                        if now - last_edit >= 3.0:
                            last_edit = now
                            spd = written / max(1.0, now - t0) / (1024 * 1024)
                            room.status_text = f"Downloading {room.progress_pct():.0f}% ({spd:.1f} MB/s)"
                            if notify_msg:
                                with suppress(Exception):
                                    await notify_msg.edit(
                                        "<b>🎀 sᴀᴠɪɴɢ ᴛᴏ ᴢᴜʙɪ sᴛᴏʀᴀɢᴇ...</b>\n"
                                        "<blockquote>"
                                        f"<b>◈ Movie :</b> <code>{_safe_escape(room.title)}</code>\n"
                                        f"<b>◈ Progress :</b> <code>{room.progress_pct():.1f}% ({format_size(written)} / {format_size(room.total_bytes)})</code>\n"
                                        f"<b>◈ Speed :</b> <code>{spd:.1f} MB/s</code>"
                                        "</blockquote>"
                                    )
                except FloodWait as fw:
                    wait_s = min(int(fw.value) + 1, 20)
                    room.status_text = f"TG rate limit, resuming in {wait_s}s..."
                    await asyncio.sleep(wait_s)
                    continue
                finally:
                    with suppress(Exception):
                        await ait.aclose()
                if finished:
                    break
        await optimize_for_browser(room, notify_msg=notify_msg, on_ready_cb=on_ready_cb)
    except asyncio.CancelledError:
        with suppress(FileNotFoundError, OSError):
            room.raw_path.unlink()
        raise
    except Exception as exc:
        with suppress(FileNotFoundError, OSError):
            room.raw_path.unlink()
        room.status = "error"
        room.status_text = f"TG Error: {str(exc)[:80]}"
        if notify_msg:
            with suppress(Exception):
                await notify_msg.edit(
                    f"<b>▸ ᴇʀʀᴏʀ</b>\n<blockquote><code>{_safe_escape(room.status_text)}</code></blockquote>"
                )


async def download_http_to_storage(
    room: MovieRoom,
    url: str,
    notify_msg: Message | None = None,
    on_ready_cb: Callable[[MovieRoom], tuple] | None = None,
) -> None:
    try:
        room.status = "downloading"
        room.status_text = "Connecting..."
        room.raw_path.parent.mkdir(parents=True, exist_ok=True)
        timeout = aiohttp.ClientTimeout(total=None, sock_connect=20, sock_read=30)
        loop_time = asyncio.get_running_loop().time
        t0 = last_edit = loop_time()
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, allow_redirects=True) as resp:
                if resp.status >= 400:
                    raise RuntimeError(f"HTTP {resp.status} from URL")
                cl = resp.headers.get("Content-Length")
                if cl and cl.isdigit():
                    room.total_bytes = int(cl)
                    await ensure_disk_space(room.total_bytes, keep_room_id=room.room_id)
                    if free_disk_bytes() < room.total_bytes + (300 * 1024 * 1024):
                        raise RuntimeError("SSD space low for this file size")
                written = 0
                with open(room.raw_path, "wb") as f:
                    async for chunk in resp.content.iter_chunked(512 * 1024):
                        if not chunk:
                            continue
                        await asyncio.to_thread(f.write, chunk)
                        written += len(chunk)
                        room.done_bytes = written
                        now = loop_time()
                        room.last_activity = now
                        if now - last_edit >= 2.0:
                            last_edit = now
                            spd = written / max(1.0, now - t0) / (1024 * 1024)
                            pct = f"{room.progress_pct():.0f}%" if room.total_bytes else format_size(written)
                            room.status_text = f"Downloading {pct} ({spd:.1f} MB/s)"
                            if notify_msg:
                                with suppress(Exception):
                                    await notify_msg.edit(
                                        "<b>🎀 sᴀᴠɪɴɢ ᴜʀʟ ᴛᴏ ᴢᴜʙɪ...</b>\n"
                                        f"<blockquote><code>{_safe_escape(room.title)}</code>\n<code>{_safe_escape(room.status_text)}</code></blockquote>"
                                    )
        await optimize_for_browser(room, notify_msg=notify_msg, on_ready_cb=on_ready_cb)
    except asyncio.CancelledError:
        with suppress(FileNotFoundError, OSError):
            room.raw_path.unlink()
        raise
    except Exception as exc:
        with suppress(FileNotFoundError, OSError):
            room.raw_path.unlink()
        room.status = "error"
        room.status_text = f"URL Error: {str(exc)[:80]}"
        if notify_msg:
            with suppress(Exception):
                await notify_msg.edit(
                    f"<b>▸ ᴜʀʟ ᴇʀʀᴏʀ</b>\n<blockquote><code>{_safe_escape(room.status_text)}</code></blockquote>"
                )