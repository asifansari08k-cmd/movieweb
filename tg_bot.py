import asyncio
import html
import os
import secrets
import threading
import time
from contextlib import suppress

from pyrogram import Client, enums, filters
from pyrogram.errors import MessageNotModified
from pyrogram.types import (
    BotCommand,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from config import (
    API_HASH,
    API_ID,
    BOT_TOKEN,
    GH_RUN_ID,
    STORAGE_DIR,
    get_public_base,
    is_owner,
    runtime,
)
from media import (
    download_http_to_storage,
    download_tg_to_storage,
    switch_room_audio,
)
from models import (
    MovieRoom,
    create_game_room,
    delete_room,
    ensure_disk_space,
    format_size,
    format_uptime,
    free_disk_bytes,
    free_disk_gb,
    game_rooms,
    normalize_direct_url,
    parse_tg_link,
    rooms,
    safe_ext,
)

bot = Client(
    "zubi_watch_party",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN,
    parse_mode=enums.ParseMode.HTML,
    max_concurrent_transmissions=4,
    in_memory=True,
)

_stop_event: asyncio.Event | None = None


def bind_stop_event(ev: asyncio.Event) -> None:
    global _stop_event
    _stop_event = ev


async def trigger_action_stop(delay: float = 1.2) -> None:
    await asyncio.sleep(delay)
    guard = threading.Timer(10.0, os._exit, args=(0,))
    guard.daemon = True
    guard.start()
    if _stop_event is not None:
        _stop_event.set()
    else:
        os._exit(0)


def build_main_menu_kb() -> InlineKeyboardMarkup:
    base = get_public_base()
    rows = []
    if base.startswith("https://"):
        rows.append(
            [
                InlineKeyboardButton("🎀 Open Zubi Website", url=base),
                InlineKeyboardButton("🎮 Games Arcade", url=f"{base}/games"),
            ]
        )
    rows.extend(
        [
            [
                InlineKeyboardButton("🎬 Movie Rooms", callback_data="zb_rooms"),
                InlineKeyboardButton("🎲 Create Game", callback_data="zb_newgame"),
            ],
            [
                InlineKeyboardButton("🕹 Active Games", callback_data="zb_games"),
                InlineKeyboardButton("📊 System Status", callback_data="zb_status"),
            ],
            [
                InlineKeyboardButton("🗑 Clear Storage", callback_data="zb_clear_ask"),
                InlineKeyboardButton("🌐 Domain Info", callback_data="zb_domain"),
            ],
            [
                InlineKeyboardButton("🛑 Stop / Restart Action", callback_data="zb_stop_ask"),
            ],
        ]
    )
    return InlineKeyboardMarkup(rows)


def render_main_menu_text() -> str:
    base = get_public_base()
    m_viewers = sum(len(r.viewer_objects()) for r in rooms.values())
    g_players = sum(sum(1 for p in g.seated_list() if p["online"]) for g in game_rooms.values())
    return (
        "<b>🎀 ᴢᴜʙɪ • ᴄᴏᴢʏ ᴍᴏᴠɪᴇ &amp; ɢᴀᴍᴇs ᴘᴀɴᴇʟ</b>\n"
        "<blockquote>"
        f"<b>◈ Website :</b> <code>{html.escape(base)}</code>\n"
        f"<b>◈ Free SSD :</b> <code>{free_disk_gb()}</code>\n"
        f"<b>◈ Movies :</b> <code>{len(rooms)} saved ({m_viewers} watching)</code>\n"
        f"<b>◈ Games :</b> <code>{len(game_rooms)} active ({g_players} playing)</code>"
        "</blockquote>\n"
        "<i>DM me seedha movie forward karo, ya niche buttons se sab kuch 1-tap me control karo!</i>"
    )


def render_rooms_panel() -> tuple[str, InlineKeyboardMarkup]:
    base = get_public_base()
    if not rooms:
        text = (
            "<b>🎬 ᴍᴏᴠɪᴇ ʀᴏᴏᴍs</b>\n"
            "<blockquote><code>Abhi koi movie saved nahi hai.\n"
            "DM me movie forward karo ya website se upload karo!</code></blockquote>"
        )
        return text, InlineKeyboardMarkup([[InlineKeyboardButton("◀️ Back", callback_data="zb_home")]])
    lines, rows = [], []
    for idx, r in enumerate(rooms.values(), 1):
        link = f"{base}/room/{r.room_id}"
        aud = f" • 🔊 {html.escape(r.current_audio_label())}" if len(r.audio_tracks) > 1 else ""
        lines.append(
            f"<b>{idx}.</b> <code>{html.escape(r.title[:30])}</code> "
            f"[{html.escape(r.status_text)}{aud}]\n"
            f"   └ <code>{html.escape(link)}</code>"
        )
        row = []
        if base.startswith("https://"):
            row.append(InlineKeyboardButton(f"▶ Open #{idx}", url=link))
        if len(r.audio_tracks) > 1:
            row.append(InlineKeyboardButton(f"🔊 Audio #{idx}", callback_data=f"zb_aud_{r.room_id}"))
        row.append(InlineKeyboardButton(f"🗑 #{idx}", callback_data=f"zb_delm_{r.room_id}"))
        rows.append(row)
    rows.append(
        [
            InlineKeyboardButton("↻ Refresh", callback_data="zb_rooms"),
            InlineKeyboardButton("◀️ Back", callback_data="zb_home"),
        ]
    )
    return (
        "<b>🎬 ᴀᴄᴛɪᴠᴇ ᴢᴜʙɪ ᴍᴏᴠɪᴇ ʀᴏᴏᴍs</b>\n<blockquote>" + "\n".join(lines) + "</blockquote>",
        InlineKeyboardMarkup(rows),
    )


def render_games_panel() -> tuple[str, InlineKeyboardMarkup]:
    base = get_public_base()
    if not game_rooms:
        text = (
            "<b>🕹 ᴀᴄᴛɪᴠᴇ ɢᴀᴍᴇ ʀᴏᴏᴍs</b>\n"
            "<blockquote><code>Abhi koi active game room nahi hai.</code></blockquote>"
        )
        kb = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("🎲 Create Game", callback_data="zb_newgame"),
                    InlineKeyboardButton("◀️ Back", callback_data="zb_home"),
                ]
            ]
        )
        return text, kb
    lines, rows = [], []
    for idx, g in enumerate(game_rooms.values(), 1):
        plist = g.seated_list()
        online_cnt = sum(1 for p in plist if p["online"])
        link = f"{base}/game/{g.game_id}"
        lines.append(
            f"<b>{idx}.</b> {g.emoji} <code>{html.escape(g.title)}</code> "
            f"({online_cnt} online • {len(plist)}/{g.max_players} seats)\n"
            f"   └ <code>{html.escape(link)}</code>"
        )
        r = []
        if base.startswith("https://"):
            r.append(InlineKeyboardButton(f"▶ Play #{idx}", url=link))
        r.append(InlineKeyboardButton(f"🗑 Del #{idx}", callback_data=f"zb_delg_{g.game_id}"))
        rows.append(r)
    rows.append(
        [
            InlineKeyboardButton("↻ Refresh", callback_data="zb_games"),
            InlineKeyboardButton("◀️ Back", callback_data="zb_home"),
        ]
    )
    return (
        "<b>🕹 ᴀᴄᴛɪᴠᴇ ɢᴀᴍᴇ ʀᴏᴏᴍs</b>\n<blockquote>" + "\n".join(lines) + "</blockquote>",
        InlineKeyboardMarkup(rows),
    )


def build_audio_menu(room: MovieRoom) -> tuple[str, InlineKeyboardMarkup]:
    lines, rows = [], []
    for t in room.audio_tracks:
        mark = "✅ " if t["index"] == room.audio_index else ""
        lines.append(f"<b>{t['index'] + 1}.</b> <code>{mark}{html.escape(t['label'])}</code>")
        rows.append(
            [
                InlineKeyboardButton(
                    f"{'✅ ' if t['index'] == room.audio_index else '🔊 '}{t['label']}",
                    callback_data=f"zb_seta_{room.room_id}_{t['index']}",
                )
            ]
        )
    if not lines:
        lines.append("<code>Is movie me sirf 1 default audio track hai.</code>")
    rows.append(
        [
            InlineKeyboardButton("◀️ Movie Rooms", callback_data="zb_rooms"),
            InlineKeyboardButton("📋 Panel", callback_data="zb_home"),
        ]
    )
    text = (
        f"<b>🔊 ᴀᴜᴅɪᴏ ᴛʀᴀᴄᴋs • {html.escape(room.title[:32])}</b>\n"
        "<blockquote>" + "\n".join(lines) + "</blockquote>\n"
        "<i>Kisi bhi track par tap karo — 5-12s me change hokar player me live switch ho jayega!</i>"
    )
    return text, InlineKeyboardMarkup(rows)


def build_room_reply(room: MovieRoom) -> tuple[str, InlineKeyboardMarkup]:
    base = get_public_base()
    link = f"{base}/room/{room.room_id}"
    audio_info = (
        f"{room.current_audio_label()} ({len(room.audio_tracks)} tracks)"
        if len(room.audio_tracks) > 1
        else room.current_audio_label()
    )
    text = (
        "<b>🎀 ᴢᴜʙɪ ᴄᴏᴢʏ ʀᴏᴏᴍ ʀᴇᴀᴅʏ</b>\n"
        "<blockquote>"
        f"<b>◈ Movie :</b> <code>{html.escape(room.title)}</code>\n"
        f"<b>◈ Size :</b> <code>{format_size(room.total_bytes)}</code>\n"
        f"<b>◈ Audio :</b> <code>{html.escape(audio_info)}</code>\n"
        f"<b>◈ Link :</b> <code>{html.escape(link)}</code>"
        "</blockquote>\n"
        "<i>Link dost ko bhej do — koi bhi play/pause, seek ya audio change karega toh dono ka sync chalega!</i>"
    )
    rows = []
    if base.startswith("https://"):
        rows.append([InlineKeyboardButton("🎀 Open Cozy Room", url=link)])
    if len(room.audio_tracks) > 1:
        rows.append([InlineKeyboardButton("🔊 Change Audio Track", callback_data=f"zb_aud_{room.room_id}")])
    if base.startswith("https://"):
        rows.append(
            [
                InlineKeyboardButton("🌐 Zubi Home", url=base),
                InlineKeyboardButton("🎮 Games", url=f"{base}/games"),
            ]
        )
    rows.append([InlineKeyboardButton("📋 Control Panel", callback_data="zb_home")])
    return text, InlineKeyboardMarkup(rows)


def _games_picker_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("🎲 Ludo", callback_data="zb_mk_ludo"),
                InlineKeyboardButton("♟️ Chess", callback_data="zb_mk_chess"),
            ],
            [
                InlineKeyboardButton("🎯 Carrom", callback_data="zb_mk_carrom"),
                InlineKeyboardButton("🐍 Saanp Seedhi", callback_data="zb_mk_snakes"),
            ],
            [
                InlineKeyboardButton("🔴 Connect 4", callback_data="zb_mk_c4"),
                InlineKeyboardButton("⭕ Tic-Tac-Toe", callback_data="zb_mk_ttt"),
            ],
            [InlineKeyboardButton("◀️ Back to Panel", callback_data="zb_home")],
        ]
    )


async def start_tg_save_job(target: Message, status_msg: Message) -> None:
    media = target.video or target.document
    if not media or not media.file_size:
        raise ValueError("Is message me koi valid MP4/MKV movie file nahi mili.")
    room_id = secrets.token_hex(4)
    await ensure_disk_space(media.file_size, keep_room_id=room_id)
    if free_disk_bytes() < media.file_size + (300 * 1024 * 1024):
        raise ValueError(f"SSD par jagah kam hai (Free: {free_disk_gb()}). Clear Storage dabao.")
    cap = (target.caption or "").strip()
    title = getattr(media, "file_name", None) or (cap.splitlines()[0] if cap else "Zubi Movie.mp4")
    room = MovieRoom(
        room_id=room_id,
        title=title[:70],
        raw_path=STORAGE_DIR / f"{room_id}.raw{safe_ext(title)}",
        total_bytes=media.file_size,
        status="downloading",
        status_text="Downloading...",
    )
    rooms[room_id] = room
    room.task = asyncio.create_task(
        download_tg_to_storage(
            bot, room, target, notify_msg=status_msg, on_ready_cb=build_room_reply
        )
    )


@bot.on_message(
    filters.command(["start", "menu", "help", "site", "web"], prefixes=["/", "!"], case_sensitive=False)
)
async def start_command(_, message: Message):
    await message.reply(render_main_menu_text(), reply_markup=build_main_menu_kb())


@bot.on_message(filters.command("audio", prefixes=["/", "!"], case_sensitive=False))
async def audio_command(_, message: Message):
    if not rooms:
        return await message.reply("<blockquote><code>Abhi Zubi me koi saved movie nahi hai.</code></blockquote>")
    room = next(reversed(rooms.values()))
    if len(message.command) >= 2 and message.command[1].isdigit():
        pick = int(message.command[1]) - 1
        actor = message.from_user.first_name if message.from_user else "Host"
        wait_msg = await message.reply("<blockquote><code>🔊 Audio track switch kar raha hoon (5-12s)...</code></blockquote>")
        ok, info = await switch_room_audio(room, pick, actor=actor)
        if ok:
            text, kb = build_audio_menu(room)
            return await wait_msg.edit(
                f"<b>✅ Audio Switched: {html.escape(info)}</b>\n\n" + text, reply_markup=kb
            )
        return await wait_msg.edit(f"<blockquote><code>{html.escape(info)}</code></blockquote>")

    text, kb = build_audio_menu(room)
    await message.reply(text, reply_markup=kb)


@bot.on_message(filters.command("games", prefixes=["/", "!"], case_sensitive=False))
async def games_command(_, message: Message):
    await message.reply(
        "<b>🎮 ᴢᴜʙɪ ᴍᴜʟᴛɪᴘʟᴀʏᴇʀ ɢᴀᴍᴇs</b>\n"
        "<blockquote><code>Koi bhi game tap karo — turant shareable room link ban jayega!</code></blockquote>",
        reply_markup=_games_picker_kb(),
    )


@bot.on_message(filters.command("setdomain", prefixes=["/", "!"], case_sensitive=False))
async def setdomain_command(_, message: Message):
    if not is_owner(message.from_user.id if message.from_user else None):
        return await message.reply("<blockquote><code>Sirf Bot Owner use kar sakta hai.</code></blockquote>")
    if len(message.command) < 2 or not message.command[1].startswith("https://"):
        return await message.reply(
            f"<blockquote><code>Current: {html.escape(runtime.vercel_domain or 'Not Set')}\n\n"
            "Usage: /setdomain https://your-project.vercel.app</code></blockquote>"
        )
    runtime.vercel_domain = message.command[1].strip().rstrip("/")
    await message.reply(
        f"<b>🎀 ᴠᴇʀᴄᴇʟ ᴅᴏᴍᴀɪɴ sᴀᴠᴇᴅ</b>\n<blockquote><code>{html.escape(runtime.vercel_domain)}</code></blockquote>",
        reply_markup=build_main_menu_kb(),
    )


@bot.on_message(filters.command(["watch", "play"], prefixes=["/", "!"], case_sensitive=False))
async def watch_command(_, message: Message):
    if not runtime.tunnel_url and not runtime.vercel_domain:
        return await message.reply("<blockquote><code>Zubi backend start ho raha hai, 5s baad try karo.</code></blockquote>")
    status_msg = await message.reply("<blockquote><code>Zubi storage me save kar raha hoon...</code></blockquote>")
    try:
        if len(message.command) < 2:
            reply = message.reply_to_message
            if reply and (reply.video or reply.document):
                await start_tg_save_job(reply, status_msg)
            else:
                return await status_msg.edit(
                    "<blockquote><code>Usage:\n/watch https://t.me/channel/123\n"
                    "ya /watch https://direct-link.mp4\n"
                    "ya video par reply karke /watch likho.</code></blockquote>"
                )
        else:
            raw_link = message.command[1].strip()
            ch_id, msg_id = parse_tg_link(raw_link)
            if ch_id:
                target = await asyncio.wait_for(bot.get_messages(ch_id, msg_id), timeout=15.0)
                if not target or target.empty:
                    raise ValueError("Post nahi mili ya bot channel me Admin nahi hai.")
                await start_tg_save_job(target, status_msg)
            elif raw_link.startswith(("http://", "https://")):
                clean_url = normalize_direct_url(raw_link)
                title = clean_url.split("/")[-1].split("?")[0] or "Zubi Movie.mp4"
                room_id = secrets.token_hex(4)
                room = MovieRoom(
                    room_id=room_id,
                    title=title[:70],
                    raw_path=STORAGE_DIR / f"{room_id}.raw{safe_ext(title)}",
                    status="downloading",
                    status_text="Downloading URL...",
                )
                rooms[room_id] = room
                room.task = asyncio.create_task(
                    download_http_to_storage(
                        room, clean_url, notify_msg=status_msg, on_ready_cb=build_room_reply
                    )
                )
            else:
                raise ValueError("Sahi Telegram channel link ya direct HTTP URL do.")
    except Exception as e:
        await status_msg.edit(
            f"<b>▸ ᴇʀʀᴏʀ</b>\n<blockquote><code>{html.escape(str(e) or e.__class__.__name__)}</code></blockquote>"
        )


@bot.on_message(filters.private & (filters.video | filters.document))
async def dm_file_handler(_, message: Message):
    if not runtime.tunnel_url and not runtime.vercel_domain:
        return await message.reply("<blockquote><code>Zubi backend ready ho raha hai, 5s baad forward karo.</code></blockquote>")
    status_msg = await message.reply("<blockquote><code>Movie mil gayi • Zubi storage me save ho rahi hai...</code></blockquote>")
    try:
        await start_tg_save_job(message, status_msg)
    except Exception as e:
        await status_msg.edit(
            f"<b>▸ ᴇʀʀᴏʀ</b>\n<blockquote><code>{html.escape(str(e) or e.__class__.__name__)}</code></blockquote>"
        )


@bot.on_message(filters.command(["stopaction", "restart", "off"], prefixes=["/", "!"], case_sensitive=False))
async def stop_action_command(_, message: Message):
    if not is_owner(message.from_user.id if message.from_user else None):
        return await message.reply("<blockquote><code>Sirf Bot Owner Action stop/restart kar sakta hai.</code></blockquote>")
    await message.reply(
        "<b>🛑 ᴄᴜʀʀᴇɴᴛ ᴀᴄᴛɪᴏɴ sᴛᴏᴘᴘɪɴɢ...</b>\n"
        "<blockquote><code>Abhi chal raha GitHub Action cleanly band ho raha hai.\n"
        "(Auto-restart active hone par 20-30s me fresh Zubi online aa jayega.)</code></blockquote>"
    )
    asyncio.create_task(trigger_action_stop(1.2))


@bot.on_message(filters.command("status", prefixes=["/", "!"], case_sensitive=False))
async def status_command(_, message: Message):
    uptime = format_uptime(int(time.monotonic() - runtime.boot_time))
    await message.reply(
        "<b>📊 ᴢᴜʙɪ sʏsᴛᴇᴍ sᴛᴀᴛᴜs</b>\n"
        "<blockquote>"
        f"<b>◈ Uptime :</b> <code>{uptime}</code>\n"
        f"<b>◈ Vercel :</b> <code>{html.escape(runtime.vercel_domain or 'Not Set (/setdomain)')}</code>\n"
        f"<b>◈ Tunnel :</b> <code>{html.escape(runtime.tunnel_url or 'Starting...')}</code>\n"
        f"<b>◈ Movies :</b> <code>{len(rooms)} saved</code>\n"
        f"<b>◈ Games :</b> <code>{len(game_rooms)} active</code>\n"
        f"<b>◈ Free SSD :</b> <code>{free_disk_gb()}</code>\n"
        f"<b>◈ Run ID :</b> <code>{html.escape(GH_RUN_ID or 'Local')}</code>"
        "</blockquote>",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ Back to Panel", callback_data="zb_home")]]),
    )


@bot.on_message(filters.command("clearall", prefixes=["/", "!"], case_sensitive=False))
async def clearall_command(_, message: Message):
    if not is_owner(message.from_user.id if message.from_user else None):
        return await message.reply("<blockquote><code>Sirf Bot Owner use kar sakta hai.</code></blockquote>")
    for rid in list(rooms.keys()):
        await delete_room(rid)
    game_rooms.clear()
    await message.reply(
        "<blockquote><code>Sabhi saved movies aur game rooms clear ho gaye!</code></blockquote>",
        reply_markup=build_main_menu_kb(),
    )


@bot.on_callback_query(filters.regex(r"^zb_"))
async def zubi_panel_callbacks(_, query: CallbackQuery):
    data = query.data
    uid = query.from_user.id if query.from_user else None
    actor = query.from_user.first_name if query.from_user else "Host"
    base = get_public_base()

    if data == "zb_home":
        with suppress(MessageNotModified):
            await query.message.edit_text(render_main_menu_text(), reply_markup=build_main_menu_kb())
        return await query.answer("Panel refreshed")

    if data == "zb_status":
        uptime = format_uptime(int(time.monotonic() - runtime.boot_time))
        text = (
            "<b>📊 ᴢᴜʙɪ sʏsᴛᴇᴍ sᴛᴀᴛᴜs</b>\n"
            "<blockquote>"
            f"<b>◈ Uptime :</b> <code>{uptime}</code>\n"
            f"<b>◈ Vercel :</b> <code>{html.escape(runtime.vercel_domain or 'Not Set')}</code>\n"
            f"<b>◈ Tunnel :</b> <code>{html.escape(runtime.tunnel_url or 'Starting...')}</code>\n"
            f"<b>◈ Movies :</b> <code>{len(rooms)} saved</code>\n"
            f"<b>◈ Games :</b> <code>{len(game_rooms)} active</code>\n"
            f"<b>◈ Free SSD :</b> <code>{free_disk_gb()}</code>\n"
            f"<b>◈ Run ID :</b> <code>{html.escape(GH_RUN_ID or 'Local')}</code>"
            "</blockquote>"
        )
        kb = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("↻ Refresh", callback_data="zb_status"),
                    InlineKeyboardButton("◀️ Back", callback_data="zb_home"),
                ]
            ]
        )
        with suppress(MessageNotModified):
            await query.message.edit_text(text, reply_markup=kb)
        return await query.answer()

    if data == "zb_domain":
        text = (
            "<b>🌐 ᴢᴜʙɪ ᴅᴏᴍᴀɪɴ &amp; ᴛᴜɴɴᴇʟ</b>\n"
            "<blockquote>"
            f"<b>◈ Vercel Domain :</b> <code>{html.escape(runtime.vercel_domain or 'Not Set')}</code>\n"
            f"<b>◈ Live Tunnel :</b> <code>{html.escape(runtime.tunnel_url or 'Starting...')}</code>\n\n"
            "Domain set karne ke liye bhejo:\n<code>/setdomain https://your-project.vercel.app</code>"
            "</blockquote>"
        )
        with suppress(MessageNotModified):
            await query.message.edit_text(
                text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ Back", callback_data="zb_home")]])
            )
        return await query.answer()

    if data == "zb_rooms":
        text, kb = render_rooms_panel()
        with suppress(MessageNotModified):
            await query.message.edit_text(text, reply_markup=kb)
        return await query.answer()

    if data.startswith("zb_aud_"):
        room = rooms.get(data[7:])
        if not room:
            return await query.answer("Movie room nahi mila.", show_alert=True)
        text, kb = build_audio_menu(room)
        with suppress(MessageNotModified):
            await query.message.edit_text(text, reply_markup=kb)
        return await query.answer()

    if data.startswith("zb_seta_"):
        tail = data[8:]
        if "_" not in tail:
            return await query.answer("Invalid track")
        rid, idx_str = tail.rsplit("_", 1)
        room = rooms.get(rid)
        if not room or not idx_str.isdigit():
            return await query.answer("Room nahi mila.", show_alert=True)
        await query.answer("🔊 Switching audio track (5-12s)...")
        with suppress(MessageNotModified):
            await query.message.edit_text(
                "<b>🔊 sᴡɪᴛᴄʜɪɴɢ ᴀᴜᴅɪᴏ...</b>\n"
                f"<blockquote><code>{html.escape(room.title[:40])}\n"
                "Naya audio track prepare ho raha hai (5-12s)...</code></blockquote>"
            )
        ok, info = await switch_room_audio(room, int(idx_str), actor=actor)
        text, kb = build_audio_menu(room)
        prefix = f"<b>✅ Active Audio: {html.escape(info)}</b>\n\n" if ok else f"<b>⚠️ {html.escape(info)}</b>\n\n"
        with suppress(MessageNotModified):
            await query.message.edit_text(prefix + text, reply_markup=kb)
        return

    if data.startswith("zb_delm_"):
        if not is_owner(uid):
            return await query.answer("Sirf Owner delete kar sakta hai.", show_alert=True)
        await delete_room(data[8:])
        await query.answer("Movie deleted")
        text, kb = render_rooms_panel()
        with suppress(MessageNotModified):
            await query.message.edit_text(text, reply_markup=kb)
        return

    if data == "zb_newgame":
        with suppress(MessageNotModified):
            await query.message.edit_text(
                "<b>🎲 ᴄʀᴇᴀᴛᴇ ᴍᴜʟᴛɪᴘʟᴀʏᴇʀ ɢᴀᴍᴇ</b>\n"
                "<blockquote><code>Konsa game khelna hai? 1 tap me room link ban jayega!</code></blockquote>",
                reply_markup=_games_picker_kb(),
            )
        return await query.answer()

    if data.startswith("zb_mk_"):
        gr = create_game_room(data[6:])
        link = f"{base}/game/{gr.game_id}"
        text = (
            f"<b>{gr.emoji} {html.escape(gr.title.upper())} ʀᴏᴏᴍ ʀᴇᴀᴅʏ</b>\n"
            "<blockquote>"
            f"<b>◈ Room ID :</b> <code>#{html.escape(gr.game_id)}</code>\n"
            f"<b>◈ Players :</b> <code>Up to {gr.max_players}</code>\n"
            f"<b>◈ Link :</b> <code>{html.escape(link)}</code>"
            "</blockquote>\n"
            "<i>Ye link apne dost ko bhej do aur saath khelo!</i>"
        )
        rows = []
        if base.startswith("https://"):
            rows.append([InlineKeyboardButton(f"{gr.emoji} Open {gr.title}", url=link)])
        rows.append(
            [
                InlineKeyboardButton("🎲 Another Game", callback_data="zb_newgame"),
                InlineKeyboardButton("◀️ Panel", callback_data="zb_home"),
            ]
        )
        with suppress(MessageNotModified):
            await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup(rows))
        return await query.answer(f"{gr.title} room created!")

    if data == "zb_games":
        text, kb = render_games_panel()
        with suppress(MessageNotModified):
            await query.message.edit_text(text, reply_markup=kb)
        return await query.answer()

    if data.startswith("zb_delg_"):
        if not is_owner(uid):
            return await query.answer("Sirf Owner delete kar sakta hai.", show_alert=True)
        game_rooms.pop(data[8:], None)
        await query.answer("Game room deleted")
        text, kb = render_games_panel()
        with suppress(MessageNotModified):
            await query.message.edit_text(text, reply_markup=kb)
        return

    if data == "zb_clear_ask":
        if not is_owner(uid):
            return await query.answer("Sirf Owner clear kar sakta hai.", show_alert=True)
        kb = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("✅ Yes, Clear All", callback_data="zb_clear_yes"),
                    InlineKeyboardButton("✕ Cancel", callback_data="zb_home"),
                ]
            ]
        )
        with suppress(MessageNotModified):
            await query.message.edit_text(
                "<b>🗑 ᴄʟᴇᴀʀ sᴛᴏʀᴀɢᴇ?</b>\n"
                "<blockquote><code>Sabhi saved movies aur active game rooms delete ho jayenge.</code></blockquote>",
                reply_markup=kb,
            )
        return await query.answer()

    if data == "zb_clear_yes":
        if not is_owner(uid):
            return await query.answer("Owner only.", show_alert=True)
        for rid in list(rooms.keys()):
            await delete_room(rid)
        game_rooms.clear()
        await query.answer("All movies & games cleared!")
        with suppress(MessageNotModified):
            await query.message.edit_text(render_main_menu_text(), reply_markup=build_main_menu_kb())
        return

    if data == "zb_stop_ask":
        if not is_owner(uid):
            return await query.answer("Sirf Owner Action stop kar sakta hai.", show_alert=True)
        kb = InlineKeyboardMarkup(
            [
                [InlineKeyboardButton("🛑 Confirm Stop Action", callback_data="zb_stop_yes")],
                [InlineKeyboardButton("◀️ Cancel", callback_data="zb_home")],
            ]
        )
        with suppress(MessageNotModified):
            await query.message.edit_text(
                "<b>🛑 sᴛᴏᴘ / ʀᴇsᴛᴀʀᴛ ɢɪᴛʜᴜʙ ᴀᴄᴛɪᴏɴ?</b>\n"
                "<blockquote><code>Current Action cleanly band ho jayega.\n"
                "Agar restart.yml ON hai toh 20-30s me fresh Zubi online aa jayega.</code></blockquote>",
                reply_markup=kb,
            )
        return await query.answer()

    if data == "zb_stop_yes":
        if not is_owner(uid):
            return await query.answer("Owner only.", show_alert=True)
        await query.answer("Stopping current GitHub Action...")
        with suppress(MessageNotModified):
            await query.message.edit_text(
                "<b>🛑 ᴀᴄᴛɪᴏɴ sᴛᴏᴘᴘɪɴɢ...</b>\n"
                "<blockquote><code>Current GitHub Action band kar diya gaya hai.</code></blockquote>"
            )
        asyncio.create_task(trigger_action_stop(1.2))
        return


async def register_commands() -> None:
    cmds = [
        BotCommand("start", "Zubi Button Control Panel kholein"),
        BotCommand("menu", "Zubi Control Panel buttons dekhein"),
        BotCommand("watch", "Telegram link ya direct URL ko Zubi me save karein"),
        BotCommand("audio", "Dual-audio movie ka audio track change karein"),
        BotCommand("games", "Ludo, Chess, Carrom, Saanp Seedhi room banayein"),
        BotCommand("setdomain", "Permanent Vercel domain set karein"),
        BotCommand("status", "Uptime, storage aur active rooms dekhein"),
        BotCommand("clearall", "Sabhi movies aur game rooms clear karein"),
        BotCommand("stopaction", "Current GitHub Action band/restart karein"),
    ]
    with suppress(Exception):
        await bot.set_bot_commands(cmds)