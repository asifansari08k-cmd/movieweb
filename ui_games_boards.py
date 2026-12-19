GAMES_BOARDS_JS = r"""
let ludoRaf = null;
let carromRaf = null;
let carromBotIv = null;
let chessTimerIv = null;
let botRetryTimer = null;
let chessSel = null;
let chessHist = [];
let chessTimerStartAt = 0;
let chessBaseTimers = [300, 300];
let chessTurnKey = '';
let carromPovFlip = false;
let carromSliderX = 240;
let carromTurnBaseline = -1;
let activeCarromDrag = null;
let snlDicePending = false;
let ludoDicePending = false;
let c4HoverCol = -1;

window.addEventListener('mousemove', (e) => { if (activeCarromDrag) activeCarromDrag.move(e); });
window.addEventListener('mouseup', () => { if (activeCarromDrag) activeCarromDrag.end(); });
window.addEventListener('touchmove', (e) => { if (activeCarromDrag) activeCarromDrag.move(e); }, { passive: false });
window.addEventListener('touchend', () => { if (activeCarromDrag) activeCarromDrag.end(); });
window.addEventListener('touchcancel', () => { if (activeCarromDrag) activeCarromDrag.end(); });

function stopBoardLoops() {
  cancelAnimationFrame(ludoRaf);
  cancelAnimationFrame(carromRaf);
  clearInterval(carromBotIv);
  clearInterval(chessTimerIv);
  clearTimeout(botRetryTimer);
  activeCarromDrag = null;
  snlDicePending = false;
  ludoDicePending = false;
}

function resetChessSelection() {
  chessSel = null;
}

function waitIdleThen(fn, gen) {
  clearTimeout(botRetryTimer);
  if (gen !== animGen || playMode !== 'bot') return;
  if (isAnimating) {
    botRetryTimer = setTimeout(() => waitIdleThen(fn, gen), 180);
    return;
  }
  fn();
}

function rRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
  ctx.closePath();
}

function renderBoardByType(st) {
  if (!st) return;
  if (GAME_TYPE === 'ttt') renderTTT(st);
  else if (GAME_TYPE === 'c4') renderC4(st);
  else if (GAME_TYPE === 'snakes') renderSnakes(st);
  else if (GAME_TYPE === 'ludo') renderLudo(st);
  else if (GAME_TYPE === 'chess') renderChess(st);
  else if (GAME_TYPE === 'carrom') renderCarrom(st);
}

function maybeRunBotTurn(st) {
  if (playMode !== 'bot' || !st || st.winner !== null || st.turn === 0) return;
  const gen = animGen;
  waitIdleThen(() => {
    const cur = activeGameState();
    if (!cur || cur.winner !== null || cur.turn === 0 || playMode !== 'bot') return;
    if (GAME_TYPE === 'ttt') runTTTBot(cur);
    else if (GAME_TYPE === 'c4') runC4Bot(cur);
    else if (GAME_TYPE === 'snakes') rollSnl(true);
    else if (GAME_TYPE === 'ludo') runLudoBot(cur);
    else if (GAME_TYPE === 'chess') runChessBot(cur);
    else if (GAME_TYPE === 'carrom') runCarromBot(cur);
  }, gen);
}

// ==================== 1. TIC-TAC-TOE ====================
const TTT_LINES = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];

function renderTTT(st) {
  const stage = document.getElementById('gStage');
  const anim = (st.anim && typeof st.anim.id === 'number' && st.anim.id > lastAnimId) ? st.anim : null;
  if (anim) {
    lastAnimId = anim.id;
    playSfx('place');
  }
  const board = st.board || Array(9).fill(null);
  let strikeSvg = '';
  if (Array.isArray(st.winLine) && st.winLine.length === 3) {
    const pt = (i) => ({ x: (i % 3) * 100 + 50, y: Math.floor(i / 3) * 100 + 50 });
    const a = pt(st.winLine[0]), b = pt(st.winLine[2]);
    strikeSvg = `<svg class="ttt-strike" viewBox="0 0 300 300"><line class="ttt-line" x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}"/></svg>`;
  }

  const cellsHtml = board.map((v, i) => {
    const isNew = anim && anim.idx === i;
    const inner = v === 0
      ? `<div class="${isNew ? 'ttt-pop' : ''}">${STICKERS.bow(54)}</div>`
      : (v === 1 ? `<div class="${isNew ? 'ttt-pop' : ''}">${STICKERS.chocoheart(52)}</div>` : '');
    return `<div class="ttt-cell" data-ti="${i}">${inner}</div>`;
  }).join('');

  const map = getSeatMap();
  const noteText = st.winner === -1
    ? "It's a Draw! Play next round."
    : (st.winner !== null && st.winner !== undefined
      ? (((map[st.winner] && map[st.winner].name) || 'Winner') + ' wins Round ' + (st.round || 1) + '!')
      : ('Round ' + (st.round || 1) + ' • Pink Bow vs Cocoa Heart'));

  stage.innerHTML =
    `<div class="ttt-wrap"><div class="ttt-grid">${cellsHtml}</div>${strikeSvg}</div>` +
    `<div class="stage-note">${escapeHtml(noteText)}</div>` +
    `<div class="board-bar"><button class="nb-btn bg-pink" style="flex:1;" type="button" onclick="doRematch(true)">${st.winner !== null ? 'Next Round' : 'Rematch'}</button></div>`;

  stage.querySelectorAll('[data-ti]').forEach((cell) => {
    cell.addEventListener('click', () => {
      const idx = Number(cell.getAttribute('data-ti'));
      if (!canAct(st) || board[idx] !== null) return;
      makeTTTMove(st, idx, getEffectiveSeat(st));
    });
  });
}

function makeTTTMove(st, idx, seat) {
  const nb = (st.board || Array(9).fill(null)).slice();
  nb[idx] = seat;
  let winner = null, winLine = [];
  for (let i = 0; i < TTT_LINES.length; i++) {
    const l = TTT_LINES[i];
    if (nb[l[0]] !== null && nb[l[0]] === nb[l[1]] && nb[l[1]] === nb[l[2]]) {
      winner = nb[l[0]];
      winLine = l;
      break;
    }
  }
  if (winner === null && nb.every((x) => x !== null)) winner = -1;
  const scores = (st.scores || [0, 0]).slice();
  if (winner === 0 || winner === 1) scores[winner] = (scores[winner] || 0) + 1;
  commitMove({
    board: nb,
    turn: 1 - seat,
    firstTurn: st.firstTurn || 0,
    winner: winner,
    winLine: winLine,
    scores: scores,
    round: st.round || 1,
    anim: { id: 0, idx: idx, p: seat }
  });
}

function runTTTBot(st) {
  const b = (st.board || Array(9).fill(null)).slice();
  const open = b.map((v, i) => (v === null ? i : -1)).filter((i) => i >= 0);
  if (!open.length) return;
  const findWin = (p) => {
    for (let i = 0; i < open.length; i++) {
      const idx = open[i];
      b[idx] = p;
      const ok = TTT_LINES.some((l) => b[l[0]] === p && b[l[1]] === p && b[l[2]] === p);
      b[idx] = null;
      if (ok) return idx;
    }
    return -1;
  };
  let pick = findWin(1);
  if (pick < 0) pick = findWin(0);
  if (pick < 0 && b[4] === null) pick = 4;
  if (pick < 0) {
    const corners = [0, 2, 6, 8].filter((i) => b[i] === null);
    if (corners.length) pick = corners[Math.floor(Math.random() * corners.length)];
  }
  if (pick < 0) pick = open[Math.floor(Math.random() * open.length)];
  makeTTTMove(st, pick, 1);
}

// ==================== 2. CONNECT 4 ====================
function findC4DropRow(board, col) {
  for (let r = 5; r >= 0; r--) {
    if (board[r][col] === null) return r;
  }
  return -1;
}

function checkC4Win(board, r, c, seat) {
  const dirs = [[0,1],[1,0],[1,1],[1,-1]];
  for (let i = 0; i < dirs.length; i++) {
    const dr = dirs[i][0], dc = dirs[i][1];
    const line = [[r, c]];
    for (const sgn of [1, -1]) {
      let rr = r + dr * sgn, cc = c + dc * sgn;
      while (rr >= 0 && rr < 6 && cc >= 0 && cc < 7 && board[rr][cc] === seat) {
        line.push([rr, cc]);
        rr += dr * sgn;
        cc += dc * sgn;
      }
    }
    if (line.length >= 4) return line;
  }
  return null;
}

function renderC4(st) {
  const stage = document.getElementById('gStage');
  const board = st.board || Array.from({ length: 6 }, () => Array(7).fill(null));
  const anim = (st.anim && typeof st.anim.id === 'number' && st.anim.id > lastAnimId) ? st.anim : null;
  if (anim) {
    lastAnimId = anim.id;
    const g = animGen;
    setTimeout(() => { if (g === animGen) playSfx('drop'); }, 240);
  }
  const winSet = new Set((st.winCells || []).map((x) => x[0] + ',' + x[1]));
  const effSeat = getEffectiveSeat(st);
  const canDropNow = canAct(st);

  let ghostHtml = '';
  let numsHtml = '';
  for (let c = 0; c < 7; c++) {
    const full = board[0][c] !== null;
    const showG = canDropNow && !full && c4HoverCol === c;
    ghostHtml += `<div class="c4-ghost-slot ${showG ? 'show' : ''}" data-c4c="${c}"><div class="c4-ghost-chip p${effSeat}"></div></div>`;
    numsHtml += `<button type="button" class="c4-num" data-c4c="${c}" ${(!canDropNow || full) ? 'disabled' : ''}>${c + 1}</button>`;
  }

  let gridHtml = '';
  for (let r = 0; r < 6; r++) {
    for (let c = 0; c < 7; c++) {
      const v = board[r][c];
      let disc = '';
      if (v !== null) {
        const isDrop = anim && anim.r === r && anim.c === c;
        const style = isDrop ? `style="--drop-y:-${(r + 1.4) * 116}%;"` : '';
        disc = `<div class="c4-disc p${v} ${winSet.has(r + ',' + c) ? 'win' : ''} ${isDrop ? 'dropping' : ''}" ${style}></div>`;
      }
      gridHtml += `<div class="c4-slot" data-c4c="${c}">${disc}</div>`;
    }
  }

  const map = getSeatMap();
  const noteText = st.winner === -1
    ? "Board full — it's a Draw!"
    : (st.winner !== null && st.winner !== undefined
      ? (((map[st.winner] && map[st.winner].name) || 'Winner') + ' connected 4!')
      : ('Round ' + (st.round || 1) + ' • Tap a column to drop'));

  stage.innerHTML =
    `<div class="c4-wrap">` +
    `<div class="c4-ghost-row">${ghostHtml}</div>` +
    `<div class="c4-nums">${numsHtml}</div>` +
    `<div class="c4-board">${gridHtml}</div>` +
    `</div>` +
    `<div class="stage-note">${escapeHtml(noteText)}</div>` +
    `<div class="board-bar"><button class="nb-btn bg-pink" style="flex:1;" type="button" onclick="doRematch(true)">${st.winner !== null ? 'Next Round' : 'Rematch'}</button></div>`;

  const updateGhosts = (col) => {
    c4HoverCol = col;
    stage.querySelectorAll('.c4-ghost-slot').forEach((g) => {
      const gc = Number(g.getAttribute('data-c4c'));
      g.classList.toggle('show', canDropNow && board[0][gc] === null && gc === col);
    });
  };

  stage.querySelectorAll('[data-c4c]').forEach((el) => {
    const col = Number(el.getAttribute('data-c4c'));
    el.addEventListener('mouseenter', () => updateGhosts(col));
    el.addEventListener('click', () => {
      if (!canAct(st)) return;
      const dropR = findC4DropRow(board, col);
      if (dropR < 0) return;
      makeC4Move(st, dropR, col, getEffectiveSeat(st));
    });
  });
}

function makeC4Move(st, dropR, col, seat) {
  const nb = st.board.map((row) => row.slice());
  nb[dropR][col] = seat;
  const winLine = checkC4Win(nb, dropR, col, seat);
  let winner = winLine ? seat : null;
  if (winner === null && nb[0].every((x) => x !== null)) winner = -1;
  const scores = (st.scores || [0, 0]).slice();
  if (winner === 0 || winner === 1) scores[winner] = (scores[winner] || 0) + 1;
  commitMove({
    board: nb,
    turn: 1 - seat,
    firstTurn: st.firstTurn || 0,
    winner: winner,
    winCells: winLine || [],
    scores: scores,
    round: st.round || 1,
    anim: { id: 0, r: dropR, c: col, p: seat }
  });
}

function runC4Bot(st) {
  const b = st.board.map((row) => row.slice());
  const avail = [];
  for (let c = 0; c < 7; c++) {
    const r = findC4DropRow(b, c);
    if (r >= 0) avail.push({ r, c });
  }
  if (!avail.length) return;
  for (let i = 0; i < avail.length; i++) {
    const { r, c } = avail[i];
    b[r][c] = 1;
    if (checkC4Win(b, r, c, 1)) { makeC4Move(st, r, c, 1); return; }
    b[r][c] = null;
  }
  for (let i = 0; i < avail.length; i++) {
    const { r, c } = avail[i];
    b[r][c] = 0;
    if (checkC4Win(b, r, c, 0)) { makeC4Move(st, r, c, 1); return; }
    b[r][c] = null;
  }
  const safe = avail.filter(({ r, c }) => {
    if (r === 0) return true;
    b[r][c] = 1;
    b[r - 1][c] = 0;
    const oppWins = !!checkC4Win(b, r - 1, c, 0);
    b[r - 1][c] = null;
    b[r][c] = null;
    return !oppWins;
  });
  const pool = safe.length ? safe : avail;
  pool.sort((a, b2) => Math.abs(a.c - 3) - Math.abs(b2.c - 3));
  const pick = pool[Math.floor(Math.random() * Math.min(3, pool.length))];
  makeC4Move(st, pick.r, pick.c, 1);
}

// ==================== 3. SAANP SEEDHI ====================
const SNL_LADDERS = [[3, 22], [13, 46], [41, 62], [69, 90]];
const SNL_SNAKES = [
  { from: 98, to: 64, id: 'g', c1: '#86EFAC', c2: '#22C55E', belly: '#FEFCE8', spot: '#15803D', wave: -44 },
  { from: 95, to: 55, id: 'p', c1: '#FDA4AF', c2: '#F43F5E', belly: '#FFF1F2', spot: '#BE123C', wave: 42 },
  { from: 76, to: 36, id: 'o', c1: '#FDBA74', c2: '#F97316', belly: '#FFF7ED', spot: '#C2410C', wave: -40 },
  { from: 49, to: 30, id: 'l', c1: '#DDD6FE', c2: '#8B5CF6', belly: '#F5F3FF', spot: '#5B21B6', wave: -38 },
  { from: 44, to: 16, id: 'c', c1: '#BAE6FD', c2: '#0EA5E9', belly: '#F0F9FF', spot: '#0369A1', wave: 38 }
];

function snlTileCenter(n) {
  const idx = Math.max(0, Math.min(99, n - 1));
  const rowFromBottom = Math.floor(idx / 10);
  const colRaw = idx % 10;
  const col = rowFromBottom % 2 === 0 ? colRaw : 9 - colRaw;
  const row = 9 - rowFromBottom;
  return { x: (col + 0.5) * 100, y: (row + 0.5) * 100 };
}

function cubicPt(p0, p1, p2, p3, t) {
  const u = 1 - t;
  return {
    x: u*u*u*p0.x + 3*u*u*t*p1.x + 3*u*t*t*p2.x + t*t*t*p3.x,
    y: u*u*u*p0.y + 3*u*u*t*p1.y + 3*u*t*t*p2.y + t*t*t*p3.y
  };
}

function buildSnakeSvg(snk) {
  const a = snlTileCenter(snk.from), b = snlTileCenter(snk.to);
  const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy) || 1;
  const nx0 = -dy / len, ny0 = dx / len;
  const p1 = { x: a.x + dx * 0.3 + nx0 * snk.wave, y: a.y + dy * 0.3 + ny0 * snk.wave };
  const p2 = { x: a.x + dx * 0.7 - nx0 * snk.wave, y: a.y + dy * 0.7 - ny0 * snk.wave };
  const N = 40, pts = [];
  for (let i = 0; i <= N; i++) pts.push(cubicPt(a, p1, p2, b, i / N));
  const left = [], right = [], bellyL = [], bellyR = [], spineTop = [], spots = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N, p = pts[i];
    const pPrev = pts[Math.max(0, i - 1)], pNext = pts[Math.min(N, i + 1)];
    const tx = pNext.x - pPrev.x, ty = pNext.y - pPrev.y, tlen = Math.hypot(tx, ty) || 1;
    const nx = -ty / tlen, ny = tx / tlen;
    const r = t < 0.25 ? 16 + (t / 0.25) * 7 : 23 * Math.pow(1 - (t - 0.25) / 0.75, 0.85) + 3;
    left.push((p.x + nx * r).toFixed(1) + ',' + (p.y + ny * r).toFixed(1));
    right.unshift((p.x - nx * r).toFixed(1) + ',' + (p.y - ny * r).toFixed(1));
    const br = r * 0.48;
    bellyL.push((p.x + nx * br * 0.8).toFixed(1) + ',' + (p.y + ny * br * 0.8).toFixed(1));
    bellyR.unshift((p.x - nx * br * 0.35).toFixed(1) + ',' + (p.y - ny * br * 0.35).toFixed(1));
    if (i % 2 === 0 && t < 0.85) spineTop.push((i === 0 ? 'M' : 'L') + (p.x - nx * r * 0.55).toFixed(1) + ',' + (p.y - ny * r * 0.55).toFixed(1));
    if (i >= 8 && i <= 30 && i % 5 === 0) {
      const ang = Math.atan2(ty, tx) * 180 / Math.PI;
      spots.push(`<ellipse cx="${(p.x - nx * r * 0.2).toFixed(1)}" cy="${(p.y - ny * r * 0.2).toFixed(1)}" rx="${(r * 0.36).toFixed(1)}" ry="${(r * 0.22).toFixed(1)}" transform="rotate(${ang.toFixed(1)} ${(p.x - nx * r * 0.2).toFixed(1)} ${(p.y - ny * r * 0.2).toFixed(1)})" fill="${snk.spot}" opacity="0.65"/>`);
    }
  }
  const bodyPath = 'M' + left.join(' L') + ' L' + right.join(' L') + ' Z';
  const bellyPath = 'M' + bellyL.join(' L') + ' L' + bellyR.join(' L') + ' Z';
  const headAng = Math.atan2(pts[2].y - pts[0].y, pts[2].x - pts[0].x) * 180 / Math.PI - 90;
  return `<g>` +
    `<path d="${bodyPath}" transform="translate(4,6)" fill="rgba(20,20,20,0.16)"/>` +
    `<path d="${bodyPath}" fill="url(#snkGrad-${snk.id})" stroke="#141414" stroke-width="4.8" stroke-linejoin="round"/>` +
    `<path d="${bellyPath}" fill="${snk.belly}" opacity="0.9"/>${spots.join('')}` +
    `<path d="${spineTop.join(' ')}" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" fill="none" opacity="0.42"/>` +
    `<g transform="translate(${a.x.toFixed(1)},${a.y.toFixed(1)}) rotate(${headAng.toFixed(1)})">` +
    `<g class="snl-tongue"><path d="M0 24 L0 39 M0 35 L-6 43 M0 35 L6 43" stroke="#F43F5E" stroke-width="4" stroke-linecap="round"/></g>` +
    `<path d="M-28 -4 C-30 -26, 30 -26, 28 -4 C28 16, 14 26, 0 26 C-14 26, -28 16, -28 -4 Z" fill="url(#snkGrad-${snk.id})" stroke="#141414" stroke-width="4.8"/>` +
    `<ellipse cx="0" cy="-12" rx="14" ry="5" fill="#FFFFFF" opacity="0.32"/>` +
    `<circle cx="-11" cy="2" r="7.5" fill="#141414"/><circle cx="-13" cy="-0.5" r="2.8" fill="#FFFFFF"/><circle cx="-9" cy="4.2" r="1.2" fill="#FFFFFF"/>` +
    `<circle cx="11" cy="2" r="7.5" fill="#141414"/><circle cx="9" cy="-0.5" r="2.8" fill="#FFFFFF"/><circle cx="13" cy="4.2" r="1.2" fill="#FFFFFF"/>` +
    `<ellipse cx="-18" cy="10" rx="5.2" ry="3.2" fill="#FF85B3" opacity="0.82"/>` +
    `<ellipse cx="18" cy="10" rx="5.2" ry="3.2" fill="#FF85B3" opacity="0.82"/>` +
    `<path d="M-6 14 Q0 19 6 14" stroke="#141414" stroke-width="2.8" stroke-linecap="round" fill="none"/>` +
    `</g></g>`;
}

function buildLadderSvg(pair) {
  const a = snlTileCenter(pair[0]), b = snlTileCenter(pair[1]);
  const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy) || 1;
  const nx = (-dy / len) * 23, ny = (dx / len) * 23;
  const rungCount = len > 260 ? 7 : 5, rungs = [];
  for (let i = 1; i <= rungCount; i++) {
    const t = i / (rungCount + 1), rx = a.x + dx * t, ry = a.y + dy * t;
    rungs.push(
      `<line x1="${(rx+nx).toFixed(1)}" y1="${(ry+ny).toFixed(1)}" x2="${(rx-nx).toFixed(1)}" y2="${(ry-ny).toFixed(1)}" stroke="#141414" stroke-width="14" stroke-linecap="round"/>` +
      `<line x1="${(rx+nx).toFixed(1)}" y1="${(ry+ny).toFixed(1)}" x2="${(rx-nx).toFixed(1)}" y2="${(ry-ny).toFixed(1)}" stroke="#F6BE7C" stroke-width="8.5" stroke-linecap="round"/>` +
      `<line x1="${(rx+nx*0.7).toFixed(1)}" y1="${(ry+ny*0.7-1.5).toFixed(1)}" x2="${(rx-nx*0.7).toFixed(1)}" y2="${(ry-ny*0.7-1.5).toFixed(1)}" stroke="#FFF4BD" stroke-width="2" stroke-linecap="round"/>` +
      `<circle cx="${(rx+nx).toFixed(1)}" cy="${(ry+ny).toFixed(1)}" r="2.2" fill="#FFFDF5"/>` +
      `<circle cx="${(rx-nx).toFixed(1)}" cy="${(ry-ny).toFixed(1)}" r="2.2" fill="#FFFDF5"/>`
    );
  }
  return `<g>` +
    `<g transform="translate(4,6)" opacity="0.14">` +
    `<line x1="${(a.x+nx).toFixed(1)}" y1="${(a.y+ny).toFixed(1)}" x2="${(b.x+nx).toFixed(1)}" y2="${(b.y+ny).toFixed(1)}" stroke="#141414" stroke-width="16" stroke-linecap="round"/>` +
    `<line x1="${(a.x-nx).toFixed(1)}" y1="${(a.y-ny).toFixed(1)}" x2="${(b.x-nx).toFixed(1)}" y2="${(b.y-ny).toFixed(1)}" stroke="#141414" stroke-width="16" stroke-linecap="round"/>` +
    `</g>${rungs.join('')}` +
    `<line x1="${(a.x+nx).toFixed(1)}" y1="${(a.y+ny).toFixed(1)}" x2="${(b.x+nx).toFixed(1)}" y2="${(b.y+ny).toFixed(1)}" stroke="#141414" stroke-width="15" stroke-linecap="round"/>` +
    `<line x1="${(a.x+nx).toFixed(1)}" y1="${(a.y+ny).toFixed(1)}" x2="${(b.x+nx).toFixed(1)}" y2="${(b.y+ny).toFixed(1)}" stroke="#E59B56" stroke-width="9.5" stroke-linecap="round"/>` +
    `<line x1="${(a.x-nx).toFixed(1)}" y1="${(a.y-ny).toFixed(1)}" x2="${(b.x-nx).toFixed(1)}" y2="${(b.y-ny).toFixed(1)}" stroke="#141414" stroke-width="15" stroke-linecap="round"/>` +
    `<line x1="${(a.x-nx).toFixed(1)}" y1="${(a.y-ny).toFixed(1)}" x2="${(b.x-nx).toFixed(1)}" y2="${(b.y-ny).toFixed(1)}" stroke="#E59B56" stroke-width="9.5" stroke-linecap="round"/>` +
    `</g>`;
}

function positionSnlPawns(pos, seats) {
  const offs = [[-1.7, -1.7], [1.7, -1.7], [-1.7, 1.7], [1.7, 1.7]];
  seats.forEach((seatIdx) => {
    const el = document.getElementById('snlPawn-' + seatIdx);
    if (!el) return;
    const tile = pos[seatIdx] || 1;
    const pt = snlTileCenter(tile);
    const same = seats.filter((s) => (pos[s] || 1) === tile);
    const rank = same.indexOf(seatIdx);
    const ox = same.length > 1 ? offs[rank % 4][0] : 0;
    const oy = same.length > 1 ? offs[rank % 4][1] : 0;
    el.style.left = (pt.x / 10 + ox) + '%';
    el.style.top = (pt.y / 10 + oy) + '%';
  });
}

function renderSnakes(st) {
  const stage = document.getElementById('gStage');
  const seats = getActiveSeats();
  const map = getSeatMap();
  const pos = (st.positions || [1, 1, 1, 1]).slice();
  const pal = ['#FFFDF5', '#FFF1B8', '#FFD6E5', '#CFF5DC', '#D6EEFF'];
  let tilesHtml = '';
  for (let r = 9; r >= 0; r--) {
    for (let c = 0; c < 10; c++) {
      const n = r % 2 === 0 ? r * 10 + c + 1 : r * 10 + (9 - c) + 1;
      const bg = n === 100 ? '#FFE169' : pal[(r * 3 + c) % pal.length];
      const extra = n === 1 ? '<span class="go-pill">GO</span>' : (n === 100 ? '<span class="crown-100">' + STICKERS.star(13) + '</span>' : '');
      tilesHtml += `<div class="snl-tile" style="background:${bg};">${n}${extra}</div>`;
    }
  }
  const defs = SNL_SNAKES.map((s) => `<linearGradient id="snkGrad-${s.id}" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="${s.c1}"/><stop offset="100%" stop-color="${s.c2}"/></linearGradient>`).join('');
  const svgArt = `<svg class="snl-art-svg" viewBox="0 0 1000 1000"><defs>${defs}</defs>${SNL_LADDERS.map(buildLadderSvg).join('')}${SNL_SNAKES.map(buildSnakeSvg).join('')}</svg>`;
  const pawnsHtml = seats.map((sIdx) => {
    const p = map[sIdx];
    const bId = (p && BUDDY_IDS[p.avatar]) ? p.avatar : BUDDIES[sIdx % 4].id;
    const hex = BUDDIES[sIdx % 4].hex;
    return `<div class="snl-pawn" id="snlPawn-${sIdx}" style="background:${hex};">${renderBuddySVG(bId, { size: 22, faceOnly: true })}</div>`;
  }).join('');

  stage.innerHTML =
    `<div class="snl-board-shell"><div class="snl-grid">${tilesHtml}</div>${svgArt}<div class="snl-pawns-layer">${pawnsHtml}</div></div>` +
    `<div class="stage-note">${escapeHtml(st.note || 'Roll 6 for a bonus turn!')}</div>` +
    `<div class="board-bar">` +
    `<button class="nb-btn bg-pink" id="snlRollBtn" style="flex:1;" type="button" ${canAct(st) ? '' : 'disabled'}>ROLL DICE</button>` +
    `<div class="dice-svg-wrap" id="snlDieWrap">${renderDieSVG(st.dice || 1, 44)}</div>` +
    `</div>`;

  const rollBtn = document.getElementById('snlRollBtn');
  const dieWrap = document.getElementById('snlDieWrap');
  rollBtn.addEventListener('click', () => rollSnl(false));

  const anim = (st.anim && typeof st.anim.id === 'number' && st.anim.id > lastAnimId) ? st.anim : null;
  if (anim) {
    lastAnimId = anim.id;
    const myGen = animGen;
    const showPos = pos.slice();
    showPos[anim.p] = anim.from;
    positionSnlPawns(showPos, seats);

    const runMotion = () => {
      if (myGen !== animGen) return;
      if (anim.mid === anim.from) {
        positionSnlPawns(pos, seats);
        flushPendingRender();
        if (rollBtn) rollBtn.disabled = !canAct(activeGameState());
        return;
      }
      isAnimating = true;
      if (rollBtn) rollBtn.disabled = true;
      let curTile = anim.from;
      const stepHop = () => {
        if (myGen !== animGen) return;
        curTile += 1;
        showPos[anim.p] = curTile;
        const el = document.getElementById('snlPawn-' + anim.p);
        if (el) { el.classList.add('hopping'); setTimeout(() => el.classList.remove('hopping'), 115); }
        playSfx('hop', curTile);
        positionSnlPawns(showPos, seats);
        if (curTile < anim.mid) {
          setTimeout(stepHop, 165);
        } else if (anim.kind === 'ladder') {
          playSfx('ladder');
          showToast('Ladder ' + anim.mid + ' -> ' + anim.to + '!');
          setTimeout(() => {
            if (myGen !== animGen) return;
            positionSnlPawns(pos, seats);
            setTimeout(() => {
              flushPendingRender();
              if (rollBtn) rollBtn.disabled = !canAct(activeGameState());
            }, 260);
          }, 180);
        } else if (anim.kind === 'snake') {
          playSfx('snake');
          showToast('Snake ' + anim.mid + ' -> ' + anim.to + '!');
          const snk = SNL_SNAKES.find((x) => x.from === anim.mid);
          if (el) el.classList.add('dizzy');
          setTimeout(() => {
            if (myGen !== animGen) return;
            if (el) el.classList.remove('dizzy');
            if (!snk) {
              positionSnlPawns(pos, seats);
              flushPendingRender();
              return;
            }
            const a = snlTileCenter(snk.from), b = snlTileCenter(snk.to);
            const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy) || 1;
            const nx = -dy / len, ny = dx / len;
            const p1 = { x: a.x + dx * 0.3 + nx * snk.wave, y: a.y + dy * 0.3 + ny * snk.wave };
            const p2 = { x: a.x + dx * 0.7 - nx * snk.wave, y: a.y + dy * 0.7 - ny * snk.wave };
            let t = 0;
            const iv = setInterval(() => {
              if (myGen !== animGen) { clearInterval(iv); return; }
              t += 0.06;
              const pt = cubicPt(a, p1, p2, b, Math.min(1, t));
              if (el) { el.style.left = (pt.x / 10) + '%'; el.style.top = (pt.y / 10) + '%'; }
              if (t >= 1) {
                clearInterval(iv);
                positionSnlPawns(pos, seats);
                flushPendingRender();
                if (rollBtn) rollBtn.disabled = !canAct(activeGameState());
              }
            }, 24);
          }, 360);
        } else {
          positionSnlPawns(pos, seats);
          flushPendingRender();
          if (rollBtn) rollBtn.disabled = !canAct(activeGameState());
        }
      };
      stepHop();
    };

    const needDice = (playMode === 'online' && anim.roller !== myCid) || (playMode === 'bot' && anim.p > 0);
    if (needDice) {
      isAnimating = true;
      if (rollBtn) rollBtn.disabled = true;
      animateDiceEl(dieWrap, anim.dice || st.dice || 1, myGen, runMotion);
    } else {
      runMotion();
    }
  } else {
    positionSnlPawns(pos, seats);
  }
}

function rollSnl(isBot) {
  const st = activeGameState();
  if (!st || st.winner !== null || snlDicePending) return;
  if (!isBot && !canAct(st)) return;
  const seat = isBot ? st.turn : getEffectiveSeat(st);
  const btn = document.getElementById('snlRollBtn');
  const dieWrap = document.getElementById('snlDieWrap');
  snlDicePending = true;
  if (btn) btn.disabled = true;
  const myGen = animGen;
  const d = 1 + Math.floor(Math.random() * 6);
  const from = (st.positions && st.positions[seat]) || 1;
  const finishRoll = () => {
    snlDicePending = false;
    if (myGen !== animGen) return;
    const npos = (st.positions || [1, 1, 1, 1]).slice();
    let mid = from + d, to = mid, kind = null;
    const map = getSeatMap();
    const nm = (map[seat] && map[seat].name) || ('Player ' + (seat + 1));
    let note = nm + ' rolled ' + d;
    if (mid > 100) {
      mid = from; to = from; note += ' (need exact 100!)';
    } else {
      const lad = SNL_LADDERS.find((l) => l[0] === mid);
      const snk = SNL_SNAKES.find((s) => s.from === mid);
      if (lad) { to = lad[1]; kind = 'ladder'; note += ' • Ladder to ' + to + '!'; }
      else if (snk) { to = snk.to; kind = 'snake'; note += ' • Snake to ' + to + '!'; }
      npos[seat] = to;
    }
    const winner = npos[seat] === 100 ? seat : null;
    const nextTurn = (d === 6 && winner === null) ? seat : nextActiveSeat(seat);
    commitMove({
      positions: npos,
      dice: d,
      turn: nextTurn,
      firstTurn: st.firstTurn || 0,
      winner: winner,
      note: note,
      anim: { id: 0, p: seat, from: from, mid: mid, to: to, kind: kind, dice: d, roller: isBot ? 'bot' : myCid }
    });
  };
  if (isBot) finishRoll();
  else animateDiceEl(dieWrap, d, myGen, finishRoll);
}

// ==================== 4. LUDO ====================
const L_TRACK = [
  [6,1],[6,2],[6,3],[6,4],[6,5],[5,6],[4,6],[3,6],[2,6],[1,6],[0,6],[0,7],[0,8],
  [1,8],[2,8],[3,8],[4,8],[5,8],[6,9],[6,10],[6,11],[6,12],[6,13],[6,14],[7,14],[8,14],
  [8,13],[8,12],[8,11],[8,10],[8,9],[9,8],[10,8],[11,8],[12,8],[13,8],[14,8],[14,7],[14,6],
  [13,6],[12,6],[11,6],[10,6],[9,6],[8,5],[8,4],[8,3],[8,2],[8,1],[8,0],[7,0],[6,0]
];
const L_STARTS = [0, 13, 26, 39];
const L_LANES = [
  [[7,1],[7,2],[7,3],[7,4],[7,5],[7,6]],
  [[1,7],[2,7],[3,7],[4,7],[5,7],[6,7]],
  [[7,13],[7,12],[7,11],[7,10],[7,9],[7,8]],
  [[13,7],[12,7],[11,7],[10,7],[9,7],[8,7]]
];
const L_YARDS = [
  [[1.8,1.8],[4.2,1.8],[1.8,4.2],[4.2,4.2]],
  [[10.8,1.8],[13.2,1.8],[10.8,4.2],[13.2,4.2]],
  [[10.8,10.8],[13.2,10.8],[10.8,13.2],[13.2,13.2]],
  [[1.8,10.8],[4.2,10.8],[1.8,13.2],[4.2,13.2]]
];
const L_SAFE = new Set([0, 8, 13, 21, 26, 34, 39, 47]);
const L_COLS = ['#FF85B3', '#8CE99A', '#89D4FF', '#FFE169'];
const L_SOFT = ['#FFD6E7', '#D3F9D8', '#D6F2FF', '#FFF4BD'];

function ludoBaseXY(p, ti, val) {
  if (val === -1) return { x: L_YARDS[p][ti][0] * 60, y: L_YARDS[p][ti][1] * 60, key: 'y-' + p + '-' + ti };
  if (val === 56) return { x: 450, y: 450, key: 'home' };
  const rc = val <= 50 ? L_TRACK[(L_STARTS[p] + val) % 52] : L_LANES[p][val - 51];
  return { x: (rc[1] + 0.5) * 60, y: (rc[0] + 0.5) * 60, key: rc[0] + ',' + rc[1] };
}

function ludoMovable(tokens, p, dice) {
  const arr = [];
  (tokens[p] || []).forEach((v, ti) => {
    if ((v === -1 && dice === 6) || (v >= 0 && v + dice <= 56)) arr.push(ti);
  });
  return arr;
}

function drawLudoPawn(ctx, cx, cy, col, glow, scale) {
  ctx.save();
  ctx.translate(cx, cy);
  ctx.scale(scale || 1, scale || 1);
  if (glow) {
    ctx.strokeStyle = '#141414';
    ctx.lineWidth = 6;
    ctx.beginPath(); ctx.arc(0, 0, 24, 0, Math.PI * 2); ctx.stroke();
    ctx.strokeStyle = '#FFE169';
    ctx.lineWidth = 3.5;
    ctx.beginPath(); ctx.arc(0, 0, 24, 0, Math.PI * 2); ctx.stroke();
  }
  ctx.fillStyle = 'rgba(20,20,20,0.18)';
  ctx.beginPath(); ctx.ellipse(0, 17, 15, 5, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = col;
  ctx.strokeStyle = '#141414';
  ctx.lineWidth = 3.8;
  ctx.beginPath(); ctx.arc(0, 0, 18, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#141414';
  ctx.beginPath(); ctx.arc(-5.5, -2.5, 2.4, 0, Math.PI * 2); ctx.arc(5.5, -2.5, 2.4, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = '#141414'; ctx.lineWidth = 2.4; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.arc(0, 3.5, 4.5, 0.1 * Math.PI, 0.9 * Math.PI); ctx.stroke();
  ctx.restore();
}

function drawLudoScene(ctx, tokens, seats, movable, effP, overrides, sparks, pulse) {
  ctx.fillStyle = '#FFFDF5';
  ctx.fillRect(0, 0, 900, 900);

  [[0,0,0],[540,0,1],[540,540,2],[0,540,3]].forEach(([x, y, pi]) => {
    ctx.fillStyle = L_COLS[pi]; ctx.strokeStyle = '#141414'; ctx.lineWidth = 4;
    ctx.fillRect(x, y, 360, 360); ctx.strokeRect(x, y, 360, 360);
    ctx.fillStyle = '#FFFDF5'; rRect(ctx, x + 36, y + 36, 288, 288, 32); ctx.fill(); ctx.stroke();
    L_YARDS[pi].forEach(([px, py]) => {
      ctx.fillStyle = L_SOFT[pi];
      ctx.beginPath(); ctx.arc(px * 60, py * 60, 32, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#141414'; ctx.lineWidth = 3; ctx.stroke();
    });
  });

  L_TRACK.forEach(([r, c], idx) => {
    const sIdx = L_STARTS.indexOf(idx);
    ctx.fillStyle = sIdx >= 0 ? L_COLS[sIdx] : (L_SAFE.has(idx) ? '#FFF4BD' : '#FFFDF5');
    ctx.fillRect(c * 60, r * 60, 60, 60);
    ctx.strokeStyle = 'rgba(20,20,20,0.28)'; ctx.lineWidth = 2; ctx.strokeRect(c * 60, r * 60, 60, 60);
    if (L_SAFE.has(idx)) {
      ctx.fillStyle = sIdx >= 0 ? '#FFFDF5' : '#FF85B3';
      ctx.font = 'bold 28px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('★', c * 60 + 30, r * 60 + 32);
    }
  });

  L_LANES.forEach((lane, pi) => {
    lane.slice(0, 5).forEach(([r, c]) => {
      ctx.fillStyle = L_SOFT[pi]; ctx.fillRect(c * 60, r * 60, 60, 60);
      ctx.strokeStyle = 'rgba(20,20,20,0.28)'; ctx.lineWidth = 2; ctx.strokeRect(c * 60, r * 60, 60, 60);
    });
  });

  [[[360,360],[360,540],0],[[360,360],[540,360],1],[[540,360],[540,540],2],[[360,540],[540,540],3]].forEach(([a, b, pi]) => {
    ctx.fillStyle = L_COLS[pi]; ctx.strokeStyle = '#141414'; ctx.lineWidth = 3.5;
    ctx.beginPath(); ctx.moveTo(450, 450); ctx.lineTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.closePath(); ctx.fill(); ctx.stroke();
  });

  const groups = {};
  const flying = [];
  seats.forEach((p) => {
    (tokens[p] || []).forEach((val, ti) => {
      const key = p + ',' + ti;
      if (overrides && overrides[key]) {
        flying.push({ p, ...overrides[key] });
        return;
      }
      const pt = ludoBaseXY(p, ti, val);
      if (!groups[pt.key]) groups[pt.key] = [];
      groups[pt.key].push({ p, ti, x: pt.x, y: pt.y, val });
    });
  });

  const hitSpots = [];
  const stackOff = [[-14, -14], [14, -14], [-14, 14], [14, 14]];
  const drawLater = [];

  Object.values(groups).forEach((list) => {
    list.forEach((item, idx) => {
      const isStack = list.length > 1;
      const ox = isStack ? stackOff[idx % 4][0] : 0;
      const oy = isStack ? stackOff[idx % 4][1] : 0;
      const sc = isStack ? 0.72 : 1;
      const isMov = item.p === effP && movable.includes(item.ti);
      const px = item.x + ox, py = item.y + oy;
      if (isMov) {
        hitSpots.push({ ti: item.ti, cx: px, cy: py });
        drawLater.push({ p: item.p, x: px, y: py, sc: sc * (1 + (pulse || 0) * 0.08) });
      } else {
        drawLudoPawn(ctx, px, py, L_COLS[item.p], false, sc);
      }
    });
  });
  drawLater.forEach((d) => drawLudoPawn(ctx, d.x, d.y, L_COLS[d.p], true, d.sc));
  flying.forEach((f) => drawLudoPawn(ctx, f.x, f.y, L_COLS[f.p], false, f.scale || 1.15));

  (sparks || []).forEach((sp) => {
    ctx.globalAlpha = sp.a;
    ctx.fillStyle = sp.c;
    ctx.beginPath(); ctx.arc(sp.x, sp.y, sp.r, 0, Math.PI * 2); ctx.fill();
    ctx.globalAlpha = 1;
  });
  return hitSpots;
}

function renderLudo(st) {
  cancelAnimationFrame(ludoRaf);
  const stage = document.getElementById('gStage');
  const seats = getActiveSeats();
  const effP = getEffectiveSeat(st);
  const movable = (canAct(st) && st.phase === 'move') ? ludoMovable(st.tokens, effP, st.dice) : [];

  stage.innerHTML =
    `<canvas id="ludoCanvas" class="hi-canvas" width="900" height="900" style="cursor:pointer;"></canvas>` +
    `<div class="stage-note">${escapeHtml(st.note || 'Roll 6 to bring a pawn out!')}</div>` +
    `<div class="board-bar">` +
    `<button class="nb-btn bg-pink" id="ludoRollBtn" style="flex:1;" type="button" ${canAct(st) && st.phase === 'roll' ? '' : 'disabled'}>${st.phase === 'move' && canAct(st) ? 'TAP PAWN [' + (st.dice || '') + ']' : 'ROLL DICE'}</button>` +
    `<div class="dice-svg-wrap" id="ludoDieWrap">${renderDieSVG(st.dice || 5, 44)}</div>` +
    `</div>`;

  const cv = document.getElementById('ludoCanvas');
  const ctx = cv.getContext('2d');
  const rollBtn = document.getElementById('ludoRollBtn');
  const dieWrap = document.getElementById('ludoDieWrap');
  const myGen = animGen;
  let hitSpots = [];

  const startPulseLoop = () => {
    cancelAnimationFrame(ludoRaf);
    const loop = (now) => {
      if (myGen !== animGen || activeGameState() !== st || isAnimating) return;
      const p = (Math.sin(now / 180) + 1) / 2;
      hitSpots = drawLudoScene(ctx, st.tokens, seats, movable, effP, null, null, p);
      if (movable.length) ludoRaf = requestAnimationFrame(loop);
    };
    hitSpots = drawLudoScene(ctx, st.tokens, seats, movable, effP, null, null, 0);
    if (movable.length) ludoRaf = requestAnimationFrame(loop);
  };

  rollBtn.addEventListener('click', () => rollLudo(false));
  cv.addEventListener('click', (e) => {
    if (!hitSpots.length || !canAct(st) || st.phase !== 'move') return;
    const rect = cv.getBoundingClientRect();
    const mx = (e.clientX - rect.left) * (900 / rect.width);
    const my = (e.clientY - rect.top) * (900 / rect.height);
    let best = null, bestD = 56;
    hitSpots.forEach((h) => {
      const d = Math.hypot(h.cx - mx, h.cy - my);
      if (d < bestD) { bestD = d; best = h.ti; }
    });
    if (best !== null) executeLudoMove(st, effP, best, st.dice, myCid);
  });

  const anim = (st.anim && typeof st.anim.id === 'number' && st.anim.id > lastAnimId) ? st.anim : null;
  if (anim) {
    lastAnimId = anim.id;
    const needDice = (playMode === 'online' && anim.roller !== myCid) || (playMode === 'bot' && anim.p > 0 && anim.ti === -1);
    if (anim.ti === -1) {
      startPulseLoop();
      if (needDice) animateDiceEl(dieWrap, anim.dice || st.dice || 1, myGen);
      return;
    }

    isAnimating = true;
    rollBtn.disabled = true;
    const baseTokens = st.tokens.map((arr) => arr.slice());
    baseTokens[anim.p][anim.ti] = anim.from;
    const caps = Array.isArray(anim.captured) ? anim.captured : [];
    caps.forEach((c) => { baseTokens[c.p][c.ti] = c.from; });

    const waypoints = [];
    if (anim.from === -1) waypoints.push(ludoBaseXY(anim.p, anim.ti, -1), ludoBaseXY(anim.p, anim.ti, 0));
    else for (let v = anim.from; v <= anim.to; v++) waypoints.push(ludoBaseXY(anim.p, anim.ti, v));

    const runHop = () => {
      if (myGen !== animGen) return;
      let seg = 0, segStart = performance.now();
      const segDur = anim.from === -1 ? 230 : 135;
      const frame = (now) => {
        if (myGen !== animGen) return;
        const u = Math.min(1, (now - segStart) / segDur);
        const a = waypoints[seg], b = waypoints[seg + 1] || a;
        const x = a.x + (b.x - a.x) * u;
        const y = a.y + (b.y - a.y) * u - Math.sin(u * Math.PI) * 32;
        drawLudoScene(ctx, baseTokens, seats, [], -1, { [anim.p + ',' + anim.ti]: { x, y, scale: 1.18 } }, null, 0);
        if (u < 1) { ludoRaf = requestAnimationFrame(frame); return; }
        playSfx('hop', seg);
        seg += 1;
        if (seg < waypoints.length - 1) { segStart = performance.now(); ludoRaf = requestAnimationFrame(frame); return; }

        if (caps.length) {
          playSfx('capture');
          baseTokens[anim.p][anim.ti] = anim.to;
          const startAt = performance.now(), dur = 480;
          const flyAll = (tNow) => {
            if (myGen !== animGen) return;
            const t = Math.min(1, (tNow - startAt) / dur);
            const ov = {};
            const sparks = [];
            caps.forEach((cap) => {
              const cf = ludoBaseXY(cap.p, cap.ti, cap.from);
              const ct = ludoBaseXY(cap.p, cap.ti, -1);
              ov[cap.p + ',' + cap.ti] = {
                x: cf.x + (ct.x - cf.x) * t,
                y: cf.y + (ct.y - cf.y) * t - Math.sin(t * Math.PI) * 78,
                scale: 1.06
              };
              for (let k = 0; k < 6; k++) {
                const ang = (k / 6) * Math.PI * 2;
                sparks.push({ x: cf.x + Math.cos(ang) * t * 62, y: cf.y + Math.sin(ang) * t * 62, r: 7 * (1 - t), c: '#FF85B3', a: 1 - t });
              }
            });
            drawLudoScene(ctx, baseTokens, seats, [], -1, ov, sparks, 0);
            if (t < 1) ludoRaf = requestAnimationFrame(flyAll);
            else {
              flushPendingRender();
              startPulseLoop();
              rollBtn.disabled = !canAct(activeGameState()) || st.phase !== 'roll';
            }
          };
          ludoRaf = requestAnimationFrame(flyAll);
        } else {
          flushPendingRender();
          startPulseLoop();
          rollBtn.disabled = !canAct(activeGameState()) || st.phase !== 'roll';
        }
      };
      ludoRaf = requestAnimationFrame(frame);
    };

    if (needDice) animateDiceEl(dieWrap, anim.dice || st.dice || 1, myGen, runHop);
    else runHop();
  } else {
    startPulseLoop();
  }
}

function executeLudoMove(st, seat, ti, diceVal, roller) {
  const ntok = st.tokens.map((arr) => arr.slice());
  const fromV = ntok[seat][ti];
  const nextV = fromV === -1 ? 0 : fromV + diceVal;
  ntok[seat][ti] = nextV;
  const captured = [];
  const seats = getActiveSeats();
  if (nextV >= 0 && nextV <= 50) {
    const gCell = (L_STARTS[seat] + nextV) % 52;
    if (!L_SAFE.has(gCell)) {
      seats.forEach((op) => {
        if (op === seat) return;
        ntok[op].forEach((ov, oti) => {
          if (ov >= 0 && ov <= 50 && ((L_STARTS[op] + ov) % 52) === gCell) {
            captured.push({ p: op, ti: oti, from: ov });
            ntok[op][oti] = -1;
          }
        });
      });
    }
  }
  const winner = ntok[seat].every((x) => x === 56) ? seat : null;
  const bonus = (diceVal === 6 || captured.length > 0 || nextV === 56) && winner === null;
  const nextTurn = bonus ? seat : nextActiveSeat(seat);
  const map = getSeatMap();
  const nm = (map[seat] && map[seat].name) || ('Player ' + (seat + 1));
  const note = captured.length
    ? (nm + ' captured ' + captured.length + ' pawn' + (captured.length > 1 ? 's' : '') + '! Bonus roll!')
    : (nextV === 56 ? (nm + ' reached Home! Bonus roll!') : (bonus ? (nm + ' rolled 6 — bonus roll!') : (nm + ' moved')));
  commitMove({
    tokens: ntok,
    dice: diceVal,
    phase: 'roll',
    turn: nextTurn,
    firstTurn: st.firstTurn || 0,
    winner: winner,
    note: note,
    anim: { id: 0, p: seat, ti: ti, from: fromV, to: nextV, captured: captured, dice: diceVal, roller: roller }
  });
}

function rollLudo(isBot) {
  const st = activeGameState();
  if (!st || st.winner !== null || st.phase !== 'roll' || ludoDicePending) return;
  if (!isBot && !canAct(st)) return;
  const seat = isBot ? st.turn : getEffectiveSeat(st);
  const btn = document.getElementById('ludoRollBtn');
  const dieWrap = document.getElementById('ludoDieWrap');
  ludoDicePending = true;
  if (btn) btn.disabled = true;
  const myGen = animGen;
  const d = 1 + Math.floor(Math.random() * 6);
  const finish = () => {
    ludoDicePending = false;
    if (myGen !== animGen) return;
    const mov = ludoMovable(st.tokens, seat, d);
    const map = getSeatMap();
    const nm = (map[seat] && map[seat].name) || ('Player ' + (seat + 1));
    if (!mov.length) {
      commitMove({
        tokens: st.tokens,
        dice: d,
        phase: 'roll',
        turn: nextActiveSeat(seat),
        firstTurn: st.firstTurn || 0,
        winner: null,
        note: nm + ' rolled ' + d + ' (no move)',
        anim: { id: 0, p: seat, ti: -1, dice: d, roller: isBot ? 'bot' : myCid }
      });
    } else if (mov.length === 1 && !isBot) {
      executeLudoMove(st, seat, mov[0], d, myCid);
    } else {
      commitMove({
        tokens: st.tokens,
        dice: d,
        phase: 'move',
        turn: seat,
        firstTurn: st.firstTurn || 0,
        winner: null,
        note: nm + ' rolled ' + d + ' — pick a pawn!',
        anim: { id: 0, p: seat, ti: -1, dice: d, roller: isBot ? 'bot' : myCid }
      });
    }
  };
  if (isBot) finish();
  else animateDiceEl(dieWrap, d, myGen, finish);
}

function runLudoBot(st) {
  if (st.phase === 'roll') { rollLudo(true); return; }
  const seat = st.turn;
  const mov = ludoMovable(st.tokens, seat, st.dice);
  if (!mov.length) return;
  let bestTi = mov[0], bestScore = -999;
  const seats = getActiveSeats();
  mov.forEach((ti) => {
    const v = st.tokens[seat][ti];
    const nextV = v === -1 ? 0 : v + st.dice;
    let sc = nextV;
    if (v === -1) sc += 30;
    if (nextV === 56) sc += 100;
    if (nextV >= 0 && nextV <= 50) {
      const gCell = (L_STARTS[seat] + nextV) % 52;
      if (L_SAFE.has(gCell)) sc += 18;
      else {
        seats.forEach((op) => {
          if (op === seat) return;
          st.tokens[op].forEach((ov) => {
            if (ov >= 0 && ov <= 50 && ((L_STARTS[op] + ov) % 52) === gCell) sc += 65;
          });
        });
      }
    }
    if (sc > bestScore) { bestScore = sc; bestTi = ti; }
  });
  executeLudoMove(st, seat, bestTi, st.dice, 'bot');
}

// ==================== 5. CHESS (FULL RULES + SVG PIECES + GLIDE + TIMERS) ====================
function chessPieceSVG(code) {
  const isW = code[0] === 'w';
  const fill = isW ? '#FFFDF5' : '#3B3646';
  const jewel = isW ? '#FF85B3' : '#FFE169';
  const t = code[1];
  const map = {
    p: `<path d="M11 32C12 22 28 22 29 32Z" fill="${fill}" stroke="#141414" stroke-width="2.5"/><circle cx="20" cy="14" r="7" fill="${fill}" stroke="#141414" stroke-width="2.5"/><rect x="9" y="31" width="22" height="5" rx="2.5" fill="${fill}" stroke="#141414" stroke-width="2.4"/>`,
    r: `<path d="M10 8H14.5V12H18V8H22V12H25.5V8H30V17H10Z" fill="${fill}" stroke="#141414" stroke-width="2.4" stroke-linejoin="round"/><rect x="12.5" y="17" width="15" height="14" fill="${fill}" stroke="#141414" stroke-width="2.4"/><rect x="9" y="31" width="22" height="5" rx="2.5" fill="${fill}" stroke="#141414" stroke-width="2.4"/>`,
    n: `<path d="M11 31L13 15C13 9 22 6 27.5 10.5L31 15.5L25 19L28 31Z" fill="${fill}" stroke="#141414" stroke-width="2.5" stroke-linejoin="round"/><circle cx="22.5" cy="13.5" r="2" fill="#141414"/><rect x="9" y="31" width="22" height="5" rx="2.5" fill="${fill}" stroke="#141414" stroke-width="2.4"/>`,
    b: `<circle cx="20" cy="7.5" r="3.2" fill="${jewel}" stroke="#141414" stroke-width="2.2"/><path d="M20 10.5C12.5 15 12.5 24 14.5 31H25.5C27.5 24 27.5 15 20 10.5Z" fill="${fill}" stroke="#141414" stroke-width="2.4"/><rect x="9" y="31" width="22" height="5" rx="2.5" fill="${fill}" stroke="#141414" stroke-width="2.4"/>`,
    q: `<polygon points="8.5,13 15,21 20,9 25,21 31.5,13 28,31 12,31" fill="${fill}" stroke="#141414" stroke-width="2.4" stroke-linejoin="round"/><circle cx="20" cy="7.5" r="2.8" fill="${jewel}" stroke="#141414" stroke-width="2"/><rect x="9" y="31" width="22" height="5" rx="2.5" fill="${fill}" stroke="#141414" stroke-width="2.4"/>`,
    k: `<line x1="20" y1="3.5" x2="20" y2="11.5" stroke="#141414" stroke-width="3" stroke-linecap="round"/><line x1="16" y1="7.5" x2="24" y2="7.5" stroke="#141414" stroke-width="3" stroke-linecap="round"/><path d="M11.5 31L9.5 16.5C9.5 11.5 30.5 11.5 30.5 16.5L28.5 31Z" fill="${fill}" stroke="#141414" stroke-width="2.5"/><circle cx="20" cy="22" r="2.8" fill="${jewel}" stroke="#141414" stroke-width="1.8"/><rect x="9" y="31" width="22" height="5" rx="2.5" fill="${fill}" stroke="#141414" stroke-width="2.4"/>`
  };
  return `<svg viewBox="0 0 40 40" width="88%" height="88%">${map[t] || ''}</svg>`;
}

function chessCode(ch) { return (ch === ch.toUpperCase() ? 'w' : 'b') + ch.toLowerCase(); }
function isWP(ch) { return ch && ch === ch.toUpperCase(); }

function isSqAttacked(b, tr, tc, byWhite) {
  const inB = (r, c) => r >= 0 && r < 8 && c >= 0 && c < 8;
  const pRow = tr + (byWhite ? 1 : -1);
  const pChar = byWhite ? 'P' : 'p';
  if (inB(pRow, tc - 1) && b[pRow][tc - 1] === pChar) return true;
  if (inB(pRow, tc + 1) && b[pRow][tc + 1] === pChar) return true;
  const nChar = byWhite ? 'N' : 'n';
  for (const [dr, dc] of [[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]]) {
    const r = tr + dr, c = tc + dc;
    if (inB(r, c) && b[r][c] === nChar) return true;
  }
  const kChar = byWhite ? 'K' : 'k';
  for (let dr = -1; dr <= 1; dr++) for (let dc = -1; dc <= 1; dc++) {
    if (!dr && !dc) continue;
    const r = tr + dr, c = tc + dc;
    if (inB(r, c) && b[r][c] === kChar) return true;
  }
  const rq = byWhite ? ['R', 'Q'] : ['r', 'q'];
  for (const [dr, dc] of [[1,0],[-1,0],[0,1],[0,-1]]) {
    let r = tr + dr, c = tc + dc;
    while (inB(r, c)) {
      if (b[r][c]) { if (rq.includes(b[r][c])) return true; break; }
      r += dr; c += dc;
    }
  }
  const bq = byWhite ? ['B', 'Q'] : ['b', 'q'];
  for (const [dr, dc] of [[1,1],[1,-1],[-1,1],[-1,-1]]) {
    let r = tr + dr, c = tc + dc;
    while (inB(r, c)) {
      if (b[r][c]) { if (bq.includes(b[r][c])) return true; break; }
      r += dr; c += dc;
    }
  }
  return false;
}

function findKingPos(b, whiteKing) {
  const target = whiteKing ? 'K' : 'k';
  for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) if (b[r][c] === target) return [r, c];
  return null;
}

function isKingChecked(b, whiteKing) {
  const kp = findKingPos(b, whiteKing);
  return kp ? isSqAttacked(b, kp[0], kp[1], !whiteKing) : false;
}

function getChessLegalMoves(st, r, c) {
  const b = st.board, p = b[r][c];
  if (!p) return [];
  const w = isWP(p), low = p.toLowerCase(), cast = st.castling || {}, ep = st.enPassant;
  const inB = (nr, nc) => nr >= 0 && nr < 8 && nc >= 0 && nc < 8;
  const isEn = (nr, nc) => b[nr][nc] && isWP(b[nr][nc]) !== w;
  const raw = [];
  if (low === 'p') {
    const dir = w ? -1 : 1;
    if (inB(r + dir, c) && !b[r + dir][c]) {
      raw.push({ r: r + dir, c: c });
      if (((w && r === 6) || (!w && r === 1)) && !b[r + dir * 2][c]) raw.push({ r: r + dir * 2, c: c });
    }
    [-1, 1].forEach((dc) => {
      const nr = r + dir, nc = c + dc;
      if (inB(nr, nc) && isEn(nr, nc)) raw.push({ r: nr, c: nc });
      if (ep && ep[0] === nr && ep[1] === nc) raw.push({ r: nr, c: nc, ep: true });
    });
  } else if (low === 'n') {
    [[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]].forEach(([dr, dc]) => {
      const nr = r + dr, nc = c + dc;
      if (inB(nr, nc) && (!b[nr][nc] || isEn(nr, nc))) raw.push({ r: nr, c: nc });
    });
  } else if (low === 'k') {
    for (let dr = -1; dr <= 1; dr++) for (let dc = -1; dc <= 1; dc++) {
      if (!dr && !dc) continue;
      const nr = r + dr, nc = c + dc;
      if (inB(nr, nc) && (!b[nr][nc] || isEn(nr, nc))) raw.push({ r: nr, c: nc });
    }
    if (!isKingChecked(b, w)) {
      const row = w ? 7 : 0;
      if (r === row && c === 4) {
        const kR = w ? 'K' : 'k', qR = w ? 'Q' : 'q';
        if (cast[kR] && !b[row][5] && !b[row][6] && b[row][7] === (w ? 'R' : 'r') &&
            !isSqAttacked(b, row, 5, !w) && !isSqAttacked(b, row, 6, !w)) {
          raw.push({ r: row, c: 6, castle: 'k' });
        }
        if (cast[qR] && !b[row][3] && !b[row][2] && !b[row][1] && b[row][0] === (w ? 'R' : 'r') &&
            !isSqAttacked(b, row, 3, !w) && !isSqAttacked(b, row, 2, !w)) {
          raw.push({ r: row, c: 2, castle: 'q' });
        }
      }
    }
  } else {
    const dirs = low === 'r' ? [[1,0],[-1,0],[0,1],[0,-1]] : (low === 'b' ? [[1,1],[1,-1],[-1,1],[-1,-1]] : [[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]]);
    dirs.forEach(([dr, dc]) => {
      let nr = r + dr, nc = c + dc;
      while (inB(nr, nc)) {
        if (!b[nr][nc]) raw.push({ r: nr, c: nc });
        else { if (isEn(nr, nc)) raw.push({ r: nr, c: nc }); break; }
        nr += dr; nc += dc;
      }
    });
  }
  return raw.filter((m) => {
    const nb = b.map((row) => row.slice());
    if (m.ep) nb[r][m.c] = '';
    nb[m.r][m.c] = nb[r][c];
    nb[r][c] = '';
    return !isKingChecked(nb, w);
  });
}

function liveChessTimers(st) {
  const base = (st.timers || [300, 300]).slice();
  if (st.winner === null && st.lastMove && chessTimerStartAt > 0) {
    const elapsed = Math.floor((Date.now() - chessTimerStartAt) / 1000);
    base[st.turn] = Math.max(0, base[st.turn] - elapsed);
  }
  return base;
}

function syncChessClock(st) {
  clearInterval(chessTimerIv);
  const key = JSON.stringify([st.turn, st.timers, !!st.lastMove, st.winner]);
  if (key !== chessTurnKey) {
    chessTurnKey = key;
    chessBaseTimers = (st.timers || [300, 300]).slice();
    chessTimerStartAt = (st.lastMove && st.winner === null) ? Date.now() : 0;
  }
  if (st.winner !== null || !st.lastMove) return;
  chessTimerIv = setInterval(() => {
    const cur = activeGameState();
    if (!cur || GAME_TYPE !== 'chess' || cur.winner !== null || !cur.lastMove) {
      clearInterval(chessTimerIv);
      return;
    }
    const elapsed = Math.floor((Date.now() - chessTimerStartAt) / 1000);
    const live = chessBaseTimers.slice();
    live[cur.turn] = Math.max(0, live[cur.turn] - elapsed);
    const fake = Object.assign({}, cur, { timers: live });
    lastPlayersHash = '';
    renderPlayersStrip(fake);
    if (live[cur.turn] <= 0) {
      clearInterval(chessTimerIv);
      if (playMode !== 'online' || cur.turn === mySeat) {
        const next = JSON.parse(JSON.stringify(cur));
        next.timers = live;
        next.winner = 1 - cur.turn;
        next.note = 'Time out!';
        if (playMode === 'online') sendSpecialAction('resign');
        else commitMove(next);
      }
    }
  }, 1000);
}

function renderChess(st) {
  const stage = document.getElementById('gStage');
  syncChessClock(st);
  const anim = (st.anim && typeof st.anim.id === 'number' && st.anim.id > lastAnimId) ? st.anim : null;
  if (anim) lastAnimId = anim.id;
  const flip = playMode === 'online' && mySeat === 1;
  const filesArr = flip ? ['H','G','F','E','D','C','B','A'] : ['A','B','C','D','E','F','G','H'];
  const ranksArr = flip ? [1,2,3,4,5,6,7,8] : [8,7,6,5,4,3,2,1];
  const legal = chessSel ? getChessLegalMoves(st, chessSel[0], chessSel[1]) : [];
  const capW = (st.captured && st.captured.w) || [];
  const capB = (st.captured && st.captured.b) || [];
  const chkPos = isKingChecked(st.board, st.turn === 0) ? findKingPos(st.board, st.turn === 0) : null;
  const lm = st.lastMove;
  const effSeat = getEffectiveSeat(st);
  const offerBanner = (playMode === 'online' && st.winner === null && st.drawOffer !== null && st.drawOffer !== undefined && st.drawOffer !== mySeat)
    ? `<div class="stage-note" style="display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:6px;margin-top:0;"><span>Draw offered!</span><div style="display:flex;gap:5px;"><button class="nb-btn sm bg-mint" type="button" onclick="sendSpecialAction('draw_accept')">Accept</button><button class="nb-btn sm bg-danger" type="button" onclick="sendSpecialAction('draw_decline')">Decline</button></div></div>`
    : '';

  const capHtml = (arr) => arr.map((ch) => `<span style="width:18px;height:18px;display:inline-flex;align-items:center;">${chessPieceSVG(chessCode(ch))}</span>`).join('');
  let squaresHtml = '';
  for (let vi = 0; vi < 8; vi++) {
    for (let vj = 0; vj < 8; vj++) {
      const r = flip ? 7 - vi : vi, c = flip ? 7 - vj : vj;
      let p = st.board[r][c];
      let hideP = false;
      if (anim && anim.tr === r && anim.tc === c) {
        if (anim.captured && !anim.ep) { p = anim.captured; }
        else hideP = true;
      }
      const isSel = chessSel && chessSel[0] === r && chessSel[1] === c;
      const lmMatch = lm && ((lm.fr === r && lm.fc === c) || (lm.tr === r && lm.tc === c));
      const isChk = chkPos && chkPos[0] === r && chkPos[1] === c;
      const mObj = legal.find((m) => m.r === r && m.c === c);
      const cls = ['c-sq', (r + c) % 2 === 0 ? 'light' : 'dark'];
      if (lmMatch) cls.push('last');
      if (isSel) cls.push('sel');
      if (isChk) cls.push('chk');
      if (mObj) cls.push((st.board[r][c] || mObj.ep) ? 'v-cap' : 'v-move');
      squaresHtml += `<div class="${cls.join(' ')}" data-cr="${r}" data-cc="${c}">${(p && !hideP) ? chessPieceSVG(chessCode(p)) : ''}</div>`;
    }
  }

  const undoDisabled = (playMode === 'online' || !chessHist.length || isAnimating) ? 'disabled' : '';
  stage.innerHTML =
    offerBanner +
    `<div class="cap-tray"><div class="cap-group">${capHtml(capW)}</div><span style="font-size:10px;font-weight:800;color:#5C524A;">CAPTURED</span><div class="cap-group">${capHtml(capB)}</div></div>` +
    `<div class="chess-outer">` +
    `<div></div><div class="chess-files">${filesArr.map((f) => '<span>' + f + '</span>').join('')}</div><div></div>` +
    `<div class="chess-ranks">${ranksArr.map((n) => '<span>' + n + '</span>').join('')}</div>` +
    `<div class="c-board-wrap"><div class="c-board-frame">${squaresHtml}</div><div class="c-anim-layer" id="chessAnimLayer"></div></div>` +
    `<div class="chess-ranks">${ranksArr.map((n) => '<span>' + n + '</span>').join('')}</div>` +
    `<div></div><div class="chess-files">${filesArr.map((f) => '<span>' + f + '</span>').join('')}</div><div></div>` +
    `</div>` +
    `<div class="stage-note">${escapeHtml(st.note || (st.turn === 0 ? 'White turn' : 'Black turn'))}</div>` +
    `<div class="board-bar" style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px;">` +
    `<button class="nb-btn sm bg-yellow" type="button" id="cUndoBtn" ${undoDisabled}>Undo</button>` +
    `<button class="nb-btn sm bg-mint" type="button" id="cDrawBtn" ${st.winner !== null ? 'disabled' : ''}>Draw</button>` +
    `<button class="nb-btn sm bg-danger" type="button" id="cResignBtn" ${st.winner !== null ? 'disabled' : ''}>Resign</button>` +
    `</div>`;

  stage.querySelectorAll('[data-cr]').forEach((sq) => {
    sq.addEventListener('click', async () => {
      if (!canAct(st)) return;
      const r = Number(sq.getAttribute('data-cr'));
      const c = Number(sq.getAttribute('data-cc'));
      const myWhite = effSeat === 0;
      const mv = chessSel ? legal.find((m) => m.r === r && m.c === c) : null;
      if (mv) {
        await performChessMove(st, chessSel[0], chessSel[1], mv, false);
        return;
      }
      const p = st.board[r][c];
      if (p && isWP(p) === myWhite) {
        chessSel = [r, c];
        playSfx('chessSelect');
      } else {
        chessSel = null;
      }
      renderChess(st);
    });
  });

  document.getElementById('cUndoBtn').addEventListener('click', () => {
    if (playMode === 'online' || !chessHist.length || isAnimating) return;
    const plies = (playMode === 'bot' && chessHist.length >= 2 && st.turn === 0) ? 2 : 1;
    let prev = null;
    for (let i = 0; i < plies && chessHist.length; i++) prev = chessHist.pop();
    if (!prev) return;
    chessSel = null;
    playSfx('chessUndo');
    localState = prev;
    chessTurnKey = '';
    lastPlayersHash = '';
    updateTurnAndSeatUI(localState);
    renderPlayersStrip(localState);
    renderChess(localState);
  });
  document.getElementById('cDrawBtn').addEventListener('click', async () => {
    const ok = await zubiConfirm({ badge: 'DRAW', title: 'Offer a Draw?', body: 'Ask your opponent to end the match as a draw.', okText: 'Offer Draw', okClass: 'bg-mint' });
    if (ok) sendSpecialAction('draw_offer');
  });
  document.getElementById('cResignBtn').addEventListener('click', async () => {
    const ok = await zubiConfirm({ badge: 'RESIGN', title: 'Resign Match?', body: 'Your opponent will win this game.', okText: 'Resign', okClass: 'bg-danger' });
    if (ok) sendSpecialAction('resign');
  });

  if (anim) {
    const layer = document.getElementById('chessAnimLayer');
    const myGen = animGen;
    const toVR = (r) => flip ? 7 - r : r;
    const toVC = (c) => flip ? 7 - c : c;
    const landPiece = () => {
      if (myGen !== animGen) return;
      const destEl = stage.querySelector(`[data-cr="${anim.tr}"][data-cc="${anim.tc}"]`);
      if (destEl) {
        destEl.innerHTML = chessPieceSVG(chessCode(anim.piece));
        destEl.classList.add('c-land-pop');
      }
      if (anim.promote) playSfx('chessPromote');
      else if (anim.captured) playSfx('chessCapture');
      else playSfx('chessMove');
      if (anim.captured && layer) {
        const burst = document.createElement('div');
        burst.className = 'c-cap-burst';
        burst.style.left = (toVC(anim.tc) * 12.5) + '%';
        burst.style.top = (toVR(anim.tr) * 12.5) + '%';
        burst.innerHTML = '<div class="c-cap-ring"></div>';
        layer.appendChild(burst);
        setTimeout(() => burst.remove(), 400);
      }
      if (anim.check) setTimeout(() => { if (myGen === animGen) playSfx('chessCheck'); }, 110);
      flushPendingRender();
    };

    if (layer && typeof Element.prototype.animate === 'function') {
      isAnimating = true;
      const sr = toVR(anim.fr), sc = toVC(anim.fc), tr = toVR(anim.tr), tc = toVC(anim.tc);
      const fly = document.createElement('div');
      fly.className = 'c-flying-piece';
      fly.style.left = (sc * 12.5) + '%';
      fly.style.top = (sr * 12.5) + '%';
      const srcPiece = anim.promote ? (isWP(anim.piece) ? 'P' : 'p') : anim.piece;
      fly.innerHTML = chessPieceSVG(chessCode(srcPiece));
      layer.appendChild(fly);
      const dxPct = (tc - sc) * 100, dyPct = (tr - sr) * 100;
      const isN = anim.piece.toLowerCase() === 'n';
      const lift = isN ? -32 : -14;
      const a = fly.animate([
        { transform: 'translate(0%, 0%) scale(1)' },
        { transform: `translate(${dxPct * 0.5}%, ${dyPct * 0.5 + lift}%) scale(${isN ? 1.26 : 1.15})` },
        { transform: `translate(${dxPct}%, ${dyPct}%) scale(1.02)` }
      ], { duration: isN ? 280 : 230, easing: 'cubic-bezier(0.22, 1, 0.36, 1)', fill: 'forwards' });
      a.onfinish = () => { fly.remove(); landPiece(); };
    } else {
      landPiece();
    }
  }
}

async function performChessMove(st, sr, sc, mv, isBot) {
  const nb = st.board.map((row) => row.slice());
  const moving = nb[sr][sc];
  const w = isWP(moving);
  let capturedPiece = nb[mv.r][mv.c] || '';
  if (mv.ep) {
    capturedPiece = nb[sr][mv.c] || '';
    nb[sr][mv.c] = '';
  }
  let finalPiece = moving;
  let promoted = false;
  if (moving.toLowerCase() === 'p' && (mv.r === 0 || mv.r === 7)) {
    promoted = true;
    const choice = isBot ? 'q' : await openPromotePicker(w);
    finalPiece = w ? choice.toUpperCase() : choice.toLowerCase();
  }
  if (playMode !== 'online') chessHist.push(JSON.parse(JSON.stringify(st)));
  nb[mv.r][mv.c] = finalPiece;
  nb[sr][sc] = '';

  const cast = Object.assign({ K: true, Q: true, k: true, q: true }, st.castling || {});
  if (mv.castle) {
    const row = w ? 7 : 0;
    if (mv.castle === 'k') { nb[row][5] = nb[row][7]; nb[row][7] = ''; }
    else { nb[row][3] = nb[row][0]; nb[row][0] = ''; }
  }
  if (moving === 'K') { cast.K = false; cast.Q = false; }
  if (moving === 'k') { cast.k = false; cast.q = false; }
  if ((sr === 7 && sc === 0) || (mv.r === 7 && mv.c === 0)) cast.Q = false;
  if ((sr === 7 && sc === 7) || (mv.r === 7 && mv.c === 7)) cast.K = false;
  if ((sr === 0 && sc === 0) || (mv.r === 0 && mv.c === 0)) cast.q = false;
  if ((sr === 0 && sc === 7) || (mv.r === 0 && mv.c === 7)) cast.k = false;

  const newEP = (moving.toLowerCase() === 'p' && Math.abs(mv.r - sr) === 2) ? [(sr + mv.r) / 2, sc] : null;
  const captured = { w: ((st.captured && st.captured.w) || []).slice(), b: ((st.captured && st.captured.b) || []).slice() };
  if (capturedPiece) {
    if (w) captured.w.push(capturedPiece);
    else captured.b.push(capturedPiece);
  }
  const timers = liveChessTimers(st);
  const nextTurn = 1 - st.turn;
  const nextObj = { board: nb, castling: cast, enPassant: newEP, turn: nextTurn };
  const oppChk = isKingChecked(nb, nextTurn === 0);
  let oppHas = false;
  for (let r = 0; r < 8 && !oppHas; r++) for (let c = 0; c < 8 && !oppHas; c++) {
    if (nb[r][c] && isWP(nb[r][c]) === (nextTurn === 0) && getChessLegalMoves(nextObj, r, c).length) oppHas = true;
  }
  let winner = null;
  let note = oppChk ? 'Check!' : (mv.castle ? 'Castled!' : (promoted ? 'Pawn promoted!' : (nextTurn === 0 ? 'White turn' : 'Black turn')));
  if (!oppHas) {
    winner = oppChk ? st.turn : -1;
    note = oppChk ? 'Checkmate!' : 'Stalemate!';
  }
  chessSel = null;
  commitMove({
    board: nb,
    turn: nextTurn,
    firstTurn: 0,
    winner: winner,
    castling: cast,
    enPassant: newEP,
    captured: captured,
    timers: timers,
    inCheck: oppChk,
    lastMove: { fr: sr, fc: sc, tr: mv.r, tc: mv.c },
    drawOffer: null,
    note: note,
    anim: { id: 0, fr: sr, fc: sc, tr: mv.r, tc: mv.c, piece: finalPiece, captured: capturedPiece, castle: mv.castle || '', ep: !!mv.ep, check: oppChk, promote: promoted }
  });
}

function runChessBot(st) {
  const all = [];
  for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) {
    if (st.board[r][c] && !isWP(st.board[r][c])) {
      getChessLegalMoves(st, r, c).forEach((m) => {
        const cap = st.board[m.r][m.c] || (m.ep ? st.board[r][m.c] : '');
        all.push({ sr: r, sc: c, m: m, cap: cap });
      });
    }
  }
  if (!all.length) return;
  const val = { q: 9, r: 5, b: 3, n: 3, p: 1, k: 100 };
  const caps = all.filter((x) => x.cap).sort((a, b) => (val[b.cap.toLowerCase()] || 0) - (val[a.cap.toLowerCase()] || 0));
  const pick = caps.length ? caps[0] : all[Math.floor(Math.random() * all.length)];
  performChessMove(st, pick.sr, pick.sc, pick.m, true);
}

// ==================== 6. CARROM (19 COINS, 180° POV, SUBSTEPS, QUEEN COVER) ====================
const C_MIN = 24, C_MAX = 456, C_STRIKER_R = 15, C_POCKET_R = 20;
const C_POCKETS = [[42,42],[438,42],[42,438],[438,438]];

function carromIsRotated() {
  const baseRot = (playMode === 'online' && mySeat === 1);
  return carromPovFlip ? !baseRot : baseRot;
}

function carromStrikerBlocked(coins, sx, sy) {
  return coins.some((c) => !c.pocketed && Math.hypot(c.x - sx, c.y - sy) < (c.r + C_STRIKER_R + 1.5));
}

function findClearStrikerX(coins, sy, preferredX) {
  if (!carromStrikerBlocked(coins, preferredX, sy)) return preferredX;
  for (let d = 4; d <= 280; d += 4) {
    if (preferredX + d <= 380 && !carromStrikerBlocked(coins, preferredX + d, sy)) return preferredX + d;
    if (preferredX - d >= 100 && !carromStrikerBlocked(coins, preferredX - d, sy)) return preferredX - d;
  }
  return preferredX;
}

function placeQueenCenter(coins) {
  const q = coins.find((c) => c.t === 'q');
  if (!q) return;
  const free = (x, y) => coins.every((o) => o === q || o.pocketed || Math.hypot(o.x - x, o.y - y) >= o.r + q.r + 1);
  let px = 240, py = 240;
  if (!free(px, py)) {
    let found = false;
    for (let rad = 12; rad <= 96 && !found; rad += 10) {
      for (let k = 0; k < 16; k++) {
        const a = (k / 16) * Math.PI * 2;
        const tx = Math.round(240 + Math.cos(a) * rad), ty = Math.round(240 + Math.sin(a) * rad);
        if (free(tx, ty)) { px = tx; py = ty; found = true; break; }
      }
    }
  }
  q.x = px; q.y = py; q.pocketed = false;
}

function drawCarromBoard(ctx, coins, striker, dragPt, pocketRings, blocked) {
  const S = 480;
  ctx.fillStyle = '#B38063'; ctx.fillRect(0, 0, S, S);
  ctx.strokeStyle = '#141414'; ctx.lineWidth = 6; ctx.strokeRect(3, 3, S - 6, S - 6);
  ctx.fillStyle = '#FFF4DC'; ctx.fillRect(24, 24, S - 48, S - 48);
  ctx.strokeStyle = '#141414'; ctx.lineWidth = 3; ctx.strokeRect(24, 24, S - 48, S - 48);

  C_POCKETS.forEach(([px, py]) => {
    ctx.fillStyle = '#141414'; ctx.beginPath(); ctx.arc(px, py, C_POCKET_R, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.arc(px, py, C_POCKET_R - 4, 0, Math.PI * 2); ctx.stroke();
  });

  ctx.strokeStyle = '#141414'; ctx.lineWidth = 2;
  ctx.strokeRect(94, 76, S - 188, 22); ctx.strokeRect(94, S - 98, S - 188, 22);
  ctx.strokeRect(76, 94, 22, S - 188); ctx.strokeRect(S - 98, 94, 22, S - 188);
  [[94,87],[S-94,87],[94,S-87],[S-94,S-87],[87,94],[87,S-94],[S-87,94],[S-87,S-94]].forEach(([x, y]) => {
    ctx.fillStyle = '#FF85B3'; ctx.strokeStyle = '#141414'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(x, y, 9, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  });

  ctx.save(); ctx.translate(240, 240);
  for (let i = 0; i < 8; i++) {
    ctx.rotate(Math.PI / 4);
    ctx.fillStyle = i % 2 === 0 ? '#FFD6E7' : '#FF85B3';
    ctx.strokeStyle = '#141414'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.ellipse(0, -34, 10, 22, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }
  ctx.fillStyle = '#FFE169'; ctx.strokeStyle = '#141414'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.arc(0, 0, 14, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.restore();

  if (dragPt && striker && !blocked) {
    const dx = striker.x - dragPt.x, dy = striker.y - dragPt.y;
    const dist = Math.min(115, Math.hypot(dx, dy));
    if (dist > 6) {
      ctx.strokeStyle = '#8CE99A'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.arc(striker.x, striker.y, 18 + dist * 0.42, 0, Math.PI * 2); ctx.stroke();
      ctx.strokeStyle = '#141414'; ctx.lineWidth = 2.8; ctx.setLineDash([7, 7]);
      ctx.beginPath(); ctx.moveTo(striker.x, striker.y); ctx.lineTo(striker.x + (dx / dist) * Math.min(200, dist * 1.9), striker.y + (dy / dist) * Math.min(200, dist * 1.9)); ctx.stroke();
      ctx.setLineDash([]);
    }
  }

  coins.forEach((c) => {
    if (c.pocketed) return;
    ctx.fillStyle = c.t === 'q' ? '#FF4F9A' : (c.t === 'w' ? '#FFFDF5' : '#5D4037');
    ctx.strokeStyle = '#141414'; ctx.lineWidth = 2.4;
    ctx.beginPath(); ctx.arc(c.x, c.y, c.r, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = c.t === 'w' ? 'rgba(20,20,20,0.22)' : 'rgba(255,255,255,0.3)'; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.arc(c.x, c.y, c.r - 3.5, 0, Math.PI * 2); ctx.stroke();
  });

  if (striker) {
    ctx.fillStyle = blocked ? '#FF6B6B' : '#FF85B3';
    ctx.strokeStyle = '#141414'; ctx.lineWidth = 2.8;
    ctx.beginPath(); ctx.arc(striker.x, striker.y, striker.r, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.arc(striker.x, striker.y, striker.r - 4.5, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = '#FFE169'; ctx.beginPath(); ctx.arc(striker.x, striker.y, 4, 0, Math.PI * 2); ctx.fill();
  }

  (pocketRings || []).forEach((pr) => {
    ctx.strokeStyle = pr.c; ctx.lineWidth = 3 * pr.life; ctx.globalAlpha = pr.life;
    ctx.beginPath(); ctx.arc(pr.x, pr.y, pr.r, 0, Math.PI * 2); ctx.stroke();
    ctx.globalAlpha = 1;
  });
}

function runCarromPhysics(cv, startCoins, strikerObj, gen, onSettled) {
  cancelAnimationFrame(carromRaf);
  isAnimating = true;
  const ctx = cv.getContext('2d');
  const bodies = startCoins.map((c) => Object.assign({}, c, { vx: 0, vy: 0 }));
  const st = Object.assign({}, strikerObj, { isStriker: true, pocketed: false });
  const all = bodies.concat([st]);
  const newlyPocketed = [];
  const pocketRings = [];
  playSfx('carromHit', Math.hypot(st.vx, st.vy) * 0.8);

  const SUBSTEPS = 4;
  const step = () => {
    if (gen !== animGen) { isAnimating = false; return; }
    let moving = false;
    for (let s = 0; s < SUBSTEPS; s++) {
      for (let i = 0; i < all.length; i++) {
        const b = all[i];
        if (b.pocketed) continue;
        b.x += b.vx / SUBSTEPS;
        b.y += b.vy / SUBSTEPS;
        let fell = false;
        for (let pk = 0; pk < C_POCKETS.length; pk++) {
          const px = C_POCKETS[pk][0], py = C_POCKETS[pk][1];
          if (Math.hypot(b.x - px, b.y - py) < C_POCKET_R) {
            b.pocketed = true; b.vx = 0; b.vy = 0; fell = true;
            const kind = b.isStriker ? 'striker' : b.t;
            newlyPocketed.push(kind);
            playSfx('carromPocket', kind === 'q');
            pocketRings.push({ x: px, y: py, r: 16, life: 1, c: kind === 'q' ? '#FF4F9A' : '#FFE169' });
            break;
          }
        }
        if (fell) continue;
        const spd = Math.hypot(b.vx, b.vy);
        if (b.x - b.r < C_MIN) { b.x = C_MIN + b.r; b.vx = Math.abs(b.vx) * 0.86; if (spd > 1.5) playSfx('carromHit', spd); }
        if (b.x + b.r > C_MAX) { b.x = C_MAX - b.r; b.vx = -Math.abs(b.vx) * 0.86; if (spd > 1.5) playSfx('carromHit', spd); }
        if (b.y - b.r < C_MIN) { b.y = C_MIN + b.r; b.vy = Math.abs(b.vy) * 0.86; if (spd > 1.5) playSfx('carromHit', spd); }
        if (b.y + b.r > C_MAX) { b.y = C_MAX - b.r; b.vy = -Math.abs(b.vy) * 0.86; if (spd > 1.5) playSfx('carromHit', spd); }
      }
      for (let i = 0; i < all.length; i++) {
        for (let j = i + 1; j < all.length; j++) {
          const a = all[i], b = all[j];
          if (a.pocketed || b.pocketed) continue;
          const dx = b.x - a.x, dy = b.y - a.y, dist = Math.hypot(dx, dy), minD = a.r + b.r;
          if (dist > 0 && dist < minD) {
            const nx = dx / dist, ny = dy / dist, ov = (minD - dist) / 2;
            a.x -= nx * ov; a.y -= ny * ov; b.x += nx * ov; b.y += ny * ov;
            const dot = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny;
            if (dot > 0) {
              if (dot > 1.2) playSfx('carromHit', dot);
              const imp = dot * 0.94;
              a.vx -= imp * nx; a.vy -= imp * ny; b.vx += imp * nx; b.vy += imp * ny;
            }
          }
        }
      }
    }

    for (let i = 0; i < all.length; i++) {
      const b = all[i];
      if (b.pocketed) continue;
      b.vx *= 0.978; b.vy *= 0.978;
      if (Math.hypot(b.vx, b.vy) < 0.09) { b.vx = 0; b.vy = 0; }
      else moving = true;
    }
    for (let i = pocketRings.length - 1; i >= 0; i--) {
      pocketRings[i].r += 1.5; pocketRings[i].life -= 0.045;
      if (pocketRings[i].life <= 0) pocketRings.splice(i, 1);
    }

    drawCarromBoard(ctx, bodies, st.pocketed ? null : st, null, pocketRings, false);
    if (moving || pocketRings.length > 0) carromRaf = requestAnimationFrame(step);
    else {
      isAnimating = false;
      if (gen === animGen) {
        const cleanCoins = bodies.map((c) => ({ id: c.id, t: c.t, x: Math.round(c.x * 10) / 10, y: Math.round(c.y * 10) / 10, r: c.r, pocketed: !!c.pocketed }));
        onSettled(cleanCoins, newlyPocketed);
      }
    }
  };
  step();
}

function resolveCarromTurn(st, shooter, finalCoins, pock, shotObj) {
  const scores = (st.scores || [0, 0]).slice();
  const myType = shooter === 0 ? 'w' : 'b';
  const ownPocketed = pock.filter((t) => t === myType).length;
  const oppPocketed = pock.filter((t) => t !== myType && t !== 'q' && t !== 'striker').length;
  const queenNow = pock.includes('q');
  const fouled = pock.includes('striker');
  let qPending = st.queenPendingBy !== undefined ? st.queenPendingBy : null;
  let qCovered = !!st.queenCovered;
  const notes = [];

  scores[shooter] += ownPocketed;
  scores[1 - shooter] += oppPocketed;
  if (fouled) {
    scores[shooter] = Math.max(0, scores[shooter] - 1);
    notes.push('Striker foul (-1)');
  }

  if (queenNow) {
    if (ownPocketed > 0 && !fouled) {
      scores[shooter] += 3;
      qPending = null;
      qCovered = true;
      notes.push('Queen covered (+3)!');
    } else if (fouled) {
      placeQueenCenter(finalCoins);
      qPending = null;
      notes.push('Foul — Queen returned!');
    } else {
      qPending = shooter;
      notes.push('Queen pocketed! Cover it next shot.');
    }
  } else if (qPending === shooter) {
    if (ownPocketed > 0 && !fouled) {
      scores[shooter] += 3;
      qPending = null;
      qCovered = true;
      notes.push('Queen covered (+3)!');
    } else {
      placeQueenCenter(finalCoins);
      qPending = null;
      notes.push('Queen not covered — returned!');
    }
  }

  const remW = finalCoins.filter((c) => c.t === 'w' && !c.pocketed).length;
  const remB = finalCoins.filter((c) => c.t === 'b' && !c.pocketed).length;
  let winner = null;
  if ((remW === 0 || remB === 0) && qPending === null) {
    winner = scores[0] === scores[1] ? -1 : (scores[0] > scores[1] ? 0 : 1);
    notes.push(winner === -1 ? 'Final Score Draw!' : ('Final: ' + scores[0] + ' - ' + scores[1]));
  }
  const keepTurn = ((ownPocketed > 0 || (queenNow && !fouled)) && !fouled && winner === null);
  const nextTurn = keepTurn ? shooter : (1 - shooter);

  commitMove({
    coins: finalCoins,
    scores: scores,
    turn: nextTurn,
    firstTurn: st.firstTurn || 0,
    winner: winner,
    queenPendingBy: qPending,
    queenCovered: qCovered,
    note: notes.length ? notes.join(' • ') : (keepTurn ? 'Nice shot! Shoot again.' : 'Pull striker back to shoot!'),
    lastShot: shotObj
  });
}

function handleRemoteCarromShot(shot) {
  const cv = document.getElementById('carromCanvas');
  if (!cv) { flushPendingRender(); return; }
  const g = animGen;
  runCarromPhysics(cv, shot.beforeCoins, { x: shot.sx, y: shot.sy, r: C_STRIKER_R, vx: shot.vx, vy: shot.vy }, g, () => {
    flushPendingRender();
    if (currentData && currentData.state) renderCarrom(currentData.state);
  });
}

function renderCarrom(st) {
  activeCarromDrag = null;
  const stage = document.getElementById('gStage');
  const myTurn = canAct(st);
  const strikerY = st.turn === 0 ? (480 - 87) : 87;
  if (carromTurnBaseline !== st.turn) {
    carromTurnBaseline = st.turn;
    carromSliderX = findClearStrikerX(st.coins, strikerY, 240);
  }
  const rotated = carromIsRotated();
  const sliderVal = rotated ? (480 - carromSliderX) : carromSliderX;
  const blocked = myTurn && carromStrikerBlocked(st.coins, carromSliderX, strikerY);
  const strikerObj = { x: carromSliderX, y: strikerY, r: C_STRIKER_R };

  stage.innerHTML =
    `<div class="pov-bar">` +
    `<button type="button" class="pov-pill ${!carromPovFlip ? 'active' : ''}" id="povDefault">My POV</button>` +
    `<button type="button" class="pov-pill ${carromPovFlip ? 'active' : ''}" id="povFlip">Flip 180&deg;</button>` +
    `</div>` +
    `<div class="carrom-board-box ${rotated ? 'rotated' : ''}" id="carromBox">` +
    `<canvas id="carromCanvas" class="hi-canvas" width="480" height="480" style="cursor:crosshair;"></canvas>` +
    `</div>` +
    `<div class="stage-note" id="carromNote">${escapeHtml(blocked ? 'Blocked by a coin — slide striker clear!' : (st.note || 'Pull striker back to shoot!'))}</div>` +
    `<div style="margin-top:8px;">` +
    `<div style="display:flex;justify-content:space-between;font-size:11px;font-weight:800;margin-bottom:4px;">` +
    `<span>&lt; Slide Striker &gt;</span><span>Coins: ${(st.coins || []).filter((c) => !c.pocketed).length}/19</span>` +
    `</div>` +
    `<input type="range" id="carromSlider" class="nb-range" style="background:#FFE2CC;" min="100" max="380" value="${Math.round(sliderVal)}" ${myTurn ? '' : 'disabled'} />` +
    `</div>`;

  document.getElementById('povDefault').addEventListener('click', () => { playSfx('pop'); carromPovFlip = false; renderCarrom(st); });
  document.getElementById('povFlip').addEventListener('click', () => { playSfx('pop'); carromPovFlip = true; renderCarrom(st); });

  const cv = document.getElementById('carromCanvas');
  const ctx = cv.getContext('2d');
  const noteEl = document.getElementById('carromNote');
  drawCarromBoard(ctx, st.coins, myTurn ? strikerObj : null, null, null, blocked);

  const slider = document.getElementById('carromSlider');
  slider.addEventListener('input', (e) => {
    if (isAnimating) return;
    const raw = Number(e.target.value);
    carromSliderX = rotated ? (480 - raw) : raw;
    strikerObj.x = carromSliderX;
    const isBlk = carromStrikerBlocked(st.coins, carromSliderX, strikerY);
    noteEl.textContent = isBlk ? 'Blocked by a coin — slide striker clear!' : (st.note || 'Pull striker back to shoot!');
    drawCarromBoard(ctx, st.coins, myTurn ? strikerObj : null, null, null, isBlk);
  });

  const ptFromEv = (e) => {
    const rect = cv.getBoundingClientRect();
    const t = (e.touches && e.touches[0]) ? e.touches[0] : (e.changedTouches && e.changedTouches[0]) ? e.changedTouches[0] : e;
    let x = ((t.clientX - rect.left) / rect.width) * 480;
    let y = ((t.clientY - rect.top) / rect.height) * 480;
    if (rotated) { x = 480 - x; y = 480 - y; }
    return { x, y };
  };

  let dragging = false, dragPt = null;
  const onMove = (e) => {
    if (!dragging) return;
    if (e.cancelable) e.preventDefault();
    dragPt = ptFromEv(e);
    drawCarromBoard(ctx, st.coins, strikerObj, dragPt, null, false);
  };
  const onEnd = () => {
    if (!dragging) return;
    dragging = false;
    activeCarromDrag = null;
    if (!dragPt) { drawCarromBoard(ctx, st.coins, strikerObj, null, null, false); return; }
    const dx = strikerObj.x - dragPt.x, dy = strikerObj.y - dragPt.y;
    dragPt = null;
    const power = Math.min(20, Math.hypot(dx, dy) * 0.19);
    if (power < 1.5) { drawCarromBoard(ctx, st.coins, strikerObj, null, null, false); return; }
    const ang = Math.atan2(dy, dx);
    const vx = Math.cos(ang) * power, vy = Math.sin(ang) * power;
    const beforeCoins = st.coins.map((c) => Object.assign({}, c));
    const shooter = getEffectiveSeat(st);
    const shotObj = { id: 0, shooter: myCid, sx: strikerObj.x, sy: strikerObj.y, vx: vx, vy: vy, beforeCoins: beforeCoins };
    const shotGen = animGen;
    slider.disabled = true;
    runCarromPhysics(cv, beforeCoins, { x: strikerObj.x, y: strikerObj.y, r: C_STRIKER_R, vx: vx, vy: vy }, shotGen, (finalCoins, pock) => {
      resolveCarromTurn(st, shooter, finalCoins, pock, shotObj);
    });
  };
  const onStart = (e) => {
    if (!myTurn || isAnimating || sendingMove) return;
    if (carromStrikerBlocked(st.coins, strikerObj.x, strikerObj.y)) {
      showToast('Slide striker away from coin first!');
      return;
    }
    const p = ptFromEv(e);
    if (Math.hypot(p.x - strikerObj.x, p.y - strikerObj.y) < 42) {
      playSfx('pop');
      dragging = true;
      dragPt = p;
      activeCarromDrag = { move: onMove, end: onEnd };
    }
  };
  cv.addEventListener('mousedown', onStart);
  cv.addEventListener('touchstart', onStart, { passive: true });
}

function runCarromBot(st) {
  const cv = document.getElementById('carromCanvas');
  if (!cv || isAnimating || st.winner !== null) return;
  const targets = st.coins.filter((c) => !c.pocketed && (c.t === 'b' || c.t === 'q'));
  const pool = targets.length ? targets : st.coins.filter((c) => !c.pocketed);
  if (!pool.length) return;
  const target = pool[Math.floor(Math.random() * pool.length)];
  const sy = 87;
  const sx = findClearStrikerX(st.coins, sy, Math.max(105, Math.min(375, target.x)));
  const ang = Math.atan2(target.y - sy, target.x - sx);
  const pwr = 13 + Math.random() * 5;
  const vx = Math.cos(ang) * pwr, vy = Math.sin(ang) * pwr;
  const beforeCoins = st.coins.map((c) => Object.assign({}, c));
  const shotObj = { id: 0, shooter: myCid, sx: sx, sy: sy, vx: vx, vy: vy, beforeCoins: beforeCoins };
  const shotGen = animGen;
  runCarromPhysics(cv, beforeCoins, { x: sx, y: sy, r: C_STRIKER_R, vx: vx, vy: vy }, shotGen, (finalCoins, pock) => {
    resolveCarromTurn(st, 1, finalCoins, pock, shotObj);
  });
}
"""