from ui_theme import BASE_CSS, FONT_LINKS, THEME_INIT_SCRIPT, THEME_JS, THEME_MODALS_HTML

_HOME_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <title>Zubi &bull; Cozy Movie Night &amp; Games</title>
  __FONT_LINKS__
  __THEME_INIT__
  <style>
    __BASE_CSS__

    .home-main {
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    @media (min-width: 960px) {
      .home-main { padding: 20px 24px 36px; gap: 22px; }
    }

    .hero-card {
      background: #FFE169;
      border: var(--bw) solid #141414;
      border-radius: var(--r-xl);
      box-shadow: var(--sh-lg);
      overflow: hidden;
      color: #141414;
    }
    .hero-top-bar {
      background: #FF85B3;
      border-bottom: var(--bw) solid #141414;
      padding: 6px 12px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-family: 'Fredoka', sans-serif;
      font-size: 11.5px;
      font-weight: 700;
    }
    .hero-grid {
      display: grid;
      grid-template-columns: 1fr;
    }
    @media (min-width: 820px) {
      .hero-grid {
        grid-template-columns: 1.05fr 0.95fr;
        align-items: center;
        padding: 14px;
        gap: 16px;
      }
    }
    .hero-scene-wrap {
      position: relative;
      margin: 10px 10px 0;
      border-radius: 14px;
      border: var(--bw) solid #141414;
      background: #191624;
      box-shadow: 2.5px 2.5px 0 #141414;
      overflow: hidden;
      aspect-ratio: 16 / 9;
    }
    @media (min-width: 820px) {
      .hero-scene-wrap { margin: 0; }
    }
    .hero-scene-wrap video,
    .hero-scene-wrap svg {
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
    }
    .hero-vid-mute {
      position: absolute;
      bottom: 8px;
      right: 8px;
      z-index: 6;
      width: 32px;
      height: 32px;
      border-radius: 999px;
      border: 2px solid #141414;
      background: rgba(255, 253, 245, 0.94);
      color: #141414;
      box-shadow: 2px 2px 0 #141414;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 0;
    }
    .hero-vid-mute:active {
      transform: translate(1.5px, 1.5px);
      box-shadow: 0.5px 0.5px 0 #141414;
    }
    .hero-body {
      padding: 12px 12px 14px;
      text-align: center;
    }
    @media (min-width: 820px) {
      .hero-body {
        text-align: left;
        padding: 4px 6px;
      }
      .hero-btns { max-width: 360px; }
    }
    .hero-body h1 {
      font-size: clamp(24px, 4vw, 34px);
      line-height: 1.06;
      margin-bottom: 6px;
    }
    .hero-body p {
      margin: 0 0 12px;
      font-size: 13px;
      font-weight: 700;
      color: #3D322D;
      line-height: 1.45;
    }
    .hero-btns {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
    }
    .hero-foot {
      background: #FFF9EB;
      border-top: var(--bw) solid #141414;
      padding: 7px 12px;
      font-family: 'Fredoka', sans-serif;
      font-size: 11.5px;
      font-weight: 700;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      flex-wrap: wrap;
    }

    .upload-card {
      background: #FFF9EB;
      color: #141414;
      border: var(--bw) solid #141414;
      border-radius: var(--r-lg);
      box-shadow: var(--sh);
      padding: 14px;
    }
    .mode-row {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin-bottom: 10px;
    }
    .dropzone {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 6px;
      border: 2.5px dashed #141414;
      border-radius: 13px;
      padding: 18px 12px;
      text-align: center;
      background: #FFFFFF;
      cursor: pointer;
      transition: background 0.15s ease, transform 0.1s ease;
    }
    .dropzone.dragover {
      background: var(--pink-soft);
      transform: scale(0.99);
    }
    .url-row {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }
    .url-row .nb-input {
      flex: 1;
      min-width: 200px;
    }
    .prog-box {
      display: none;
      margin-top: 12px;
      background: #FFFFFF;
      border: var(--bw) solid #141414;
      border-radius: 13px;
      box-shadow: var(--sh-sm);
      padding: 10px 12px;
      color: #141414;
    }
    .prog-box.show { display: block; }
    .prog-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      font-size: 12.5px;
      font-weight: 800;
    }
    .prog-name {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .prog-track {
      height: 14px;
      background: #FFF4BD;
      border: 2px solid #141414;
      border-radius: 999px;
      overflow: hidden;
      margin: 8px 0 6px;
    }
    .prog-fill {
      height: 100%;
      width: 0%;
      background: #FF85B3;
      border-right: 2px solid #141414;
      transition: width 0.16s ease;
    }
    .prog-fill.err { background: #FF6B6B; }
    .prog-sub {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      font-size: 11.5px;
      font-weight: 700;
      color: #5C524A;
      flex-wrap: wrap;
    }

    .rooms-grid {
      display: grid;
      grid-template-columns: 1fr;
      gap: 11px;
    }
    @media (min-width: 680px) {
      .rooms-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (min-width: 1040px) {
      .rooms-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    }
    .ticket-row {
      display: flex;
      gap: 10px;
      align-items: center;
    }
    .ticket-thumb {
      width: 68px;
      height: 84px;
      flex-shrink: 0;
      border-radius: 10px;
      border: 2px solid #141414;
      overflow: hidden;
      background: #2D2345;
    }
    .ticket-info {
      flex: 1;
      min-width: 0;
    }
    .ticket-title {
      font-family: 'Fredoka', sans-serif;
      font-size: 15px;
      font-weight: 700;
      line-height: 1.2;
      margin-bottom: 5px;
      overflow-wrap: anywhere;
    }
    .ticket-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      margin-bottom: 7px;
    }
    .room-mini-bar {
      height: 8px;
      background: #FFF4BD;
      border: 1.5px solid #141414;
      border-radius: 999px;
      overflow: hidden;
      margin-bottom: 7px;
    }
    .room-mini-fill {
      height: 100%;
      background: #FF85B3;
      transition: width 0.25s ease;
    }
    .room-acts {
      display: flex;
      gap: 5px;
      align-items: center;
    }
    .empty-card {
      grid-column: 1 / -1;
      background: var(--surface);
      border: 2.5px dashed #141414;
      border-radius: var(--r-lg);
      padding: 26px 14px;
      text-align: center;
      box-shadow: var(--sh-sm);
    }
    [data-theme="dim"] .empty-card {
      border-color: #8E82AB;
      color: #FFFDF5;
    }
    .empty-card p {
      margin: 8px 0 4px;
      font-family: 'Fredoka', sans-serif;
      font-size: 16px;
      font-weight: 700;
    }
    .empty-card small {
      font-size: 12.5px;
      font-weight: 600;
      color: var(--muted);
    }

    .games-strip {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
    }
    @media (min-width: 680px) {
      .games-strip { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    }
    @media (min-width: 1020px) {
      .games-strip { grid-template-columns: repeat(6, minmax(0, 1fr)); }
    }
    .g-tile {
      border: var(--bw) solid #141414;
      border-radius: var(--r-lg);
      box-shadow: var(--sh);
      padding: 10px 8px;
      color: #141414;
      cursor: pointer;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 5px;
      text-align: center;
      transition: transform 0.08s ease, box-shadow 0.08s ease;
    }
    .g-tile:active {
      transform: translate(2px, 2px);
      box-shadow: 1px 1px 0 #141414;
    }
    .g-tile:disabled { opacity: 0.55; pointer-events: none; }
    .g-tile-art {
      height: 54px;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 3px;
    }
    .g-tile-name {
      font-family: 'Fredoka', sans-serif;
      font-size: 14px;
      font-weight: 700;
      line-height: 1.1;
    }
    .g-tile-tag {
      font-size: 10.5px;
      font-weight: 800;
      opacity: 0.85;
    }
  </style>
</head>
<body>
  <div class="app-shell wide" id="top">
    <header class="top-header">
      <a class="brand" href="/">
        <span id="hdrBow"></span>
        <span class="brand-title">Zubi</span>
      </a>
      <nav class="top-nav-desk">
        <button class="nb-btn sm bg-pink" id="deskNavHome" type="button" onclick="scrollToTab('home')">Home</button>
        <button class="nb-btn sm bg-cream" id="deskNavRooms" type="button" onclick="scrollToTab('rooms')">Rooms</button>
        <a class="nb-btn sm bg-yellow" href="/games" onmouseenter="ZubiNav.prefetch('/games')">Games</a>
      </nav>
      <div class="hdr-right">
        <span class="nb-pill bg-mint"><span class="status-dot"></span><span id="diskBadge">Storage...</span></span>
        <button class="nb-btn sq bg-cream" type="button" data-mute-btn onclick="toggleMute()"></button>
        <button class="nb-btn sq bg-yellow" type="button" data-theme-btn onclick="toggleTheme()"></button>
        <button class="nb-btn sm bg-pink" type="button" onclick="openModal('addModal')">+ Add</button>
      </div>
    </header>

    <main class="home-main">
      <section class="hero-card" id="homeSection">
        <div class="hero-top-bar">
          <span style="display:flex;align-items:center;gap:4px;"><span id="heroStarMini"></span> NOW STREAMING</span>
          <span>COZY SYNC</span>
        </div>
        <div class="hero-grid">
          <div class="hero-scene-wrap">
            <div id="heroSceneBox" style="width:100%;height:100%;"></div>
            <button class="hero-vid-mute" id="heroMuteBtn" type="button" onclick="toggleHeroVideoMute()" title="Toggle Banner Sound"></button>
          </div>
          <div class="hero-body">
            <h1>MOVIE NIGHT, BESTIES!</h1>
            <p>Sync movies, talk live with mic, switch dual-audio tracks &amp; play 6 animated multiplayer games together.</p>
            <div class="hero-btns">
              <button class="nb-btn bg-pink" type="button" onclick="openModal('addModal')">Upload Movie</button>
              <a class="nb-btn bg-yellow" href="/games">Game Arcade</a>
            </div>
          </div>
        </div>
        <div class="hero-foot" id="heroFoot"></div>
      </section>

      <section id="addSection">
        <div class="sec-head" style="margin-top:0;">
          <h2 class="sec-title"><span id="addBowIcon"></span> Add Movie to Zubi</h2>
        </div>
        <div class="upload-card">
          <div class="mode-row">
            <button class="nb-btn bg-pink" id="tabFile" type="button" onclick="setInlineMode('file')">Upload File</button>
            <button class="nb-btn bg-cream" id="tabUrl" type="button" onclick="setInlineMode('url')">Direct URL</button>
          </div>
          <div id="paneFile">
            <label class="dropzone" for="fileInput" id="dropzone">
              <span id="dropUploadIcon"></span>
              <div class="font-display" style="font-size:14.5px;font-weight:700;">Tap to pick a movie or drag it here</div>
              <div style="font-size:11.5px;font-weight:700;color:#5C524A;">MP4, MKV, MOV, WEBM &bull; Real browser upload progress</div>
            </label>
            <input id="fileInput" type="file" accept="video/*,.mkv,.mp4,.mov,.webm" style="display:none;" />
          </div>
          <div id="paneUrl" class="hidden">
            <div class="url-row">
              <input id="urlInput" class="nb-input" type="url" placeholder="https://example.com/movie.mp4 or Pixeldrain link" />
              <button id="urlBtn" class="nb-btn bg-yellow" type="button" onclick="importUrl('urlInput','urlBtn')">Save to Zubi</button>
            </div>
          </div>

          <div id="uploadProg" class="prog-box">
            <div class="prog-top">
              <span id="upName" class="prog-name">Uploading...</span>
              <span id="upPct">0%</span>
            </div>
            <div class="prog-track"><div id="upBar" class="prog-fill"></div></div>
            <div class="prog-sub">
              <span id="upDetail">0 MB / 0 MB</span>
              <span id="upSpeed">Starting...</span>
              <button id="upCancelBtn" class="nb-btn sm bg-danger" type="button" onclick="cancelActiveUpload()">Cancel</button>
            </div>
          </div>

          <div style="margin-top:10px;font-size:11.5px;font-weight:700;color:#5C524A;">
            Tip: Forward any movie to the Telegram bot DM and it will appear right here automatically.
          </div>
        </div>
      </section>

      <section id="roomsSection" style="scroll-margin-top:68px;">
        <div class="sec-head" style="margin-top:0;">
          <h2 class="sec-title"><span id="secTicketIcon"></span> Active Cozy Rooms</h2>
          <div style="display:flex;gap:6px;">
            <button class="nb-pill bg-cream" type="button" style="cursor:pointer;" onclick="loadRooms(true)">Refresh</button>
            <button class="nb-pill bg-yellow" type="button" style="cursor:pointer;" onclick="openModal('addModal')">+ New</button>
          </div>
        </div>
        <div id="movieList" class="rooms-grid">
          <div class="empty-card"><p>Loading rooms...</p></div>
        </div>
      </section>

      <section id="gamesSection">
        <div class="sec-head" style="margin-top:0;">
          <h2 class="sec-title"><span id="secGamesIcon"></span> Quick Multiplayer Games</h2>
          <a class="nb-pill bg-pink" href="/games" style="text-decoration:none;">Full Arcade &rarr;</a>
        </div>
        <div class="games-strip">
          <button class="g-tile bg-mint" type="button" data-quick-game="ludo">
            <div class="g-tile-art" id="qArtLudo"></div>
            <div class="g-tile-name">Ludo</div>
            <div class="g-tile-tag">2&ndash;4P &bull; Hop</div>
          </button>
          <button class="g-tile bg-lilac" type="button" data-quick-game="chess">
            <div class="g-tile-art" id="qArtChess"></div>
            <div class="g-tile-name">Chess</div>
            <div class="g-tile-tag">2P &bull; Classic</div>
          </button>
          <button class="g-tile bg-peach" type="button" data-quick-game="carrom">
            <div class="g-tile-art" id="qArtCarrom"></div>
            <div class="g-tile-name">Carrom</div>
            <div class="g-tile-tag">2P &bull; 19 Coins</div>
          </button>
          <button class="g-tile bg-yellow" type="button" data-quick-game="snakes">
            <div class="g-tile-art" id="qArtSnakes"></div>
            <div class="g-tile-name">Saanp Seedhi</div>
            <div class="g-tile-tag">2&ndash;4P &bull; Snakes</div>
          </button>
          <button class="g-tile bg-sky" type="button" data-quick-game="c4">
            <div class="g-tile-art" id="qArtC4"></div>
            <div class="g-tile-name">Connect 4</div>
            <div class="g-tile-tag">2P &bull; Drop</div>
          </button>
          <button class="g-tile bg-pink" type="button" data-quick-game="ttt">
            <div class="g-tile-art" id="qArtTtt"></div>
            <div class="g-tile-name">Tic-Tac-Toe</div>
            <div class="g-tile-tag">2P &bull; Quick</div>
          </button>
        </div>
      </section>
    </main>

    <nav class="bottom-nav">
      <button class="nav-btn active" id="navHomeBtn" type="button" onclick="scrollToTab('home')"><span id="icoNavHome"></span><span>Home</span></button>
      <button class="nav-btn" id="navRoomsBtn" type="button" onclick="scrollToTab('rooms')"><span id="icoNavRooms"></span><span>Rooms</span></button>
      <a class="nav-btn" id="navGamesBtn" href="/games" ontouchstart="ZubiNav.prefetch('/games')"><span id="icoNavGames"></span><span>Games</span></a>
    </nav>
  </div>

  <div class="modal-bg" id="addModal" onclick="if(event.target===this) closeModal('addModal')">
    <div class="modal-box">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
        <h3 style="font-size:19px;">Add Movie to Zubi</h3>
        <button class="nb-btn sq bg-cream" style="width:30px;height:30px;" type="button" id="modCloseBtn" onclick="closeModal('addModal')"></button>
      </div>
      <div class="mode-row">
        <button class="nb-btn bg-pink" id="modTabFile" type="button" onclick="setModMode('file')">Upload File</button>
        <button class="nb-btn bg-cream" id="modTabUrl" type="button" onclick="setModMode('url')">Direct URL</button>
      </div>
      <div id="modFilePane">
        <label class="dropzone" for="modFileInput" style="padding:18px 10px;">
          <div id="modFileLabel" class="font-display" style="font-size:13.5px;font-weight:700;">Tap to pick MP4 / MKV / MOV / WEBM</div>
        </label>
        <input id="modFileInput" type="file" accept="video/*,.mkv,.mp4,.mov,.webm" style="display:none;" />
      </div>
      <div id="modUrlPane" class="hidden">
        <input id="modUrlIn" class="nb-input" type="url" placeholder="https://example.com/movie.mp4 or Pixeldrain link" />
      </div>
      <button id="modCreateBtn" class="nb-btn bg-yellow" style="width:100%;margin-top:11px;" type="button" onclick="submitModalAdd()">CREATE COZY ROOM</button>
    </div>
  </div>

  __THEME_MODALS__

  <script>
    __THEME_JS__

    const HERO_VIDEO_SOURCES = [
      'https://raw.githubusercontent.com/asifansari08k-cmd/movievcbot-/main/VID_20261219_120403_386.mp4',
      'https://github.com/asifansari08k-cmd/movievcbot-/raw/main/VID_20261219_120403_386.mp4'
    ];
    let heroVidMuted = true;

    const DEFAULT_HERO_SVG = `<svg viewBox="0 0 400 225" width="100%" height="100%" fill="none">
      <rect width="400" height="225" fill="#FFF4BD"/>
      <path d="M0 24 Q100 54 200 24 T400 24" stroke="#141414" stroke-width="2.5" fill="none"/>
      <circle cx="50" cy="36" r="6" fill="#FFE169" stroke="#141414" stroke-width="2" class="twinkle"/>
      <circle cx="125" cy="42" r="6" fill="#FF85B3" stroke="#141414" stroke-width="2" class="twinkle" style="animation-delay:0.4s"/>
      <circle cx="200" cy="24" r="6" fill="#8CE99A" stroke="#141414" stroke-width="2" class="twinkle" style="animation-delay:0.8s"/>
      <circle cx="275" cy="42" r="6" fill="#89D4FF" stroke="#141414" stroke-width="2" class="twinkle" style="animation-delay:1.1s"/>
      <circle cx="350" cy="32" r="6" fill="#C9A9FF" stroke="#141414" stroke-width="2" class="twinkle" style="animation-delay:1.5s"/>
      <rect x="26" y="64" width="110" height="68" rx="10" fill="#2A2142" stroke="#141414" stroke-width="3"/>
      <rect x="36" y="74" width="90" height="48" rx="6" fill="#89D4FF" opacity="0.88"/>
      <ellipse cx="220" cy="186" rx="126" ry="30" fill="#FF85B3" stroke="#141414" stroke-width="3"/>
      <g transform="translate(152,66)">${renderBuddySVG('bubu', { size: 128 })}</g>
      <g transform="translate(284,132)">${STICKERS.popcorn(54)}</g>
      <g transform="translate(110,140)">${STICKERS.sparkleHeart(34)}</g>
    </svg>`;

    function setActiveHomeTab(which) {
      const isRooms = which === 'rooms';
      const bH = document.getElementById('navHomeBtn');
      const bR = document.getElementById('navRoomsBtn');
      const dH = document.getElementById('deskNavHome');
      const dR = document.getElementById('deskNavRooms');
      if (bH) bH.classList.toggle('active', !isRooms);
      if (bR) bR.classList.toggle('active', isRooms);
      if (dH) dH.className = 'nb-btn sm ' + (!isRooms ? 'bg-pink' : 'bg-cream');
      if (dR) dR.className = 'nb-btn sm ' + (isRooms ? 'bg-pink' : 'bg-cream');
    }

    function scrollToTab(which) {
      playSfx('pop');
      setActiveHomeTab(which);
      if (which === 'rooms') {
        const el = document.getElementById('roomsSection');
        if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
      } else {
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
    }

    function renderHeroBanner() {
      const box = document.getElementById('heroSceneBox');
      const muteBtn = document.getElementById('heroMuteBtn');
      box.innerHTML =
        `<video id="heroBannerVideo" autoplay loop muted playsinline preload="metadata" onclick="toggleHeroVideoMute()">` +
        `<source src="${HERO_VIDEO_SOURCES[0]}" type="video/mp4" />` +
        `<source src="${HERO_VIDEO_SOURCES[1]}" type="video/mp4" />` +
        `</video>`;
      const vid = document.getElementById('heroBannerVideo');
      muteBtn.style.display = 'inline-flex';
      muteBtn.innerHTML = ICONS.soundOff;
      let errCount = 0;
      vid.querySelectorAll('source').forEach((src) => {
        src.addEventListener('error', () => {
          errCount += 1;
          if (errCount >= HERO_VIDEO_SOURCES.length) {
            box.innerHTML = DEFAULT_HERO_SVG;
            muteBtn.style.display = 'none';
          }
        });
      });
      vid.play().catch(() => {});
    }

    function toggleHeroVideoMute() {
      const vid = document.getElementById('heroBannerVideo');
      const btn = document.getElementById('heroMuteBtn');
      if (!vid) return;
      heroVidMuted = !heroVidMuted;
      vid.muted = heroVidMuted;
      if (vid.paused) vid.play().catch(() => {});
      btn.innerHTML = heroVidMuted ? ICONS.soundOff : ICONS.soundOn;
      showToast(heroVidMuted ? 'Banner Muted' : 'Banner Sound On');
    }

    const CHUNK_SIZE = 3 * 1024 * 1024;
    let uploading = false;
    let uploadAborted = false;
    let activeXhr = null;
    let activeUploadRoomId = null;
    let modMode = 'file';
    let modFile = null;
    let lastRoomsHash = '';
    let roomsLoading = false;

    function setInlineMode(m) {
      playSfx('pop');
      document.getElementById('paneFile').classList.toggle('hidden', m !== 'file');
      document.getElementById('paneUrl').classList.toggle('hidden', m !== 'url');
      document.getElementById('tabFile').className = 'nb-btn ' + (m === 'file' ? 'bg-pink' : 'bg-cream');
      document.getElementById('tabUrl').className = 'nb-btn ' + (m === 'url' ? 'bg-pink' : 'bg-cream');
      if (m === 'url') document.getElementById('urlInput').focus();
    }

    function setModMode(m) {
      playSfx('pop');
      modMode = m;
      document.getElementById('modFilePane').classList.toggle('hidden', m !== 'file');
      document.getElementById('modUrlPane').classList.toggle('hidden', m !== 'url');
      document.getElementById('modTabFile').className = 'nb-btn ' + (m === 'file' ? 'bg-pink' : 'bg-cream');
      document.getElementById('modTabUrl').className = 'nb-btn ' + (m === 'url' ? 'bg-pink' : 'bg-cream');
      if (m === 'url') document.getElementById('modUrlIn').focus();
    }

    function resetProgressUI() {
      const box = document.getElementById('uploadProg');
      const fill = document.getElementById('upBar');
      box.classList.remove('show');
      fill.classList.remove('err');
      fill.style.width = '0%';
      document.getElementById('upPct').textContent = '0%';
      document.getElementById('upDetail').textContent = '0 MB / 0 MB';
      document.getElementById('upSpeed').textContent = 'Starting...';
      document.getElementById('upCancelBtn').classList.remove('hidden');
    }

    function sendChunk(url, blob, onProg) {
      return new Promise((res, rej) => {
        if (uploadAborted) return rej(new Error('CANCELLED'));
        const xhr = new XMLHttpRequest();
        activeXhr = xhr;
        xhr.open('POST', url, true);
        xhr.timeout = 60000;
        xhr.upload.onprogress = (e) => {
          if (e.lengthComputable && onProg && !uploadAborted) onProg(e.loaded);
        };
        xhr.onload = () => {
          activeXhr = null;
          if (xhr.status >= 200 && xhr.status < 300) res();
          else rej(new Error(xhr.responseText || ('HTTP ' + xhr.status)));
        };
        xhr.onerror = () => { activeXhr = null; rej(new Error('Network error')); };
        xhr.ontimeout = () => { activeXhr = null; rej(new Error('Chunk timed out')); };
        xhr.onabort = () => { activeXhr = null; rej(new Error('CANCELLED')); };
        xhr.send(blob);
      });
    }

    async function cancelActiveUpload() {
      if (!uploading) { resetProgressUI(); return; }
      uploadAborted = true;
      if (activeXhr) {
        try { activeXhr.abort(); } catch (e) {}
        activeXhr = null;
      }
      const rid = activeUploadRoomId;
      activeUploadRoomId = null;
      if (rid) fetch('/api/rooms/' + encodeURIComponent(rid), { method: 'DELETE' }).catch(() => {});
      showToast('Upload cancelled');
      resetProgressUI();
      lastRoomsHash = '';
      loadRooms(true);
    }

    async function uploadFile(file) {
      if (uploading) return showToast('Ek upload pehle se chal raha hai!');
      if (!file || !file.size) return showToast('Empty file select ki hai.');
      uploading = true;
      uploadAborted = false;
      activeUploadRoomId = null;

      const box = document.getElementById('uploadProg');
      const fill = document.getElementById('upBar');
      const cancelBtn = document.getElementById('upCancelBtn');
      box.classList.add('show');
      fill.classList.remove('err');
      cancelBtn.classList.remove('hidden');
      document.getElementById('upName').textContent = file.name;
      document.getElementById('upPct').textContent = '0%';
      fill.style.width = '0%';
      document.getElementById('upDetail').textContent = '0 MB / ' + fmtMB(file.size);
      document.getElementById('upSpeed').textContent = 'Initializing...';
      document.getElementById('addSection').scrollIntoView({ behavior: 'smooth', block: 'center' });

      let createdRoomId = null;
      try {
        const initRes = await fetch('/api/upload/init', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ filename: file.name, size: file.size })
        });
        if (!initRes.ok) throw new Error(await initRes.text());
        const { room_id } = await initRes.json();
        createdRoomId = room_id;
        activeUploadRoomId = room_id;
        if (uploadAborted) throw new Error('CANCELLED');

        const t0 = Date.now();
        let offset = 0;
        while (offset < file.size) {
          if (uploadAborted) throw new Error('CANCELLED');
          const end = Math.min(offset + CHUNK_SIZE, file.size);
          const slice = file.slice(offset, end);
          for (let attempt = 1; attempt <= 4; attempt++) {
            try {
              await sendChunk('/api/upload/chunk/' + encodeURIComponent(room_id) + '?offset=' + offset, slice, (loaded) => {
                const done = Math.min(file.size, offset + loaded);
                const pct = Math.min(99.9, (done / file.size) * 100);
                const spd = (done / Math.max(0.5, (Date.now() - t0) / 1000)) / (1024 * 1024);
                document.getElementById('upPct').textContent = pct.toFixed(1) + '%';
                fill.style.width = pct + '%';
                document.getElementById('upDetail').textContent = fmtMB(done) + ' / ' + fmtMB(file.size);
                document.getElementById('upSpeed').textContent = spd.toFixed(1) + ' MB/s';
              });
              break;
            } catch (err) {
              if (uploadAborted || err.message === 'CANCELLED') throw new Error('CANCELLED');
              if (attempt === 4) throw err;
              document.getElementById('upSpeed').textContent = 'Retrying (' + attempt + '/3)...';
              await new Promise((r) => setTimeout(r, 1200 * attempt));
            }
          }
          offset = end;
        }

        if (uploadAborted) throw new Error('CANCELLED');
        cancelBtn.classList.add('hidden');
        document.getElementById('upPct').textContent = '100%';
        fill.style.width = '100%';
        document.getElementById('upSpeed').textContent = 'Optimizing...';
        const fin = await fetch('/api/upload/finish/' + encodeURIComponent(room_id), { method: 'POST' });
        if (!fin.ok) throw new Error(await fin.text());
        document.getElementById('upSpeed').textContent = 'Saved!';
        showToast('Upload complete! Preparing cozy room...');
        activeUploadRoomId = null;
        setTimeout(() => { if (!uploading) resetProgressUI(); }, 2200);
        lastRoomsHash = '';
        await loadRooms(true);
      } catch (err) {
        if (createdRoomId) {
          fetch('/api/rooms/' + encodeURIComponent(createdRoomId), { method: 'DELETE' }).catch(() => {});
        }
        activeUploadRoomId = null;
        if (err && err.message === 'CANCELLED') {
          resetProgressUI();
        } else {
          fill.classList.add('err');
          document.getElementById('upSpeed').textContent = 'Failed';
          zubiAlert('Upload Error', (err && err.message) || 'Upload failed. Please try again.', { badge: 'UPLOAD' });
          setTimeout(() => { if (!uploading) resetProgressUI(); }, 2400);
        }
      } finally {
        uploading = false;
        uploadAborted = false;
        activeXhr = null;
        document.getElementById('fileInput').value = '';
        document.getElementById('modFileInput').value = '';
      }
    }

    async function importUrl(inputId, btnId) {
      const inp = document.getElementById(inputId);
      const btn = document.getElementById(btnId);
      const url = (inp.value || '').trim();
      if (!url.startsWith('http://') && !url.startsWith('https://')) {
        return showToast('Sahi http/https link daalo!');
      }
      const oldText = btn.textContent;
      btn.disabled = true;
      btn.textContent = 'Saving...';
      try {
        const res = await fetch('/api/import_url', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ url })
        });
        if (!res.ok) throw new Error(await res.text());
        inp.value = '';
        closeModal('addModal');
        showToast('URL added! Downloading to Zubi...');
        lastRoomsHash = '';
        await loadRooms(true);
      } catch (err) {
        zubiAlert('URL Error', (err && err.message) || 'Could not import URL.', { badge: 'ERROR' });
      } finally {
        btn.disabled = false;
        btn.textContent = oldText;
      }
    }

    function submitModalAdd() {
      if (modMode === 'file') {
        if (!modFile) return showToast('Pick a video file first!');
        const picked = modFile;
        modFile = null;
        document.getElementById('modFileLabel').textContent = 'Tap to pick MP4 / MKV / MOV / WEBM';
        closeModal('addModal');
        uploadFile(picked);
      } else {
        importUrl('modUrlIn', 'modCreateBtn');
      }
    }

    function renderRoomsEmpty(el) {
      el.innerHTML =
        `<div class="empty-card">` +
        `<div>${renderBuddySVG('mimi', { size: 58 })}</div>` +
        `<p>No cozy rooms yet</p>` +
        `<small>Upload a movie, paste a direct link, or forward one to the Telegram bot DM.</small>` +
        `</div>`;
    }

    async function loadRooms(force) {
      if (roomsLoading || (!force && document.hidden)) return;
      roomsLoading = true;
      const sig = ZubiNav.makeSignal();
      const diskBadge = document.getElementById('diskBadge');
      const movieList = document.getElementById('movieList');
      try {
        const res = await fetch('/api/rooms', { cache: 'no-store', signal: sig.signal });
        if (!res.ok) return;
        const data = await res.json();
        diskBadge.textContent = (data.free_disk || 'N/A') + ' free';

        const list = Array.isArray(data.rooms) ? data.rooms : [];
        const h = JSON.stringify(list);
        if (!force && h === lastRoomsHash) return;
        lastRoomsHash = h;

        if (!list.length) {
          renderRoomsEmpty(movieList);
          return;
        }

        movieList.innerHTML = '';
        list.forEach((m, idx) => {
          const card = document.createElement('div');
          card.className = 'ticket-card';
          const isReady = m.status === 'ready';
          const isErr = m.status === 'error';
          const dotCls = isReady ? '' : (isErr ? 'off' : 'warn');
          const pct = Math.max(0, Math.min(100, Number(m.progress || 0)));
          const roomUrl = location.origin + '/room/' + encodeURIComponent(m.room_id);
          const audioPill = (m.audio_tracks && m.audio_tracks > 1)
            ? `<span class="nb-pill bg-lilac">${Number(m.audio_tracks)} Audio</span>`
            : '';
          const barHtml = !isReady && !isErr
            ? `<div class="room-mini-bar"><div class="room-mini-fill" style="width:${pct.toFixed(1)}%;"></div></div>`
            : '';
          const titleStr = m.display_title || m.title || 'Cozy Movie';
          const qualStr = m.quality || 'HD';
          const viewersTxt = Number(m.viewers || 0) + ' watching';

          card.innerHTML =
            `<div class="ticket-notch l"></div>` +
            `<div class="ticket-notch r"></div>` +
            `<div class="ticket-inner">` +
            `<div class="ticket-row">` +
            `<div class="ticket-thumb">${ROOM_POSTERS[idx % ROOM_POSTERS.length]}</div>` +
            `<div class="ticket-info">` +
            `<div class="ticket-title"></div>` +
            `<div class="ticket-pills">` +
            `<span class="nb-pill bg-mint"><span class="status-dot ${dotCls}"></span><span class="st-lbl"></span></span>` +
            `<span class="nb-pill bg-sky">${escapeHtml(qualStr)}</span>` +
            `<span class="nb-pill bg-yellow">${escapeHtml(m.size_str || '0 MB')}</span>` +
            `${audioPill}` +
            `</div>` +
            `${barHtml}` +
            `<div style="font-size:11px;font-weight:800;color:#5C524A;margin-bottom:6px;" class="vw-lbl"></div>` +
            `<div class="room-acts"></div>` +
            `</div></div></div>`;

          card.querySelector('.ticket-title').textContent = titleStr;
          card.querySelector('.st-lbl').textContent = isReady ? 'Ready' : (m.status_text || m.status || 'Working...');
          card.querySelector('.vw-lbl').textContent = viewersTxt;

          const acts = card.querySelector('.room-acts');
          if (isReady) {
            const join = document.createElement('a');
            join.className = 'nb-btn sm bg-pink';
            join.style.flex = '1';
            join.href = '/room/' + encodeURIComponent(m.room_id);
            join.textContent = 'Join Room';
            acts.appendChild(join);

            const copyB = document.createElement('button');
            copyB.className = 'nb-btn sm bg-cream';
            copyB.type = 'button';
            copyB.textContent = 'Copy';
            copyB.addEventListener('click', () => copyText(roomUrl, 'Room link copied!'));
            acts.appendChild(copyB);
          }

          const del = document.createElement('button');
          del.className = 'nb-btn sq bg-danger';
          del.style.width = '30px';
          del.style.height = '30px';
          del.type = 'button';
          del.title = 'Delete Room';
          del.innerHTML = ICONS.trash;
          del.addEventListener('click', async () => {
            const ok = await zubiConfirm({
              badge: 'DELETE ROOM',
              title: 'Delete Movie?',
              body: '"' + titleStr + '" will be removed from Zubi storage.',
              okText: 'Delete',
              okClass: 'bg-danger'
            });
            if (!ok) return;
            const r = await fetch('/api/rooms/' + encodeURIComponent(m.room_id), { method: 'DELETE' });
            if (r.ok) {
              showToast('Room deleted');
              lastRoomsHash = '';
              loadRooms(true);
            } else {
              showToast('Could not delete room');
            }
          });
          acts.appendChild(del);
          movieList.appendChild(card);
        });
      } catch (e) {} finally {
        sig.done();
        roomsLoading = false;
      }
    }

    function bindQuickGames() {
      document.querySelectorAll('[data-quick-game]').forEach((btn) => {
        btn.addEventListener('click', async () => {
          const type = btn.getAttribute('data-quick-game');
          btn.disabled = true;
          playSfx('pop');
          ZubiNav.startBar();
          try {
            const res = await fetch('/api/games/create', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ type })
            });
            if (!res.ok) throw new Error('HTTP ' + res.status);
            const data = await res.json();
            if (data.game_id) ZubiNav.go('/game/' + encodeURIComponent(data.game_id));
            else throw new Error('Missing room code');
          } catch (e) {
            showToast('Could not create game room. Try again!');
            btn.disabled = false;
          }
        });
      });
    }

    function hydrateArt() {
      document.getElementById('hdrBow').innerHTML = STICKERS.bow(28);
      document.getElementById('addBowIcon').innerHTML = STICKERS.bow(21);
      document.getElementById('heroStarMini').innerHTML = STICKERS.star(15);
      document.getElementById('secTicketIcon').innerHTML = ICONS.ticket;
      document.getElementById('secGamesIcon').innerHTML = ICONS.games;
      document.getElementById('dropUploadIcon').innerHTML = ICONS.upload;
      document.getElementById('modCloseBtn').innerHTML = ICONS.close;
      document.getElementById('icoNavHome').innerHTML = ICONS.home;
      document.getElementById('icoNavRooms').innerHTML = ICONS.rooms;
      document.getElementById('icoNavGames').innerHTML = ICONS.games;
      document.getElementById('heroFoot').innerHTML =
        renderBuddySVG('mimi', { size: 24, faceOnly: true }) + ' ' +
        renderBuddySVG('yuki', { size: 24, faceOnly: true }) + ' ' +
        renderBuddySVG('bunbun', { size: 24, faceOnly: true }) + ' ' +
        renderBuddySVG('pippin', { size: 24, faceOnly: true }) + ' ' +
        '<span>Mimi, Yuki, BunBun &amp; Pippin are ready!</span> ' +
        STICKERS.popcorn(20);

      document.getElementById('qArtLudo').innerHTML = renderBuddySVG('mimi', { size: 42 }) + renderDieSVG(6, 30);
      document.getElementById('qArtChess').innerHTML = renderBuddySVG('yuki', { size: 44, crown: true });
      document.getElementById('qArtCarrom').innerHTML = renderBuddySVG('bunbun', { size: 44 });
      document.getElementById('qArtSnakes').innerHTML = '<svg width="48" height="46" viewBox="0 0 80 80"><path d="M22 68C6 46 38 30 22 14" stroke="#141414" stroke-width="14" stroke-linecap="round" fill="none"/><path d="M22 68C6 46 38 30 22 14" stroke="#22C55E" stroke-width="9" stroke-linecap="round" fill="none"/><circle cx="22" cy="14" r="9" fill="#86EFAC" stroke="#141414" stroke-width="2.6"/><circle cx="19" cy="13" r="2" fill="#141414"/><circle cx="25" cy="13" r="2" fill="#141414"/><line x1="56" y1="68" x2="64" y2="16" stroke="#141414" stroke-width="7" stroke-linecap="round"/><line x1="56" y1="68" x2="64" y2="16" stroke="#E59B56" stroke-width="4" stroke-linecap="round"/><line x1="42" y1="68" x2="50" y2="16" stroke="#141414" stroke-width="7" stroke-linecap="round"/><line x1="42" y1="68" x2="50" y2="16" stroke="#E59B56" stroke-width="4" stroke-linecap="round"/></svg>';
      document.getElementById('qArtC4').innerHTML = '<svg width="48" height="44" viewBox="0 0 60 52"><rect x="4" y="6" width="52" height="40" rx="8" fill="#FFFDF5" stroke="#141414" stroke-width="3.2"/><circle cx="17" cy="20" r="6" fill="#FF85B3" stroke="#141414" stroke-width="2.2"/><circle cx="30" cy="20" r="6" fill="#FFE169" stroke="#141414" stroke-width="2.2"/><circle cx="43" cy="20" r="6" fill="#FF85B3" stroke="#141414" stroke-width="2.2"/><circle cx="17" cy="34" r="6" fill="#FFE169" stroke="#141414" stroke-width="2.2"/><circle cx="30" cy="34" r="6" fill="#FF85B3" stroke="#141414" stroke-width="2.2"/><circle cx="43" cy="34" r="6" fill="#FFE169" stroke="#141414" stroke-width="2.2"/></svg>';
      document.getElementById('qArtTtt').innerHTML = STICKERS.bow(32) + STICKERS.chocoheart(30);

      syncThemeBtns();
      syncMuteBtns();
    }

    document.addEventListener('DOMContentLoaded', () => {
      hydrateArt();
      renderHeroBanner();
      bindQuickGames();
      setTimeout(() => ZubiNav.prefetch('/games'), 700);

      if (location.hash === '#roomsSection') {
        setActiveHomeTab('rooms');
      }

      const roomsEl = document.getElementById('roomsSection');
      if (roomsEl && typeof IntersectionObserver !== 'undefined') {
        const obs = new IntersectionObserver((entries) => {
          entries.forEach((en) => {
            if (en.isIntersecting) setActiveHomeTab('rooms');
            else if (window.scrollY < 260) setActiveHomeTab('home');
          });
        }, { threshold: 0.25 });
        obs.observe(roomsEl);
      }

      const dz = document.getElementById('dropzone');
      ['dragenter', 'dragover'].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.add('dragover'); }));
      ['dragleave', 'drop'].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.remove('dragover'); }));
      dz.addEventListener('drop', (e) => {
        const f = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
        if (f) uploadFile(f);
      });

      document.getElementById('fileInput').addEventListener('change', (e) => {
        const f = e.target.files && e.target.files[0];
        if (f) uploadFile(f);
      });
      document.getElementById('modFileInput').addEventListener('change', (e) => {
        const f = e.target.files && e.target.files[0];
        if (f) {
          modFile = f;
          const p = parseMovieTitle(f.name);
          document.getElementById('modFileLabel').textContent = p.displayTitle + ' (' + p.quality + ')';
        }
      });
      document.getElementById('urlInput').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') importUrl('urlInput', 'urlBtn');
      });
      document.getElementById('modUrlIn').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') submitModalAdd();
      });

      document.addEventListener('visibilitychange', () => {
        const hv = document.getElementById('heroBannerVideo');
        if (hv) {
          if (document.hidden) hv.pause();
          else hv.play().catch(() => {});
        }
        if (!document.hidden) loadRooms(false);
      });

      loadRooms(true);
      setInterval(() => loadRooms(false), 3500);
    });
  </script>
</body>
</html>
"""

HOME_HTML = (
    _HOME_TEMPLATE
    .replace("__FONT_LINKS__", FONT_LINKS)
    .replace("__THEME_INIT__", THEME_INIT_SCRIPT)
    .replace("__BASE_CSS__", BASE_CSS)
    .replace("__THEME_MODALS__", THEME_MODALS_HTML)
    .replace("__THEME_JS__", THEME_JS)
)