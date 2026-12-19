from ui_theme import BASE_CSS, FONT_LINKS, THEME_INIT_SCRIPT, THEME_JS, THEME_MODALS_HTML

_GAME_ROOM_BASE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <title>__GAME_TITLE__ &bull; Zubi</title>
  __FONT_LINKS__
  __THEME_INIT__
  <style>
    __BASE_CSS__

    .game-main {
      padding: 12px;
      display: grid;
      grid-template-columns: 1fr;
      gap: 12px;
      align-items: start;
    }
    @media (min-width: 960px) {
      .game-main {
        grid-template-columns: minmax(0, 1fr) 340px;
        padding: 18px 20px;
        gap: 16px;
      }
    }
    .rm-title-grp {
      display: flex;
      align-items: center;
      gap: 7px;
      min-width: 0;
      flex: 1;
    }
    .rm-title {
      font-family: 'Fredoka', sans-serif;
      font-size: 15.5px;
      font-weight: 700;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .rm-sub-pills {
      display: flex;
      align-items: center;
      gap: 5px;
      flex-wrap: wrap;
      margin-top: 2px;
    }

    .players-strip {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 8px;
      margin-bottom: 10px;
    }
    .players-strip.four-p {
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 6px;
    }
    @media (min-width: 520px) {
      .players-strip.four-p { grid-template-columns: repeat(4, minmax(0, 1fr)); }
    }
    .p-card {
      border: var(--bw) solid #141414;
      border-radius: 13px;
      box-shadow: var(--sh);
      padding: 7px 9px;
      display: flex;
      align-items: center;
      gap: 8px;
      color: #141414;
      position: relative;
      min-width: 0;
      transition: transform 0.14s ease, opacity 0.18s ease;
    }
    .p-card.offline { opacity: 0.62; }
    .p-card.active-turn {
      outline: 3px solid #FFE169;
      transform: translateY(-2px);
    }
    .p-avatar {
      flex-shrink: 0;
      width: 40px;
      height: 40px;
      display: flex;
      align-items: center;
      justify-content: center;
      background: rgba(255, 253, 245, 0.72);
      border: 2px solid #141414;
      border-radius: 11px;
    }
    .players-strip.four-p .p-card {
      flex-direction: column;
      text-align: center;
      padding: 6px 4px;
      gap: 3px;
    }
    .players-strip.four-p .p-avatar {
      width: 34px;
      height: 34px;
      border-radius: 9px;
    }
    .turn-star-pos {
      position: absolute;
      top: -11px;
      right: -7px;
      z-index: 3;
      animation: starBob 0.9s infinite;
    }

    .game-stage-card {
      position: relative;
      background: #FFFDF5;
      border: var(--bw) solid #141414;
      border-radius: var(--r-lg);
      box-shadow: var(--sh-lg);
      padding: 10px;
      color: #141414;
      width: 100%;
    }
    .board-max {
      max-width: 500px;
      margin: 0 auto;
      width: 100%;
    }
    .hi-canvas {
      width: 100%;
      aspect-ratio: 1 / 1;
      display: block;
      border-radius: 13px;
      border: var(--bw) solid #141414;
      box-shadow: 2.5px 2.5px 0 #141414;
      touch-action: none;
    }
    .stage-note {
      margin-top: 8px;
      text-align: center;
      font-family: 'Fredoka', sans-serif;
      font-weight: 700;
      font-size: 12.5px;
      color: #141414;
      background: #FFF4BD;
      border: 2px solid #141414;
      border-radius: 10px;
      padding: 5px 9px;
      box-shadow: 1.5px 1.5px 0 #141414;
    }
    .board-bar {
      display: flex;
      gap: 8px;
      align-items: center;
      margin-top: 9px;
      flex-wrap: wrap;
    }

    .dice-svg-wrap {
      width: 48px;
      height: 48px;
      flex-shrink: 0;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .dice-svg-wrap.tumbling {
      animation: dTumble 0.4s cubic-bezier(0.3, 1.3, 0.5, 1) infinite;
    }
    @keyframes dTumble {
      0% { transform: rotate(0deg) scale(1); }
      35% { transform: rotate(180deg) scale(1.2) translateY(-6px); }
      100% { transform: rotate(360deg) scale(1); }
    }

    .snl-board-shell {
      position: relative;
      width: 100%;
      aspect-ratio: 1 / 1;
      border: var(--bw) solid #141414;
      border-radius: 14px;
      box-shadow: 3px 3px 0 #141414;
      overflow: hidden;
      background: #FFFDF5;
    }
    .snl-grid {
      position: absolute;
      inset: 0;
      display: grid;
      grid-template-columns: repeat(10, 1fr);
      grid-template-rows: repeat(10, 1fr);
    }
    .snl-tile {
      position: relative;
      border-right: 1px solid rgba(20, 20, 20, 0.14);
      border-bottom: 1px solid rgba(20, 20, 20, 0.14);
      padding: 2px 3px;
      font-family: 'Fredoka', sans-serif;
      font-weight: 700;
      font-size: clamp(7.5px, 2.2vw, 10px);
      color: #3A2A2E;
      line-height: 1;
    }
    .snl-tile .go-pill {
      position: absolute;
      bottom: 2px;
      right: 2px;
      background: #8CE99A;
      border: 1.5px solid #141414;
      border-radius: 4px;
      font-size: 7px;
      padding: 1px 2px;
      color: #141414;
    }
    .snl-tile .crown-100 { position: absolute; bottom: 2px; right: 2px; }
    .snl-art-svg { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 2; }
    .snl-pawns-layer { position: absolute; inset: 0; pointer-events: none; z-index: 4; }
    .snl-pawn {
      position: absolute;
      width: 7.4%;
      height: 7.4%;
      transform: translate(-50%, -50%);
      border-radius: 50%;
      border: 2px solid #141414;
      box-shadow: 1.5px 2px 0 #141414;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
      transition: left 0.14s ease-out, top 0.14s ease-out, transform 0.12s ease-out;
    }
    .snl-pawn.hopping { transform: translate(-50%, -84%) scale(1.16); }
    .snl-pawn.dizzy { animation: shakeX 0.35s ease 2; }

    .pov-bar { display: flex; justify-content: center; gap: 8px; margin-bottom: 8px; }
    .pov-pill {
      flex: 1;
      padding: 6px 10px;
      font-size: 12px;
      border-radius: 999px;
      border: 2px solid #141414;
      background: #FFF9EB;
      color: #141414;
      font-family: 'Fredoka', sans-serif;
      font-weight: 700;
      cursor: pointer;
      box-shadow: 1.5px 1.5px 0 #141414;
      text-align: center;
    }
    .pov-pill.active { background: #FFE169; }
    .carrom-board-box {
      position: relative;
      width: 100%;
      transition: transform 0.52s cubic-bezier(0.25, 0.9, 0.35, 1);
    }
    .carrom-board-box.rotated { transform: rotate(180deg); }

    .chess-outer {
      display: grid;
      grid-template-columns: 18px 1fr 18px;
      grid-template-rows: 18px auto 18px;
      background: #FFF9EB;
      border: var(--bw) solid #141414;
      border-radius: 14px;
      box-shadow: 2.5px 2.5px 0 #141414;
      padding: 2px;
      align-items: center;
      justify-items: center;
    }
    .chess-files {
      display: grid;
      grid-template-columns: repeat(8, 1fr);
      width: 100%;
      text-align: center;
      font-family: 'Fredoka', sans-serif;
      font-size: 9.5px;
      font-weight: 700;
      color: #5C524A;
    }
    .chess-ranks {
      display: grid;
      grid-template-rows: repeat(8, 1fr);
      height: 100%;
      width: 100%;
      text-align: center;
      align-items: center;
      font-family: 'Fredoka', sans-serif;
      font-size: 9.5px;
      font-weight: 700;
      color: #5C524A;
    }
    .c-board-wrap { position: relative; width: 100%; aspect-ratio: 1 / 1; }
    .c-board-frame {
      width: 100%;
      height: 100%;
      display: grid;
      grid-template-columns: repeat(8, 1fr);
      grid-template-rows: repeat(8, 1fr);
      border: 2.5px solid #141414;
      border-radius: 6px;
      overflow: hidden;
    }
    .c-anim-layer { position: absolute; inset: 0; pointer-events: none; z-index: 15; }
    .c-flying-piece {
      position: absolute;
      width: 12.5%;
      height: 12.5%;
      display: flex;
      align-items: center;
      justify-content: center;
      will-change: transform;
      filter: drop-shadow(0 8px 6px rgba(20, 20, 20, 0.34));
    }
    .c-cap-burst {
      position: absolute;
      width: 12.5%;
      height: 12.5%;
      display: flex;
      align-items: center;
      justify-content: center;
      pointer-events: none;
    }
    .c-cap-ring {
      width: 82%;
      height: 82%;
      border-radius: 50%;
      border: 3.5px solid #FF4F9A;
      background: rgba(255, 225, 105, 0.48);
      animation: capRingPop 0.38s ease-out forwards;
    }
    @keyframes capRingPop {
      0% { transform: scale(0.45); opacity: 1; }
      100% { transform: scale(1.75); opacity: 0; }
    }
    .c-land-pop svg { animation: cLandPop 0.24s cubic-bezier(0.3, 1.5, 0.5, 1); }
    @keyframes cLandPop {
      0% { transform: scale(1.22, 0.82); }
      55% { transform: scale(0.92, 1.1); }
      100% { transform: scale(1, 1); }
    }
    .c-sq {
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      position: relative;
      user-select: none;
      transition: background-color 0.14s ease;
    }
    .c-sq svg { transition: transform 0.14s ease; }
    .c-sq.sel svg { transform: translateY(-3px) scale(1.09); filter: drop-shadow(0 4px 3px rgba(20, 20, 20, 0.25)); }
    .c-sq.light { background: #FFFDF5; }
    .c-sq.dark { background: #FFCEE2; }
    .c-sq.last { background: #FFF4BD !important; }
    .c-sq.sel { background: #FFE169 !important; box-shadow: inset 0 0 0 2.5px #141414; }
    .c-sq.chk { background: #FF8787 !important; box-shadow: inset 0 0 0 3px #C92A2A; animation: shakeX 0.36s ease; }
    .c-sq.v-move::after {
      content: '';
      width: 30%;
      height: 30%;
      border-radius: 50%;
      background: #8CE99A;
      border: 2px solid #141414;
      position: absolute;
      animation: dotPop 0.18s cubic-bezier(0.3, 1.6, 0.5, 1);
    }
    .c-sq.v-cap::after {
      content: '';
      width: 82%;
      height: 82%;
      border-radius: 50%;
      border: 3.5px solid #FF4F9A;
      position: absolute;
      animation: dotPop 0.18s cubic-bezier(0.3, 1.6, 0.5, 1);
    }
    @keyframes dotPop { from { transform: scale(0.2); opacity: 0; } to { transform: scale(1); opacity: 1; } }
    .cap-tray {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 6px;
      margin-bottom: 6px;
      padding: 4px 7px;
      background: #FFF9EB;
      border: 2px solid #141414;
      border-radius: 10px;
      min-height: 28px;
    }
    .cap-group { display: flex; flex-wrap: wrap; align-items: center; gap: 1px; min-height: 20px; }

    .c4-wrap { display: flex; flex-direction: column; gap: 5px; width: 100%; max-width: 440px; margin: 0 auto; }
    .c4-ghost-row { display: grid; grid-template-columns: repeat(7, 1fr); gap: 6px; padding: 0 9px; height: 34px; }
    .c4-ghost-slot { display: flex; align-items: center; justify-content: center; cursor: pointer; }
    .c4-ghost-chip {
      width: 72%;
      aspect-ratio: 1;
      border-radius: 50%;
      border: 2px dashed #141414;
      opacity: 0;
      transform: translateY(-4px);
      transition: opacity 0.14s ease, transform 0.14s ease;
    }
    .c4-ghost-slot.show .c4-ghost-chip { opacity: 0.92; transform: translateY(0); border-style: solid; }
    .c4-ghost-chip.p0 { background: #FF85B3; }
    .c4-ghost-chip.p1 { background: #FFE169; }
    .c4-nums { display: grid; grid-template-columns: repeat(7, 1fr); gap: 6px; padding: 0 9px; }
    .c4-num {
      text-align: center;
      font-family: 'Fredoka', sans-serif;
      font-size: 11px;
      font-weight: 700;
      background: #FFF9EB;
      color: #141414;
      border: 2px solid #141414;
      border-radius: 8px;
      padding: 2px 0;
      cursor: pointer;
      box-shadow: 1.5px 1.5px 0 #141414;
    }
    .c4-board {
      width: 100%;
      background: #89D4FF;
      border: var(--bw) solid #141414;
      border-radius: 16px;
      box-shadow: 4px 4px 0 #141414;
      padding: 9px;
      display: grid;
      grid-template-columns: repeat(7, 1fr);
      gap: 6px;
      overflow: hidden;
    }
    .c4-slot {
      aspect-ratio: 1 / 1;
      border-radius: 50%;
      background: #FFFDF5;
      border: 2px solid #141414;
      cursor: pointer;
      position: relative;
    }
    .c4-disc {
      position: absolute;
      inset: -1px;
      border-radius: 50%;
      border: 2px solid #141414;
    }
    .c4-disc.p0 { background: radial-gradient(circle at 32% 28%, #FFC2DC, #FF6FA8); }
    .c4-disc.p1 { background: radial-gradient(circle at 32% 28%, #FFF5B5, #FFD43B); }
    .c4-disc.win { box-shadow: 0 0 0 3px #FFFFFF, 0 0 14px #FFFFFF; animation: starBob 0.7s infinite; }
    .c4-disc.dropping { animation: c4Bounce 0.46s cubic-bezier(0.32, 0, 0.78, 0.28) forwards; }
    @keyframes c4Bounce {
      0% { transform: translateY(var(--drop-y)); }
      62% { transform: translateY(0%); }
      78% { transform: translateY(-16%); }
      90% { transform: translateY(0%); }
      95% { transform: translateY(-5%); }
      100% { transform: translateY(0%); }
    }

    .ttt-wrap { position: relative; max-width: 280px; margin: 6px auto; }
    .ttt-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 3px;
      background: #141414;
      border: 3px solid #141414;
      border-radius: 16px;
      overflow: hidden;
      box-shadow: 4px 4px 0 #141414;
    }
    .ttt-cell {
      aspect-ratio: 1 / 1;
      background: #FFF9EB;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
    }
    .ttt-pop { animation: tPop 0.32s cubic-bezier(0.3, 1.5, 0.5, 1); }
    @keyframes tPop { from { transform: scale(0.2) rotate(-18deg); opacity: 0; } to { transform: scale(1) rotate(0deg); opacity: 1; } }
    .ttt-strike { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; }
    .ttt-line {
      stroke: #FF4F9A;
      stroke-width: 11;
      stroke-linecap: round;
      stroke-dasharray: 420;
      stroke-dashoffset: 420;
      animation: drawL 0.35s ease forwards;
    }
    @keyframes drawL { to { stroke-dashoffset: 0; } }

    .side-col { display: flex; flex-direction: column; gap: 10px; }
    .side-col .chat-msgs { height: 185px; }
    @media (min-width: 960px) {
      .side-col .chat-msgs { height: 320px; }
    }

    .join-overlay {
      position: fixed;
      inset: 0;
      z-index: 70;
      padding: 16px;
      background: rgba(20, 16, 28, 0.88);
      display: flex;
      align-items: center;
      justify-content: center;
      overflow-y: auto;
    }
    .join-ticket-outer {
      position: relative;
      width: min(94vw, 410px);
      background: #FFFDF5;
      color: #141414;
      border: var(--bw) solid #141414;
      border-radius: 22px;
      box-shadow: 5px 5px 0 #FFE169;
      padding: 18px 14px;
      overflow: hidden;
      text-align: center;
    }
    .join-notch {
      position: absolute;
      top: 38%;
      width: 22px;
      height: 22px;
      background: #141414;
      border: var(--bw) solid #141414;
      border-radius: 50%;
      z-index: 3;
    }
    .join-notch.l { left: -13px; }
    .join-notch.r { right: -13px; }
    .buddy-2x2 {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 9px;
      margin: 10px 0 12px;
    }
    .buddy-tile {
      position: relative;
      border: var(--bw) solid #141414;
      border-radius: 14px;
      box-shadow: var(--sh);
      padding: 9px 6px;
      text-align: center;
      cursor: pointer;
      color: #141414;
      font-family: 'Fredoka', sans-serif;
      font-weight: 700;
      font-size: 13.5px;
    }
    .buddy-tile.selected { outline: 3px solid #141414; transform: translateY(-2px); }
    .buddy-corner-star {
      display: none;
      position: absolute;
      top: -11px;
      right: -8px;
      z-index: 2;
      animation: starBob 1s ease-in-out infinite;
    }
    .buddy-tile.selected .buddy-corner-star { display: block; }
    .promote-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 8px;
      margin-top: 12px;
    }
    .prom-btn {
      aspect-ratio: 1 / 1;
      border: var(--bw) solid #141414;
      border-radius: 14px;
      background: #FFF9EB;
      box-shadow: var(--sh-sm);
      cursor: pointer;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 2px;
      padding: 4px;
      font-family: 'Fredoka', sans-serif;
      font-weight: 700;
      font-size: 10px;
      color: #141414;
    }
    .prom-btn:active { transform: translate(2px, 2px); box-shadow: 1px 1px 0 #141414; }
  </style>
</head>
<body>
  <div id="joinOverlay" class="join-overlay">
    <div class="join-ticket-outer">
      <div class="join-notch l"></div>
      <div class="join-notch r"></div>
      <span class="nb-pill bg-yellow">ZUBI GAME TABLE &bull; #__GAME_ID__</span>
      <h2 style="font-size:21px;margin:8px 0 6px;">__GAME_TITLE__</h2>
      <div style="background:#FF85B3;border:2px solid #141414;border-radius:9px;padding:4px;font-family:'Fredoka',sans-serif;font-weight:700;font-size:12px;">
        PICK YOUR WATCH BUDDY!
      </div>
      <div class="buddy-2x2" id="buddyPicker"></div>
      <label for="nameInput" style="font-size:11px;font-weight:800;display:block;text-align:left;margin-bottom:4px;">YOUR NICKNAME</label>
      <input id="nameInput" class="nb-input" type="text" maxlength="18" placeholder="Apna naam (e.g. Zubi / Asif)" />
      <button id="joinOnlineBtn" class="nb-btn bg-pink" style="width:100%;margin-top:10px;font-size:14.5px;" type="button">JOIN ONLINE TABLE</button>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px;">
        <button id="joinBotBtn" class="nb-btn sm bg-lilac" type="button">Solo vs Bot</button>
        <button id="joinLocalBtn" class="nb-btn sm bg-yellow" type="button">2P Local</button>
      </div>
    </div>
  </div>

  <div class="app-shell wide">
    <header class="top-header">
      <div class="rm-title-grp">
        <a class="nb-btn sq bg-cream" id="gBackBtn" href="/games" title="Back to Arcade"></a>
        <span id="gBowIcon"></span>
        <div style="min-width:0;">
          <div class="rm-title">__GAME_TITLE__</div>
          <div class="rm-sub-pills">
            <span id="gTurnPill" class="nb-pill bg-mint" style="padding:1px 7px;font-size:9.5px;"><span class="status-dot"></span> WAITING</span>
            <span id="seatBadge" class="nb-pill bg-yellow" style="padding:1px 7px;font-size:9.5px;">#__GAME_ID__</span>
          </div>
        </div>
      </div>
      <div class="hdr-right">
        <button class="nb-btn sm bg-lilac" id="modeBtn" type="button" onclick="cyclePlayMode()" title="Switch Online / vs Bot / 2P Local">Online</button>
        <button class="nb-btn sq bg-cream" type="button" data-mute-btn onclick="toggleMute()"></button>
        <button class="nb-btn sq bg-yellow" type="button" data-theme-btn onclick="toggleTheme()"></button>
        <button class="nb-btn sq bg-sky" id="copyBtn" type="button" title="Copy Invite"></button>
        <button class="nb-btn sm bg-pink" id="resetBtn" type="button">Rematch</button>
      </div>
    </header>

    <main class="game-main">
      <div style="min-width:0;">
        <div id="gPlayersStrip" class="players-strip"></div>
        <div class="game-stage-card">
          <div id="gStage" class="board-max"></div>
          <div class="stickers-layer" id="gameStickersLayer"></div>
        </div>
        <div class="sticker-dock-wrap" id="gameDockWrap"></div>
      </div>

      <aside class="side-col">
        <div class="chat-box">
          <div style="background:#FF85B3;color:#141414;border-bottom:var(--bw) solid #141414;padding:8px 11px;display:flex;justify-content:space-between;align-items:center;font-family:'Fredoka',sans-serif;font-weight:700;font-size:13.5px;">
            <span>Table Chat &amp; Log</span>
            <span class="nb-pill bg-yellow" style="font-size:10px;" id="roomCodeBadge">#__GAME_ID__</span>
          </div>
          <div class="chat-msgs" id="gameChatMsgs"></div>
          <form class="chat-in-row" id="chatForm">
            <input type="text" id="chatInput" class="nb-input" maxlength="200" placeholder="Cheer for your bestie..." autocomplete="off" />
            <button class="nb-btn sq bg-pink" id="gChatSendBtn" type="submit" title="Send"></button>
          </form>
        </div>
      </aside>
    </main>
  </div>

  <div class="modal-bg" id="victoryModal" onclick="if(event.target===this) closeModal('victoryModal')">
    <div class="modal-box" style="text-align:center;background:#FFE169;">
      <span class="nb-pill bg-pink" id="vicBadge" style="font-size:12px;">VICTORY</span>
      <div id="vicMascot" style="margin:12px 0 6px;"></div>
      <h2 id="vicTitle" style="font-size:23px;margin-bottom:5px;">Winner!</h2>
      <p id="vicSub" style="margin:0 0 13px;font-size:12.5px;font-weight:700;">So cozy &amp; well played!</p>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
        <button class="nb-btn bg-pink" type="button" onclick="closeModal('victoryModal'); doRematch(true);">Play Again</button>
        <a class="nb-btn bg-cream" href="/games">All Games</a>
      </div>
    </div>
  </div>

  <div class="modal-bg" id="promoteModal">
    <div class="modal-box" style="text-align:center;background:#FFFDF5;">
      <span class="nb-pill bg-yellow">PROMOTE PAWN</span>
      <h3 style="font-size:19px;margin-top:8px;">Choose a Piece</h3>
      <div class="promote-grid" id="promoteChoices"></div>
    </div>
  </div>

  __THEME_MODALS__

  <script>
    __THEME_JS__

    const GAME_ID = "__GAME_ID__";
    const GAME_TYPE = "__GAME_TYPE__";
    const BUDDY_IDS = Object.fromEntries(BUDDIES.map((b) => [b.id, b]));
    const COLOR_NAMES = ['Pink', 'Mint', 'Sky', 'Honey'];
    const SEAT_BGS = ['bg-pink', 'bg-mint', 'bg-sky', 'bg-yellow'];

    const cidKey = 'zubi_gcid_' + GAME_ID;
    let myCid = sessionStorage.getItem(cidKey);
    if (!myCid) {
      myCid = Math.random().toString(36).slice(2, 10);
      sessionStorage.setItem(cidKey, myCid);
    }

    let myName = '';
    let myAvatar = 'mimi';
    try {
      myName = localStorage.getItem('zubi_name') || '';
      myAvatar = localStorage.getItem('zubi_avatar') || 'mimi';
    } catch (e) {}
    if (!BUDDY_IDS[myAvatar]) myAvatar = 'mimi';

    const nameInput = document.getElementById('nameInput');
    nameInput.value = myName;

    let joined = false;
    let playMode = 'online';
    let mySeat = -1;
    let currentData = null;
    let localState = null;
    let localSeq = 1;
    let localAnimSeq = 0;
    let lastSeq = -1;
    let lastMsgId = 0;
    let lastReactId = 0;
    let lastAnimId = 0;
    let lastShotId = 0;
    let lastPlayersHash = '';
    let lastWinnerKey = '';
    let polling = false;
    let pollIv = null;
    let sendingMove = false;
    let isAnimating = false;
    let animGen = 0;
    let pendingRenderState = null;
    let roomGone = false;
    let botTimer = null;
    let lastAimSentAt = 0;

    function activeGameState() {
      return playMode === 'online' ? (currentData ? currentData.state : null) : localState;
    }

    function sendCarromAim(aimObj, force) {
      if (playMode !== 'online' || roomGone || !joined) return;
      const now = Date.now();
      if (!force && (now - lastAimSentAt) < 120) return;
      lastAimSentAt = now;
      fetch('/api/games/' + encodeURIComponent(GAME_ID) + '/sync', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          cid: myCid,
          name: myName,
          avatar: myAvatar,
          action: 'aim',
          aim: aimObj
        })
      }).catch(() => {});
    }

    function makeLocalState(gtype, firstTurn) {
      firstTurn = firstTurn || 0;
      if (gtype === 'ttt') {
        return { board: Array(9).fill(null), turn: firstTurn, firstTurn, winner: null, winLine: [], scores: [0, 0], round: 1, anim: null };
      }
      if (gtype === 'c4') {
        return { board: Array.from({ length: 6 }, () => Array(7).fill(null)), turn: firstTurn, firstTurn, winner: null, winCells: [], scores: [0, 0], round: 1, anim: null };
      }
      if (gtype === 'snakes') {
        return { positions: [1, 1, 1, 1], dice: 0, turn: firstTurn, firstTurn, winner: null, note: 'Roll 6 for a bonus turn!', anim: null };
      }
      if (gtype === 'ludo') {
        return { tokens: [[-1,-1,-1,-1],[-1,-1,-1,-1],[-1,-1,-1,-1],[-1,-1,-1,-1]], dice: 0, phase: 'roll', turn: firstTurn, firstTurn, winner: null, note: 'Roll 6 to bring a pawn out!', anim: null };
      }
      if (gtype === 'chess') {
        return {
          board: [
            ['r','n','b','q','k','b','n','r'],
            ['p','p','p','p','p','p','p','p'],
            ['','','','','','','',''],
            ['','','','','','','',''],
            ['','','','','','','',''],
            ['','','','','','','',''],
            ['P','P','P','P','P','P','P','P'],
            ['R','N','B','Q','K','B','N','R']
          ],
          turn: 0, firstTurn: 0, winner: null,
          castling: { K: true, Q: true, k: true, q: true },
          enPassant: null, captured: { w: [], b: [] },
          timers: [300, 300], inCheck: false, lastMove: null,
          drawOffer: null, note: 'White moves first', anim: null
        };
      }
      if (gtype === 'carrom') {
        const coins = [{ id: 0, t: 'q', x: 240, y: 240, r: 11, pocketed: false }];
        let cid = 1;
        for (let i = 0; i < 6; i++) {
          const a = (i * Math.PI) / 3;
          coins.push({ id: cid++, t: i % 2 === 0 ? 'w' : 'b', x: Math.round((240 + Math.cos(a) * 23) * 10) / 10, y: Math.round((240 + Math.sin(a) * 23) * 10) / 10, r: 11, pocketed: false });
        }
        for (let i = 0; i < 12; i++) {
          const a = (i * Math.PI) / 6;
          coins.push({ id: cid++, t: i % 2 === 0 ? 'w' : 'b', x: Math.round((240 + Math.cos(a) * 46) * 10) / 10, y: Math.round((240 + Math.sin(a) * 46) * 10) / 10, r: 11, pocketed: false });
        }
        return { coins, scores: [0, 0], turn: firstTurn, firstTurn, winner: null, queenPendingBy: null, queenCovered: false, note: 'Pull striker back to shoot!', lastShot: null };
      }
      return { turn: 0, winner: null };
    }

    function getActiveSeats() {
      if (playMode !== 'online') {
        return (GAME_TYPE === 'ludo' || GAME_TYPE === 'snakes') ? [0, 1, 2, 3] : [0, 1];
      }
      const seats = ((currentData && currentData.players) || [])
        .map((p) => Number(p.seat))
        .filter((s) => !isNaN(s) && s >= 0)
        .sort((a, b) => a - b);
      if (seats.length) return seats;
      return [0];
    }

    function getSeatMap() {
      const map = {};
      if (playMode !== 'online') {
        const is4 = GAME_TYPE === 'ludo' || GAME_TYPE === 'snakes';
        if (is4) {
          BUDDIES.forEach((b, i) => {
            const label = i === 0 ? (myName || b.name) : (playMode === 'bot' ? b.name + ' Bot' : b.name);
            map[i] = { seat: i, cid: i === 0 ? myCid : ('local-' + i), name: label, avatar: i === 0 ? myAvatar : b.id, online: true };
          });
        } else {
          map[0] = { seat: 0, cid: myCid, name: myName || 'Player 1', avatar: myAvatar, online: true };
          const opp = myAvatar === 'yuki' ? 'mimi' : 'yuki';
          map[1] = { seat: 1, cid: 'local-1', name: playMode === 'bot' ? (BUDDY_IDS[opp].name + ' Bot') : 'Player 2', avatar: opp, online: true };
        }
        return map;
      }
      ((currentData && currentData.players) || []).forEach((p) => {
        map[Number(p.seat)] = p;
      });
      return map;
    }

    function nextActiveSeat(curSeat) {
      if (GAME_TYPE === 'ttt' || GAME_TYPE === 'c4' || GAME_TYPE === 'chess' || GAME_TYPE === 'carrom') {
        return 1 - (curSeat % 2);
      }
      const seats = getActiveSeats();
      if (seats.length >= 2) {
        const idx = seats.indexOf(curSeat);
        return idx >= 0 ? seats[(idx + 1) % seats.length] : seats[0];
      }
      return curSeat;
    }

    function canAct(st) {
      if (!st || isAnimating || sendingMove) return false;
      if (st.winner !== null && st.winner !== undefined) return false;
      if (playMode === 'local') return true;
      if (playMode === 'bot') return st.turn === 0;
      return mySeat >= 0 && st.turn === mySeat;
    }

    function getEffectiveSeat(st) {
      if (playMode === 'local') return st ? (st.turn || 0) : 0;
      if (playMode === 'bot') return 0;
      return mySeat;
    }

    function syncModeUI() {
      const btn = document.getElementById('modeBtn');
      if (playMode === 'online') { btn.textContent = 'Online'; btn.className = 'nb-btn sm bg-mint'; }
      else if (playMode === 'bot') { btn.textContent = 'vs Bot'; btn.className = 'nb-btn sm bg-lilac'; }
      else { btn.textContent = '2P Local'; btn.className = 'nb-btn sm bg-yellow'; }
      document.getElementById('copyBtn').classList.toggle('hidden', playMode !== 'online');
      document.getElementById('roomCodeBadge').textContent = playMode === 'online' ? ('#' + GAME_ID) : (playMode === 'bot' ? 'VS BOT' : 'LOCAL');
    }

    function renderJoinPicker() {
      const grid = document.getElementById('buddyPicker');
      grid.innerHTML = BUDDIES.map((b) =>
        `<div class="buddy-tile ${b.bg} ${myAvatar === b.id ? 'selected' : ''}" data-b="${b.id}">` +
        `<span class="buddy-corner-star">${STICKERS.star(24)}</span>` +
        `<div>${renderBuddySVG(b.id, { size: 52 })}</div>` +
        `<div style="margin-top:2px;">${escapeHtml(b.name)}</div>` +
        `</div>`
      ).join('');
      grid.querySelectorAll('[data-b]').forEach((tile) => {
        tile.addEventListener('click', () => {
          playSfx('pop');
          myAvatar = tile.getAttribute('data-b');
          try { localStorage.setItem('zubi_avatar', myAvatar); } catch (e) {}
          renderJoinPicker();
        });
      });
    }

    function addChat(m, withSfx) {
      const box = document.getElementById('gameChatMsgs');
      if (m.sys) {
        const s = document.createElement('div');
        s.className = 'c-sys';
        s.textContent = m.text;
        box.appendChild(s);
      } else {
        const bub = document.createElement('div');
        const isMe = m.name === myName && !m.remote;
        bub.className = 'c-bub ' + (isMe ? 'me' : 'bg-cream');
        if (m.html) {
          const b = document.createElement('strong');
          b.textContent = m.name + ':';
          const sp = document.createElement('span');
          sp.innerHTML = m.html;
          bub.append(b, sp);
        } else {
          const av = document.createElement('span');
          av.style.display = 'inline-flex';
          av.innerHTML = renderBuddySVG(BUDDY_IDS[m.avatar] ? m.avatar : 'mimi', { size: 17, faceOnly: true });
          const b = document.createElement('strong');
          b.textContent = m.name + ':';
          const sp = document.createElement('span');
          sp.textContent = m.text;
          bub.append(av, b, sp);
          if (withSfx && m.name !== myName) playSfx('chat');
        }
        box.appendChild(bub);
      }
      box.scrollTop = box.scrollHeight;
    }

    function updateTurnAndSeatUI(st) {
      const map = getSeatMap();
      const seatBadge = document.getElementById('seatBadge');
      const turnPill = document.getElementById('gTurnPill');
      const effSeat = playMode === 'online' ? mySeat : 0;

      if (playMode === 'bot') seatBadge.textContent = 'vs Bot';
      else if (playMode === 'local') seatBadge.textContent = 'Pass & Play';
      else if (effSeat >= 0) {
        if (GAME_TYPE === 'chess') seatBadge.textContent = effSeat === 0 ? 'White' : 'Black';
        else if (GAME_TYPE === 'ttt') seatBadge.textContent = effSeat === 0 ? 'Pink Bow' : 'Cocoa Heart';
        else if (GAME_TYPE === 'c4') seatBadge.textContent = effSeat === 0 ? 'Pink Chip' : 'Honey Chip';
        else if (GAME_TYPE === 'carrom') seatBadge.textContent = effSeat === 0 ? 'Cream Coins' : 'Cocoa Coins';
        else seatBadge.textContent = 'You: ' + COLOR_NAMES[effSeat % 4];
      } else {
        seatBadge.textContent = 'Spectator';
      }

      if (st.winner !== null && st.winner !== undefined) {
        const txt = st.winner === -1
          ? 'DRAW MATCH'
          : (((map[st.winner] && map[st.winner].name) || ('Player ' + (st.winner + 1))).toUpperCase() + ' WINS!');
        turnPill.innerHTML = '<span class="status-dot"></span> ' + escapeHtml(txt);
        turnPill.className = 'nb-pill bg-yellow';
        return;
      }

      const tSeat = st.turn || 0;
      const isBotThinking = playMode === 'bot' && tSeat > 0;
      const tName = (map[tSeat] && map[tSeat].name) || ('Player ' + (tSeat + 1));
      const dotCls = isBotThinking ? 'status-dot thinking' : 'status-dot';
      const label = (playMode === 'online' && tSeat === mySeat)
        ? 'YOUR TURN'
        : (isBotThinking ? (tName.toUpperCase() + ' THINKING...') : (tName.toUpperCase() + "'S TURN"));
      turnPill.innerHTML = `<span class="${dotCls}"></span> ${escapeHtml(label)}`;
      turnPill.className = 'nb-pill ' + (isBotThinking ? 'bg-peach' : 'bg-mint');
    }

    function renderPlayersStrip(st) {
      const strip = document.getElementById('gPlayersStrip');
      const map = getSeatMap();
      const seats = playMode === 'online'
        ? Object.keys(map).map(Number).sort((a, b) => a - b)
        : getActiveSeats();
      const list = seats.map((s) => map[s]).filter(Boolean);
      const tSeat = st.turn || 0;
      const scores = st.scores || [];
      const timers = st.timers || [];
      const hash = JSON.stringify({ list, tSeat, scores, timers, tokens: st.tokens, positions: st.positions, winner: st.winner, playMode });
      if (hash === lastPlayersHash) return;
      lastPlayersHash = hash;

      strip.className = 'players-strip ' + (list.length > 2 ? 'four-p' : '');
      strip.innerHTML = '';
      list.forEach((p) => {
        const sIdx = Number(p.seat);
        const card = document.createElement('div');
        const isActive = (st.winner === null || st.winner === undefined) && sIdx === tSeat;
        const isOff = playMode === 'online' && p.online === false;
        card.className = 'p-card ' + SEAT_BGS[sIdx % 4] + (isActive ? ' active-turn' : '') + (isOff ? ' offline' : '');
        const star = isActive ? '<span class="turn-star-pos">' + STICKERS.star(20) + '</span>' : '';
        const av = renderBuddySVG(BUDDY_IDS[p.avatar] ? p.avatar : 'mimi', {
          size: list.length > 2 ? 28 : 34,
          crown: GAME_TYPE === 'chess' && sIdx === 1,
          mood: (playMode === 'bot' && sIdx > 0 && isActive) ? 'think' : ''
        });
        let sub = '';
        if (isOff) sub = 'Offline';
        else if (GAME_TYPE === 'chess' && timers.length === 2) sub = fmtTime(timers[sIdx]);
        else if (GAME_TYPE === 'ludo' && st.tokens && st.tokens[sIdx]) sub = st.tokens[sIdx].filter((t) => t === 56).length + '/4 Home';
        else if (GAME_TYPE === 'snakes' && st.positions) sub = 'Tile ' + (st.positions[sIdx] || 1);
        else if (scores[sIdx] !== undefined) sub = scores[sIdx] + (GAME_TYPE === 'carrom' ? ' pts' : ' wins');
        else sub = GAME_TYPE === 'chess' ? (sIdx === 0 ? 'White' : 'Black') : COLOR_NAMES[sIdx % 4];

        card.innerHTML =
          `${star}<div class="p-avatar">${av}</div>` +
          `<div style="min-width:0;flex:1;">` +
          `<div class="p-nm" style="font-family:'Fredoka',sans-serif;font-weight:700;font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;"></div>` +
          `<div class="p-sb" style="font-size:10.5px;font-weight:800;"></div>` +
          `</div>`;
        card.querySelector('.p-nm').textContent = p.name;
        card.querySelector('.p-sb').textContent = sub;
        strip.appendChild(card);
      });
    }

    function maybeShowVictory(st, key, isFirstLoad) {
      if (st.winner === null || st.winner === undefined) {
        lastWinnerKey = '';
        return;
      }
      if (isFirstLoad) {
        lastWinnerKey = key;
        return;
      }
      if (lastWinnerKey === key) return;
      lastWinnerKey = key;
      const map = getSeatMap();
      if (st.winner === -1) {
        document.getElementById('vicBadge').textContent = 'DRAW';
        document.getElementById('vicMascot').innerHTML = renderBuddySVG('mimi', { size: 70 }) + renderBuddySVG('yuki', { size: 70 });
        document.getElementById('vicTitle').textContent = "It's a Draw!";
        document.getElementById('vicSub').textContent = st.note || 'Evenly matched besties!';
        playSfx('pop');
        openModal('victoryModal');
      } else {
        const w = map[st.winner];
        const wName = w ? w.name : ('Player ' + (st.winner + 1));
        const wAv = (w && BUDDY_IDS[w.avatar]) ? w.avatar : 'mimi';
        document.getElementById('vicBadge').textContent = 'VICTORY';
        document.getElementById('vicMascot').innerHTML = renderBuddySVG(wAv, { size: 84, mood: 'happy' });
        document.getElementById('vicTitle').textContent = wName + ' Wins!';
        document.getElementById('vicSub').textContent = st.note || 'So cozy & well played!';
        playSfx('win');
        launchConfetti(32);
        openModal('victoryModal');
      }
    }

    function flushPendingRender() {
      isAnimating = false;
      if (pendingRenderState) {
        const next = pendingRenderState;
        pendingRenderState = null;
        lastPlayersHash = '';
        updateTurnAndSeatUI(next);
        renderPlayersStrip(next);
        if (typeof renderBoardByType === 'function') renderBoardByType(next);
      }
    }

    function animateDiceEl(wrapEl, finalVal, gen, onDone) {
      playSfx('dice');
      if (!wrapEl) { if (onDone && gen === animGen) onDone(); return; }
      wrapEl.classList.add('tumbling');
      let ticks = 0;
      const iv = setInterval(() => {
        if (gen !== animGen) { clearInterval(iv); return; }
        wrapEl.innerHTML = renderDieSVG(1 + Math.floor(Math.random() * 6), 44);
        ticks += 1;
        if (ticks >= 6) {
          clearInterval(iv);
          wrapEl.classList.remove('tumbling');
          wrapEl.innerHTML = renderDieSVG(finalVal || 1, 44);
          if (onDone && gen === animGen) onDone();
        }
      }, 58);
    }

    function applyServerData(data, forceRender) {
      if (playMode !== 'online') return;
      const firstLoad = currentData === null;
      currentData = data;
      const me = (data.players || []).find((p) => p.cid === myCid);
      mySeat = me ? Number(me.seat) : -1;

      (data.messages || []).forEach((m) => {
        if (m.id > lastMsgId) {
          lastMsgId = m.id;
          addChat({ name: m.name, text: m.text, avatar: m.avatar, sys: m.sys, remote: m.name !== myName }, !firstLoad);
        }
      });
      (data.reactions || []).forEach((r) => {
        if (r.id > lastReactId) {
          lastReactId = r.id;
          if (!firstLoad && r.sender !== myCid) {
            playSfx('squeak');
            spawnFloatStickers(r.sticker, 'gameStickersLayer', 3);
          }
        }
      });

      const st = data.state || {};
      updateTurnAndSeatUI(st);
      renderPlayersStrip(st);
      maybeShowVictory(st, 'o-' + data.seq, firstLoad);

      if (data.seq !== lastSeq || forceRender) {
        lastSeq = data.seq;
        if (typeof resetChessSelection === 'function' && !forceRender) resetChessSelection();
        if (firstLoad || forceRender) {
          if (st.anim && typeof st.anim.id === 'number') lastAnimId = Math.max(lastAnimId, st.anim.id);
          if (st.lastShot && typeof st.lastShot.id === 'number') lastShotId = Math.max(lastShotId, st.lastShot.id);
          if (typeof renderBoardByType === 'function') renderBoardByType(st);
          return;
        }
        if (GAME_TYPE === 'carrom' && st.lastShot && st.lastShot.id > lastShotId && st.lastShot.shooter !== myCid) {
          lastShotId = st.lastShot.id;
          if (typeof handleRemoteCarromShot === 'function') {
            handleRemoteCarromShot(st.lastShot);
            return;
          }
        }
        if (isAnimating) {
          pendingRenderState = st;
        } else if (typeof renderBoardByType === 'function') {
          renderBoardByType(st);
        }
      } else if (GAME_TYPE === 'carrom' && !isAnimating && typeof onRemoteCarromAim === 'function') {
        onRemoteCarromAim(data.live_aim || null, st);
      }
    }

    async function sendGameAction(action, extra) {
      if (playMode !== 'online' || roomGone) return null;
      const isMove = (action === 'state' || action === 'resign' || action === 'draw_offer' || action === 'draw_accept' || action === 'draw_decline');
      if (isMove) {
        if (sendingMove) return null;
        sendingMove = true;
      }
      try {
        const payload = Object.assign({
          cid: myCid,
          name: myName,
          avatar: myAvatar,
          action: action,
          since: lastMsgId,
          since_react: lastReactId
        }, extra || {});
        if (action === 'state') payload.base_seq = lastSeq;
        const res = await fetch('/api/games/' + encodeURIComponent(GAME_ID) + '/sync', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        if (res.status === 404) {
          roomGone = true;
          document.getElementById('gTurnPill').innerHTML = '<span class="status-dot off"></span> ROOM EXPIRED';
          showToast('Game room expired!');
          return null;
        }
        if (!res.ok) {
          if (isMove) {
            isAnimating = false;
            showToast('Move failed — try again');
            if (currentData && typeof renderBoardByType === 'function') renderBoardByType(currentData.state);
          }
          return null;
        }
        const data = await res.json();
        if (data.stale) {
          animGen += 1;
          isAnimating = false;
          pendingRenderState = null;
          if (typeof resetChessSelection === 'function') resetChessSelection();
          showToast('Out of sync — refreshed!');
          applyServerData(data, true);
          return data;
        }
        applyServerData(data, false);
        return data;
      } catch (e) {
        if (isMove) {
          isAnimating = false;
          showToast('Network error — refreshed!');
          if (currentData && typeof renderBoardByType === 'function') renderBoardByType(currentData.state);
        }
        return null;
      } finally {
        if (isMove) sendingMove = false;
      }
    }

    async function pollGame() {
      if (!joined || playMode !== 'online' || roomGone || polling || sendingMove || document.hidden) return;
      polling = true;
      const sig = ZubiNav.makeSignal();
      try {
        const q = new URLSearchParams({
          cid: myCid,
          name: myName,
          avatar: myAvatar,
          since: String(lastMsgId),
          since_react: String(lastReactId)
        });
        const res = await fetch('/api/games/' + encodeURIComponent(GAME_ID) + '/sync?' + q.toString(), {
          cache: 'no-store',
          signal: sig.signal
        });
        if (res.status === 404) {
          roomGone = true;
          document.getElementById('gTurnPill').innerHTML = '<span class="status-dot off"></span> ROOM EXPIRED';
        } else if (res.ok) {
          applyServerData(await res.json(), false);
        }
      } catch (e) {} finally {
        sig.done();
        polling = false;
      }
    }

    function commitMove(nextState) {
      if (playMode === 'online') {
        return sendGameAction('state', { state: nextState });
      }
      localSeq += 1;
      if (nextState.anim) {
        localAnimSeq += 1;
        nextState.anim.id = localAnimSeq;
      }
      if (nextState.lastShot) {
        localAnimSeq += 1;
        nextState.lastShot.id = localAnimSeq;
        if (nextState.lastShot.shooter === myCid) {
          lastShotId = localAnimSeq;
        }
      }
      localState = nextState;
      lastPlayersHash = '';
      updateTurnAndSeatUI(localState);
      renderPlayersStrip(localState);
      maybeShowVictory(localState, 'l-' + localSeq, false);
      if (typeof renderBoardByType === 'function') renderBoardByType(localState);
      if (playMode === 'bot' && localState.winner === null && localState.turn > 0) {
        clearTimeout(botTimer);
        botTimer = setTimeout(() => {
          if (playMode === 'bot' && typeof maybeRunBotTurn === 'function') maybeRunBotTurn(localState);
        }, 560);
      }
      return Promise.resolve({ ok: true });
    }

    function sendSpecialAction(action) {
      if (playMode === 'online') return sendGameAction(action);
      const st = activeGameState();
      if (!st) return;
      if (action === 'resign' && st.winner === null) {
        const next = JSON.parse(JSON.stringify(st));
        const loser = getEffectiveSeat(st);
        next.winner = 1 - loser;
        next.drawOffer = null;
        next.note = 'Resigned';
        commitMove(next);
      } else if (action === 'draw_offer' && st.winner === null) {
        showToast(playMode === 'bot' ? 'Bot accepted the draw!' : 'Draw agreed!');
        const next = JSON.parse(JSON.stringify(st));
        next.winner = -1;
        next.note = 'Draw agreed!';
        commitMove(next);
      }
    }

    function startPolling() {
      if (pollIv) clearInterval(pollIv);
      const ms = GAME_TYPE === 'carrom' ? 450 : 950;
      pollIv = setInterval(pollGame, ms);
    }

    function enterWithMode(mode) {
      ZubiSFX.unlock();
      playSfx('place');
      myName = (nameInput.value.trim() || 'Bestie').slice(0, 18);
      try { localStorage.setItem('zubi_name', myName); } catch (e) {}
      playMode = mode;
      joined = true;
      document.getElementById('joinOverlay').classList.add('hidden');
      syncModeUI();
      animGen += 1;
      clearTimeout(botTimer);
      if (typeof stopBoardLoops === 'function') stopBoardLoops();
      if (typeof resetBoardMemory === 'function') resetBoardMemory();
      lastPlayersHash = '';
      lastWinnerKey = '';
      if (mode === 'online') {
        currentData = null;
        lastSeq = -1;
        lastAnimId = 0;
        lastShotId = 0;
        sendGameAction('join');
        startPolling();
      } else {
        if (pollIv) { clearInterval(pollIv); pollIv = null; }
        localSeq = 1;
        localAnimSeq = 0;
        lastAnimId = 0;
        lastShotId = 0;
        localState = makeLocalState(GAME_TYPE, 0);
        updateTurnAndSeatUI(localState);
        renderPlayersStrip(localState);
        addChat({ sys: true, text: mode === 'bot' ? 'Solo vs Bot started (local match)' : '2P Local Pass & Play started' });
        if (typeof renderBoardByType === 'function') renderBoardByType(localState);
      }
    }

    function cyclePlayMode() {
      if (!joined) return;
      playSfx('pop');
      const next = playMode === 'online' ? 'bot' : (playMode === 'bot' ? 'local' : 'online');
      enterWithMode(next);
      showToast(next === 'online' ? 'Switched to Online Table' : (next === 'bot' ? 'Switched to Solo vs Bot' : 'Switched to 2P Local'));
    }

    async function doRematch(skipConfirm) {
      const st = activeGameState();
      const inProgress = st && st.winner === null && (playMode === 'online' ? (currentData && currentData.seq > 1) : localSeq > 1);
      if (!skipConfirm && inProgress) {
        const ok = await zubiConfirm({
          badge: 'REMATCH',
          title: 'Restart Match?',
          body: 'Current progress will reset and the next round will start.',
          okText: 'Rematch',
          okClass: 'bg-pink'
        });
        if (!ok) return;
      }
      playSfx('pop');
      animGen += 1;
      clearTimeout(botTimer);
      if (typeof stopBoardLoops === 'function') stopBoardLoops();
      if (typeof resetBoardMemory === 'function') resetBoardMemory();
      isAnimating = false;
      pendingRenderState = null;
      lastWinnerKey = '';
      if (playMode === 'online') {
        sendGameAction('reset');
      } else {
        const old = localState || {};
        const oldFirst = Number(old.firstTurn || 0);
        const nextFirst = (GAME_TYPE === 'ttt' || GAME_TYPE === 'c4' || GAME_TYPE === 'carrom') ? (1 - (oldFirst % 2)) : 0;
        const fresh = makeLocalState(GAME_TYPE, nextFirst);
        if (old.scores && fresh.scores) fresh.scores = old.scores.slice();
        if (fresh.round != null) fresh.round = Number(old.round || 1) + 1;
        localSeq += 1;
        localState = fresh;
        lastPlayersHash = '';
        updateTurnAndSeatUI(localState);
        renderPlayersStrip(localState);
        if (typeof renderBoardByType === 'function') renderBoardByType(localState);
        if (playMode === 'bot' && localState.turn > 0 && typeof maybeRunBotTurn === 'function') {
          botTimer = setTimeout(() => maybeRunBotTurn(localState), 520);
        }
      }
    }

    let _promCb = null;
    function openPromotePicker(isWhite) {
      const box = document.getElementById('promoteChoices');
      const opts = [['q', 'Queen'], ['r', 'Rook'], ['b', 'Bishop'], ['n', 'Knight']];
      box.innerHTML = opts.map(([t, label]) =>
        `<button type="button" class="prom-btn" data-pt="${t}">` +
        `<div style="width:42px;height:42px;display:flex;align-items:center;justify-content:center;">${chessPieceSVG((isWhite ? 'w' : 'b') + t)}</div>` +
        `<span>${label}</span></button>`
      ).join('');
      box.querySelectorAll('[data-pt]').forEach((btn) => {
        btn.addEventListener('click', () => {
          closeModal('promoteModal');
          const cb = _promCb; _promCb = null;
          if (cb) cb(btn.getAttribute('data-pt'));
        });
      });
      openModal('promoteModal');
      return new Promise((res) => { _promCb = res; });
    }

    __GAMES_BOARDS_JS__

    document.addEventListener('DOMContentLoaded', () => {
      document.getElementById('gBackBtn').innerHTML = ICONS.back;
      document.getElementById('gBowIcon').innerHTML = STICKERS.bow(22);
      document.getElementById('copyBtn').innerHTML = ICONS.invite;
      document.getElementById('gChatSendBtn').innerHTML = ICONS.send;
      syncThemeBtns();
      syncMuteBtns();
      renderJoinPicker();

      buildStickerDock('gameDockWrap', 'gameStickersLayer', (key) => {
        if (!joined) return;
        if (playMode === 'online') sendGameAction('react', { sticker: key });
        else addChat({ name: myName || 'You', html: STICKERS[key](22) });
      });

      document.getElementById('joinOnlineBtn').addEventListener('click', () => enterWithMode('online'));
      document.getElementById('joinBotBtn').addEventListener('click', () => enterWithMode('bot'));
      document.getElementById('joinLocalBtn').addEventListener('click', () => enterWithMode('local'));
      document.getElementById('nameInput').addEventListener('keydown', (e) => { if (e.key === 'Enter') enterWithMode('online'); });
      document.getElementById('copyBtn').addEventListener('click', () => copyText(location.href, 'Game invite copied!'));
      document.getElementById('resetBtn').addEventListener('click', () => doRematch(false));

      document.getElementById('chatForm').addEventListener('submit', (e) => {
        e.preventDefault();
        const inp = document.getElementById('chatInput');
        const txt = inp.value.trim();
        if (!txt) return;
        inp.value = '';
        playSfx('pop');
        if (playMode === 'online') sendGameAction('chat', { text: txt });
        else addChat({ name: myName || 'You', avatar: myAvatar, text: txt });
      });

      document.addEventListener('visibilitychange', () => {
        if (!document.hidden && joined && playMode === 'online') pollGame();
      });

      const sendLeave = () => {
        if (!joined || playMode !== 'online') return;
        const body = JSON.stringify({ cid: myCid, name: myName, action: 'leave' });
        navigator.sendBeacon('/api/games/' + encodeURIComponent(GAME_ID) + '/sync', new Blob([body], { type: 'application/json' }));
      };
      window.addEventListener('pagehide', sendLeave);
      window.addEventListener('beforeunload', sendLeave);
    });
  </script>
</body>
</html>
"""

GAME_ROOM_TEMPLATE = (
    _GAME_ROOM_BASE
    .replace("__FONT_LINKS__", FONT_LINKS)
    .replace("__THEME_INIT__", THEME_INIT_SCRIPT)
    .replace("__BASE_CSS__", BASE_CSS)
    .replace("__THEME_MODALS__", THEME_MODALS_HTML)
    .replace("__THEME_JS__", THEME_JS)
)