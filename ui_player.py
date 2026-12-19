from ui_theme import BASE_CSS, FONT_LINKS, THEME_INIT_SCRIPT, THEME_JS, THEME_MODALS_HTML

_PLAYER_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <title>__TITLE__ &bull; Zubi Theater</title>
  __FONT_LINKS__
  __THEME_INIT__
  <style>
    __BASE_CSS__

    body {
      background-color: var(--theater);
      background-image: radial-gradient(#2A253C 1.5px, transparent 1.5px);
      background-size: 18px 18px;
      color: #FFFDF5;
    }
    body.z-pseudo-fs {
      overflow: hidden !important;
    }
    .app-shell.theater {
      max-width: 1240px;
      background-color: var(--theater);
      background-image: radial-gradient(#2A253C 1.5px, transparent 1.5px);
      background-size: 18px 18px;
      color: #FFFDF5;
      border-left: none;
      border-right: none;
      padding-bottom: 28px;
    }
    .top-header.theater-hdr {
      background: #191624;
      border-bottom: var(--bw) solid #FFFFFF;
      color: #FFFDF5;
    }
    .rm-title-grp {
      display: flex;
      align-items: center;
      gap: 8px;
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
      color: #FFFDF5;
    }
    .rm-sub-row {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
      margin-top: 2px;
    }

    .watch-main {
      padding: 12px;
      display: grid;
      grid-template-columns: 1fr;
      gap: 12px;
      align-items: start;
    }
    @media (min-width: 960px) {
      .watch-main {
        grid-template-columns: 1fr 350px;
        padding: 18px 20px;
        gap: 16px;
      }
    }

    /* YOUTUBE-STYLE PLAYER SHELL */
    .video-shell {
      position: relative;
      border: 3px solid #FFFFFF;
      border-radius: 16px;
      box-shadow: 4px 4px 0 #0B0912;
      overflow: hidden;
      background: #000000;
      aspect-ratio: 16 / 9;
      user-select: none;
      touch-action: manipulation;
    }
    .video-shell:fullscreen,
    .video-shell:-webkit-full-screen {
      width: 100vw !important;
      height: 100vh !important;
      max-width: none !important;
      aspect-ratio: auto !important;
      border: none !important;
      border-radius: 0 !important;
      box-shadow: none !important;
      background: #000000;
    }
    .video-shell.pseudo-fs {
      position: fixed !important;
      inset: 0 !important;
      width: 100vw !important;
      height: 100dvh !important;
      max-width: none !important;
      aspect-ratio: auto !important;
      border: none !important;
      border-radius: 0 !important;
      box-shadow: none !important;
      z-index: 9990 !important;
      background: #000000;
    }
    .video-shell video {
      width: 100%;
      height: 100%;
      display: block;
      object-fit: contain;
      background: #000;
      outline: none;
    }

    /* YT OVERLAY CONTROLS */
    .yt-overlay {
      position: absolute;
      inset: 0;
      z-index: 12;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      opacity: 1;
      transition: opacity 0.22s ease;
      pointer-events: none;
    }
    .video-shell.yt-hide .yt-overlay {
      opacity: 0;
    }
    .video-shell.yt-hide .yt-overlay * {
      pointer-events: none !important;
    }
    .yt-top {
      background: linear-gradient(to bottom, rgba(0, 0, 0, 0.72), transparent);
      padding: 10px 12px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      pointer-events: auto;
    }
    .yt-title {
      font-family: 'Fredoka', sans-serif;
      font-size: 13.5px;
      font-weight: 700;
      color: #FFFFFF;
      text-shadow: 0 1px 3px rgba(0, 0, 0, 0.8);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .yt-center {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 24px;
      pointer-events: auto;
    }
    .yt-cbtn {
      width: 48px;
      height: 48px;
      border-radius: 50%;
      border: 2.5px solid #FFFFFF;
      background: rgba(20, 20, 20, 0.68);
      color: #FFFFFF;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      font-family: 'Fredoka', sans-serif;
      font-weight: 700;
      font-size: 12px;
      transition: transform 0.1s ease, background 0.15s ease;
    }
    .yt-cbtn.big {
      width: 60px;
      height: 60px;
      background: rgba(255, 133, 179, 0.92);
      color: #141414;
      border-color: #141414;
      box-shadow: 3px 3px 0 #141414;
    }
    .yt-cbtn:active { transform: scale(0.9); }

    .yt-bottom {
      background: linear-gradient(to top, rgba(0, 0, 0, 0.86) 0%, rgba(0, 0, 0, 0.45) 70%, transparent 100%);
      padding: 20px 12px 10px;
      display: flex;
      flex-direction: column;
      gap: 6px;
      pointer-events: auto;
    }
    .yt-prog-wrap {
      position: relative;
      height: 20px;
      display: flex;
      align-items: center;
      cursor: pointer;
    }
    .yt-prog-track {
      position: relative;
      width: 100%;
      height: 5px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.3);
      overflow: hidden;
      transition: height 0.12s ease;
    }
    .yt-prog-wrap:hover .yt-prog-track { height: 7px; }
    .yt-prog-buf {
      position: absolute;
      left: 0;
      top: 0;
      bottom: 0;
      width: 0%;
      background: rgba(255, 255, 255, 0.45);
    }
    .yt-prog-fill {
      position: absolute;
      left: 0;
      top: 0;
      bottom: 0;
      width: 0%;
      background: #FF4F9A;
    }
    .yt-scrub-in {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      margin: 0;
      opacity: 0;
      cursor: pointer;
      z-index: 3;
    }
    .yt-bar-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
    }
    .yt-bar-left, .yt-bar-right {
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .yt-ibtn {
      width: 34px;
      height: 34px;
      border: none;
      border-radius: 50%;
      background: rgba(255, 255, 255, 0.12);
      color: #FFFFFF;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      padding: 0;
      transition: background 0.12s ease, transform 0.08s ease;
    }
    .yt-ibtn:hover { background: rgba(255, 255, 255, 0.24); }
    .yt-ibtn:active { transform: scale(0.9); }
    .yt-time {
      font-family: 'Fredoka', sans-serif;
      font-size: 11.5px;
      font-weight: 700;
      color: #FFFFFF;
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
    }
    .yt-audio-sel {
      padding: 4px 8px;
      border-radius: 8px;
      border: 1.5px solid #FFFFFF;
      background: rgba(20, 20, 20, 0.78);
      color: #FFE169;
      font-family: 'Fredoka', sans-serif;
      font-weight: 700;
      font-size: 11px;
      outline: none;
      cursor: pointer;
      max-width: 130px;
    }

    .yt-ripple {
      position: absolute;
      top: 50%;
      transform: translateY(-50%);
      padding: 12px 18px;
      border-radius: 999px;
      background: rgba(0, 0, 0, 0.65);
      border: 2px solid #FFE169;
      color: #FFFFFF;
      font-family: 'Fredoka', sans-serif;
      font-weight: 700;
      font-size: 14px;
      pointer-events: none;
      opacity: 0;
      z-index: 20;
      transition: opacity 0.18s ease, transform 0.18s ease;
    }
    .yt-ripple.left { left: 12%; }
    .yt-ripple.right { right: 12%; }
    .yt-ripple.show { opacity: 1; transform: translateY(-50%) scale(1.06); }

    .stage-toast {
      position: absolute;
      top: 12px;
      left: 50%;
      transform: translateX(-50%) translateY(-8px);
      background: #FFE169;
      color: #141414;
      border: 2px solid #141414;
      border-radius: 999px;
      box-shadow: 2px 2px 0 #141414;
      padding: 5px 13px;
      font-family: 'Fredoka', sans-serif;
      font-weight: 700;
      font-size: 12px;
      pointer-events: none;
      opacity: 0;
      transition: all 0.2s ease;
      z-index: 25;
      white-space: nowrap;
      max-width: 90%;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .stage-toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }
    .stage-loading {
      position: absolute;
      inset: 0;
      display: none;
      align-items: center;
      justify-content: center;
      background: rgba(10, 8, 16, 0.55);
      z-index: 16;
      pointer-events: none;
    }
    .stage-loading.show { display: flex; }

    .couch-banner {
      background: var(--lilac);
      color: #141414;
      border: var(--bw) solid #141414;
      border-radius: 14px;
      box-shadow: var(--sh);
      padding: 9px 11px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      position: relative;
      overflow: hidden;
    }
    .music-note {
      position: absolute;
      font-family: 'Fredoka', sans-serif;
      font-weight: 700;
      font-size: 13px;
      color: #141414;
      animation: noteFloat 2.2s ease-out infinite;
    }

    .side-panel {
      background: #231E33;
      border: var(--bw) solid #FFFFFF;
      border-radius: 18px;
      box-shadow: 4px 4px 0 #0B0912;
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }
    .side-head {
      background: #FF85B3;
      color: #141414;
      border-bottom: var(--bw) solid #141414;
      padding: 9px 12px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-family: 'Fredoka', sans-serif;
      font-weight: 700;
      font-size: 14px;
    }
    .buddies-grid {
      padding: 10px;
      border-bottom: var(--bw) solid #141414;
      background: #2D2742;
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(68px, 1fr));
      gap: 7px;
    }
    .buddy-card {
      background: #FFF9EB;
      color: #141414;
      border: 2px solid #141414;
      border-radius: 12px;
      box-shadow: 2px 2px 0 #141414;
      padding: 6px 4px;
      text-align: center;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 3px;
    }
    .buddy-card.speaking .buddy-av {
      border-color: #16A34A;
      animation: pinkPulse 1.1s infinite;
    }
    .buddy-av {
      width: 42px;
      height: 42px;
      border-radius: 50%;
      background: #FFFFFF;
      border: 2px solid #141414;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
    }
    .buddy-name {
      font-size: 10.5px;
      font-weight: 800;
      max-width: 64px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .side-panel .chat-box {
      border: none;
      border-radius: 0;
      box-shadow: none;
      background: #231E33;
    }
    .side-panel .chat-msgs { height: 220px; }
    @media (min-width: 960px) {
      .side-panel .chat-msgs { height: 340px; }
    }
    .side-panel .chat-in-row {
      background: #2D2742;
      border-top: var(--bw) solid #141414;
    }

    .join-overlay {
      position: fixed;
      inset: 0;
      z-index: 70;
      padding: 16px;
      background: rgba(25, 22, 36, 0.94);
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
      box-shadow: 5px 5px 0 #FF85B3;
      padding: 18px 14px;
      overflow: hidden;
      text-align: center;
    }
    .join-notch {
      position: absolute;
      top: 38%;
      width: 22px;
      height: 22px;
      background: #191624;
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
      margin: 11px 0 13px;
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
      transition: transform 0.1s ease;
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
  </style>
</head>
<body>
  <div id="joinOverlay" class="join-overlay">
    <div class="join-ticket-outer">
      <div class="join-notch l"></div>
      <div class="join-notch r"></div>
      <span class="nb-pill bg-yellow">COZY CINEMA TICKET</span>
      <h2 style="font-size:21px;margin:9px 0 6px;line-height:1.18;overflow-wrap:anywhere;">__TITLE__</h2>
      <div style="display:flex;justify-content:center;gap:6px;margin-bottom:9px;">
        <span class="nb-pill bg-mint">LIVE SYNC</span>
        <span class="nb-pill bg-sky">__SIZE__</span>
      </div>
      <div style="background:#FF85B3;border:2px solid #141414;border-radius:9px;padding:4px;font-family:'Fredoka',sans-serif;font-weight:700;font-size:12px;">
        PICK YOUR WATCH BUDDY!
      </div>
      <div class="buddy-2x2" id="buddyPicker"></div>
      <label for="nameInput" style="font-size:11px;font-weight:800;display:block;text-align:left;margin-bottom:4px;">YOUR NICKNAME</label>
      <input type="text" id="nameInput" class="nb-input" maxlength="18" placeholder="Apna naam (e.g. Zubi / Asif)" />
      <button id="joinBtn" class="nb-btn bg-pink" style="width:100%;margin-top:10px;font-size:15px;" type="button">ENTER THEATER</button>
    </div>
  </div>

  <div class="app-shell theater">
    <header class="top-header theater-hdr">
      <div class="rm-title-grp">
        <a class="nb-btn sq bg-cream" id="backBtn" href="/" title="Back to Home"></a>
        <div style="min-width:0;">
          <div class="rm-title">__TITLE__</div>
          <div class="rm-sub-row">
            <span class="nb-pill bg-mint" style="padding:1px 7px;font-size:9.5px;"><span id="connDot" class="status-dot off"></span><span id="connText">Connecting</span></span>
            <span id="voicePill" class="nb-pill bg-cream" style="padding:1px 7px;font-size:9.5px;">Mic Off</span>
          </div>
        </div>
      </div>
      <div class="hdr-right">
        <button class="nb-btn sq bg-cream" id="voiceMicBtn" type="button" title="Toggle Live Voice Mic"></button>
        <button class="nb-btn sq bg-lilac" id="copyBtn" type="button" title="Copy Room Invite"></button>
        <button class="nb-btn sq bg-peach" id="resyncBtn" type="button" title="Force Sync"></button>
      </div>
    </header>

    <main class="watch-main">
      <div style="display:flex;flex-direction:column;gap:10px;min-width:0;">
        <div class="video-shell" id="videoShell">
          <video id="player" playsinline webkit-playsinline preload="auto"></video>
          <div class="stickers-layer" id="watchStickersLayer"></div>
          <div id="stageLoading" class="stage-loading"><span class="nb-pill bg-yellow">Loading stream...</span></div>
          <div id="stageToast" class="stage-toast">Synced</div>
          <div id="ytRippleL" class="yt-ripple left">&laquo; 10s</div>
          <div id="ytRippleR" class="yt-ripple right">10s &raquo;</div>

          <div class="yt-overlay" id="ytOverlay">
            <div class="yt-top">
              <span class="yt-title">__TITLE__</span>
              <span class="nb-pill bg-yellow" style="font-size:10px;padding:2px 8px;">__SIZE__</span>
            </div>

            <div class="yt-center">
              <button class="yt-cbtn" id="ytBack10" type="button" title="Back 10s">-10s</button>
              <button class="yt-cbtn big" id="ytCenterPlay" type="button" title="Play / Pause"></button>
              <button class="yt-cbtn" id="ytFwd10" type="button" title="Forward 10s">+10s</button>
            </div>

            <div class="yt-bottom">
              <div class="yt-prog-wrap">
                <div class="yt-prog-track">
                  <div id="ytProgBuf" class="yt-prog-buf"></div>
                  <div id="ytProgFill" class="yt-prog-fill"></div>
                </div>
                <input type="range" id="vidScrub" class="yt-scrub-in" min="0" max="1000" value="0" />
              </div>
              <div class="yt-bar-row">
                <div class="yt-bar-left">
                  <button class="yt-ibtn" id="ytSmallPlay" type="button" title="Play / Pause"></button>
                  <button class="yt-ibtn" id="ytVolBtn" type="button" title="Mute / Unmute Video"></button>
                  <span id="timeBadge" class="yt-time">00:00 / 00:00</span>
                </div>
                <div class="yt-bar-right">
                  <select id="audioSelect" class="yt-audio-sel hidden" title="Switch Audio Track"></select>
                  <button class="yt-ibtn" id="fsBtn" type="button" title="Fullscreen"></button>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="sticker-dock-wrap" id="watchDockWrap" style="margin:0;"></div>

        <div class="couch-banner">
          <div style="min-width:0;">
            <div style="font-family:'Fredoka',sans-serif;font-weight:700;font-size:13.5px;">COZY COUCH BUDDIES</div>
            <div id="couchSub" style="font-size:11.5px;font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">Waiting for besties...</div>
          </div>
          <div id="couchMiniArt" style="width:98px;height:48px;flex-shrink:0;"></div>
          <span class="music-note" style="right:96px;top:8px;">&#9834;</span>
          <span class="music-note" style="right:14px;top:6px;animation-delay:0.9s;">&#9835;</span>
        </div>
      </div>

      <aside class="side-panel">
        <div class="side-head">
          <span>Watch Buddies &amp; Chat</span>
          <span id="viewerCount" class="nb-pill bg-yellow" style="font-size:10.5px;">0 online</span>
        </div>
        <div id="buddiesBox" class="buddies-grid"></div>
        <div class="chat-box">
          <div class="chat-msgs" id="chatLog"></div>
          <form class="chat-in-row" id="chatForm">
            <input type="text" id="chatInput" class="nb-input" maxlength="250" placeholder="Type a cute message..." autocomplete="off" />
            <button class="nb-btn sq bg-yellow" id="chatStkBtn" type="button" title="Stickers" onclick="toggleDockPopover('watchDockWrap')"></button>
            <button class="nb-btn sq bg-pink" id="chatSendBtn" type="submit" title="Send"></button>
          </form>
        </div>
      </aside>
    </main>
  </div>

  <div id="remoteAudioBin" style="display:none;"></div>
  __THEME_MODALS__

  <script>
    __THEME_JS__

    const ROOM_ID = "__ROOM_ID__";
    const BUDDY_IDS = Object.fromEntries(BUDDIES.map((b) => [b.id, b]));
    const RTC_CONFIG = {
      iceServers: [
        { urls: 'stun:stun.l.google.com:19302' },
        { urls: 'stun:stun1.l.google.com:19302' }
      ]
    };

    const video = document.getElementById('player');
    const videoShell = document.getElementById('videoShell');
    const stageToastEl = document.getElementById('stageToast');
    const stageLoading = document.getElementById('stageLoading');
    const vidScrub = document.getElementById('vidScrub');
    const ytProgFill = document.getElementById('ytProgFill');
    const ytProgBuf = document.getElementById('ytProgBuf');
    const ytCenterPlay = document.getElementById('ytCenterPlay');
    const ytSmallPlay = document.getElementById('ytSmallPlay');
    const ytVolBtn = document.getElementById('ytVolBtn');
    const fsBtn = document.getElementById('fsBtn');
    const timeBadge = document.getElementById('timeBadge');
    const audioSelect = document.getElementById('audioSelect');
    const connDot = document.getElementById('connDot');
    const connText = document.getElementById('connText');
    const voicePill = document.getElementById('voicePill');
    const voiceMicBtn = document.getElementById('voiceMicBtn');
    const viewerCount = document.getElementById('viewerCount');
    const buddiesBox = document.getElementById('buddiesBox');
    const couchSub = document.getElementById('couchSub');
    const chatLog = document.getElementById('chatLog');
    const chatForm = document.getElementById('chatForm');
    const chatInput = document.getElementById('chatInput');
    const joinOverlay = document.getElementById('joinOverlay');
    const nameInput = document.getElementById('nameInput');
    const joinBtn = document.getElementById('joinBtn');

    const cidKey = 'zubi_cid_' + ROOM_ID;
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
    nameInput.value = myName;

    let joined = false;
    let lastSeq = -1;
    let lastMsgId = 0;
    let lastReactId = 0;
    let lastRtcId = 0;
    let lastBuddiesHash = '';
    let roomGone = false;
    let polling = false;
    let pendingPosts = 0;

    let mediaAttached = false;
    let curAudioVer = 0;
    let curAudioIdx = 0;
    let audioTracksLoaded = false;
    let audioReloading = false;
    let remoteSwitchNotified = false;

    let lastLocalActionAt = 0;
    let remoteLockUntil = 0;
    let remoteSeekActive = false;
    let mismatchTicks = 0;
    let pauseTimer = null;
    let seekTimer = null;
    let localScrubbing = false;
    let intendedPlayOnSeek = false;
    let stageToastTimer = null;
    let ytHideTimer = null;
    let lastTapAt = 0;
    let lastTapSide = '';
    let pseudoFs = false;

    // REAL LIVE WEBRTC VOICE STATE
    let myMicOn = false;
    let mySpeaking = false;
    let localStream = null;
    let micAudioCtx = null;
    let micAnalyser = null;
    let micLevelIv = null;
    const rtcPeers = new Map();

    function showStageToast(text) {
      stageToastEl.textContent = text;
      stageToastEl.classList.add('show');
      clearTimeout(stageToastTimer);
      stageToastTimer = setTimeout(() => stageToastEl.classList.remove('show'), 2500);
    }

    function setConn(state, text) {
      connDot.className = 'status-dot' + (state === 'on' ? '' : (state === 'warn' ? ' warn' : ' off'));
      connText.textContent = text;
    }

    function syncPlayIcons() {
      const icon = video.paused ? ICONS.play : ICONS.pause;
      ytCenterPlay.innerHTML = icon;
      ytSmallPlay.innerHTML = icon;
    }

    function syncVolIcon() {
      ytVolBtn.innerHTML = video.muted ? ICONS.volOff : ICONS.volOn;
    }

    function isAnyFs() {
      return !!(document.fullscreenElement || document.webkitFullscreenElement || pseudoFs);
    }

    function syncFsIcon() {
      fsBtn.innerHTML = isAnyFs() ? ICONS.fsExit : ICONS.fs;
    }

    function revealYtControls(autoHide) {
      videoShell.classList.remove('yt-hide');
      clearTimeout(ytHideTimer);
      if (autoHide !== false && !video.paused && !localScrubbing) {
        ytHideTimer = setTimeout(() => {
          if (!video.paused && !localScrubbing) videoShell.classList.add('yt-hide');
        }, 2800);
      }
    }

    function flashRipple(side) {
      const el = document.getElementById(side === 'left' ? 'ytRippleL' : 'ytRippleR');
      if (!el) return;
      el.classList.add('show');
      clearTimeout(el._t);
      el._t = setTimeout(() => el.classList.remove('show'), 520);
    }

    function lockRemote(ms) {
      remoteLockUntil = Math.max(remoteLockUntil, Date.now() + (ms || 1200));
    }
    function isRemoteLocked() {
      return audioReloading || remoteSeekActive || Date.now() < remoteLockUntil;
    }
    function markLocalAction() {
      lastLocalActionAt = Date.now();
      mismatchTicks = 0;
    }

    // ==================== REAL WEBRTC VOICE ENGINE ====================
    function syncMicUI() {
      voiceMicBtn.innerHTML = myMicOn ? ICONS.micOn : ICONS.micOff;
      voiceMicBtn.className = 'nb-btn sq ' + (myMicOn ? 'bg-mint' : 'bg-cream');
      const peerCount = rtcPeers.size;
      if (myMicOn) {
        voicePill.textContent = peerCount > 0 ? ('Mic Live (' + peerCount + ')') : 'Mic Live';
        voicePill.className = 'nb-pill bg-mint';
      } else {
        voicePill.textContent = peerCount > 0 ? ('Listening (' + peerCount + ')') : 'Mic Off';
        voicePill.className = 'nb-pill bg-cream';
      }
    }

    function sendRtcSignal(to, kind, data) {
      if (!joined || roomGone) return;
      fetch('/api/sync/' + encodeURIComponent(ROOM_ID), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          cid: myCid,
          name: myName,
          avatar: myAvatar,
          speaking: mySpeaking,
          mic_on: myMicOn,
          action: 'rtc',
          to: to || '*',
          kind: kind,
          data: data || {}
        })
      }).catch(() => {});
    }

    function closePeer(remoteCid) {
      const entry = rtcPeers.get(remoteCid);
      if (!entry) return;
      try { entry.pc.close(); } catch (e) {}
      if (entry.audioEl) {
        try { entry.audioEl.srcObject = null; entry.audioEl.remove(); } catch (e) {}
      }
      rtcPeers.delete(remoteCid);
      syncMicUI();
    }

    function ensurePeer(remoteCid) {
      if (rtcPeers.has(remoteCid)) return rtcPeers.get(remoteCid);
      const pc = new RTCPeerConnection(RTC_CONFIG);
      const audioEl = document.createElement('audio');
      audioEl.autoplay = true;
      audioEl.playsInline = true;
      document.getElementById('remoteAudioBin').appendChild(audioEl);

      const entry = { pc, audioEl, pendingIce: [] };
      rtcPeers.set(remoteCid, entry);

      if (localStream) {
        localStream.getTracks().forEach((tr) => pc.addTrack(tr, localStream));
      }

      pc.onicecandidate = (ev) => {
        if (ev.candidate) {
          sendRtcSignal(remoteCid, 'ice', ev.candidate.toJSON ? ev.candidate.toJSON() : ev.candidate);
        }
      };

      pc.ontrack = (ev) => {
        if (ev.streams && ev.streams[0]) {
          audioEl.srcObject = ev.streams[0];
          audioEl.play().catch(() => showStageToast('Tap screen to hear bestie voice'));
        }
      };

      pc.onconnectionstatechange = () => {
        if (pc.connectionState === 'failed' || pc.connectionState === 'closed') {
          closePeer(remoteCid);
        }
        syncMicUI();
      };

      syncMicUI();
      return entry;
    }

    async function initiateCall(remoteCid) {
      if (!localStream || remoteCid === myCid) return;
      try {
        const entry = ensurePeer(remoteCid);
        const offer = await entry.pc.createOffer({ offerToReceiveAudio: true });
        await entry.pc.setLocalDescription(offer);
        sendRtcSignal(remoteCid, 'offer', { type: offer.type, sdp: offer.sdp });
      } catch (e) {}
    }

    async function handleRtcSignal(sig) {
      const from = sig.from;
      if (!from || from === myCid) return;
      try {
        if (sig.kind === 'bye') {
          closePeer(from);
          return;
        }
        if (sig.kind === 'ready') {
          if (myMicOn && localStream && myCid < from) {
            await initiateCall(from);
          }
          return;
        }
        if (sig.kind === 'offer' && sig.data && sig.data.sdp) {
          const entry = ensurePeer(from);
          await entry.pc.setRemoteDescription(new RTCSessionDescription(sig.data));
          for (const c of entry.pendingIce) {
            try { await entry.pc.addIceCandidate(new RTCIceCandidate(c)); } catch (e) {}
          }
          entry.pendingIce = [];
          const ans = await entry.pc.createAnswer();
          await entry.pc.setLocalDescription(ans);
          sendRtcSignal(from, 'answer', { type: ans.type, sdp: ans.sdp });
          return;
        }
        if (sig.kind === 'answer' && sig.data && sig.data.sdp) {
          const entry = rtcPeers.get(from);
          if (!entry) return;
          if (entry.pc.signalingState === 'have-local-offer') {
            await entry.pc.setRemoteDescription(new RTCSessionDescription(sig.data));
            for (const c of entry.pendingIce) {
              try { await entry.pc.addIceCandidate(new RTCIceCandidate(c)); } catch (e) {}
            }
            entry.pendingIce = [];
          }
          return;
        }
        if (sig.kind === 'ice' && sig.data) {
          const entry = ensurePeer(from);
          if (entry.pc.remoteDescription && entry.pc.remoteDescription.type) {
            await entry.pc.addIceCandidate(new RTCIceCandidate(sig.data));
          } else {
            entry.pendingIce.push(sig.data);
          }
        }
      } catch (e) {}
    }

    function startMicMeter(stream) {
      stopMicMeter();
      try {
        const AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return;
        micAudioCtx = new AC();
        const src = micAudioCtx.createMediaStreamSource(stream);
        micAnalyser = micAudioCtx.createAnalyser();
        micAnalyser.fftSize = 256;
        src.connect(micAnalyser);
        const buf = new Uint8Array(micAnalyser.frequencyBinCount);
        micLevelIv = setInterval(() => {
          if (!myMicOn || !micAnalyser) { mySpeaking = false; return; }
          micAnalyser.getByteFrequencyData(buf);
          let sum = 0;
          for (let i = 0; i < buf.length; i++) sum += buf[i];
          const avg = sum / buf.length;
          mySpeaking = avg > 16;
        }, 250);
      } catch (e) {}
    }

    function stopMicMeter() {
      clearInterval(micLevelIv);
      micLevelIv = null;
      mySpeaking = false;
      if (micAudioCtx) {
        try { micAudioCtx.close(); } catch (e) {}
        micAudioCtx = null;
      }
      micAnalyser = null;
    }

    async function toggleVoiceMic() {
      if (!joined) return;
      playSfx('pop');
      if (myMicOn) {
        myMicOn = false;
        stopMicMeter();
        if (localStream) {
          localStream.getTracks().forEach((t) => t.stop());
          localStream = null;
        }
        sendRtcSignal('*', 'bye', {});
        Array.from(rtcPeers.keys()).forEach((k) => closePeer(k));
        syncMicUI();
        showStageToast('Voice Mic Off');
        postAction('vibe');
        return;
      }

      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        zubiAlert('Mic Unavailable', 'Open this link in Chrome / Safari over HTTPS to use live voice mic.', { badge: 'MIC' });
        return;
      }
      try {
        localStream = await navigator.mediaDevices.getUserMedia({
          audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
          video: false
        });
        myMicOn = true;
        startMicMeter(localStream);
        syncMicUI();
        showStageToast('Live Voice Mic ON!');
        sendRtcSignal('*', 'ready', {});
        const d = await postAction('vibe');
        if (d && Array.isArray(d.viewers)) {
          for (const v of d.viewers) {
            if (v.cid && v.cid !== myCid) await initiateCall(v.cid);
          }
        }
      } catch (err) {
        myMicOn = false;
        syncMicUI();
        zubiAlert('Mic Permission Needed', 'Allow microphone access in your browser to talk live with besties.', { badge: 'MIC' });
      }
    }

    // ==================== PLAYER & SYNC ====================
    function renderJoinPicker() {
      const grid = document.getElementById('buddyPicker');
      grid.innerHTML = BUDDIES.map((b) =>
        `<div class="buddy-tile ${b.bg} ${myAvatar === b.id ? 'selected' : ''}" data-b="${b.id}">` +
        `<span class="buddy-corner-star">${STICKERS.star(24)}</span>` +
        `<div>${renderBuddySVG(b.id, { size: 54 })}</div>` +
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

    function addChat(name, text, avatar, isSys) {
      if (isSys) {
        const s = document.createElement('div');
        s.className = 'c-sys';
        s.textContent = text;
        chatLog.appendChild(s);
      } else {
        const bub = document.createElement('div');
        const isMe = name === myName;
        bub.className = 'c-bub ' + (isMe ? 'me' : 'bg-cream');
        const av = document.createElement('span');
        av.style.display = 'inline-flex';
        av.innerHTML = renderBuddySVG(BUDDY_IDS[avatar] ? avatar : 'mimi', { size: 18, faceOnly: true });
        const b = document.createElement('strong');
        b.textContent = name + ':';
        const sp = document.createElement('span');
        sp.textContent = text;
        bub.append(av, b, sp);
        chatLog.appendChild(bub);
      }
      chatLog.scrollTop = chatLog.scrollHeight;
    }

    function renderBuddies(list) {
      const hash = JSON.stringify(list);
      if (hash === lastBuddiesHash) return;
      lastBuddiesHash = hash;
      viewerCount.textContent = list.length + ' online';
      buddiesBox.innerHTML = '';
      list.forEach((v) => {
        const card = document.createElement('div');
        card.className = 'buddy-card' + ((v.speaking || v.mic_on) ? ' speaking' : '');
        const av = document.createElement('div');
        av.className = 'buddy-av';
        av.innerHTML = renderBuddySVG(BUDDY_IDS[v.avatar] ? v.avatar : 'mimi', { size: 34, faceOnly: true });
        const nm = document.createElement('div');
        nm.className = 'buddy-name';
        nm.textContent = (v.name || 'Bestie') + (v.mic_on ? ' (Mic)' : '');
        card.append(av, nm);
        buddiesBox.appendChild(card);
      });
      if (list.length === 1) couchSub.textContent = list[0].name + ' watching solo';
      else if (list.length > 1) couchSub.textContent = list.slice(0, 3).map((x) => x.name).join(', ') + (list.length > 3 ? ' +' + (list.length - 3) : '') + ' vibing';
      else couchSub.textContent = 'Waiting for besties...';
    }

    function populateAudioDropdown(tracks, activeIdx) {
      if (!Array.isArray(tracks) || tracks.length <= 1) return;
      if (!audioTracksLoaded) {
        audioTracksLoaded = true;
        audioSelect.innerHTML = '';
        tracks.forEach((tr) => {
          const opt = document.createElement('option');
          opt.value = String(tr.index);
          opt.textContent = tr.label;
          audioSelect.appendChild(opt);
        });
        audioSelect.classList.remove('hidden');
      }
      if (!audioReloading) audioSelect.value = String(activeIdx || 0);
    }

    function loadMediaSource(trackIdx, ver, targetPos, shouldPlay, label) {
      audioReloading = true;
      mediaAttached = true;
      curAudioIdx = trackIdx;
      curAudioVer = ver;
      if (audioTracksLoaded) audioSelect.value = String(trackIdx);
      clearTimeout(pauseTimer); clearTimeout(seekTimer);
      pauseTimer = null; seekTimer = null; localScrubbing = false;
      lockRemote(3200);
      stageLoading.classList.add('show');

      const safePos = Math.max(0, Number(targetPos) || 0);
      video.src = '/media/' + encodeURIComponent(ROOM_ID) + '?a=' + encodeURIComponent(trackIdx) + '&v=' + encodeURIComponent(ver);

      let done = false;
      const finish = () => {
        if (done) return;
        done = true;
        stageLoading.classList.remove('show');
        lockRemote(1600);
        if (safePos > 0.2) {
          try { video.currentTime = safePos; } catch (e) {}
        }
        if (shouldPlay) {
          video.play().catch(() => showStageToast('Tap Play to start video'));
        } else {
          video.pause();
        }
        syncPlayIcons();
        revealYtControls(true);
        if (label) showStageToast(label);
        setTimeout(() => { audioReloading = false; }, 900);
      };
      video.addEventListener('loadedmetadata', finish, { once: true });
      setTimeout(() => {
        if (!done) {
          stageLoading.classList.remove('show');
          audioReloading = false;
        }
      }, 9000);
      video.load();
    }

    audioSelect.addEventListener('change', async () => {
      if (audioReloading) return;
      const idx = Number(audioSelect.value);
      audioReloading = true;
      audioSelect.disabled = true;
      showStageToast('Switching audio track (5-12s)...');
      stageLoading.classList.add('show');
      try {
        const res = await fetch('/api/audio/' + encodeURIComponent(ROOM_ID), {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ index: idx, actor: myName || 'Bestie' })
        });
        const out = await res.json();
        if (res.ok && out.ok) {
          lastSeq = Math.max(lastSeq, out.seq || lastSeq);
          loadMediaSource(
            out.audio_index,
            out.audio_ver,
            out.position != null ? out.position : video.currentTime,
            out.playing != null ? out.playing : !video.paused,
            'Audio: ' + (out.label || 'Updated')
          );
        } else {
          stageLoading.classList.remove('show');
          showStageToast(out.error || 'Audio switch failed');
          audioSelect.value = String(curAudioIdx);
          audioReloading = false;
        }
      } catch (e) {
        stageLoading.classList.remove('show');
        showStageToast('Audio switch error');
        audioSelect.value = String(curAudioIdx);
        audioReloading = false;
      } finally {
        audioSelect.disabled = false;
      }
    });

    function applyRemoteState(st, reasonText) {
      if (!joined || audioReloading || !mediaAttached) return;
      clearTimeout(pauseTimer); clearTimeout(seekTimer);
      pauseTimer = null; seekTimer = null; localScrubbing = false; mismatchTicks = 0;
      lockRemote(1500);

      const targetPos = Math.max(0, Number(st.position) || 0);
      if (Math.abs((video.currentTime || 0) - targetPos) > 0.85) {
        remoteSeekActive = true;
        try { video.currentTime = targetPos; } catch (e) { remoteSeekActive = false; }
        setTimeout(() => { remoteSeekActive = false; }, 3500);
      }
      if (st.playing) {
        if (video.paused) video.play().catch(() => showStageToast('Tap Play to resume'));
      } else {
        if (!video.paused) video.pause();
      }
      syncPlayIcons();
      if (reasonText) showStageToast(reasonText);
    }

    function handleSyncData(data, forceApply, reqStartedAt) {
      setConn('on', 'Synced');
      renderBuddies(Array.isArray(data.viewers) ? data.viewers : []);
      populateAudioDropdown(data.audio_tracks || [], data.audio_index || 0);

      (data.messages || []).forEach((m) => {
        if (m.id > lastMsgId) {
          lastMsgId = m.id;
          addChat(m.name, m.text, m.avatar || 'mimi', m.sys);
        }
      });

      (data.reactions || []).forEach((r) => {
        if (r.id > lastReactId) {
          lastReactId = r.id;
          if (!forceApply && r.sender !== myCid) {
            playSfx('squeak');
            spawnFloatStickers(r.sticker, 'watchStickersLayer', 3);
          }
        }
      });

      if (Array.isArray(data.rtc_signals)) {
        data.rtc_signals.forEach((sig) => {
          if (sig.id > lastRtcId) {
            lastRtcId = sig.id;
            if (!forceApply) handleRtcSignal(sig);
          }
        });
      }
      if (forceApply && typeof data.rtc_seq === 'number') {
        lastRtcId = Math.max(lastRtcId, data.rtc_seq);
      }

      if (data.switching_audio && !remoteSwitchNotified) {
        remoteSwitchNotified = true;
        showStageToast('Audio track is switching...');
      } else if (!data.switching_audio) {
        remoteSwitchNotified = false;
      }

      if (!mediaAttached) {
        lastSeq = Math.max(lastSeq, data.seq || 0);
        loadMediaSource(
          data.audio_index || 0,
          data.audio_ver || 1,
          data.position || 0,
          !!data.playing,
          'Synced at ' + fmtTime(data.position || 0)
        );
        return;
      }

      if (!audioReloading && data.audio_ver && data.audio_ver > curAudioVer) {
        lastSeq = Math.max(lastSeq, data.seq || 0);
        loadMediaSource(
          data.audio_index || 0,
          data.audio_ver,
          data.position || 0,
          !!data.playing,
          'Audio: ' + (data.audio_label || 'Updated')
        );
        return;
      }

      if (forceApply) {
        lastSeq = Math.max(lastSeq, data.seq || 0);
        applyRemoteState(data, 'Synced at ' + fmtTime(data.position || 0));
        return;
      }

      if (data.seq < lastSeq) return;
      if (pendingPosts > 0 || audioReloading) return;
      if (reqStartedAt && reqStartedAt < lastLocalActionAt) return;

      if (data.seq > lastSeq) {
        lastSeq = data.seq;
        if (data.last_sender !== myCid && data.last_action !== 'audio') {
          let label = '';
          if (data.last_action === 'play') label = data.last_actor + ' played • ' + fmtTime(data.position);
          else if (data.last_action === 'pause') label = data.last_actor + ' paused • ' + fmtTime(data.position);
          else if (data.last_action === 'seek') label = data.last_actor + ' jumped to ' + fmtTime(data.position);
          applyRemoteState(data, label);
        }
        return;
      }

      if (
        (data.viewers || []).length > 1 &&
        !isRemoteLocked() && !localScrubbing && !video.seeking &&
        video.readyState >= 4 && (Date.now() - lastLocalActionAt) > 3500
      ) {
        const drift = Math.abs((video.currentTime || 0) - Number(data.position || 0));
        const mismatch = data.playing ? video.paused : !video.paused;
        if (drift > 4.5 || mismatch) {
          mismatchTicks += 1;
          if (mismatchTicks >= 3) applyRemoteState(data);
        } else {
          mismatchTicks = 0;
        }
      }
    }

    async function postAction(action, extra) {
      if (roomGone) return null;
      const isPb = (action === 'play' || action === 'pause' || action === 'seek');
      if (isPb) { markLocalAction(); pendingPosts += 1; }
      try {
        const body = Object.assign({
          cid: myCid,
          name: myName,
          avatar: myAvatar,
          speaking: mySpeaking,
          mic_on: myMicOn,
          action: action,
          since: lastMsgId,
          since_react: lastReactId,
          since_rtc: lastRtcId
        }, extra || {});
        const res = await fetch('/api/sync/' + encodeURIComponent(ROOM_ID), {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(body)
        });
        if (res.status === 404) {
          roomGone = true;
          setConn('off', 'Room Ended');
          showStageToast('Room deleted or server restarted');
          return null;
        }
        if (!res.ok) return null;
        const data = await res.json();
        if (isPb) lastSeq = Math.max(lastSeq, data.seq || 0);
        return data;
      } catch (e) {
        setConn('warn', 'Reconnecting');
        return null;
      } finally {
        if (isPb) pendingPosts = Math.max(0, pendingPosts - 1);
      }
    }

    async function pollLoop(forceSync) {
      if (!joined || roomGone || polling || pendingPosts > 0) return;
      polling = true;
      const startedAt = Date.now();
      const sig = ZubiNav.makeSignal();
      try {
        const q = new URLSearchParams({
          cid: myCid,
          name: myName,
          avatar: myAvatar,
          speaking: mySpeaking ? '1' : '0',
          mic: myMicOn ? '1' : '0',
          since: String(lastMsgId),
          since_react: String(lastReactId),
          since_rtc: String(lastRtcId)
        });
        const res = await fetch('/api/sync/' + encodeURIComponent(ROOM_ID) + '?' + q.toString(), {
          cache: 'no-store',
          signal: sig.signal
        });
        if (res.status === 404) {
          roomGone = true;
          setConn('off', 'Room Ended');
          showStageToast('Room closed');
        } else if (res.ok) {
          handleSyncData(await res.json(), !!forceSync, startedAt);
        } else {
          setConn('warn', 'Reconnecting');
        }
      } catch (e) {
        if (e && e.name !== 'AbortError') setConn('warn', 'Reconnecting');
      } finally {
        sig.done();
        polling = false;
      }
    }

    function updateTimeUI() {
      const dur = video.duration || 0;
      const cur = video.currentTime || 0;
      if (!localScrubbing && dur > 0) {
        const pct = Math.max(0, Math.min(100, (cur / dur) * 100));
        vidScrub.value = String(Math.round(pct * 10));
        ytProgFill.style.width = pct.toFixed(2) + '%';
      }
      if (dur > 0 && video.buffered && video.buffered.length > 0) {
        const bufEnd = video.buffered.end(video.buffered.length - 1);
        ytProgBuf.style.width = Math.min(100, (bufEnd / dur) * 100).toFixed(2) + '%';
      }
      timeBadge.textContent = fmtTime(cur) + ' / ' + fmtTime(dur);
    }

    function jumpBy(delta) {
      if (!mediaAttached || audioReloading) return;
      const next = Math.max(0, Math.min(video.duration || 1e9, (video.currentTime || 0) + delta));
      const shouldPlay = !video.paused;
      clearTimeout(pauseTimer); clearTimeout(seekTimer);
      pauseTimer = null; seekTimer = null; localScrubbing = false;
      lockRemote(900);
      try { video.currentTime = next; } catch (e) {}
      postAction('seek', { position: next, playing: shouldPlay });
      flashRipple(delta < 0 ? 'left' : 'right');
      revealYtControls(true);
    }

    function togglePlayState() {
      playSfx('pop');
      if (!mediaAttached || audioReloading) return;
      if (video.paused) video.play().catch(() => showStageToast('Tap Play to start'));
      else video.pause();
      revealYtControls(true);
    }

    async function toggleFullscreen() {
      playSfx('pop');
      if (document.fullscreenElement || document.webkitFullscreenElement) {
        try {
          if (document.exitFullscreen) await document.exitFullscreen();
          else if (document.webkitExitFullscreen) document.webkitExitFullscreen();
        } catch (e) {}
        if (screen.orientation && screen.orientation.unlock) {
          try { screen.orientation.unlock(); } catch (e) {}
        }
        syncFsIcon();
        return;
      }
      if (pseudoFs) {
        pseudoFs = false;
        videoShell.classList.remove('pseudo-fs');
        document.body.classList.remove('z-pseudo-fs');
        syncFsIcon();
        return;
      }

      let entered = false;
      try {
        if (videoShell.requestFullscreen) {
          await videoShell.requestFullscreen({ navigationUI: 'hide' });
          entered = true;
        } else if (videoShell.webkitRequestFullscreen) {
          videoShell.webkitRequestFullscreen();
          entered = true;
        }
      } catch (e) {
        entered = false;
      }

      if (entered) {
        if (screen.orientation && screen.orientation.lock) {
          try { await screen.orientation.lock('landscape'); } catch (e) {}
        }
      } else {
        pseudoFs = true;
        videoShell.classList.add('pseudo-fs');
        document.body.classList.add('z-pseudo-fs');
      }
      syncFsIcon();
      revealYtControls(true);
    }

    document.addEventListener('fullscreenchange', syncFsIcon);
    document.addEventListener('webkitfullscreenchange', syncFsIcon);

    vidScrub.addEventListener('pointerdown', () => {
      localScrubbing = true;
      intendedPlayOnSeek = !video.paused;
      clearTimeout(pauseTimer);
      pauseTimer = null;
      markLocalAction();
      revealYtControls(false);
    });
    vidScrub.addEventListener('input', () => {
      const dur = video.duration || 0;
      const pct = Number(vidScrub.value) / 10;
      ytProgFill.style.width = pct.toFixed(2) + '%';
      if (dur > 0) {
        timeBadge.textContent = fmtTime((pct / 100) * dur) + ' / ' + fmtTime(dur);
      }
    });
    vidScrub.addEventListener('change', () => {
      const dur = video.duration || 0;
      const target = dur > 0 ? (Number(vidScrub.value) / 1000) * dur : 0;
      localScrubbing = false;
      revealYtControls(true);
      if (!mediaAttached || audioReloading) return;
      clearTimeout(pauseTimer); clearTimeout(seekTimer);
      pauseTimer = null; seekTimer = null;
      lockRemote(1100);
      try { video.currentTime = target; } catch (e) {}
      if (intendedPlayOnSeek && video.paused) video.play().catch(() => {});
      postAction('seek', { position: target, playing: intendedPlayOnSeek });
    });

    videoShell.addEventListener('click', (e) => {
      if (e.target.closest('button, input, select')) return;
      const rect = videoShell.getBoundingClientRect();
      const relX = (e.clientX - rect.left) / rect.width;
      const side = relX < 0.35 ? 'left' : (relX > 0.65 ? 'right' : 'mid');
      const now = Date.now();
      if (side !== 'mid' && side === lastTapSide && (now - lastTapAt) < 320) {
        lastTapAt = 0;
        jumpBy(side === 'left' ? -10 : 10);
        return;
      }
      lastTapAt = now;
      lastTapSide = side;
      if (videoShell.classList.contains('yt-hide')) revealYtControls(true);
      else if (!video.paused) videoShell.classList.add('yt-hide');
    });

    ytCenterPlay.addEventListener('click', (e) => { e.stopPropagation(); togglePlayState(); });
    ytSmallPlay.addEventListener('click', (e) => { e.stopPropagation(); togglePlayState(); });
    document.getElementById('ytBack10').addEventListener('click', (e) => { e.stopPropagation(); jumpBy(-10); });
    document.getElementById('ytFwd10').addEventListener('click', (e) => { e.stopPropagation(); jumpBy(10); });
    ytVolBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      video.muted = !video.muted;
      syncVolIcon();
      revealYtControls(true);
    });
    fsBtn.addEventListener('click', (e) => { e.stopPropagation(); toggleFullscreen(); });

    video.addEventListener('seeking', () => {
      if (isRemoteLocked()) { lockRemote(1400); return; }
      if (!joined) return;
      if (!localScrubbing) {
        const hadPause = pauseTimer !== null;
        if (hadPause) { clearTimeout(pauseTimer); pauseTimer = null; }
        intendedPlayOnSeek = hadPause || !video.paused;
        localScrubbing = true;
      }
      markLocalAction();
    });
    video.addEventListener('waiting', () => {
      if (joined && mediaAttached) stageLoading.classList.add('show');
      if (remoteSeekActive || isRemoteLocked()) lockRemote(1500);
    });
    video.addEventListener('playing', () => { stageLoading.classList.remove('show'); syncPlayIcons(); revealYtControls(true); });
    video.addEventListener('canplay', () => { stageLoading.classList.remove('show'); });
    video.addEventListener('seeked', () => {
      if (remoteSeekActive) { remoteSeekActive = false; lockRemote(800); return; }
      if (!joined || isRemoteLocked()) return;
      clearTimeout(pauseTimer); pauseTimer = null;
      clearTimeout(seekTimer); markLocalAction();
      seekTimer = setTimeout(() => {
        seekTimer = null;
        const shouldPlay = intendedPlayOnSeek || !video.paused;
        localScrubbing = false;
        if (shouldPlay && video.paused) { lockRemote(500); video.play().catch(() => {}); }
        postAction('seek', { position: video.currentTime, playing: shouldPlay });
      }, 240);
    });
    video.addEventListener('play', () => {
      syncPlayIcons();
      revealYtControls(true);
      clearTimeout(pauseTimer); pauseTimer = null;
      if (!joined || isRemoteLocked() || localScrubbing || video.seeking) return;
      postAction('play', { position: video.currentTime });
    });
    video.addEventListener('pause', () => {
      syncPlayIcons();
      revealYtControls(false);
      if (!joined || isRemoteLocked() || localScrubbing || video.seeking) return;
      clearTimeout(pauseTimer);
      pauseTimer = setTimeout(() => {
        pauseTimer = null;
        if (!video.paused || video.seeking || localScrubbing || isRemoteLocked()) return;
        postAction('pause', { position: video.currentTime });
      }, 280);
    });
    video.addEventListener('ended', () => {
      syncPlayIcons();
      revealYtControls(false);
      if (joined && !isRemoteLocked()) postAction('pause', { position: video.duration || video.currentTime });
    });
    video.addEventListener('timeupdate', updateTimeUI);
    video.addEventListener('progress', updateTimeUI);
    video.addEventListener('durationchange', updateTimeUI);

    document.addEventListener('keydown', (e) => {
      if (!joined) return;
      const tag = (e.target && e.target.tagName) || '';
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
      if (e.code === 'Space' || e.key === 'k' || e.key === 'K') { e.preventDefault(); togglePlayState(); }
      else if (e.code === 'ArrowRight' || e.key === 'l' || e.key === 'L') { e.preventDefault(); jumpBy(10); }
      else if (e.code === 'ArrowLeft' || e.key === 'j' || e.key === 'J') { e.preventDefault(); jumpBy(-10); }
      else if (e.key === 'f' || e.key === 'F') { e.preventDefault(); toggleFullscreen(); }
      else if (e.key === 'm' || e.key === 'M') { e.preventDefault(); video.muted = !video.muted; syncVolIcon(); }
      else if (e.key === 'Escape' && pseudoFs) { toggleFullscreen(); }
    });

    voiceMicBtn.addEventListener('click', toggleVoiceMic);
    document.getElementById('resyncBtn').addEventListener('click', () => { playSfx('pop'); pollLoop(true); });
    document.getElementById('copyBtn').addEventListener('click', () => { copyText(location.href, 'Room invite copied!'); });

    chatForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const txt = chatInput.value.trim();
      if (!txt) return;
      chatInput.value = '';
      playSfx('pop');
      const d = await postAction('chat', { text: txt });
      if (d) handleSyncData(d, false);
    });

    joinBtn.addEventListener('click', async () => {
      ZubiSFX.unlock();
      playSfx('place');
      myName = (nameInput.value.trim() || 'Bestie').slice(0, 18);
      try { localStorage.setItem('zubi_name', myName); } catch (e) {}
      joined = true;
      joinOverlay.classList.add('hidden');
      lockRemote(2500);

      const initData = await postAction('join');
      if (initData) handleSyncData(initData, true);
      else showStageToast('Could not connect to room');

      setInterval(() => pollLoop(false), 900);

      let lastWatchTime = -1;
      let stuckSec = 0;
      setInterval(() => {
        if (!joined || !mediaAttached || audioReloading || video.paused || video.seeking || localScrubbing) {
          stuckSec = 0;
          lastWatchTime = video.currentTime;
          return;
        }
        if (Math.abs(video.currentTime - lastWatchTime) < 0.05) {
          stuckSec += 1;
          if (stuckSec >= 7 && video.readyState >= 2) {
            stuckSec = 0;
            const jumpTo = Math.min(video.duration || 1e9, video.currentTime + 2.0);
            lockRemote(1200);
            try { video.currentTime = jumpTo; } catch (e) {}
            video.play().catch(() => {});
            showStageToast('Unstuck bad frame (+2s)');
          }
        } else {
          stuckSec = 0;
          lastWatchTime = video.currentTime;
        }
      }, 1000);
    });
    nameInput.addEventListener('keydown', (e) => { if (e.key === 'Enter') joinBtn.click(); });

    document.addEventListener('visibilitychange', () => {
      if (!document.hidden && joined) pollLoop(false);
    });
    const sendLeave = () => {
      if (!joined) return;
      stopMicMeter();
      if (localStream) localStream.getTracks().forEach((t) => t.stop());
      const body = JSON.stringify({ cid: myCid, name: myName, action: 'leave' });
      navigator.sendBeacon('/api/sync/' + encodeURIComponent(ROOM_ID), new Blob([body], { type: 'application/json' }));
    };
    window.addEventListener('pagehide', sendLeave);
    window.addEventListener('beforeunload', sendLeave);

    document.addEventListener('DOMContentLoaded', () => {
      document.getElementById('backBtn').innerHTML = ICONS.back;
      document.getElementById('copyBtn').innerHTML = ICONS.invite;
      document.getElementById('resyncBtn').innerHTML = ICONS.sync;
      document.getElementById('chatStkBtn').innerHTML = STICKERS.star(19);
      document.getElementById('chatSendBtn').innerHTML = ICONS.send;
      document.getElementById('couchMiniArt').innerHTML = COUCH_MINI_SVG;
      syncPlayIcons();
      syncVolIcon();
      syncFsIcon();
      syncMicUI();
      renderJoinPicker();
      buildStickerDock('watchDockWrap', 'watchStickersLayer', (key) => {
        if (joined) postAction('react', { sticker: key });
      });
    });
  </script>
</body>
</html>
"""

PLAYER_HTML = (
    _PLAYER_TEMPLATE
    .replace("__FONT_LINKS__", FONT_LINKS)
    .replace("__THEME_INIT__", THEME_INIT_SCRIPT)
    .replace("__BASE_CSS__", BASE_CSS)
    .replace("__THEME_MODALS__", THEME_MODALS_HTML)
    .replace("__THEME_JS__", THEME_JS)
)