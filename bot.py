import asyncio
import base64
import html
import json
import re
import shutil
import signal
import time
from contextlib import suppress

try:
    import uvloop
    uvloop.install()
except ImportError:
    pass

loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)

import aiohttp

from config import (
    GH_REF,
    GH_REPO,
    GH_TOKEN,
    OWNER_ID,
    SERVER_PORT,
    STORAGE_DIR,
    get_public_base,
    runtime,
)
from models import delete_room, game_rooms, rooms
from tg_bot import (
    bind_stop_event,
    bot,
    build_main_menu_kb,
    register_commands,
    render_main_menu_text,
)
from web_api import start_web_server

stop_event = asyncio.Event()
bind_stop_event(stop_event)


async def push_vercel_rewrite(new_tunnel_url: str) -> bool:
    if not GH_TOKEN or not GH_REPO or not new_tunnel_url.startswith("https://"):
        return False
    api_url = f"https://api.github.com/repos/{GH_REPO}/contents/vercel.json"
    headers = {
        "Authorization": f"Bearer {GH_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    config_obj = {
        "rewrites": [{"source": "/(.*)", "destination": f"{new_tunnel_url.rstrip('/')}/$1"}]
    }
    encoded = base64.b64encode((json.dumps(config_obj, indent=2) + "\n").encode()).decode("ascii")
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as session:
            sha = None
            async with session.get(api_url, headers=headers, params={"ref": GH_REF}) as resp:
                if resp.status == 200:
                    sha = (await resp.json()).get("sha")
            payload = {
                "message": "Update live Zubi backend route",
                "content": encoded,
                "branch": GH_REF or "main",
            }
            if sha:
                payload["sha"] = sha
            async with session.put(api_url, headers=headers, json=payload) as resp:
                if resp.status in (200, 201):
                    print(f"[VERCEL] vercel.json updated -> {new_tunnel_url}")
                    return True
                return False
    except Exception as exc:
        print(f"[VERCEL] Update error: {exc}")
        return False


async def start_tunnel_manager() -> None:
    if not shutil.which("cloudflared"):
        return
    ready_event = asyncio.Event()

    async def _run_tunnel() -> None:
        while not stop_event.is_set():
            proc = await asyncio.create_subprocess_exec(
                "cloudflared",
                "tunnel",
                "--no-autoupdate",
                "--url",
                f"http://127.0.0.1:{SERVER_PORT}",
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.PIPE,
            )
            runtime.tunnel_proc = proc
            assert proc.stderr is not None
            try:
                while True:
                    line = await proc.stderr.readline()
                    if not line:
                        break
                    text = line.decode("utf-8", errors="ignore").strip()
                    m = re.search(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com", text)
                    if m:
                        new_url = m.group(0)
                        if new_url != runtime.tunnel_url:
                            was_existing = bool(runtime.tunnel_url)
                            runtime.tunnel_url = new_url
                            print(f"[TUNNEL] Zubi Backend: {runtime.tunnel_url}")
                            await push_vercel_rewrite(runtime.tunnel_url)
                            if was_existing and OWNER_ID and bot.is_connected:
                                with suppress(Exception):
                                    await bot.send_message(
                                        OWNER_ID,
                                        "<b>🔄 ᴛᴜɴɴᴇʟ ʀᴇᴄᴏɴɴᴇᴄᴛᴇᴅ</b>\n"
                                        f"<blockquote><code>{html.escape(runtime.tunnel_url)}</code>\n"
                                        "<code>vercel.json auto-updated (10s me live)</code></blockquote>",
                                    )
                        ready_event.set()
            except asyncio.CancelledError:
                with suppress(ProcessLookupError):
                    proc.terminate()
                raise
            finally:
                with suppress(Exception):
                    await proc.wait()
            if not stop_event.is_set():
                await asyncio.sleep(3)

    runtime.tunnel_task = asyncio.create_task(_run_tunnel())
    with suppress(asyncio.TimeoutError):
        await asyncio.wait_for(ready_event.wait(), timeout=25.0)


async def cleanup_reaper_loop() -> None:
    while not stop_event.is_set():
        await asyncio.sleep(300.0)
        now = time.monotonic()
        for rid, r in list(rooms.items()):
            r.prune_viewers()
            if r.status == "uploading" and (now - r.last_activity) > 1500.0:
                print(f"[REAPER] Removing abandoned upload {rid}")
                await delete_room(rid)
        for gid, g in list(game_rooms.items()):
            g.refresh_online()
            has_online = any(s and s["online"] for s in g.seats)
            if not has_online and (now - g.last_activity) > 7200.0:
                game_rooms.pop(gid, None)


async def main() -> None:
    shutil.rmtree(STORAGE_DIR, ignore_errors=True)
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)

    for sig in (signal.SIGINT, signal.SIGTERM):
        with suppress(NotImplementedError):
            loop.add_signal_handler(sig, stop_event.set)

    runner = await start_web_server()
    print(f"Zubi Backend listening on 0.0.0.0:{SERVER_PORT}")

    await start_tunnel_manager()
    runtime.reaper_task = asyncio.create_task(cleanup_reaper_loop())

    await bot.start()
    await register_commands()
    me = await bot.get_me()
    print(f"Zubi Bot online: @{me.username} | Public: {get_public_base()} | Tunnel: {runtime.tunnel_url}")

    if OWNER_ID:
        with suppress(Exception):
            await bot.send_message(OWNER_ID, render_main_menu_text(), reply_markup=build_main_menu_kb())

    try:
        await stop_event.wait()
    finally:
        print("Shutting down Zubi cleanly...")
        for t in (runtime.reaper_task, runtime.tunnel_task):
            if t and not t.done():
                t.cancel()
                with suppress(asyncio.CancelledError):
                    await t
        for rid in list(rooms.keys()):
            await delete_room(rid)
        if runtime.tunnel_proc and runtime.tunnel_proc.returncode is None:
            with suppress(ProcessLookupError):
                runtime.tunnel_proc.terminate()
        shutil.rmtree(STORAGE_DIR, ignore_errors=True)
        await runner.cleanup()
        with suppress(Exception):
            await bot.stop()


if __name__ == "__main__":
    try:
        loop.run_until_complete(main())
    except KeyboardInterrupt:
        pass