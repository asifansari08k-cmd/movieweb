from ui_theme import BASE_CSS, FONT_LINKS, THEME_INIT_SCRIPT, THEME_JS, THEME_MODALS_HTML

_GAMES_LOBBY_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <title>Zubi &bull; Games Arcade</title>
  __FONT_LINKS__
  __THEME_INIT__
  <style>
    __BASE_CSS__

    .lobby-main {
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    @media (min-width: 960px) {
      .lobby-main { padding: 20px 24px 36px; gap: 22px; }
    }

    .lobby-hero {
      background: #FFE169;
      border: var(--bw) solid #141414;
      border-radius: var(--r-xl);
      box-shadow: var(--sh-lg);
      padding: 16px;
      color: #141414;
      display: grid;
      grid-template-columns: 1fr;
      gap: 14px;
      align-items: center;
    }
    @media (min-width: 860px) {
      .lobby-hero {
        grid-template-columns: auto 1fr minmax(280px, 340px);
        padding: 18px 22px;
        gap: 20px;
      }
    }
    .lobby-hero-art {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
    }
    .lobby-hero-copy {
      text-align: center;
    }
    @media (min-width: 860px) {
      .lobby-hero-copy { text-align: left; }
    }
    .lobby-hero-copy h1 {
      font-size: clamp(24px, 3.6vw, 32px);
      line-height: 1.08;
      margin: 6px 0 4px;
    }
    .lobby-hero-copy p {
      margin: 0;
      font-size: 13px;
      font-weight: 700;
      color: #3D322D;
      line-height: 1.4;
    }
    .join-box {
      background: #FFFDF5;
      border: var(--bw) solid #141414;
      border-radius: 16px;
      box-shadow: var(--sh);
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .join-box label {
      font-family: 'Fredoka', sans-serif;
      font-size: 13px;
      font-weight: 700;
    }
    .join-row {
      display: flex;
      gap: 6px;
    }

    .arcade-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 11px;
    }
    @media (min-width: 780px) {
      .arcade-grid {
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 16px;
      }
    }
    .arcade-card {
      border: var(--bw) solid #141414;
      border-radius: var(--r-lg);
      box-shadow: var(--sh);
      padding: 12px;
      color: #141414;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 6px;
      cursor: pointer;
      transition: transform 0.08s ease, box-shadow 0.08s ease;
    }
    .arcade-card:active {
      transform: translate(2px, 2px);
      box-shadow: 1px 1px 0 #141414;
    }
    .arcade-card h3 { font-size: 16.5px; line-height: 1.1; }
    .arcade-meta { font-size: 11px; font-weight: 800; opacity: 0.85; margin-top: 2px; }
    .arcade-desc { font-size: 11.5px; font-weight: 700; opacity: 0.9; line-height: 1.3; }
    .arcade-art {
      height: 82px;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 5px;
      margin: 4px 0;
      background: rgba(255, 253, 245, 0.55);
      border: 2px solid #141414;
      border-radius: 13px;
    }
    .arcade-play { width: 100%; padding: 7px; font-size: 13px; box-shadow: 2px 2px 0 #141414; }

    .active-grid {
      display: grid;
      grid-template-columns: 1fr;
      gap: 10px;
    }
    @media (min-width: 680px) {
      .active-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (min-width: 1020px) {
      .active-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    }
    .table-card {
      background: #FFF9EB;
      color: #141414;
      border: var(--bw) solid #141414;
      border-radius: var(--r-lg);
      box-shadow: var(--sh);
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .table-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }
    .table-title {
      font-family: 'Fredoka', sans-serif;
      font-size: 16px;
      font-weight: 700;
    }
    .table-sub {
      font-size: 11.5px;
      font-weight: 700;
      color: #5C524A;
      overflow-wrap: anywhere;
    }
    .table-acts {
      display: flex;
      gap: 6px;
      align-items: center;
      margin-top: auto;
    }
    .empty-card {
      grid-column: 1 / -1;
      background: var(--surface);
      border: 2.5px dashed #141414;
      border-radius: var(--r-lg);
      padding: 24px 14px;
      text-align: center;
      box-shadow: var(--sh-sm);
    }
    [data-theme="dim"] .empty-card { border-color: #8E82AB; color: #FFFDF5; }
    .empty-card p { margin: 8px 0 3px; font-family: 'Fredoka', sans-serif; font-size: 15.5px; font-weight: 700; }
    .empty-card small { font-size: 12px; font-weight: 700; color: var(--muted); }
  </style>
</head>
<body>
  <div class="app-shell wide">
    <header class="top-header">
      <a class="brand" href="/">
        <span id="hdrBow"></span>
        <span class="brand-title">Zubi</span>
      </a>
      <nav class="top-nav-desk">
        <a class="nb-btn sm bg-cream" href="/" onmouseenter="ZubiNav.prefetch('/')">Home</a>
        <a class="nb-btn sm bg-cream" href="/#roomsSection" onmouseenter="ZubiNav.prefetch('/')">Rooms</a>
        <a class="nb-btn sm bg-pink" href="/games">Games</a>
      </nav>
      <div class="hdr-right">
        <button class="nb-btn sq bg-cream" type="button" data-mute-btn onclick="toggleMute()"></button>
        <button class="nb-btn sq bg-yellow" type="button" data-theme-btn onclick="toggleTheme()"></button>
        <a class="nb-btn sm bg-pink" href="/">Movies</a>
      </div>
    </header>

    <main class="lobby-main">
      <section class="lobby-hero">
        <div class="lobby-hero-art">
          <span id="heroBuddyL"></span>
          <span id="heroDie"></span>
          <span id="heroBuddyR"></span>
        </div>
        <div class="lobby-hero-copy">
          <span class="nb-pill bg-pink">6 LIVE MULTIPLAYER GAMES</span>
          <h1>COZY GAME NIGHT!</h1>
          <p>Create a table for online besties, play vs Cozy Bot, or pass-and-play locally with stickers &amp; sound FX.</p>
        </div>
        <div class="join-box">
          <label for="roomCodeInput">Join with Room Code or Link</label>
          <div class="join-row">
            <input id="roomCodeInput" class="nb-input" type="text" maxlength="100" placeholder="Code ya link paste karo" />
            <button id="joinCodeBtn" class="nb-btn sm bg-pink" type="button">Join</button>
          </div>
        </div>
      </section>

      <section>
        <div class="sec-head" style="margin-top:0;">
          <h2 class="sec-title"><span id="arcadeIcon"></span> Games Arcade</h2>
          <span class="nb-pill bg-mint">Online &bull; Bot &bull; Local</span>
        </div>
        <div class="arcade-grid">
          <div class="arcade-card bg-mint" data-create="ludo">
            <div>
              <h3>Ludo</h3>
              <div class="arcade-meta">2&ndash;4P &bull; Safe Stars &amp; Cuts</div>
            </div>
            <div class="arcade-art" id="art-ludo"></div>
            <div class="arcade-desc">Hop tile-by-tile, capture opponents &amp; race home.</div>
            <button class="nb-btn bg-pink arcade-play" type="button">PLAY</button>
          </div>

          <div class="arcade-card bg-lilac" data-create="chess">
            <div>
              <h3>Chess</h3>
              <div class="arcade-meta">2P &bull; Full Rules &amp; Clock</div>
            </div>
            <div class="arcade-art" id="art-chess"></div>
            <div class="arcade-desc">Castling, en passant, promotion picker &amp; smooth glides.</div>
            <button class="nb-btn bg-pink arcade-play" type="button">PLAY</button>
          </div>

          <div class="arcade-card bg-peach" data-create="carrom">
            <div>
              <h3>Carrom</h3>
              <div class="arcade-meta">2P &bull; 19 Coins &bull; Live Aim</div>
            </div>
            <div class="arcade-art" id="art-carrom"></div>
            <div class="arcade-desc">Live opponent aim, Queen cover rule &amp; smooth physics.</div>
            <button class="nb-btn bg-pink arcade-play" type="button">PLAY</button>
          </div>

          <div class="arcade-card bg-yellow" data-create="snakes">
            <div>
              <h3>Saanp Seedhi</h3>
              <div class="arcade-meta">2&ndash;4P &bull; Kawaii Snakes</div>
            </div>
            <div class="arcade-art" id="art-snakes"></div>
            <div class="arcade-desc">Climb wooden ladders &amp; slide down curved snakes.</div>
            <button class="nb-btn bg-pink arcade-play" type="button">PLAY</button>
          </div>

          <div class="arcade-card bg-sky" data-create="c4">
            <div>
              <h3>Connect 4</h3>
              <div class="arcade-meta">2P &bull; Gravity Drops</div>
            </div>
            <div class="arcade-art" id="art-c4"></div>
            <div class="arcade-desc">Ghost column preview, bounce drops &amp; match 4 in a row.</div>
            <button class="nb-btn bg-pink arcade-play" type="button">PLAY</button>
          </div>

          <div class="arcade-card bg-pink" data-create="ttt">
            <div>
              <h3>Tic-Tac-Toe</h3>
              <div class="arcade-meta">2P &bull; Bows &amp; Hearts</div>
            </div>
            <div class="arcade-art" id="art-ttt"></div>
            <div class="arcade-desc">Spring-pop match with animated strike-through win line.</div>
            <button class="nb-btn bg-yellow arcade-play" type="button">PLAY</button>
          </div>
        </div>
      </section>

      <section>
        <div class="sec-head" style="margin-top:0;">
          <h2 class="sec-title"><span id="tablesBowIcon"></span> Active Game Tables</h2>
          <button id="refreshBtn" class="nb-pill bg-cream" style="cursor:pointer;" type="button">Refresh</button>
        </div>
        <div id="activeGames" class="active-grid">
          <div class="empty-card"><p>Loading active game tables...</p></div>
        </div>
      </section>
    </main>

    <nav class="bottom-nav">
      <a class="nav-btn" href="/" ontouchstart="ZubiNav.prefetch('/')"><span id="icoNavHome"></span><span>Home</span></a>
      <a class="nav-btn" href="/#roomsSection" ontouchstart="ZubiNav.prefetch('/')"><span id="icoNavRooms"></span><span>Rooms</span></a>
      <a class="nav-btn active" href="/games"><span id="icoNavGames"></span><span>Games</span></a>
    </nav>
  </div>

  __THEME_MODALS__

  <script>
    __THEME_JS__

    let lastLobbyHash = '';
    let creating = false;
    let lobbyLoading = false;

    function hydrateLobbyArt() {
      document.getElementById('hdrBow').innerHTML = STICKERS.bow(28);
      document.getElementById('tablesBowIcon').innerHTML = STICKERS.bow(20);
      document.getElementById('arcadeIcon').innerHTML = ICONS.games;
      document.getElementById('icoNavHome').innerHTML = ICONS.home;
      document.getElementById('icoNavRooms').innerHTML = ICONS.rooms;
      document.getElementById('icoNavGames').innerHTML = ICONS.games;

      document.getElementById('heroBuddyL').innerHTML = renderBuddySVG('mimi', { size: 58 });
      document.getElementById('heroDie').innerHTML = renderDieSVG(5, 36);
      document.getElementById('heroBuddyR').innerHTML = renderBuddySVG('yuki', { size: 58 });

      document.getElementById('art-ludo').innerHTML = renderBuddySVG('mimi', { size: 54 }) + renderDieSVG(6, 36);
      document.getElementById('art-chess').innerHTML = renderBuddySVG('yuki', { size: 56, crown: true });
      document.getElementById('art-carrom').innerHTML = renderBuddySVG('bunbun', { size: 56 });
      document.getElementById('art-snakes').innerHTML =
        '<svg width="68" height="64" viewBox="0 0 80 80">' +
        '<path d="M22 68C6 46 38 30 22 14" stroke="#141414" stroke-width="14" stroke-linecap="round" fill="none"/>' +
        '<path d="M22 68C6 46 38 30 22 14" stroke="#22C55E" stroke-width="9" stroke-linecap="round" fill="none"/>' +
        '<circle cx="22" cy="14" r="9" fill="#86EFAC" stroke="#141414" stroke-width="2.6"/>' +
        '<circle cx="19" cy="13" r="2" fill="#141414"/><circle cx="25" cy="13" r="2" fill="#141414"/>' +
        '<line x1="56" y1="68" x2="64" y2="16" stroke="#141414" stroke-width="7" stroke-linecap="round"/>' +
        '<line x1="56" y1="68" x2="64" y2="16" stroke="#E59B56" stroke-width="4" stroke-linecap="round"/>' +
        '<line x1="42" y1="68" x2="50" y2="16" stroke="#141414" stroke-width="7" stroke-linecap="round"/>' +
        '<line x1="42" y1="68" x2="50" y2="16" stroke="#E59B56" stroke-width="4" stroke-linecap="round"/>' +
        '</svg>';
      document.getElementById('art-c4').innerHTML =
        '<svg width="70" height="58" viewBox="0 0 64 52">' +
        '<rect x="4" y="5" width="56" height="42" rx="9" fill="#FFFDF5" stroke="#141414" stroke-width="3.2"/>' +
        '<circle cx="18" cy="19" r="6" fill="#FF85B3" stroke="#141414" stroke-width="2.2"/>' +
        '<circle cx="32" cy="19" r="6" fill="#FFE169" stroke="#141414" stroke-width="2.2"/>' +
        '<circle cx="46" cy="19" r="6" fill="#FF85B3" stroke="#141414" stroke-width="2.2"/>' +
        '<circle cx="18" cy="34" r="6" fill="#FFE169" stroke="#141414" stroke-width="2.2"/>' +
        '<circle cx="32" cy="34" r="6" fill="#FF85B3" stroke="#141414" stroke-width="2.2"/>' +
        '<circle cx="46" cy="34" r="6" fill="#FFE169" stroke="#141414" stroke-width="2.2"/>' +
        '</svg>';
      document.getElementById('art-ttt').innerHTML = STICKERS.bow(42) + STICKERS.chocoheart(40);

      syncThemeBtns();
      syncMuteBtns();
    }

    async function createTable(type, cardEl) {
      if (creating) return;
      creating = true;
      playSfx('pop');
      ZubiNav.startBar();
      const btn = cardEl ? cardEl.querySelector('.arcade-play') : null;
      const oldTxt = btn ? btn.textContent : '';
      if (btn) { btn.disabled = true; btn.textContent = '...'; }
      try {
        const res = await fetch('/api/games/create', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ type })
        });
        if (!res.ok) throw new Error('HTTP ' + res.status);
        const data = await res.json();
        if (data.game_id) ZubiNav.go('/game/' + encodeURIComponent(data.game_id));
        else throw new Error('Missing game_id');
      } catch (e) {
        showToast('Room create nahi hua, dubara try karo!');
        if (btn) { btn.disabled = false; btn.textContent = oldTxt; }
      } finally {
        creating = false;
      }
    }

    function joinByCode() {
      const inp = document.getElementById('roomCodeInput');
      const raw = (inp.value || '').trim();
      if (!raw) {
        showToast('Room code ya link paste karo!');
        inp.focus();
        return;
      }
      const m = raw.match(/\/game\/([a-zA-Z0-9_-]+)/);
      const code = (m ? m[1] : raw).replace(/^#/, '').trim();
      if (!code || !/^[a-zA-Z0-9_-]+$/.test(code)) {
        showToast('Invalid room code!');
        inp.focus();
        return;
      }
      playSfx('pop');
      ZubiNav.go('/game/' + encodeURIComponent(code));
    }

    async function loadGames(force) {
      if (lobbyLoading || (!force && document.hidden)) return;
      lobbyLoading = true;
      const sig = ZubiNav.makeSignal();
      const box = document.getElementById('activeGames');
      try {
        const res = await fetch('/api/games', { cache: 'no-store', signal: sig.signal });
        if (!res.ok) return;
        const data = await res.json();
        const list = Array.isArray(data.games) ? data.games : [];
        const h = JSON.stringify(list);
        if (!force && h === lastLobbyHash) return;
        lastLobbyHash = h;

        if (!list.length) {
          box.innerHTML =
            `<div class="empty-card">` +
            `<div>${renderBuddySVG('pippin', { size: 52 })}</div>` +
            `<p>No active game tables yet</p>` +
            `<small>Pick any game above to create a live table right now.</small>` +
            `</div>`;
          return;
        }

        box.innerHTML = '';
        list.forEach((g) => {
          const card = document.createElement('div');
          card.className = 'table-card';
          const onlineCnt = typeof g.online_count === 'number' ? g.online_count : Number(g.players || 0);
          const occCnt = typeof g.occupied_count === 'number' ? g.occupied_count : Number((g.player_names || []).length);
          const maxP = Number(g.max_players || 2);
          const link = location.origin + '/game/' + encodeURIComponent(g.game_id);
          const names = Array.isArray(g.player_names) && g.player_names.length
            ? g.player_names.join(', ')
            : 'Waiting for besties';

          card.innerHTML =
            `<div class="table-head">` +
            `<div class="table-title"></div>` +
            `<span class="nb-pill bg-mint"><span class="status-dot ${onlineCnt > 0 ? '' : 'warn'}"></span><span class="t-cnt"></span></span>` +
            `</div>` +
            `<div class="table-sub"></div>` +
            `<div class="table-acts"></div>`;

          card.querySelector('.table-title').textContent = (g.emoji ? g.emoji + ' ' : '') + (g.title || g.type);
          card.querySelector('.t-cnt').textContent = onlineCnt + ' online • ' + occCnt + '/' + maxP + ' seats';
          card.querySelector('.table-sub').textContent = 'Code: #' + g.game_id + ' • ' + names;

          const acts = card.querySelector('.table-acts');
          const joinBtn = document.createElement('a');
          joinBtn.className = 'nb-btn sm bg-pink';
          joinBtn.style.flex = '1';
          joinBtn.href = '/game/' + encodeURIComponent(g.game_id);
          joinBtn.textContent = 'Join Table';
          acts.appendChild(joinBtn);

          const copyBtn = document.createElement('button');
          copyBtn.className = 'nb-btn sm bg-cream';
          copyBtn.type = 'button';
          copyBtn.textContent = 'Copy';
          copyBtn.addEventListener('click', () => copyText(link, 'Game invite copied!'));
          acts.appendChild(copyBtn);

          const delBtn = document.createElement('button');
          delBtn.className = 'nb-btn sq bg-danger';
          delBtn.style.width = '30px';
          delBtn.style.height = '30px';
          delBtn.type = 'button';
          delBtn.title = 'Delete Table';
          delBtn.innerHTML = ICONS.trash;
          delBtn.addEventListener('click', async () => {
            const ok = await zubiConfirm({
              badge: 'DELETE TABLE',
              title: 'Close Game Table?',
              body: (g.title || 'Game') + ' (#' + g.game_id + ') will be removed.',
              okText: 'Delete',
              okClass: 'bg-danger'
            });
            if (!ok) return;
            const r = await fetch('/api/games/' + encodeURIComponent(g.game_id), { method: 'DELETE' });
            if (r.ok) {
              showToast('Table deleted');
              loadGames(true);
            } else {
              showToast('Could not delete table');
            }
          });
          acts.appendChild(delBtn);

          box.appendChild(card);
        });
      } catch (e) {} finally {
        sig.done();
        lobbyLoading = false;
      }
    }

    document.addEventListener('DOMContentLoaded', () => {
      hydrateLobbyArt();
      setTimeout(() => ZubiNav.prefetch('/'), 700);
      document.querySelectorAll('[data-create]').forEach((card) => {
        card.addEventListener('click', () => createTable(card.getAttribute('data-create'), card));
      });
      document.getElementById('joinCodeBtn').addEventListener('click', joinByCode);
      document.getElementById('roomCodeInput').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') joinByCode();
      });
      document.getElementById('refreshBtn').addEventListener('click', () => { playSfx('pop'); loadGames(true); });
      document.addEventListener('visibilitychange', () => { if (!document.hidden) loadGames(false); });
      loadGames(true);
      setInterval(() => loadGames(false), 3500);
    });
  </script>
</body>
</html>
"""

GAMES_LOBBY_HTML = (
    _GAMES_LOBBY_TEMPLATE
    .replace("__FONT_LINKS__", FONT_LINKS)
    .replace("__THEME_INIT__", THEME_INIT_SCRIPT)
    .replace("__BASE_CSS__", BASE_CSS)
    .replace("__THEME_MODALS__", THEME_MODALS_HTML)
    .replace("__THEME_JS__", THEME_JS)
)