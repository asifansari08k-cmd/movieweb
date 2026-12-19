import asyncio
import math
import re
import secrets
import shutil
import time
from collections import OrderedDict
from contextlib import suppress
from dataclasses import dataclass, field
from pathlib import Path

from config import (
    GAME_ONLINE_TTL_SEC,
    GAME_SEAT_EXPIRE_SEC,
    MIN_FREE_DISK_MB,
    STORAGE_DIR,
    VIEWER_TTL_SEC,
)

GAME_META = {
    "ludo": ("Ludo", "🎲", 4),
    "chess": ("Chess", "♟️", 2),
    "carrom": ("Carrom", "🎯", 2),
    "snakes": ("Saanp Seedhi", "🐍", 4),
    "c4": ("Connect 4", "🔴", 2),
    "ttt": ("Tic-Tac-Toe", "⭕", 2),
}


def parse_tg_link(url: str):
    private = re.search(r"t\.me/c/(\d+)/(\d+)", url)
    if private:
        return int(f"-100{private.group(1)}"), int(private.group(2))
    public = re.search(r"t\.me/([a-zA-Z0-9_]+)/(\d+)", url)
    if public:
        return public.group(1), int(public.group(2))
    return None, None


def normalize_direct_url(url: str) -> str:
    pd = re.match(r"https?://(?:www\.)?pixeldrain\.com/u/([a-zA-Z0-9]+)", url)
    return f"https://pixeldrain.com/api/file/{pd.group(1)}" if pd else url


def safe_ext(filename: str | None) -> str:
    if filename:
        ext = Path(filename).suffix.lower()
        if ext in (".mp4", ".mkv", ".webm", ".mov", ".m4v", ".avi", ".ts"):
            return ext
    return ".mp4"


def parse_movie_title(raw: str | None) -> tuple[str, str]:
    clean = re.sub(r"\.(mp4|mkv|webm|mov|m4v|avi|ts)$", "", raw or "", flags=re.I)
    clean = re.sub(r"[._-]+", " ", clean).strip()
    q_match = re.search(r"\b(2160p|4K|1080p|720p|480p)\b", clean, flags=re.I)
    y_match = re.search(r"\b(19\d{2}|20\d{2})\b", clean)
    title = re.split(
        r"\b(19\d{2}|20\d{2}|2160p|4K|1080p|720p|480p|Hindi|Dual|BluRay|WEB-DL|WEBRip|HDRip|x264|x265|HEVC)\b",
        clean,
        maxsplit=1,
        flags=re.I,
    )[0].strip()
    if not title:
        title = clean[:40] or "Cozy Movie"
    display = f"{title} ({y_match.group(1)})" if y_match else title
    quality = q_match.group(1).upper() if q_match else "HD"
    return display[:70], quality


def format_size(num_bytes: int | None) -> str:
    if not num_bytes:
        return "0 MB"
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} TB"


def format_uptime(seconds: int) -> str:
    hrs, rem = divmod(seconds, 3600)
    mins, secs = divmod(rem, 60)
    return f"{hrs:02d}:{mins:02d}:{secs:02d}"


def free_disk_bytes() -> int:
    try:
        return shutil.disk_usage(STORAGE_DIR).free
    except Exception:
        return 0


def free_disk_gb() -> str:
    fb = free_disk_bytes()
    return f"{fb / (1024 * 1024 * 1024):.1f} GB" if fb else "N/A"


def initial_game_state(gtype: str, first_turn: int = 0) -> dict:
    if gtype == "ttt":
        return {
            "board": [None] * 9,
            "turn": first_turn,
            "firstTurn": first_turn,
            "winner": None,
            "winLine": [],
            "scores": [0, 0],
            "round": 1,
            "anim": None,
        }
    if gtype == "c4":
        return {
            "board": [[None] * 7 for _ in range(6)],
            "turn": first_turn,
            "firstTurn": first_turn,
            "winner": None,
            "winCells": [],
            "scores": [0, 0],
            "round": 1,
            "anim": None,
        }
    if gtype == "snakes":
        return {
            "positions": [1, 1, 1, 1],
            "dice": 0,
            "turn": first_turn,
            "firstTurn": first_turn,
            "winner": None,
            "note": "Roll 6 for a bonus turn!",
            "anim": None,
        }
    if gtype == "ludo":
        return {
            "tokens": [[-1, -1, -1, -1] for _ in range(4)],
            "dice": 0,
            "phase": "roll",
            "turn": first_turn,
            "firstTurn": first_turn,
            "winner": None,
            "note": "Roll 6 to bring a pawn out!",
            "anim": None,
        }
    if gtype == "chess":
        board = [
            ["r", "n", "b", "q", "k", "b", "n", "r"],
            ["p"] * 8,
            [""] * 8,
            [""] * 8,
            [""] * 8,
            [""] * 8,
            ["P"] * 8,
            ["R", "N", "B", "Q", "K", "B", "N", "R"],
        ]
        return {
            "board": board,
            "turn": 0,
            "firstTurn": 0,
            "winner": None,
            "castling": {"K": True, "Q": True, "k": True, "q": True},
            "enPassant": None,
            "captured": {"w": [], "b": []},
            "timers": [300, 300],
            "inCheck": False,
            "lastMove": None,
            "drawOffer": None,
            "note": "White moves first",
            "anim": None,
        }
    if gtype == "carrom":
        coins = [{"id": 0, "t": "q", "x": 240.0, "y": 240.0, "r": 11, "pocketed": False}]
        cid = 1
        for i in range(6):
            ang = (i * math.pi) / 3
            coins.append(
                {
                    "id": cid,
                    "t": "w" if i % 2 == 0 else "b",
                    "x": round(240 + math.cos(ang) * 23, 1),
                    "y": round(240 + math.sin(ang) * 23, 1),
                    "r": 11,
                    "pocketed": False,
                }
            )
            cid += 1
        for i in range(12):
            ang = (i * math.pi) / 6
            coins.append(
                {
                    "id": cid,
                    "t": "w" if i % 2 == 0 else "b",
                    "x": round(240 + math.cos(ang) * 46, 1),
                    "y": round(240 + math.sin(ang) * 46, 1),
                    "r": 11,
                    "pocketed": False,
                }
            )
            cid += 1
        return {
            "coins": coins,
            "scores": [0, 0],
            "turn": first_turn,
            "firstTurn": first_turn,
            "winner": None,
            "queenPendingBy": None,
            "queenCovered": False,
            "note": "Pull striker back to shoot!",
            "lastShot": None,
        }
    return {"turn": 0, "winner": None}


@dataclass
class MovieRoom:
    room_id: str
    title: str
    raw_path: Path
    ready_path: Path | None = None
    total_bytes: int = 0
    done_bytes: int = 0
    duration: float = 0.0
    status: str = "uploading"
    status_text: str = "Starting..."
    created_at: float = field(default_factory=time.monotonic)
    last_activity: float = field(default_factory=time.monotonic)
    task: asyncio.Task | None = None
    v_codec: str = ""
    pix_fmt: str = ""
    audio_tracks: list[dict] = field(default_factory=list)
    audio_index: int = 0
    audio_ver: int = 1
    switching_audio: bool = False
    track_paths: dict[int, Path] = field(default_factory=dict)
    audio_lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    playing: bool = False
    position: float = 0.0
    updated_at: float = field(default_factory=time.monotonic)
    rate: float = 1.0
    seq: int = 0
    last_action: str = ""
    last_actor: str = ""
    last_sender: str = ""
    viewers: dict[str, dict] = field(default_factory=dict)
    chat_history: list[dict] = field(default_factory=list)
    msg_seq: int = 0
    reactions: list[dict] = field(default_factory=list)
    react_seq: int = 0
    rtc_signals: list[dict] = field(default_factory=list)
    rtc_seq: int = 0

    def clamp_pos(self, pos: float) -> float:
        if not math.isfinite(pos) or pos < 0.0:
            return 0.0
        if self.duration > 0.0:
            return min(pos, self.duration)
        return pos

    def live_position(self) -> float:
        if self.playing:
            pos = self.position + (time.monotonic() - self.updated_at) * self.rate
            if self.duration > 0.0 and pos >= self.duration:
                self.position = self.duration
                self.playing = False
                self.updated_at = time.monotonic()
                return self.duration
            return self.clamp_pos(pos)
        return self.clamp_pos(self.position)

    def prune_viewers(self) -> None:
        now = time.monotonic()
        stale = [cid for cid, v in self.viewers.items() if (now - v["seen"]) > VIEWER_TTL_SEC]
        for cid in stale:
            name = self.viewers.pop(cid)["name"]
            self.add_chat("", f"{name} left the cozy room", is_sys=True)
            self.add_rtc_signal(cid, "*", "bye", {})
        if self.playing and not self.viewers:
            self.position = self.live_position()
            self.playing = False
            self.updated_at = now

    def viewer_objects(self) -> list[dict]:
        self.prune_viewers()
        return [
            {
                "cid": cid,
                "name": v["name"],
                "avatar": v["avatar"],
                "speaking": bool(v.get("speaking", False)),
                "mic_on": bool(v.get("mic_on", False)),
            }
            for cid, v in self.viewers.items()
        ]

    def add_chat(self, name: str, text: str, avatar: str = "mimi", is_sys: bool = False) -> None:
        self.msg_seq += 1
        self.chat_history.append(
            {"id": self.msg_seq, "name": name, "avatar": avatar, "text": text, "sys": is_sys}
        )
        if len(self.chat_history) > 80:
            del self.chat_history[:-80]

    def add_reaction(self, sticker: str, sender: str) -> None:
        self.react_seq += 1
        self.reactions.append({"id": self.react_seq, "sticker": sticker, "sender": sender})
        if len(self.reactions) > 40:
            del self.reactions[:-40]

    def add_rtc_signal(self, sender: str, target: str, kind: str, data) -> None:
        self.rtc_seq += 1
        now = time.monotonic()
        self.rtc_signals.append(
            {
                "id": self.rtc_seq,
                "from": sender,
                "to": target or "*",
                "kind": kind,
                "data": data,
                "ts": now,
            }
        )
        if len(self.rtc_signals) > 160:
            del self.rtc_signals[:-160]

    def get_rtc_signals(self, cid: str, since_rtc: int = 0) -> list[dict]:
        now = time.monotonic()
        if self.rtc_signals and (now - self.rtc_signals[0]["ts"]) > 60.0:
            self.rtc_signals = [s for s in self.rtc_signals if (now - s["ts"]) <= 60.0]
        if not cid:
            return []
        return [
            {"id": s["id"], "from": s["from"], "to": s["to"], "kind": s["kind"], "data": s["data"]}
            for s in self.rtc_signals
            if s["id"] > since_rtc and s["from"] != cid and s["to"] in (cid, "*")
        ]

    def current_audio_label(self) -> str:
        if 0 <= self.audio_index < len(self.audio_tracks):
            return self.audio_tracks[self.audio_index]["label"]
        return "Default"

    def playable_path(self, track_idx: int | None = None) -> Path | None:
        idx = self.audio_index if track_idx is None else track_idx
        tp = self.track_paths.get(idx)
        if tp and tp.exists():
            return tp
        if self.ready_path and self.ready_path.exists():
            return self.ready_path
        if self.status == "ready" and self.raw_path.exists():
            return self.raw_path
        return None

    def progress_pct(self) -> float:
        if self.status == "ready":
            return 100.0
        if self.total_bytes > 0:
            return min(99.9, (self.done_bytes / self.total_bytes) * 100.0)
        return 0.0

    def to_dict(self) -> dict:
        p = self.playable_path()
        size_b = p.stat().st_size if p and p.exists() else (self.total_bytes or self.done_bytes)
        self.prune_viewers()
        display_title, quality = parse_movie_title(self.title)
        return {
            "room_id": self.room_id,
            "title": self.title,
            "display_title": display_title,
            "quality": quality,
            "status": self.status,
            "status_text": self.status_text,
            "progress": round(self.progress_pct(), 1),
            "size_str": format_size(size_b),
            "viewers": len(self.viewers),
            "audio_tracks": len(self.audio_tracks),
            "audio_label": self.current_audio_label(),
        }


@dataclass
class GameRoom:
    game_id: str
    gtype: str
    title: str
    emoji: str
    max_players: int
    state: dict
    created_at: float = field(default_factory=time.monotonic)
    last_activity: float = field(default_factory=time.monotonic)
    seq: int = 1
    anim_seq: int = 0
    seats: list[dict | None] = field(default_factory=list)
    chat: list[dict] = field(default_factory=list)
    msg_seq: int = 0
    reactions: list[dict] = field(default_factory=list)
    react_seq: int = 0
    live_aim: dict | None = None

    def __post_init__(self) -> None:
        if not self.seats:
            self.seats = [None] * self.max_players

    def refresh_online(self) -> None:
        now = time.monotonic()
        for i, s in enumerate(self.seats):
            if s is None:
                continue
            age = now - s["seen"]
            s["online"] = age <= GAME_ONLINE_TTL_SEC
            if self.seq <= 1 and age > 45.0:
                self.seats[i] = None

    def find_seat(self, cid: str) -> int:
        for i, s in enumerate(self.seats):
            if s is not None and s["cid"] == cid:
                return i
        return -1

    def touch_player(self, cid: str, name: str, avatar: str) -> tuple[int, bool]:
        now = time.monotonic()
        self.last_activity = now
        self.refresh_online()

        existing = self.find_seat(cid)
        if existing >= 0:
            self.seats[existing]["name"] = name
            self.seats[existing]["avatar"] = avatar
            self.seats[existing]["seen"] = now
            self.seats[existing]["online"] = True
            return existing, False

        for i, s in enumerate(self.seats):
            if s is None:
                self.seats[i] = {
                    "cid": cid,
                    "name": name,
                    "avatar": avatar,
                    "seen": now,
                    "online": True,
                }
                return i, True

        for i, s in enumerate(self.seats):
            if s is not None and (now - s["seen"]) > GAME_SEAT_EXPIRE_SEC:
                self.seats[i] = {
                    "cid": cid,
                    "name": name,
                    "avatar": avatar,
                    "seen": now,
                    "online": True,
                }
                return i, True

        return -1, False

    def leave_player(self, cid: str) -> None:
        idx = self.find_seat(cid)
        if idx >= 0 and self.seats[idx] is not None:
            name = self.seats[idx]["name"]
            if self.seq <= 1:
                self.seats[idx] = None
            else:
                self.seats[idx]["online"] = False
                self.seats[idx]["seen"] = time.monotonic() - GAME_ONLINE_TTL_SEC - 1.0
            self.add_chat("", f"{name} left the table", is_sys=True)

    def seated_list(self) -> list[dict]:
        self.refresh_online()
        out = []
        for idx, s in enumerate(self.seats):
            if s is not None:
                out.append(
                    {
                        "seat": idx,
                        "cid": s["cid"],
                        "name": s["name"],
                        "avatar": s["avatar"],
                        "online": s["online"],
                    }
                )
        return out

    def occupied_seats(self) -> list[int]:
        self.refresh_online()
        return [idx for idx, s in enumerate(self.seats) if s is not None]

    def set_live_aim(self, seat: int, cid: str, aim: dict) -> None:
        try:
            sx = max(90.0, min(390.0, float(aim.get("sx", 240.0))))
            sy = max(60.0, min(420.0, float(aim.get("sy", 393.0))))
            dx = max(-200.0, min(680.0, float(aim.get("dx", sx))))
            dy = max(-200.0, min(680.0, float(aim.get("dy", sy))))
        except (ValueError, TypeError):
            return
        self.live_aim = {
            "seat": seat,
            "cid": cid,
            "sx": round(sx, 1),
            "sy": round(sy, 1),
            "dx": round(dx, 1),
            "dy": round(dy, 1),
            "pulling": bool(aim.get("pulling", False)),
            "ts": time.monotonic(),
        }
        self.last_activity = time.monotonic()

    def active_live_aim(self) -> dict | None:
        if not self.live_aim:
            return None
        if (time.monotonic() - self.live_aim["ts"]) > 4.5:
            self.live_aim = None
            return None
        return {
            "seat": self.live_aim["seat"],
            "cid": self.live_aim["cid"],
            "sx": self.live_aim["sx"],
            "sy": self.live_aim["sy"],
            "dx": self.live_aim["dx"],
            "dy": self.live_aim["dy"],
            "pulling": self.live_aim["pulling"],
        }

    def stamp_state(self, new_state: dict) -> None:
        if isinstance(new_state.get("anim"), dict):
            self.anim_seq += 1
            new_state["anim"]["id"] = self.anim_seq
        if isinstance(new_state.get("lastShot"), dict):
            self.anim_seq += 1
            new_state["lastShot"]["id"] = self.anim_seq
        self.live_aim = None
        self.state = new_state
        self.seq += 1
        self.last_activity = time.monotonic()

    def reset_game(self, actor: str) -> None:
        old_state = self.state if isinstance(self.state, dict) else {}
        old_scores = old_state.get("scores")
        old_first = int(old_state.get("firstTurn") or 0)
        old_round = int(old_state.get("round") or 1)
        if self.gtype in ("ttt", "c4", "carrom"):
            next_first = 1 - (old_first % 2)
        elif self.gtype in ("ludo", "snakes"):
            occ = self.occupied_seats()
            next_first = occ[0] if occ else 0
        else:
            next_first = 0
        new_state = initial_game_state(self.gtype, first_turn=next_first)
        if old_scores and "scores" in new_state:
            new_state["scores"] = list(old_scores)
        if "round" in new_state:
            new_state["round"] = old_round + 1
        now = time.monotonic()
        for i, s in enumerate(self.seats):
            if s is not None and (now - s["seen"]) > 120.0:
                self.seats[i] = None
        self.live_aim = None
        self.state = new_state
        self.seq += 1
        self.anim_seq += 1
        self.last_activity = now
        self.add_chat("", f"{actor} started a rematch ✨", is_sys=True)

    def add_chat(self, name: str, text: str, avatar: str = "mimi", is_sys: bool = False) -> None:
        self.msg_seq += 1
        self.chat.append(
            {"id": self.msg_seq, "name": name, "avatar": avatar, "text": text, "sys": is_sys}
        )
        if len(self.chat) > 60:
            del self.chat[:-60]

    def add_reaction(self, sticker: str, sender: str) -> None:
        self.react_seq += 1
        self.reactions.append({"id": self.react_seq, "sticker": sticker, "sender": sender})
        if len(self.reactions) > 40:
            del self.reactions[:-40]

    def to_payload(self, since_msg: int = 0, since_react: int = 0, stale: bool = False) -> dict:
        return {
            "seq": self.seq,
            "anim_seq": self.anim_seq,
            "stale": stale,
            "state": self.state,
            "live_aim": self.active_live_aim(),
            "players": self.seated_list(),
            "messages": [m for m in self.chat if m["id"] > since_msg],
            "reactions": [r for r in self.reactions if r["id"] > since_react],
        }

    def summary(self) -> dict:
        plist = self.seated_list()
        online_cnt = sum(1 for p in plist if p["online"])
        return {
            "game_id": self.game_id,
            "type": self.gtype,
            "title": self.title,
            "emoji": self.emoji,
            "max_players": self.max_players,
            "players": online_cnt,
            "online_count": online_cnt,
            "occupied_count": len(plist),
            "active_seats": [p["seat"] for p in plist],
            "player_names": [p["name"] for p in plist],
        }


rooms: OrderedDict[str, MovieRoom] = OrderedDict()
game_rooms: OrderedDict[str, GameRoom] = OrderedDict()


def create_game_room(gtype: str) -> GameRoom:
    if gtype not in GAME_META:
        gtype = "ludo"
    title, emoji, max_p = GAME_META[gtype]
    gid = secrets.token_hex(3)
    gr = GameRoom(
        game_id=gid,
        gtype=gtype,
        title=title,
        emoji=emoji,
        max_players=max_p,
        state=initial_game_state(gtype, first_turn=0),
    )
    game_rooms[gid] = gr
    while len(game_rooms) > 15:
        game_rooms.popitem(last=False)
    return gr


async def delete_room(room_id: str) -> bool:
    room = rooms.pop(room_id, None)
    if not room:
        return False
    if room.task and not room.task.done():
        room.task.cancel()
        with suppress(asyncio.CancelledError):
            await room.task
    paths = [room.raw_path, room.ready_path, *room.track_paths.values()]
    for p in paths:
        if p:
            with suppress(FileNotFoundError, OSError):
                p.unlink()
    for tmp in STORAGE_DIR.glob(f"{room.room_id}.*.tmp.mp4"):
        with suppress(FileNotFoundError, OSError):
            tmp.unlink()
    return True


async def ensure_disk_space(needed_bytes: int, keep_room_id: str | None = None) -> None:
    min_free = (MIN_FREE_DISK_MB * 1024 * 1024) + max(0, needed_bytes)
    if free_disk_bytes() >= min_free:
        return
    now = time.monotonic()
    for rid in list(rooms.keys()):
        if free_disk_bytes() >= min_free:
            break
        if rid == keep_room_id:
            continue
        r = rooms.get(rid)
        if not r:
            continue
        r.prune_viewers()
        abandoned_upload = r.status == "uploading" and (now - r.last_activity) > 900.0
        if (len(r.viewers) == 0 and r.status in ("ready", "error")) or abandoned_upload:
            await delete_room(rid)