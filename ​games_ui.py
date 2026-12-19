from ui_games_boards import GAMES_BOARDS_JS
from ui_games_core import GAME_ROOM_TEMPLATE
from ui_games_lobby import GAMES_LOBBY_HTML

GAME_ROOM_HTML = GAME_ROOM_TEMPLATE.replace("__GAMES_BOARDS_JS__", GAMES_BOARDS_JS)

__all__ = ["GAMES_LOBBY_HTML", "GAME_ROOM_HTML"]