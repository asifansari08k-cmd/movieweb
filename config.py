import os
import time
from pathlib import Path


def _load_env_file(path: Path = Path(".env")) -> None:
    if not path.is_file():
        return
    try:
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = val
    except OSError:
        pass


_load_env_file()

API_ID = int(os.environ.get("API_ID") or "37314366")
API_HASH = (os.environ.get("API_HASH") or "bd4c934697e7e91942ac911a5a287b46").strip()
BOT_TOKEN = (os.environ.get("BOT_TOKEN") or "9217689066:AAFE4YGyro0KHjshgsv5kNtjuhibnvwbY_o").strip()
OWNER_ID = int(os.environ.get("OWNER_ID") or "9199947957")

VERCEL_DOMAIN = os.environ.get("VERCEL_DOMAIN", "").strip().rstrip("/")
GH_TOKEN = (os.environ.get("GH_PAT") or os.environ.get("GITHUB_TOKEN") or "").strip()
GH_REPO = os.environ.get("GITHUB_REPOSITORY", "").strip()
GH_RUN_ID = os.environ.get("GITHUB_RUN_ID", "").strip()
GH_REF = os.environ.get("GITHUB_REF_NAME", "main").strip()

SERVER_PORT = int(os.environ.get("PORT", "8080"))
STORAGE_DIR = Path(os.environ.get("STORAGE_DIR", "/tmp/zubi_storage"))
MIN_FREE_DISK_MB = 800
UPLOAD_CHUNK_LIMIT_MB = 6
STREAM_RANGE_CAP = 8 * 1024 * 1024
STREAM_WRITE_SIZE = 256 * 1024
CHUNK_TIMEOUT = 25.0
VIEWER_TTL_SEC = 45.0
GAME_ONLINE_TTL_SEC = 28.0
GAME_SEAT_EXPIRE_SEC = 300.0


class RuntimeState:
    def __init__(self) -> None:
        self.boot_time: float = time.monotonic()
        self.vercel_domain: str = VERCEL_DOMAIN
        self.tunnel_url: str = ""
        self.tunnel_proc = None
        self.tunnel_task = None
        self.reaper_task = None


runtime = RuntimeState()


def is_owner(user_id: int | None) -> bool:
    return OWNER_ID is None or user_id == OWNER_ID


def get_public_base() -> str:
    return runtime.vercel_domain or runtime.tunnel_url or f"http://127.0.0.1:{SERVER_PORT}"