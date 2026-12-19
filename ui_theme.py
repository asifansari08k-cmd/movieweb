FONT_LINKS = r"""<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet" />"""

THEME_INIT_SCRIPT = r"""<script>
try { if (localStorage.getItem('zubi_theme') === 'dim') document.documentElement.setAttribute('data-theme', 'dim'); } catch (e) {}
</script>"""

BASE_CSS = r"""
:root {
  --bg: #FFFDF5;
  --dot: #E6DEC9;
  --surface: #FFFFFF;
  --paper: #FFF9EB;
  --ink: #141414;
  --muted: #5C524A;
  --pink: #FF85B3;
  --pink-soft: #FFD6E7;
  --yellow: #FFE169;
  --yellow-soft: #FFF4BD;
  --mint: #8CE99A;
  --mint-soft: #D3F9D8;
  --lilac: #C9A9FF;
  --lilac-soft: #EAE0FF;
  --peach: #FFB07C;
  --peach-soft: #FFE2CC;
  --sky: #89D4FF;
  --sky-soft: #D6F2FF;
  --danger: #FF6B6B;
  --theater: #191624;
  --bw: 2.5px;
  --sh: 3px 3px 0 #141414;
  --sh-lg: 4px 4px 0 #141414;
  --sh-sm: 2px 2px 0 #141414;
  --r-xl: 22px;
  --r-lg: 18px;
  --r-md: 13px;
  --r-sm: 9px;
}

[data-theme="dim"] {
  --bg: #191624;
  --dot: #2A253C;
  --surface: #242034;
  --paper: #2E2842;
  --muted: #C9C0DE;
}

* { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }

html {
  scroll-behavior: smooth;
}

html, body {
  margin: 0;
  padding: 0;
  min-height: 100vh;
  background-color: var(--bg);
  background-image: radial-gradient(var(--dot) 1.5px, transparent 1.5px);
  background-size: 18px 18px;
  color: var(--ink);
  font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
  overflow-x: hidden;
  transition: background-color 0.2s ease, color 0.2s ease;
}

[data-theme="dim"] body { color: #FFFDF5; }

h1, h2, h3, h4, .font-display {
  font-family: 'Fredoka', sans-serif;
  letter-spacing: 0.01em;
  margin: 0;
}

.z-nav-progress {
  position: fixed;
  top: 0;
  left: 0;
  height: 3.5px;
  width: 0%;
  background: linear-gradient(90deg, #FF85B3, #FFE169, #8CE99A);
  z-index: 9999;
  opacity: 0;
  pointer-events: none;
  transition: width 0.28s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.16s ease;
}
.z-nav-progress.show {
  opacity: 1;
  width: 78%;
}

.app-shell {
  width: 100%;
  max-width: 440px;
  min-height: 100vh;
  margin: 0 auto;
  position: relative;
  display: flex;
  flex-direction: column;
  background-color: var(--bg);
  background-image: radial-gradient(var(--dot) 1.5px, transparent 1.5px);
  background-size: 18px 18px;
  padding-bottom: 84px;
  animation: pageIn 0.18s ease-out;
}
.app-shell.wide { max-width: 1180px; }

@keyframes pageIn {
  from { opacity: 0.72; transform: translateY(4px); }
  to { opacity: 1; transform: translateY(0); }
}

@media (min-width: 460px) {
  .app-shell:not(.wide) {
    border-left: var(--bw) solid #141414;
    border-right: var(--bw) solid #141414;
  }
}
@media (min-width: 960px) {
  .app-shell.wide { padding-bottom: 32px; }
}

.nb-card {
  background: var(--surface);
  border: var(--bw) solid #141414;
  border-radius: var(--r-lg);
  box-shadow: var(--sh);
  color: var(--ink);
}
[data-theme="dim"] .nb-card { color: #FFFDF5; }
.nb-card.ink-dark { color: #141414 !important; }

.nb-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  font-family: 'Fredoka', sans-serif;
  font-weight: 700;
  font-size: 13.5px;
  padding: 8px 13px;
  color: #141414;
  background: #FFFDF5;
  border: var(--bw) solid #141414;
  border-radius: var(--r-md);
  box-shadow: var(--sh);
  cursor: pointer;
  text-decoration: none;
  user-select: none;
  white-space: nowrap;
  transition: transform 0.08s ease, box-shadow 0.08s ease;
}
.nb-btn:active {
  transform: translate(2px, 2px);
  box-shadow: 1px 1px 0 #141414;
}
.nb-btn:disabled {
  opacity: 0.5;
  pointer-events: none;
}
.nb-btn.sq {
  width: 34px;
  height: 34px;
  padding: 0;
  border-radius: 10px;
  box-shadow: var(--sh-sm);
}
.nb-btn.sm {
  padding: 5px 9px;
  font-size: 11.5px;
  border-radius: 9px;
  box-shadow: var(--sh-sm);
}

.nb-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 9px;
  border: 2px solid #141414;
  border-radius: 999px;
  box-shadow: var(--sh-sm);
  background: #FFFDF5;
  color: #141414;
  font-family: 'Fredoka', sans-serif;
  font-weight: 700;
  font-size: 11px;
  white-space: nowrap;
}

.nb-input {
  width: 100%;
  padding: 9px 12px;
  background: #FFFFFF;
  color: #141414;
  border: var(--bw) solid #141414;
  border-radius: var(--r-md);
  box-shadow: var(--sh-sm);
  outline: none;
  font-family: 'Plus Jakarta Sans', sans-serif;
  font-weight: 700;
  font-size: 13.5px;
}
.nb-input:focus {
  box-shadow: 0 0 0 2px var(--pink), var(--sh-sm);
}
.nb-select {
  padding: 6px 10px;
  background: #FFE169;
  color: #141414;
  border: 2px solid #141414;
  border-radius: 10px;
  box-shadow: var(--sh-sm);
  font-family: 'Fredoka', sans-serif;
  font-weight: 700;
  font-size: 12px;
  outline: none;
  cursor: pointer;
  max-width: 170px;
}

.bg-pink { background: var(--pink) !important; color: #141414 !important; }
.bg-yellow { background: var(--yellow) !important; color: #141414 !important; }
.bg-mint { background: var(--mint) !important; color: #141414 !important; }
.bg-lilac { background: var(--lilac) !important; color: #141414 !important; }
.bg-peach { background: var(--peach) !important; color: #141414 !important; }
.bg-sky { background: var(--sky) !important; color: #141414 !important; }
.bg-danger { background: var(--danger) !important; color: #141414 !important; }
.bg-cream { background: #FFFDF5 !important; color: #141414 !important; }
.bg-paper { background: #FFF9EB !important; color: #141414 !important; }

.nb-range {
  -webkit-appearance: none;
  appearance: none;
  width: 100%;
  height: 9px;
  background: #FFF4BD;
  border: 2px solid #141414;
  border-radius: 999px;
  outline: none;
}
.nb-range::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #FF85B3;
  border: 2.5px solid #141414;
  cursor: pointer;
}
.nb-range::-moz-range-thumb {
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #FF85B3;
  border: 2.5px solid #141414;
  cursor: pointer;
}

.buddy-svg {
  display: inline-block;
  transform-origin: bottom center;
  animation: bBreathe 3s ease-in-out infinite;
  cursor: pointer;
}
.buddy-svg .blink {
  transform-box: fill-box;
  transform-origin: center;
  animation: bBlink 4.2s infinite;
}
.buddy-svg.boop { animation: bBoop 0.42s cubic-bezier(0.3, 1.5, 0.5, 1) !important; }
.buddy-svg.happy { animation: bHappy 0.52s ease-in-out infinite !important; }
.buddy-svg.think { animation: bThink 1.1s ease-in-out infinite !important; }

@keyframes bBreathe { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.03, 0.95); } }
@keyframes bBlink { 0%, 92%, 100% { transform: scaleY(1); } 96% { transform: scaleY(0.08); } }
@keyframes bBoop { 0% { transform: scale(1); } 35% { transform: scale(1.2, 0.8); } 70% { transform: scale(0.92, 1.12) translateY(-6px); } 100% { transform: scale(1); } }
@keyframes bHappy { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-7px) scale(1.06, 0.96); } }
@keyframes bThink { 0%, 100% { transform: rotate(-4deg); } 50% { transform: rotate(5deg); } }
@keyframes starBob { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-4px); } }
@keyframes pulseDot { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.4; transform: scale(0.8); } }
@keyframes noteFloat { 0% { transform: translateY(0) rotate(-6deg); opacity: 0.95; } 100% { transform: translateY(-18px) rotate(12deg); opacity: 0; } }
@keyframes shakeX { 0%, 100% { transform: translateX(0); } 20% { transform: translateX(-7px); } 40% { transform: translateX(7px); } 60% { transform: translateX(-5px); } 80% { transform: translateX(5px); } }
@keyframes tongueFlick { 0%, 70%, 100% { transform: scaleY(0.2); opacity: 0.3; } 80%, 90% { transform: scaleY(1.15); opacity: 1; } }
@keyframes twinkle { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.45; transform: scale(0.82); } }
@keyframes stkRise {
  0% { transform: translateY(0) scale(0.6) rotate(-8deg); opacity: 0; }
  18% { opacity: 1; transform: translateY(-22px) scale(1.1) rotate(8deg); }
  100% { transform: translateY(-170px) scale(0.92) rotate(-10deg); opacity: 0; }
}
@keyframes cFall {
  0% { transform: translateY(-20px) rotate(0deg); opacity: 1; }
  100% { transform: translateY(100vh) rotate(520deg); opacity: 0; }
}
@keyframes pinkPulse {
  0% { box-shadow: 0 0 0 0 rgba(255, 133, 179, 0.75); }
  70% { box-shadow: 0 0 0 10px rgba(255, 133, 179, 0); }
  100% { box-shadow: 0 0 0 0 rgba(255, 133, 179, 0); }
}

.shake-x { animation: shakeX 0.36s ease; }
.snl-tongue { transform-box: fill-box; transform-origin: top center; animation: tongueFlick 2.8s infinite; }
.twinkle { animation: twinkle 1.9s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }

.status-dot {
  display: inline-block;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #16A34A;
  border: 1.5px solid #141414;
  flex-shrink: 0;
}
.status-dot.off { background: #FF6B6B; }
.status-dot.warn { background: #F59E0B; }
.status-dot.thinking {
  background: #E8590C;
  animation: pulseDot 0.7s infinite;
}

.top-header {
  position: sticky;
  top: 0;
  z-index: 40;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  padding: 9px 12px;
  background: var(--bg);
  border-bottom: var(--bw) solid #141414;
}
.brand {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  text-decoration: none;
  color: inherit;
}
.brand-title {
  font-family: 'Fredoka', sans-serif;
  font-size: 22px;
  font-weight: 700;
  line-height: 1;
}
.hdr-right {
  display: flex;
  align-items: center;
  gap: 5px;
  flex-wrap: wrap;
}
.top-nav-desk {
  display: none;
  align-items: center;
  gap: 6px;
}
@media (min-width: 960px) {
  .top-nav-desk { display: flex; }
}

.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 100%;
  max-width: 440px;
  z-index: 45;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  background: var(--surface);
  border-top: var(--bw) solid #141414;
  will-change: transform;
}
@media (min-width: 460px) {
  .bottom-nav {
    border-left: var(--bw) solid #141414;
    border-right: var(--bw) solid #141414;
  }
}
@media (min-width: 960px) {
  .app-shell.wide .bottom-nav { display: none; }
}
.nav-btn {
  border: none;
  border-right: 2px solid #141414;
  background: var(--surface);
  padding: 8px 4px 10px;
  cursor: pointer;
  text-decoration: none;
  color: var(--muted);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  font-family: 'Fredoka', sans-serif;
  font-weight: 700;
  font-size: 11.5px;
  transition: background-color 0.12s ease, transform 0.08s ease;
}
.nav-btn:active { transform: scale(0.96); }
.nav-btn:last-child { border-right: none; }
.nav-btn.active { background: var(--pink); color: #141414; }

.sec-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin: 14px 0 9px;
}
.sec-title {
  font-size: 17.5px;
  font-weight: 700;
  display: flex;
  align-items: center;
  gap: 6px;
}

.ticket-card {
  position: relative;
  background: #FFFFFF;
  color: #141414;
  border: var(--bw) solid #141414;
  border-radius: var(--r-lg);
  box-shadow: var(--sh);
  padding: 9px;
  overflow: hidden;
}
.ticket-notch {
  position: absolute;
  top: 50%;
  width: 18px;
  height: 18px;
  background: var(--bg);
  border: var(--bw) solid #141414;
  border-radius: 50%;
  transform: translateY(-50%);
  z-index: 2;
}
.ticket-notch.l { left: -11px; }
.ticket-notch.r { right: -11px; }
.ticket-inner {
  border: 2px dashed #141414;
  border-radius: 12px;
  padding: 9px;
  background: #FFF9EB;
}

.sticker-dock-wrap { position: relative; margin: 9px 0; }
.sticker-dock {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 4px;
  background: #FFE169;
  border: var(--bw) solid #141414;
  border-radius: 14px;
  box-shadow: var(--sh);
  padding: 5px 6px;
}
.stk-btn {
  width: 38px;
  height: 38px;
  padding: 3px;
  border-radius: 9px;
  border: 2px solid transparent;
  background: transparent;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.1s ease;
}
.stk-btn:active, .stk-btn:hover {
  background: #FFFDF5;
  border-color: #141414;
  transform: scale(1.12);
}
.stk-plus {
  width: 34px;
  height: 34px;
  border-radius: 9px;
  border: 2px solid #141414;
  background: #FFFDF5;
  color: #141414;
  font-family: 'Fredoka', sans-serif;
  font-size: 20px;
  font-weight: 700;
  cursor: pointer;
  box-shadow: 1.5px 1.5px 0 #141414;
  display: flex;
  align-items: center;
  justify-content: center;
}
.stk-popover {
  display: none;
  position: absolute;
  bottom: calc(100% + 7px);
  left: 0;
  right: 0;
  z-index: 35;
  background: #FFFDF5;
  border: var(--bw) solid #141414;
  border-radius: 16px;
  box-shadow: var(--sh-lg);
  padding: 9px;
  grid-template-columns: repeat(6, 1fr);
  gap: 6px;
}
.stk-popover.open { display: grid; }
.stk-popover .stk-btn {
  border: 1.5px solid #E6DEC9;
  background: #FFF9EB;
  width: 100%;
  height: 42px;
}

.stickers-layer {
  position: absolute;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
  z-index: 18;
}
.float-stk {
  position: absolute;
  bottom: 8px;
  animation: stkRise 1.85s ease-out forwards;
}

.chat-box {
  background: #FFFDF5;
  border: var(--bw) solid #141414;
  border-radius: 16px;
  box-shadow: var(--sh);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
[data-theme="dim"] .chat-box { background: #231E33; }
.chat-msgs {
  height: 150px;
  overflow-y: auto;
  padding: 9px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.c-bub {
  align-self: flex-start;
  max-width: 88%;
  padding: 5px 9px;
  border: 2px solid #141414;
  border-radius: 10px;
  box-shadow: 2px 2px 0 #141414;
  font-size: 12px;
  font-weight: 700;
  color: #141414;
  background: #FFFDF5;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  flex-wrap: wrap;
  overflow-wrap: anywhere;
}
.c-bub.me { align-self: flex-end; background: #FF85B3; }
.c-sys {
  align-self: center;
  background: #FFFDF5;
  color: #141414;
  border: 2px solid #141414;
  border-radius: 999px;
  padding: 2px 10px;
  font-size: 10.5px;
  font-weight: 700;
  box-shadow: 1.5px 1.5px 0 #141414;
}
.chat-in-row {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 7px;
  background: #FFF9EB;
  border-top: var(--bw) solid #141414;
}
[data-theme="dim"] .chat-in-row { background: #2D2742; }

.modal-bg {
  position: fixed;
  inset: 0;
  background: rgba(20, 16, 28, 0.72);
  z-index: 80;
  display: none;
  align-items: center;
  justify-content: center;
  padding: 14px;
}
.modal-bg.open { display: flex; }
.modal-box {
  width: min(94vw, 390px);
  max-height: 90vh;
  overflow-y: auto;
  background: #FFFDF5;
  color: #141414;
  border: var(--bw) solid #141414;
  border-radius: 20px;
  box-shadow: 4px 4px 0 #141414;
  padding: 16px;
}

.confetti {
  position: fixed;
  width: 11px;
  height: 11px;
  border: 2px solid #141414;
  z-index: 95;
  pointer-events: none;
  animation: cFall 1.85s ease-out forwards;
}

.toast {
  position: fixed;
  bottom: 84px;
  left: 50%;
  transform: translateX(-50%) translateY(14px);
  background: #FFE169;
  color: #141414;
  border: var(--bw) solid #141414;
  border-radius: 999px;
  box-shadow: var(--sh);
  padding: 7px 14px;
  font-family: 'Fredoka', sans-serif;
  font-weight: 700;
  font-size: 12.5px;
  z-index: 100;
  opacity: 0;
  pointer-events: none;
  transition: all 0.18s ease;
  max-width: 90vw;
  text-align: center;
}
.toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }
.hidden { display: none !important; }
"""

THEME_MODALS_HTML = r"""
<div id="zNavBar" class="z-nav-progress"></div>

<div class="modal-bg" id="zubiConfirmModal" onclick="if(event.target===this) _resolveConfirm(false)">
  <div class="modal-box" style="text-align:center;">
    <span class="nb-pill bg-yellow" id="zConfBadge">CONFIRM</span>
    <h3 id="zConfTitle" style="font-size:20px;margin:10px 0 6px;">Are you sure?</h3>
    <p id="zConfBody" style="margin:0 0 14px;font-size:13px;font-weight:700;color:#5C524A;"></p>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
      <button class="nb-btn bg-cream" type="button" onclick="_resolveConfirm(false)">Cancel</button>
      <button class="nb-btn bg-pink" id="zConfOkBtn" type="button" onclick="_resolveConfirm(true)">Confirm</button>
    </div>
  </div>
</div>

<div class="modal-bg" id="zubiAlertModal" onclick="if(event.target===this) _resolveAlert()">
  <div class="modal-box" style="text-align:center;">
    <span class="nb-pill bg-pink" id="zAlertBadge">ZUBI</span>
    <h3 id="zAlertTitle" style="font-size:19px;margin:10px 0 6px;">Notice</h3>
    <p id="zAlertBody" style="margin:0 0 12px;font-size:13px;font-weight:700;color:#5C524A;overflow-wrap:anywhere;"></p>
    <input id="zAlertInput" class="nb-input hidden" type="text" readonly style="margin-bottom:12px;text-align:center;" onclick="this.select()" />
    <button class="nb-btn bg-yellow" style="width:100%;" type="button" onclick="_resolveAlert()">Got it!</button>
  </div>
</div>

<div class="toast" id="toastEl">Done!</div>
"""

THEME_JS = r"""
const ZubiNav = (() => {
  const controllers = new Set();
  const prefetched = new Set();
  let navigating = false;

  function makeSignal() {
    if (typeof AbortController === 'undefined') return { signal: undefined, done: () => {} };
    const ac = new AbortController();
    controllers.add(ac);
    return { signal: ac.signal, done: () => controllers.delete(ac) };
  }

  function abortAll() {
    controllers.forEach((ac) => { try { ac.abort(); } catch (e) {} });
    controllers.clear();
  }

  function prefetch(url) {
    if (!url || prefetched.has(url)) return;
    prefetched.add(url);
    try {
      const l = document.createElement('link');
      l.rel = 'prefetch';
      l.href = url;
      document.head.appendChild(l);
    } catch (e) {}
  }

  function startBar() {
    const bar = document.getElementById('zNavBar');
    if (bar) bar.classList.add('show');
  }

  function go(url) {
    if (!url || navigating) return;
    navigating = true;
    startBar();
    abortAll();
    document.querySelectorAll('video').forEach((v) => { try { v.pause(); } catch (e) {} });
    location.href = url;
  }

  function bindSmoothLinks() {
    document.addEventListener('click', (e) => {
      const a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
      if (!a) return;
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.target === '_blank') return;
      const href = a.getAttribute('href') || '';
      if (!href || href.startsWith('#') || href.startsWith('javascript:')) return;
      if (href.startsWith('/') && !href.startsWith('//')) {
        const curFull = location.pathname + location.hash;
        if (href === curFull) return;
        e.preventDefault();
        go(href);
      }
    });
    window.addEventListener('pageshow', () => {
      navigating = false;
      const bar = document.getElementById('zNavBar');
      if (bar) bar.classList.remove('show');
    });
  }

  return { makeSignal, abortAll, prefetch, go, startBar, bindSmoothLinks };
})();

const ZubiSFX = (() => {
  const AC = window.AudioContext || window.webkitAudioContext;
  let ctx = null;
  let muted = false;
  let lastHitAt = 0;
  try { muted = localStorage.getItem('zubi_muted') === '1'; } catch (e) {}

  function ensure() {
    if (muted || !AC) return null;
    try {
      if (!ctx) ctx = new AC();
      if (ctx.state === 'suspended') ctx.resume().catch(() => {});
      return ctx;
    } catch (e) {
      return null;
    }
  }

  function tone(f1, f2, dur, wave, vol, delay) {
    const c = ensure(); if (!c) return;
    const t0 = c.currentTime + (delay || 0);
    const o = c.createOscillator(), g = c.createGain();
    o.type = wave || 'triangle';
    o.frequency.setValueAtTime(f1, t0);
    if (f2) o.frequency.exponentialRampToValueAtTime(Math.max(20, f2), t0 + dur);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(vol || 0.13, t0 + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g); g.connect(c.destination);
    o.start(t0); o.stop(t0 + dur + 0.02);
  }

  function noise(dur, pitch, vol, delay, q) {
    const c = ensure(); if (!c) return;
    const t0 = c.currentTime + (delay || 0);
    const len = Math.max(1, Math.floor(c.sampleRate * dur));
    const buf = c.createBuffer(1, len, c.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i++) data[i] = (Math.random() * 2 - 1) * Math.exp(-i / (len * 0.3));
    const src = c.createBufferSource(); src.buffer = buf;
    const flt = c.createBiquadFilter();
    flt.type = 'bandpass';
    flt.frequency.setValueAtTime(pitch || 900, t0);
    flt.Q.setValueAtTime(q || 2.5, t0);
    const g = c.createGain();
    g.gain.setValueAtTime(vol || 0.22, t0);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur + 0.01);
    src.connect(flt); flt.connect(g); g.connect(c.destination);
    src.start(t0);
  }

  return {
    unlock: () => ensure(),
    isMuted: () => muted,
    toggle: () => {
      muted = !muted;
      try { localStorage.setItem('zubi_muted', muted ? '1' : '0'); } catch (e) {}
      if (!muted) tone(440, 660, 0.07, 'sine', 0.11);
      return muted;
    },
    play: (kind, arg) => {
      if (muted) return;
      if (kind === 'pop') tone(420, 640, 0.06, 'sine', 0.11);
      else if (kind === 'squeak') { tone(660, 1080, 0.08, 'sine', 0.12); tone(920, 1300, 0.07, 'sine', 0.09, 0.06); }
      else if (kind === 'clack') tone(560, 190, 0.048, 'sine', 0.16);
      else if (kind === 'place') { tone(360, 620, 0.08, 'sine', 0.14); tone(740, 880, 0.08, 'triangle', 0.08, 0.04); }
      else if (kind === 'dice') {
        for (let i = 0; i < 5; i++) {
          noise(0.036, 1200 + Math.random() * 800, 0.12, i * 0.06, 2.2);
          tone(220 + Math.random() * 170, 140, 0.038, 'triangle', 0.06, i * 0.06);
        }
      }
      else if (kind === 'hop') tone(400 + ((arg || 0) % 6) * 42, 290, 0.075, 'triangle', 0.12);
      else if (kind === 'ladder') [523, 659, 784, 1046].forEach((f, i) => tone(f, f * 1.03, 0.13, 'triangle', 0.12, i * 0.075));
      else if (kind === 'snake') { tone(740, 175, 0.44, 'sine', 0.13); tone(580, 140, 0.36, 'triangle', 0.08, 0.06); }
      else if (kind === 'drop') { tone(260, 115, 0.11, 'sine', 0.18); tone(340, 180, 0.07, 'sine', 0.11, 0.11); }
      else if (kind === 'capture') { tone(520, 160, 0.14, 'sawtooth', 0.1); noise(0.1, 820, 0.16, 0.02); }
      else if (kind === 'chat') tone(640, 820, 0.065, 'sine', 0.07);
      else if (kind === 'chessSelect') { noise(0.028, 1400, 0.16); tone(520, 680, 0.045, 'triangle', 0.07); }
      else if (kind === 'chessMove') { noise(0.032, 950, 0.28); tone(235, 92, 0.075, 'triangle', 0.18); tone(480, 190, 0.038, 'sine', 0.1, 0.006); }
      else if (kind === 'chessCapture') { noise(0.035, 1250, 0.34); tone(310, 82, 0.11, 'triangle', 0.22); noise(0.035, 720, 0.24, 0.048); tone(580, 220, 0.085, 'sawtooth', 0.08, 0.042); }
      else if (kind === 'chessCheck') { tone(660, 660, 0.09, 'triangle', 0.14); tone(880, 920, 0.16, 'triangle', 0.15, 0.09); }
      else if (kind === 'chessPromote') [523, 659, 784, 1046].forEach((f, i) => tone(f, f * 1.04, 0.11, 'triangle', 0.13, i * 0.055));
      else if (kind === 'chessUndo') { tone(460, 290, 0.075, 'sine', 0.11); noise(0.026, 820, 0.14, 0.02); }
      else if (kind === 'carromHit') {
        const now = performance.now();
        if (now - lastHitAt < 34) return;
        lastHitAt = now;
        const v = Math.min(0.24, Math.max(0.04, (arg || 6) * 0.018));
        noise(0.032, 1850 + Math.random() * 600, v);
        tone(760 + Math.random() * 220, 360, 0.038, 'triangle', v * 0.55);
      }
      else if (kind === 'carromPocket') {
        tone(240, 95, 0.14, 'sine', 0.18);
        noise(0.07, 600, 0.12, 0.02);
        if (arg) [587, 740, 880, 1175].forEach((f, i) => tone(f, f, 0.16, 'triangle', 0.14, 0.05 + i * 0.07));
        else tone(523, 659, 0.12, 'triangle', 0.11, 0.06);
      }
      else if (kind === 'win') [523, 659, 784, 1046, 1318].forEach((f, i) => tone(f, f, 0.2, 'triangle', 0.14, i * 0.095));
    }
  };
})();

function playSfx(kind, arg) { ZubiSFX.play(kind, arg); }

const ICONS = {
  home: '<svg width="19" height="19" viewBox="0 0 24 24" fill="none"><path d="M4 11L12 4L20 11V20H14.5V14H9.5V20H4V11Z" fill="#FFFDF5" stroke="#141414" stroke-width="2.2" stroke-linejoin="round"/></svg>',
  rooms: '<svg width="19" height="19" viewBox="0 0 24 24" fill="none"><rect x="3" y="3" width="7" height="7" rx="1.8" fill="#FFFDF5" stroke="#141414" stroke-width="2.2"/><rect x="14" y="3" width="7" height="7" rx="1.8" fill="#FFFDF5" stroke="#141414" stroke-width="2.2"/><rect x="3" y="14" width="7" height="7" rx="1.8" fill="#FFFDF5" stroke="#141414" stroke-width="2.2"/><rect x="14" y="14" width="7" height="7" rx="1.8" fill="#FFFDF5" stroke="#141414" stroke-width="2.2"/></svg>',
  games: '<svg width="19" height="19" viewBox="0 0 24 24" fill="none"><rect x="2.5" y="7" width="19" height="11" rx="5.5" fill="#FFFDF5" stroke="#141414" stroke-width="2.2"/><path d="M7.5 10.5V14.5M5.5 12.5H9.5" stroke="#141414" stroke-width="2.2" stroke-linecap="round"/><circle cx="15.5" cy="11.2" r="1.2" fill="#141414"/><circle cx="18" cy="13.5" r="1.2" fill="#141414"/></svg>',
  lamp: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M7 11L9 4H15L17 11H7Z" fill="#FFF9EB" stroke="#141414" stroke-width="2.2" stroke-linejoin="round"/><path d="M12 11V19M8.5 19H15.5" stroke="#141414" stroke-width="2.2" stroke-linecap="round"/></svg>',
  sun: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="4.5" fill="#FFE169" stroke="#141414" stroke-width="2.2"/><path d="M12 2.5V5M12 19V21.5M2.5 12H5M19 12H21.5M5.2 5.2L7 7M17 17L18.8 18.8M18.8 5.2L17 7M7 17L5.2 18.8" stroke="#141414" stroke-width="2.1" stroke-linecap="round"/></svg>',
  soundOn: '<svg width="17" height="17" viewBox="0 0 24 24" fill="none"><path d="M4 9H8L13 5V19L8 15H4V9Z" fill="#FF85B3" stroke="#141414" stroke-width="2.2" stroke-linejoin="round"/><path d="M16.5 9.5C17.8 11 17.8 13 16.5 14.5M19 7C21.6 9.8 21.6 14.2 19 17" stroke="#141414" stroke-width="2.2" stroke-linecap="round"/></svg>',
  soundOff: '<svg width="17" height="17" viewBox="0 0 24 24" fill="none"><path d="M4 9H8L13 5V19L8 15H4V9Z" fill="#E6DEC9" stroke="#141414" stroke-width="2.2" stroke-linejoin="round"/><path d="M16.5 9.5L21 14.5M21 9.5L16.5 14.5" stroke="#141414" stroke-width="2.2" stroke-linecap="round"/></svg>',
  back: '<svg width="17" height="17" viewBox="0 0 24 24" fill="none"><path d="M15 5L8 12L15 19" stroke="#141414" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  micOn: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none"><rect x="9" y="3" width="6" height="11" rx="3" fill="#FFFDF5" stroke="#141414" stroke-width="2.2"/><path d="M5 11C5 15 8 18 12 18C16 18 19 15 19 11M12 18V21" stroke="#141414" stroke-width="2.2" stroke-linecap="round"/></svg>',
  micOff: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none"><rect x="9" y="3" width="6" height="11" rx="3" fill="#E6DEC9" stroke="#141414" stroke-width="2.2"/><path d="M4 4L20 20" stroke="#141414" stroke-width="2.4" stroke-linecap="round"/></svg>',
  invite: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none"><circle cx="9" cy="8" r="3.5" fill="#FFFDF5" stroke="#141414" stroke-width="2.2"/><path d="M3 19C3 15.5 5.5 14 9 14C12.5 14 15 15.5 15 19" stroke="#141414" stroke-width="2.2" stroke-linecap="round"/><path d="M19 8V14M16 11H22" stroke="#141414" stroke-width="2.2" stroke-linecap="round"/></svg>',
  sync: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none"><path d="M4 12A8 8 0 0 1 18 6.5L20 9M20 12A8 8 0 0 1 6 17.5L4 15" stroke="#141414" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  send: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none"><path d="M4 12L20 4L14 20L11 13L4 12Z" fill="#FFFDF5" stroke="#141414" stroke-width="2.2" stroke-linejoin="round"/></svg>',
  ticket: '<svg width="19" height="19" viewBox="0 0 24 24" fill="none"><path d="M3 7H21V10.5A1.5 1.5 0 0 0 21 13.5V17H3V13.5A1.5 1.5 0 0 0 3 10.5V7Z" fill="#FFE169" stroke="#141414" stroke-width="2.2" stroke-linejoin="round"/><path d="M14 7V17" stroke="#141414" stroke-width="2" stroke-dasharray="2 2"/></svg>',
  trash: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none"><path d="M4 7H20M9 7V4H15V7M6.5 7L7.5 20H16.5L17.5 7" stroke="#141414" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  upload: '<svg width="32" height="32" viewBox="0 0 24 24" fill="none"><path d="M21 15V19A2 2 0 0 1 19 21H5A2 2 0 0 1 3 19V15" stroke="#141414" stroke-width="2.4" stroke-linecap="round"/><path d="M17 8L12 3L7 8M12 3V15" stroke="#141414" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  fs: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M4 9V4H9M20 9V4H15M4 15V20H9M20 15V20H15" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  fsExit: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M9 4V9H4M15 4V9H20M9 20V15H4M15 20V15H20" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  play: '<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><polygon points="6,4 20,12 6,20"/></svg>',
  pause: '<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="4" width="4.5" height="16" rx="1.2"/><rect x="13.5" y="4" width="4.5" height="16" rx="1.2"/></svg>',
  volOn: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M4 9H8L13 5V19L8 15H4V9Z" fill="currentColor"/><path d="M16.5 9.2C18 10.8 18 13.2 16.5 14.8M19.2 6.8C22 9.8 22 14.2 19.2 17.2" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
  volOff: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M4 9H8L13 5V19L8 15H4V9Z" fill="currentColor"/><path d="M16.5 9.5L21 14.5M21 9.5L16.5 14.5" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
  close: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none"><path d="M6 6L18 18M18 6L6 18" stroke="#141414" stroke-width="2.6" stroke-linecap="round"/></svg>'
};

const BUDDIES = [
  { id: 'mimi', name: 'Mimi', bg: 'bg-pink', hex: '#FF85B3' },
  { id: 'yuki', name: 'Yuki', bg: 'bg-yellow', hex: '#FFE169' },
  { id: 'bunbun', name: 'BunBun', bg: 'bg-lilac', hex: '#C9A9FF' },
  { id: 'pippin', name: 'Pippin', bg: 'bg-sky', hex: '#89D4FF' }
];

function boopEl(el) {
  playSfx('squeak');
  el.classList.remove('boop');
  void el.offsetWidth;
  el.classList.add('boop');
}

function renderBuddySVG(id, opts) {
  opts = opts || {};
  const size = opts.size || 46;
  const mood = opts.mood || '';
  const hp = opts.headphones !== false && !opts.faceOnly;
  const crown = !!opts.crown;
  const cls = opts.faceOnly ? '' : ('buddy-svg ' + mood);
  const clk = opts.faceOnly ? '' : 'onclick="boopEl(this)"';

  if (id === 'bubu') {
    return `<svg class="${cls}" width="${size}" height="${size}" viewBox="0 0 80 80" fill="none" ${clk}>
      <circle cx="20" cy="22" r="10" fill="#43302A" stroke="#141414" stroke-width="2.8"/>
      <circle cx="60" cy="22" r="10" fill="#43302A" stroke="#141414" stroke-width="2.8"/>
      <path d="M22 52C22 65 58 65 58 52V68H22Z" fill="#FFFDF8" stroke="#141414" stroke-width="2.8"/>
      <path d="M26 52L40 60L54 52" fill="#43302A" stroke="#141414" stroke-width="2.4" stroke-linejoin="round"/>
      <ellipse cx="40" cy="40" rx="26" ry="22" fill="#FFFDF8" stroke="#141414" stroke-width="3"/>
      <g class="blink"><circle cx="30" cy="39" r="3.8" fill="#43302A"/><circle cx="50" cy="39" r="3.8" fill="#43302A"/></g>
      <ellipse cx="21" cy="46" rx="6" ry="4" fill="#FFA8C5" opacity="0.9"/>
      <ellipse cx="59" cy="46" rx="6" ry="4" fill="#FFA8C5" opacity="0.9"/>
      <path d="M36 44Q38 47 40 44Q42 47 44 44" stroke="#43302A" stroke-width="2.2" stroke-linecap="round"/>
      <circle cx="22" cy="56" r="7" fill="#FFFDF8" stroke="#141414" stroke-width="2.6"/>
      <circle cx="58" cy="56" r="7" fill="#FFFDF8" stroke="#141414" stroke-width="2.6"/>
    </svg>`;
  }
  if (id === 'mimi') {
    return `<svg class="${cls}" width="${size}" height="${size}" viewBox="0 0 64 64" fill="none" ${clk}>
      <ellipse cx="22" cy="16" rx="6.2" ry="13.5" fill="#FFFDF8" stroke="#141414" stroke-width="2.7"/>
      <ellipse cx="22" cy="16" rx="2.8" ry="8" fill="#FFA6C9"/>
      <ellipse cx="42" cy="16" rx="6.2" ry="13.5" fill="#FFFDF8" stroke="#141414" stroke-width="2.7"/>
      <ellipse cx="42" cy="16" rx="2.8" ry="8" fill="#FFA6C9"/>
      ${hp ? '<path d="M13 38C13 24 51 24 51 38" stroke="#141414" stroke-width="4.5" stroke-linecap="round"/><rect x="7" y="34" width="9" height="14" rx="4.5" fill="#FF85B3" stroke="#141414" stroke-width="2.4"/><rect x="48" y="34" width="9" height="14" rx="4.5" fill="#FF85B3" stroke="#141414" stroke-width="2.4"/>' : ''}
      <ellipse cx="32" cy="40" rx="19" ry="16" fill="#FFFDF8" stroke="#141414" stroke-width="2.7"/>
      <g class="blink"><circle cx="24.5" cy="39" r="3.4" fill="#141414"/><circle cx="23.4" cy="37.8" r="1.2" fill="#FFF"/><circle cx="39.5" cy="39" r="3.4" fill="#141414"/><circle cx="38.4" cy="37.8" r="1.2" fill="#FFF"/></g>
      <ellipse cx="18.5" cy="44" rx="3.8" ry="2.2" fill="#FFA6C9"/>
      <ellipse cx="45.5" cy="44" rx="3.8" ry="2.2" fill="#FFA6C9"/>
      <path d="M29 43Q30.5 45.2 32 43Q33.5 45.2 35 43" stroke="#141414" stroke-width="2" stroke-linecap="round"/>
    </svg>`;
  }
  if (id === 'yuki') {
    return `<svg class="${cls}" width="${size}" height="${size}" viewBox="0 0 64 64" fill="none" ${clk}>
      ${crown ? '<polygon points="23,19 26,8 32,14 38,8 41,19" fill="#FFE169" stroke="#141414" stroke-width="2.3" stroke-linejoin="round"/>' : ''}
      <polygon points="15,28 16,12 29,22" fill="#F29E4C" stroke="#141414" stroke-width="2.6" stroke-linejoin="round"/>
      <polygon points="18,24 19,16 25,21" fill="#FFD6E7"/>
      <polygon points="49,28 48,12 35,22" fill="#595763" stroke="#141414" stroke-width="2.6" stroke-linejoin="round"/>
      <polygon points="46,24 45,16 39,21" fill="#FFD6E7"/>
      ${hp ? '<path d="M12 39C12 24 52 24 52 39" stroke="#141414" stroke-width="4.5" stroke-linecap="round"/><rect x="6.5" y="35" width="9" height="14" rx="4.5" fill="#FF85B3" stroke="#141414" stroke-width="2.4"/><rect x="48.5" y="35" width="9" height="14" rx="4.5" fill="#FF85B3" stroke="#141414" stroke-width="2.4"/>' : ''}
      <ellipse cx="32" cy="40" rx="19.5" ry="16" fill="#FFF9EB" stroke="#141414" stroke-width="2.7"/>
      <path d="M15 31C18 25 26 25 27 32C22 35 16 35 15 31Z" fill="#F29E4C"/>
      <path d="M49 31C46 25 38 25 37 32C42 35 48 35 49 31Z" fill="#595763"/>
      <g class="blink"><circle cx="24.5" cy="40" r="3.4" fill="#141414"/><circle cx="23.4" cy="38.8" r="1.2" fill="#FFF"/><circle cx="39.5" cy="40" r="3.4" fill="#141414"/><circle cx="38.4" cy="38.8" r="1.2" fill="#FFF"/></g>
      <polygon points="30.2,42.5 33.8,42.5 32,44.8" fill="#FF85B3"/>
      <path d="M29 45.5Q32 48 35 45.5" stroke="#141414" stroke-width="1.9" stroke-linecap="round"/>
    </svg>`;
  }
  if (id === 'bunbun') {
    return `<svg class="${cls}" width="${size}" height="${size}" viewBox="0 0 64 64" fill="none" ${clk}>
      <circle cx="17" cy="21" r="7.5" fill="#B57B56" stroke="#141414" stroke-width="2.6"/>
      <circle cx="17" cy="21" r="3.6" fill="#FFA6C9"/>
      <circle cx="47" cy="21" r="7.5" fill="#B57B56" stroke="#141414" stroke-width="2.6"/>
      <circle cx="47" cy="21" r="3.6" fill="#FFA6C9"/>
      <ellipse cx="32" cy="39" rx="19.5" ry="16.5" fill="#D4956A" stroke="#141414" stroke-width="2.7"/>
      <ellipse cx="32" cy="44" rx="8.5" ry="6.2" fill="#F2D7B6" stroke="#141414" stroke-width="2"/>
      <g class="blink"><path d="M21 35Q24 32 27 35" stroke="#141414" stroke-width="2.4" stroke-linecap="round"/><circle cx="40" cy="35" r="3.2" fill="#141414"/><circle cx="39" cy="34" r="1.1" fill="#FFF"/></g>
      <ellipse cx="32" cy="41.5" rx="2.6" ry="1.8" fill="#141414"/>
      <path d="M29.5 45Q32 47.5 34.5 45" stroke="#141414" stroke-width="1.9" stroke-linecap="round"/>
    </svg>`;
  }
  return `<svg class="${cls}" width="${size}" height="${size}" viewBox="0 0 64 64" fill="none" ${clk}>
    <path d="M28 21Q26 11 32 14Q35 9 36 21" fill="#FFE169" stroke="#141414" stroke-width="2.4" stroke-linejoin="round"/>
    ${hp ? '<path d="M12 38C12 24 52 24 52 38" stroke="#141414" stroke-width="4.5" stroke-linecap="round"/><rect x="6.5" y="34" width="9" height="14" rx="4.5" fill="#89D4FF" stroke="#141414" stroke-width="2.4"/><rect x="48.5" y="34" width="9" height="14" rx="4.5" fill="#89D4FF" stroke="#141414" stroke-width="2.4"/>' : ''}
    <ellipse cx="32" cy="39" rx="19" ry="16.5" fill="#FFE169" stroke="#141414" stroke-width="2.7"/>
    <g class="blink"><circle cx="24" cy="36" r="3.2" fill="#141414"/><circle cx="23" cy="35" r="1.1" fill="#FFF"/><circle cx="40" cy="36" r="3.2" fill="#141414"/><circle cx="39" cy="35" r="1.1" fill="#FFF"/></g>
    <ellipse cx="17.5" cy="41.5" rx="3.8" ry="2.2" fill="#FF85B3"/>
    <ellipse cx="46.5" cy="41.5" rx="3.8" ry="2.2" fill="#FF85B3"/>
    <ellipse cx="32" cy="43" rx="6.5" ry="4" fill="#FF9F43" stroke="#141414" stroke-width="2.2"/>
  </svg>`;
}

const STICKERS = {
  popcorn: (s = 30) => `<svg width="${s}" height="${s}" viewBox="0 0 40 40" fill="none"><circle cx="13" cy="12" r="5" fill="#FFE169" stroke="#141414" stroke-width="2.2"/><circle cx="20" cy="9" r="5.5" fill="#FFFDF5" stroke="#141414" stroke-width="2.2"/><circle cx="27" cy="12" r="5" fill="#FFE169" stroke="#141414" stroke-width="2.2"/><polygon points="8,15 32,15 28,35 12,35" fill="#FFFDF5" stroke="#141414" stroke-width="2.4" stroke-linejoin="round"/><line x1="16" y1="15" x2="17" y2="35" stroke="#FF6B8A" stroke-width="4"/><line x1="24" y1="15" x2="23" y2="35" stroke="#FF6B8A" stroke-width="4"/><circle cx="17" cy="24" r="1.4" fill="#141414"/><circle cx="23" cy="24" r="1.4" fill="#141414"/><path d="M18.5 27Q20 28.5 21.5 27" stroke="#141414" stroke-width="1.6" stroke-linecap="round"/></svg>`,
  bow: (s = 30) => `<svg width="${s}" height="${s}" viewBox="0 0 40 34" fill="none"><path d="M20 16C11 4 2 4 3 16C2 28 11 28 20 16Z" fill="#FF85B3" stroke="#141414" stroke-width="2.5" stroke-linejoin="round"/><path d="M20 16C29 4 38 4 37 16C38 28 29 28 20 16Z" fill="#FF85B3" stroke="#141414" stroke-width="2.5" stroke-linejoin="round"/><path d="M15 19L9 31L16 27Z" fill="#FF85B3" stroke="#141414" stroke-width="2.2" stroke-linejoin="round"/><path d="M25 19L31 31L24 27Z" fill="#FF85B3" stroke="#141414" stroke-width="2.2" stroke-linejoin="round"/><circle cx="20" cy="16" r="4.8" fill="#FFE169" stroke="#141414" stroke-width="2.3"/></svg>`,
  bunny: (s = 30) => renderBuddySVG('mimi', { size: s, faceOnly: true }),
  cat: (s = 30) => renderBuddySVG('yuki', { size: s, faceOnly: true }),
  bear: (s = 30) => renderBuddySVG('bunbun', { size: s, faceOnly: true }),
  duck: (s = 30) => renderBuddySVG('pippin', { size: s, faceOnly: true }),
  cryingHappy: (s = 30) => `<svg width="${s}" height="${s}" viewBox="0 0 40 40" fill="none"><circle cx="20" cy="20" r="15" fill="#FFE169" stroke="#141414" stroke-width="2.5"/><path d="M10 18L13 33H16L14 18Z" fill="#89D4FF" stroke="#141414" stroke-width="1.5"/><path d="M30 18L27 33H24L26 18Z" fill="#89D4FF" stroke="#141414" stroke-width="1.5"/><path d="M11 16Q14 12 17 16M23 16Q26 12 29 16" stroke="#141414" stroke-width="2.3" stroke-linecap="round"/><path d="M15 23Q20 29 25 23Z" fill="#FF85B3" stroke="#141414" stroke-width="2"/></svg>`,
  sparkleHeart: (s = 30) => `<svg width="${s}" height="${s}" viewBox="0 0 40 38" fill="none"><path d="M20 33C20 33 5 23 5 12.5C5 7 9.5 4 14 4C17 4 19 6 20 8C21 6 23 4 26 4C30.5 4 35 7 35 12.5C35 23 20 33 20 33Z" fill="#FF5C9E" stroke="#141414" stroke-width="2.5" stroke-linejoin="round"/><ellipse cx="12.5" cy="11.5" rx="3.2" ry="1.8" transform="rotate(-30 12.5 11.5)" fill="#FFD6E7"/><path d="M32 6L33 9L36 10L33 11L32 14L31 11L28 10L31 9Z" fill="#FFE169" stroke="#141414" stroke-width="1.2"/></svg>`,
  star: (s = 30) => `<svg width="${s}" height="${s}" viewBox="0 0 40 40" fill="none"><path d="M20 4L24.8 14L35.8 15.5L27.8 23.2L29.8 34.2L20 29L10.2 34.2L12.2 23.2L4.2 15.5L15.2 14Z" fill="#FFE169" stroke="#141414" stroke-width="2.4" stroke-linejoin="round"/><circle cx="16.5" cy="20" r="1.6" fill="#141414"/><circle cx="23.5" cy="20" r="1.6" fill="#141414"/><path d="M18.2 23.2Q20 25 21.8 23.2" stroke="#141414" stroke-width="1.6" stroke-linecap="round"/></svg>`,
  fire: (s = 30) => `<svg width="${s}" height="${s}" viewBox="0 0 40 40" fill="none"><path d="M20 4C20 4 33 15 33 25A13 13 0 0 1 7 25C7 17 13 12 13 12C13 12 14 17 16 17C18 17 16 9 20 4Z" fill="#FF922B" stroke="#141414" stroke-width="2.4" stroke-linejoin="round"/><path d="M20 17C20 17 26 22 26 27A6 6 0 0 1 14 27C14 22 20 17 20 17Z" fill="#FFE169" stroke="#141414" stroke-width="1.8"/></svg>`,
  clap: (s = 30) => `<svg width="${s}" height="${s}" viewBox="0 0 40 40" fill="none"><ellipse cx="15" cy="23" rx="7" ry="10" transform="rotate(-18 15 23)" fill="#FFF9EB" stroke="#141414" stroke-width="2.3"/><ellipse cx="25" cy="23" rx="7" ry="10" transform="rotate(18 25 23)" fill="#FFD6E7" stroke="#141414" stroke-width="2.3"/><path d="M20 6V10M12 9L14 12M28 9L26 12" stroke="#141414" stroke-width="2.2" stroke-linecap="round"/></svg>`,
  trophy: (s = 30) => `<svg width="${s}" height="${s}" viewBox="0 0 40 40" fill="none"><path d="M10 10H6A4 4 0 0 0 10 18M30 10H34A4 4 0 0 1 30 18" stroke="#141414" stroke-width="2.4" stroke-linecap="round"/><path d="M10 7H30V18A10 10 0 0 1 10 18Z" fill="#FFE169" stroke="#141414" stroke-width="2.4"/><rect x="17" y="27" width="6" height="5" fill="#FFB07C" stroke="#141414" stroke-width="2"/><rect x="12" y="31" width="16" height="5" rx="2" fill="#FF85B3" stroke="#141414" stroke-width="2.2"/></svg>`,
  chocoheart: (s = 30) => `<svg width="${s}" height="${s}" viewBox="0 0 40 38" fill="none"><path d="M20 34C20 34 4 23 4 12.5C4 6.5 9 3.5 14 3.5C17 3.5 19 5.5 20 7.5C21 5.5 23 3.5 26 3.5C31 3.5 36 6.5 36 12.5C36 23 20 34 20 34Z" fill="#8D5B4C" stroke="#141414" stroke-width="2.5" stroke-linejoin="round"/><circle cx="15" cy="14.5" r="1.9" fill="#141414"/><circle cx="25" cy="14.5" r="1.9" fill="#141414"/><path d="M18 18.5Q20 21 22 18.5" stroke="#141414" stroke-width="1.9" stroke-linecap="round"/><ellipse cx="11" cy="17.5" rx="2.4" ry="1.4" fill="#FF85B3"/><ellipse cx="29" cy="17.5" rx="2.4" ry="1.4" fill="#FF85B3"/></svg>`
};
STICKERS.heart = STICKERS.sparkleHeart;
STICKERS.cry = STICKERS.cryingHappy;
STICKERS.gg = STICKERS.clap;
STICKERS.target = STICKERS.star;

const DOCK_SIX = ['popcorn', 'bow', 'bunny', 'cat', 'cryingHappy', 'sparkleHeart'];
const ALL_TWELVE = ['popcorn', 'bow', 'bunny', 'cat', 'bear', 'duck', 'cryingHappy', 'sparkleHeart', 'star', 'fire', 'clap', 'trophy'];

const COUCH_MINI_SVG = `<svg viewBox="0 0 110 54" width="100%" height="100%" fill="none"><rect x="6" y="24" width="98" height="24" rx="10" fill="#FF85B3" stroke="#141414" stroke-width="2.5"/><g transform="translate(14,4)">${renderBuddySVG('mimi', { size: 42 })}</g><g transform="translate(54,4)">${renderBuddySVG('yuki', { size: 42 })}</g></svg>`;

const ROOM_POSTERS = [
  `<svg viewBox="0 0 70 86" width="100%" height="100%" fill="none"><rect width="70" height="86" fill="#2A2142"/><circle cx="16" cy="18" r="8" fill="#FFE169" opacity="0.9"/><path d="M12 48A23 22 0 0 1 58 48Z" fill="#FF85B3" stroke="#141414" stroke-width="2.2"/><line x1="35" y1="48" x2="35" y2="76" stroke="#141414" stroke-width="2.2"/><circle cx="26" cy="60" r="7" fill="#FFFDF5" stroke="#141414" stroke-width="1.8"/><circle cx="44" cy="59" r="7.5" fill="#FFFDF5" stroke="#141414" stroke-width="1.8"/></svg>`,
  `<svg viewBox="0 0 70 86" width="100%" height="100%" fill="none"><rect width="70" height="86" fill="#FFE169"/><rect x="10" y="16" width="50" height="36" rx="8" fill="#FFFDF5" stroke="#141414" stroke-width="2.2"/><polygon points="30,24 46,34 30,44" fill="#FF85B3" stroke="#141414" stroke-width="2" stroke-linejoin="round"/><rect x="14" y="62" width="42" height="10" rx="5" fill="#8CE99A" stroke="#141414" stroke-width="2"/></svg>`,
  `<svg viewBox="0 0 70 86" width="100%" height="100%" fill="none"><rect width="70" height="86" fill="#C9A9FF"/><circle cx="35" cy="34" r="18" fill="#FFF4BD" stroke="#141414" stroke-width="2.2"/><circle cx="29" cy="32" r="2.2" fill="#141414"/><circle cx="41" cy="32" r="2.2" fill="#141414"/><path d="M31 38Q35 42 39 38" stroke="#141414" stroke-width="2" stroke-linecap="round"/><rect x="12" y="60" width="46" height="14" rx="7" fill="#FF85B3" stroke="#141414" stroke-width="2"/></svg>`
];

function renderDieSVG(val, size = 46) {
  val = val || 5;
  const pips = {
    1: [[24, 24]],
    2: [[15, 15], [33, 33]],
    3: [[15, 15], [24, 24], [33, 33]],
    4: [[15, 15], [33, 15], [15, 33], [33, 33]],
    5: [[15, 15], [33, 15], [24, 24], [15, 33], [33, 33]],
    6: [[15, 13], [33, 13], [15, 24], [33, 24], [15, 35], [33, 35]]
  };
  const dots = (pips[val] || pips[5]).map((p) => `<circle cx="${p[0]}" cy="${p[1]}" r="3.5" fill="#141414"/>`).join('');
  return `<svg width="${size}" height="${size}" viewBox="0 0 48 48" style="transform:rotate(-6deg);"><rect x="5" y="5" width="38" height="38" rx="9" fill="#FFFDF5" stroke="#141414" stroke-width="2.8"/><rect x="8" y="8" width="32" height="32" rx="7" fill="none" stroke="#FFE169" stroke-width="2"/>${dots}</svg>`;
}

function escapeHtml(s) {
  return String(s == null ? '' : s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function fmtTime(sec) {
  if (!isFinite(sec) || sec < 0) return '00:00';
  const s = Math.floor(sec), h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), r = s % 60;
  return h > 0
    ? `${h}:${String(m).padStart(2, '0')}:${String(r).padStart(2, '0')}`
    : `${String(m).padStart(2, '0')}:${String(r).padStart(2, '0')}`;
}

function fmtMB(b) {
  return (Number(b || 0) / (1024 * 1024)).toFixed(1) + ' MB';
}

function parseMovieTitle(raw) {
  const clean = String(raw || '').replace(/\.(mp4|mkv|mov|webm|m4v|avi|ts)$/i, '').replace(/[._-]+/g, ' ').trim();
  const q = clean.match(/\b(2160p|4K|1080p|720p|480p)\b/i);
  const y = clean.match(/\b(19\d{2}|20\d{2})\b/);
  let title = clean.split(/\b(19\d{2}|20\d{2}|2160p|4K|1080p|720p|480p|Hindi|Dual|BluRay|WEB-DL|WEBRip|HDRip|x264|x265|HEVC)\b/i)[0].trim();
  if (!title) title = clean.slice(0, 32) || 'Cozy Movie';
  return { displayTitle: title + (y ? ` (${y[0]})` : ''), quality: q ? q[0].toUpperCase() : 'HD' };
}

function showToast(msg, ms) {
  const t = document.getElementById('toastEl');
  if (!t) return;
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(window._zToastTimer);
  window._zToastTimer = setTimeout(() => t.classList.remove('show'), ms || 2300);
}

function openModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.add('open');
}

function closeModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.remove('open');
}

let _confirmCb = null;
function zubiConfirm(opts) {
  opts = opts || {};
  document.getElementById('zConfBadge').textContent = opts.badge || 'CONFIRM';
  document.getElementById('zConfTitle').textContent = opts.title || 'Are you sure?';
  document.getElementById('zConfBody').textContent = opts.body || '';
  const okBtn = document.getElementById('zConfOkBtn');
  okBtn.textContent = opts.okText || 'Confirm';
  okBtn.className = 'nb-btn ' + (opts.okClass || 'bg-pink');
  openModal('zubiConfirmModal');
  return new Promise((res) => { _confirmCb = res; });
}
function _resolveConfirm(val) {
  closeModal('zubiConfirmModal');
  const cb = _confirmCb; _confirmCb = null;
  if (cb) cb(!!val);
}

let _alertCb = null;
function zubiAlert(title, body, opts) {
  opts = opts || {};
  document.getElementById('zAlertBadge').textContent = opts.badge || 'ZUBI';
  document.getElementById('zAlertTitle').textContent = title || 'Notice';
  document.getElementById('zAlertBody').textContent = body || '';
  const inp = document.getElementById('zAlertInput');
  if (opts.copyText) {
    inp.value = opts.copyText;
    inp.classList.remove('hidden');
  } else {
    inp.classList.add('hidden');
  }
  openModal('zubiAlertModal');
  return new Promise((res) => { _alertCb = res; });
}
function _resolveAlert() {
  closeModal('zubiAlertModal');
  const cb = _alertCb; _alertCb = null;
  if (cb) cb();
}

async function copyText(txt, toastMsg) {
  playSfx('pop');
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(txt);
      showToast(toastMsg || 'Copied!');
      return;
    }
  } catch (e) {}
  try {
    const ta = document.createElement('textarea');
    ta.value = txt;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand('copy');
    document.body.removeChild(ta);
    if (ok) { showToast(toastMsg || 'Copied!'); return; }
  } catch (e) {}
  zubiAlert('Copy Link', 'Tap the box below and copy manually:', { badge: 'SHARE', copyText: txt });
}

function isDimMode() {
  return document.documentElement.getAttribute('data-theme') === 'dim';
}

function syncThemeBtns() {
  const dim = isDimMode();
  document.querySelectorAll('[data-theme-btn]').forEach((btn) => {
    btn.innerHTML = dim ? ICONS.sun : ICONS.lamp;
    btn.title = dim ? 'Cozy Light Mode' : 'Cozy Dim Mode';
  });
}

function toggleTheme() {
  playSfx('pop');
  const nextDim = !isDimMode();
  if (nextDim) document.documentElement.setAttribute('data-theme', 'dim');
  else document.documentElement.removeAttribute('data-theme');
  try { localStorage.setItem('zubi_theme', nextDim ? 'dim' : 'light'); } catch (e) {}
  syncThemeBtns();
  showToast(nextDim ? 'Cozy Dim Mode' : 'Cozy Light Mode');
}

function syncMuteBtns() {
  const m = ZubiSFX.isMuted();
  document.querySelectorAll('[data-mute-btn]').forEach((btn) => {
    btn.innerHTML = m ? ICONS.soundOff : ICONS.soundOn;
    btn.title = m ? 'Unmute Sound' : 'Mute Sound';
  });
}

function toggleMute() {
  const m = ZubiSFX.toggle();
  syncMuteBtns();
  showToast(m ? 'Sound Muted' : 'Sound On');
}

function spawnFloatStickers(key, layerId, count) {
  const layer = document.getElementById(layerId);
  const fn = STICKERS[key];
  if (!layer || !fn) return;
  const n = count || 3;
  for (let i = 0; i < n; i++) {
    const el = document.createElement('div');
    el.className = 'float-stk';
    el.innerHTML = fn(34);
    el.style.left = (12 + Math.random() * 72) + '%';
    el.style.animationDelay = (i * 0.08) + 's';
    layer.appendChild(el);
    setTimeout(() => el.remove(), 2000);
  }
}

function buildStickerDock(wrapId, layerId, onPick) {
  const wrap = document.getElementById(wrapId);
  if (!wrap) return;
  wrap.innerHTML =
    `<div class="stk-popover" data-stk-pop>${ALL_TWELVE.map((k) => `<button type="button" class="stk-btn" data-stk="${k}" title="${k}">${STICKERS[k](28)}</button>`).join('')}</div>` +
    `<div class="sticker-dock">${DOCK_SIX.map((k) => `<button type="button" class="stk-btn" data-stk="${k}" title="${k}">${STICKERS[k](30)}</button>`).join('')}<button type="button" class="stk-plus" data-stk-toggle>+</button></div>`;
  const pop = wrap.querySelector('[data-stk-pop]');
  wrap.querySelector('[data-stk-toggle]').addEventListener('click', (e) => {
    e.stopPropagation();
    playSfx('pop');
    pop.classList.toggle('open');
  });
  wrap.querySelectorAll('[data-stk]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const key = btn.getAttribute('data-stk');
      pop.classList.remove('open');
      playSfx('squeak');
      spawnFloatStickers(key, layerId, 3);
      if (typeof onPick === 'function') onPick(key);
    });
  });
  document.addEventListener('click', (e) => {
    if (!wrap.contains(e.target)) pop.classList.remove('open');
  });
}

function toggleDockPopover(wrapId) {
  const pop = document.querySelector('#' + wrapId + ' [data-stk-pop]');
  if (pop) {
    playSfx('pop');
    pop.classList.toggle('open');
  }
}

function launchConfetti(count) {
  const cols = ['#FF85B3', '#FFE169', '#8CE99A', '#C9A9FF', '#89D4FF', '#FFB07C'];
  const n = count || 28;
  for (let i = 0; i < n; i++) {
    const c = document.createElement('div');
    c.className = 'confetti';
    c.style.left = (Math.random() * 100) + 'vw';
    c.style.top = '-15px';
    c.style.background = cols[i % cols.length];
    c.style.animationDelay = (Math.random() * 0.45) + 's';
    document.body.appendChild(c);
    setTimeout(() => c.remove(), 2250);
  }
}

document.addEventListener('DOMContentLoaded', () => {
  ZubiNav.bindSmoothLinks();
});
"""