const A = ASSETS;
const $ = id => document.getElementById(id);
const WASH = $('wash'), WASHIMG = $('washimg'), WARM = $('warm'), STAGE = $('stage');
$('player').innerHTML = A.player;

const S = {
  dia: 'bac', started: false, x: A.start.x, y: A.start.y,
  talking: null, beat: 0, over: false, mins: 1330,
  spoke: {}, comp: {}, stayedWith: {}, refused: {}, roomTime: {}, path: [],
  envelopes: 0, incense: false, pronOk: 0, pronBad: 0, selves: {}, asked: {},
  hintShown: false, allDone: false, snd: true,
  dog: { x: 810, y: 662, pats: 0, follow: false, face: -1 }
};
let CAST = null, SELFMAP = null, REFU = null;
const NODES = A.npcs.concat([{ id: 'altar', x: A.altar.x, y: A.altar.y + 46 }]);
const PEOPLE = ORDER.filter(k => k !== 'altar');
const MINUTE_MS = 4200;          // the night runs a little under eight minutes
const STAY_COST = 14;            // in-game minutes

// ---------- saving
const KEY = 'acc.save.v3', EKEY = 'acc.endings.v3';
let canStore = true; const mem = {};
const store = {
  get(k) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : null; } catch (e) { canStore = false; return mem[k] || null; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { canStore = false; mem[k] = v; } },
  del(k) { try { localStorage.removeItem(k); } catch (e) { canStore = false; } delete mem[k]; }
};
const snapshot = () => ({ dia: S.dia, x: Math.round(S.x), y: Math.round(S.y), mins: S.mins, spoke: S.spoke, comp: S.comp,
  stayedWith: S.stayedWith, refused: S.refused, roomTime: S.roomTime, path: S.path.slice(-260), envelopes: S.envelopes,
  incense: S.incense, pronOk: S.pronOk, pronBad: S.pronBad, selves: S.selves, asked: S.asked, allDone: S.allDone, hintShown: S.hintShown, snd: S.snd, dog: S.dog });
function save() { if (S.started && !S.over) store.set(KEY, snapshot()); }
const endingsFound = () => store.get(EKEY) || {};

// ---------- comprehension: the subtitle is your attention, not a product
function hash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return ((h >>> 0) % 10000) / 10000; }
function gapped(text, comp) {
  if (comp >= 0.95) return esc(text);
  return text.split(/(\s+)/).map((w, i) => {
    const bare = w.replace(/[^A-Za-zÀ-ỹ']/g, '');
    if (bare.length < 4 || /^\s+$/.test(w)) return esc(w);
    if (hash(text.slice(0, 12) + i + bare) < (1 - comp) * 0.62) {
      return '<em class="gap" aria-label="a word you did not catch">' + '—'.repeat(Math.min(7, Math.max(3, Math.round(bare.length * 0.8)))) + '</em>';
    }
    return esc(w);
  }).join('');
}
const esc = s => s.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const compOf = k => S.comp[k] == null ? 0.2 : S.comp[k];

// ---------- setup screen
function clockOf(m) { return String(Math.floor(m / 60) % 24).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); }
const pick = $('picker');
const REGIONS = Object.keys(DIALECTS);
function choose(k) { S.dia = k; [...pick.children].forEach(c => c.classList.toggle('on', c.dataset.k === k)); }
Object.entries(DIALECTS).forEach(([k, d]) => {
  const b = document.createElement('button');
  b.className = 'dia' + (k === S.dia ? ' on' : ''); b.dataset.k = k;
  const fl = { bac: 'dao', trung: 'mai', nam: 'mai_nam' }[k];
  b.innerHTML = '<span class="fl">' + FLOWER[fl] + '</span><b>' + d.label + '</b><i>' + d.place + '</i>';
  b.onclick = () => choose(k);
  b.ondblclick = () => { choose(k); $('go').click(); };
  pick.appendChild(b);
});
function showStartExtras() { try { startExtras(); } catch (e) { $('resume').hidden = true; } }
function startExtras() {
  const f = endingsFound(), keys = Object.keys(ENDINGS), n = keys.filter(k => f[k]).length;
  $('endRow').innerHTML = keys.map(k => '<span class="epill' + (f[k] ? ' got' : '') + '">' + (f[k] ? ENDINGS[k].vi : '·  ·  ·') + '</span>').join('');
  $('endCount').textContent = 'Endings found ' + n + '/' + keys.length;
  $('noSave').hidden = canStore;
  const sv = store.get(KEY);
  $('resume').hidden = !sv;
  if (sv) {
    const d = DIALECTS[sv.dia], k = Object.keys(sv.spoke || {}).filter(x => sv.spoke[x]).length;
    $('resumeInfo').textContent = d.label + ' · ' + clockOf(sv.mins) + ' · ' + k + ' of 8 greeted';
  }
}
showStartExtras();

function startGame(sv) {
  if (sv) { Object.assign(S, sv); S.talking = null; S.started = false; }
  CAST = DIALECTS[S.dia].cast; SELFMAP = DIALECTS[S.dia].self; REFU = REFUSALS[S.dia];
  WARM.src = 'img/' + S.dia + '_warm.png';
  /* wash removed */
  buildRoster(); placeRoster(); buildRefusals(); buildDog();
  $('start').hidden = true; $('hud').hidden = false; $('roster').hidden = false;
  S.started = true; fit(); setWash();
  AMB.start(); AMB.setOn(S.snd); $('sndState').textContent = S.snd ? 'On' : 'Off';
  toast(sv ? 'Welcome back. It is ' + clockOf(S.mins) + '.' : 'Greet everyone in the house, then go to the altar. Walk up and press E.', 5200);
  save();
}
$('go').onclick = () => { store.del(KEY); startGame(null); };
$('cont').onclick = () => { const sv = store.get(KEY); if (sv) startGame(sv); };
$('fresh').onclick = () => { store.del(KEY); $('resume').hidden = true; };
$('helpBtn').onclick = $('storyBtn').onclick = () => { $('help').hidden = false; };
$('helpClose').onclick = () => { $('help').hidden = true; };
$('sndBtn').onclick = toggleSnd;
function toggleSnd() { S.snd = !S.snd; AMB.setOn(S.snd); $('sndState').textContent = S.snd ? 'On' : 'Off'; save(); }

// ---------- roster
const ROS = $('roster'), RH = $('rosHead');
function setCollapsed(c) { ROS.classList.toggle('collapsed', c); $('rosToggle').setAttribute('aria-expanded', !c); $('rosToggle').textContent = c ? '▸' : '▾'; }
$('rosToggle').onclick = e => { e.stopPropagation(); setCollapsed(!ROS.classList.contains('collapsed')); };
let drag = null;
RH.addEventListener('pointerdown', e => {
  if (e.target.id === 'rosToggle') return;
  const r = ROS.getBoundingClientRect();
  drag = { dx: e.clientX - r.left, dy: e.clientY - r.top, moved: 0, sx: e.clientX, sy: e.clientY };
  RH.setPointerCapture(e.pointerId);
});
RH.addEventListener('pointermove', e => {
  if (!drag) return;
  drag.moved = Math.max(drag.moved, Math.hypot(e.clientX - drag.sx, e.clientY - drag.sy));
  ROS.style.left = Math.min(innerWidth - 60, Math.max(0, e.clientX - drag.dx)) + 'px';
  ROS.style.top = Math.min(innerHeight - 40, Math.max(40, e.clientY - drag.dy)) + 'px';
});
RH.addEventListener('pointerup', () => { if (drag && drag.moved < 4) setCollapsed(!ROS.classList.contains('collapsed')); drag = null; });
function placeRoster() {
  const k = Math.min(innerWidth / 1040, (innerHeight - 56) / 760);
  ROS.style.left = '16px'; ROS.style.top = '52px';
  setCollapsed((innerWidth - 1040 * k) / 2 < 236);
}
const ROLE_EN = { me: 'Mother', ba: 'Grandmother', ong: 'Grandfather', di: 'Aunt', cau: 'Uncle',
  linh: 'Cousin, your age', na: 'Cousin, age six', altar: 'Ancestral altar' };
const ROOM_EN = { 'Buồng': 'Bedroom', 'Phòng khách': 'Front room', 'Bếp': 'Kitchen', 'Hiên': 'Veranda', 'Sân': 'Courtyard' };
function buildRoster() {
  const ul = $('rosterList'); ul.innerHTML = '';
  ORDER.forEach(k => {
    const c = CAST[k], li = document.createElement('li');
    li.id = 'ros-' + k; li.className = 'ros' + (k === 'altar' ? ' ros--alt' : '');
    li.innerHTML = '<span class="ros__tick" aria-hidden="true"></span>' +
      '<span class="ros__n"><b lang="vi">' + c.name + '</b><small>' + (ROLE_EN[k] || '') + '</small></span>' +
      '<span class="ros__r"><b lang="vi">' + c.room + '</b><small>' + (ROOM_EN[c.room] || '') + '</small></span>';
    ul.appendChild(li);
  });
  updateRoster(true);
}
function updateRoster(quiet) {
  ORDER.forEach(k => {
    const li = $('ros-' + k);
    li.classList.toggle('done', !!S.spoke[k]);
    li.classList.toggle('stayed', !!S.stayedWith[k]);
  });
  const n = ORDER.filter(k => S.spoke[k]).length;
  $('rosCount').textContent = n + '/' + ORDER.length;
  if (PEOPLE.every(k => S.spoke[k]) && !S.spoke.altar) {
    const al = $('ros-altar'); if (al) al.classList.add('next');
    S.allDone = true;
  }
  const cue = $('altarCue'); if (cue) cue.hidden = !(S.allDone && !S.spoke.altar);
}
let toastT = 0;
function toast(msg, ms) {
  const t = $('toast'); t.textContent = msg; t.hidden = false; t.classList.add('on');
  clearTimeout(toastT); toastT = setTimeout(() => { t.classList.remove('on'); setTimeout(() => { if (!t.classList.contains('on')) t.hidden = true; }, 420); }, ms || 3200);
}

// ---------- tags, signs, atmosphere
NODES.forEach(n => {
  const d = document.createElement('div');
  d.className = 'tag'; d.id = 'tag-' + n.id;
  d.style.left = n.x + 'px'; d.style.top = (n.y - 46) + 'px';
  $('tags').appendChild(d);
});
[[766, 92, 0], [836, 98, 1.3], [525, 82, 0.6], [507, 82, 1.9], [543, 82, 2.5]].forEach(([x, y, dl], i) => {
  for (let k = 0; k < 3; k++) {
    const p = document.createElement('div'); p.className = 'puff' + (i > 1 ? ' puff--smoke' : '');
    p.style.left = (x - 13) + 'px'; p.style.top = (y - 13) + 'px'; p.style.animationDelay = (dl + k * 1.1) + 's';
    $('fx').appendChild(p);
  }
});
const ROOM_SIGN = { 'Buồng': ['bedroom', 205, 24], 'Phòng khách': ['front room', 525, 24], 'Bếp': ['kitchen', 840, 24],
  'Hiên': ['veranda', 716, 424], 'Sân': ['courtyard', 880, 518] };
Object.entries(ROOM_SIGN).forEach(([vi, [en, x, y]]) => {
  const d = document.createElement('div');
  d.className = 'sign'; d.dataset.room = vi; d.style.left = x + 'px'; d.style.top = y + 'px';
  d.innerHTML = '<b>' + vi + '</b><i>' + en + '</i>';
  $('signs').appendChild(d);
});
let lastRoom = '';

// ---------- things you are not allowed to do
const SPOTS = [[560, 300], [790, 180], [900, 312], [250, 450]];
function buildRefusals() {
  const w = $('chores'); w.innerHTML = '';
  REFU.forEach((r, i) => {
    const d = document.createElement('div');
    d.className = 'chore'; d.id = 'chore-' + i;
    d.style.left = SPOTS[i][0] + 'px'; d.style.top = SPOTS[i][1] + 'px';
    if (S.refused[i]) d.classList.add('done');
    w.appendChild(d);
  });
}
function nearChore() {
  for (let i = 0; i < SPOTS.length; i++) {
    if (!S.refused[i] && Math.hypot(SPOTS[i][0] - S.x, SPOTS[i][1] - S.y) < 62) return i;
  }
  return -1;
}
function tryChore(i) {
  S.refused[i] = true;
  $('chore-' + i).classList.add('done');
  const [what, vi, en] = REFU[i];
  $('refuseVi').textContent = vi; $('refuseEn').textContent = en;
  $('refuseWhat').textContent = 'You reach for ' + what + '.';
  $('refuse').hidden = false;
  setTimeout(() => { $('refuse').hidden = true; }, 3400);
  save();
}

// ---------- Vàng, the dog in the courtyard
function buildDog() {
  const d = $('dog'); d.innerHTML = '<div class="dg">' + ART.dog + '</div>';
  const cue = $('altarCue'); cue.style.left = A.altar.x + 'px'; cue.style.top = (A.altar.y + 40) + 'px';
  placeDog(false);
}
function placeDog(moving) {
  const d = S.dog, el = $('dog');
  el.style.transform = 'translate(' + (d.x - 40) + 'px,' + (d.y - 56) + 'px)';
  el.classList.toggle('flip', d.face < 0); el.classList.toggle('walk', !!moving);
}
const nearDog = () => !S.dog.follow && Math.hypot(S.dog.x - S.x, S.dog.y - S.y) < 80;
const PLAY = ['Vàng sniffs your hand, then your bag. His tail starts.', 'You throw a stick. He brings it back, delighted with himself.', 'He rolls over for you. You are laughing. When did you last do that?'];
function playDog() {
  const d = S.dog; d.pats++; d.face = S.x > d.x ? 1 : -1; placeDog(false);
  const el = $('dog'); el.classList.remove('hop'); void el.offsetWidth; el.classList.add('hop');
  if (d.pats >= 3) { d.follow = true; toast('Vàng · gâu gâu! He follows you now.', 4200); }
  else toast(PLAY[d.pats - 1], 3000);
  save();
}

// ---------- camera
let CAM = null;
function fit() {
  const w = innerWidth, h = innerHeight, k = Math.min(w / 1040, (h - 56) / 760);
  let z = 1, tx = (w - 1040 * k) / 2, ty = 46 + (h - 56 - 760 * k) / 2;
  if (CAM) { z = CAM.z; tx = w / 2 - CAM.fx * k * z; ty = h * 0.27 - CAM.fy * k * z; }
  STAGE.style.transform = 'translate(' + tx + 'px,' + ty + 'px) scale(' + (k * z) + ')';
}
addEventListener('resize', fit);

// the house is dim where you are not attending
function setWash() {
  const c = S.talking ? compOf(S.talking) : 0;
  WASH.style.opacity = 0; // overlay removed: the house always reads in full colour
}

// ---------- input
const keys = {};
addEventListener('keydown', e => {
  const k = e.key.toLowerCase();
  if (e.metaKey || e.ctrlKey) return;
  if ([' ', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright'].includes(k)) e.preventDefault();
  keys[k] = true;
  if (!$('start').hidden && $('help').hidden) {
    const i = REGIONS.indexOf(S.dia);
    if (k === 'arrowleft' || k === 'a') choose(REGIONS[(i + 2) % 3]);
    if (k === 'arrowright' || k === 'd') choose(REGIONS[(i + 1) % 3]);
    if (k === 'enter' || k === ' ') { e.preventDefault(); ($('resume').hidden ? $('go') : $('cont')).click(); }
    if (k === '?') $('help').hidden = false;
    return;
  }
  if (!S.started || S.over) return;
  if (!$('help').hidden) { if (k === 'escape' || k === '?') $('help').hidden = true; return; }
  if (k === 'm') toggleSnd();
  if (k === 'l') setCollapsed(!ROS.classList.contains('collapsed'));
  if (k === 'e' || k === ' ') {
    if (S.talking) { if (CORR) clearCorrection(); }
    else if (!near() && nearDog()) playDog();
    else { const c = nearChore(); if (c >= 0 && !near()) tryChore(c); else tryTalk(); }
  }
  if (k === 'escape' && S.talking) closeTalk();
  if (k >= '1' && k <= '3' && S.talking && !CORR) { const b = document.querySelectorAll('#replies button')[+k - 1]; if (b) b.click(); }
});
addEventListener('keyup', e => keys[e.key.toLowerCase()] = false);

const hit = (r, x, y) => x > r[0] && x < r[0] + r[2] && y > r[1] && y < r[1] + r[3];
const inWalk = (x, y) => A.walk.some(r => hit(r, x, y)) && !A.block.some(r => hit(r, x, y));
const roomAt = (x, y) => { const r = A.rooms.find(r => x > r.x && x < r.x + r.w && y > r.y && y < r.y + r.h); return r ? r.label : 'Hiên'; };
function near() {
  let best = null, bd = 1e9;
  NODES.forEach(n => { const d = Math.hypot(n.x - S.x, n.y - S.y); if (d < 88 && d < bd) { bd = d; best = n; } });
  return best;
}

// ---------- conversation
function tryTalk() {
  const n = near(); if (!n) return;
  if (n.id === 'altar' && !PEOPLE.every(k => S.spoke[k])) { toast('The altar comes last. Greet everyone in the house first.', 3600); return; }
  S.talking = n.id; S.beat = 0;
  if (S.comp[n.id] == null) S.comp[n.id] = 0.2;
  const vg = $('vig'); vg.innerHTML = VIG[n.id] || ''; vg.classList.remove('in'); void vg.offsetWidth; vg.classList.add('in');
  $('panel').hidden = false;
  CAM = { z: 1.3, fx: (S.x + n.x) / 2, fy: (S.y + n.y) / 2 }; fit();
  render();
  if (n.id === 'altar') AMB.bell();
}
function closeTalk() {
  S.talking = null; CORR = null; $('panel').hidden = true; $('stay').hidden = true; CAM = null; fit(); setWash(); save();
  if (PEOPLE.every(k => S.spoke[k]) && !S.spoke.altar && !S.altarToast) {
    S.altarToast = true;
    setTimeout(() => toast('Everyone is greeted. One place is left: the altar, in the front room. Follow the gold arrow.', 7500), 450);
  }
}

let CORR = null;
function clearCorrection() { CORR = null; stepOn(); }

function choose_reply(r) {
  const k = S.talking, want = SELFMAP[k];
  const cb = CAST[k].beats[S.beat]; if (cb && cb.ask) { S.asked = S.asked || {}; S.asked[k] = true; }
  AMB.tick();
  if (!r.p || r.p === want) {
    if (r.p) { S.pronOk++; S.selves[r.p] = true; }
    stepOn();
  } else {
    S.pronBad++;
    CORR = { said: fill(r.t, r.p), fixed: fill(r.t, want), wrong: r.p, want: want };
    renderCorrection();
  }
}
const fill = (t, p) => t.replace('{p}', p || '');

function renderCorrection() {
  const sc = CAST[S.talking];
  $('corr').hidden = false;
  $('corrSaid').textContent = CORR.said;
  $('corrWho').textContent = sc.name + ' says it back to you, and carries on:';
  $('corrFixed').innerHTML = esc(CORR.fixed).replace(esc(CORR.want), '<b>' + esc(CORR.want) + '</b>');
  $('corrNote').innerHTML = '<b lang="vi">' + esc(CORR.wrong) + '</b> ' + esc(PRON_EN[CORR.wrong] || '') +
    ' — ' + esc(WRONG[CORR.wrong] || '') + '<br><b lang="vi">' + esc(CORR.want) + '</b> ' + esc(PRON_EN[CORR.want] || '') + ' is the word here.';
  $('replies').hidden = true; $('stay').hidden = true;
}

function stepOn() {
  const sc = CAST[S.talking], k = S.talking;
  $('corr').hidden = true; $('replies').hidden = false;
  S.comp[k] = Math.min(0.92, compOf(k) + 0.14);
  S.beat++;
  if (S.beat >= sc.beats.length) {
    S.spoke[k] = true;
    if (sc.lixi) S.envelopes++;
    if (sc.isAltar) { S.incense = true; updateRoster(); closeTalk(); showAltarNarr(); return; }
    updateRoster();
    offerStay();
  } else {
    if (S.beat === sc.beats.length - 1 && sc.lixi) AMB.rustle();
    render();
  }
}

// staying is the only thing in the game that costs you the night
function offerStay() {
  const sc = CAST[S.talking];
  if (S.stayedWith[S.talking]) { closeTalk(); return; }
  $('replies').hidden = true; $('corr').hidden = true;
  $('stay').hidden = false;
  $('stayLine').textContent = 'There is nothing else to say to ' + sc.name + '. You can go, or you can stay.';
  $('stayCost').textContent = STAY_COST + ' minutes of the night';
  $('stayNo').onclick = () => { toast(sc.name + ' · greeted', 1600); closeTalk(); };
  $('stayYes').onclick = () => doStay();
}
function doStay() {
  const k = S.talking, sc = CAST[k];
  S.stayedWith[k] = true; S.comp[k] = 1; S.mins += STAY_COST;
  updateRoster(); setWash();
  $('stay').hidden = true; $('corr').hidden = true; $('replies').hidden = true;
  $('wordless').hidden = false;
  $('wordlessText').textContent = sc.stay;
  document.body.classList.add('bloom');
  $('wordlessGo').onclick = () => {
    $('wordless').hidden = true; document.body.classList.remove('bloom');
    toast(sc.name + ' · you stayed', 2200); closeTalk();
  };
}

function render() {
  const sc = CAST[S.talking], b = sc.beats[S.beat], k = S.talking, c = compOf(k);
  $('who').textContent = sc.name;
  $('whoRel').textContent = sc.rel;
  $('vi').textContent = b.vi;
  $('en').innerHTML = gapped(b.en, c);
  ['vi', 'en'].forEach(x => { const e = $(x); e.classList.remove('lin'); void e.offsetWidth; e.classList.add('lin'); });
  $('step').textContent = (S.beat + 1) + ' / ' + sc.beats.length;
  $('compBar').style.width = Math.round(c * 100) + '%';
  $('compTxt').textContent = c >= 0.9 ? 'you are following her' : c > 0.5 ? 'most of it' : 'about half of it';
  if (sc.name === 'Ông' || sc.name === 'Ông ngoại' || sc.name === 'Chú Hùng' || sc.name === 'Cậu Tư' || sc.name === 'Bé Cu')
    $('compTxt').textContent = $('compTxt').textContent.replace('her', 'him');
  setWash();
  $('corr').hidden = true; $('stay').hidden = true; $('wordless').hidden = true; $('replies').hidden = false;
  const rp = $('replies'); rp.innerHTML = '';
  b.replies.forEach((r, i) => {
    const el = document.createElement('button');
    el.className = 'reply ui-body' + (i === 0 ? ' reply--lacquer' : '');
    const txt = r.p ? esc(fill(r.t, r.p)).replace(esc(r.p), '<u>' + esc(r.p) + '</u>') : esc(r.t);
    const en = replyEn(k, S.beat, i), gl = r.p ? PRON_EN[r.p] : '';
    el.innerHTML = '<span class="reply__t"><span lang="vi">' + txt + '</span>' +
      (en && en !== r.t ? '<small>' + esc(en) + '</small>' : '') +
      (gl ? '<i><b lang="vi">' + esc(r.p) + '</b> ' + esc(gl) + '</i>' : '') +
      '</span><em>' + (i + 1) + '</em>';
    el.onclick = () => choose_reply(r);
    rp.appendChild(el);
  });
}

// ---------- loop
let last = performance.now(), acc = 0, frame = 0, saveAcc = 0;
function loop(t) {
  const dt = Math.min(34, t - last); last = t;
  let moving = false;
  if (S.started && !S.over) {
    if (!S.talking && $('help').hidden) {
      let vx = 0, vy = 0;
      if (keys.a || keys.arrowleft) vx -= 1;
      if (keys.d || keys.arrowright) vx += 1;
      if (keys.w || keys.arrowup) vy -= 1;
      if (keys.s || keys.arrowdown) vy += 1;
      const m = Math.hypot(vx, vy) || 1, sp = dt * 0.2;
      const nx = S.x + vx / m * sp, ny = S.y + vy / m * sp;
      if (vx || vy) moving = true;
      if (inWalk(nx, S.y)) S.x = nx;
      if (inWalk(S.x, ny)) S.y = ny;
    }
    { const d = S.dog;
      if (d.follow && !S.talking) {
        const dx = S.x - d.x, dy = S.y - d.y, dist = Math.hypot(dx, dy);
        if (dist > 320) { d.x = S.x - 36; d.y = S.y; }
        let mv = false;
        if (dist > 62) {
          const sp = Math.min(dt * 0.17, dist - 50), ux = dx / dist * sp, uy = dy / dist * sp;
          const ox = d.x, oy = d.y;
          if (inWalk(d.x + ux, d.y)) d.x += ux;
          if (inWalk(d.x, d.y + uy)) d.y += uy;
          mv = Math.hypot(d.x - ox, d.y - oy) > .05;
          if (Math.abs(dx) > 8) d.face = dx > 0 ? 1 : -1;
          if (!mv && dist > 140) { d.x += ux * 4; d.y += uy * 4; }
        }
        placeDog(mv);
      }
    }
    acc += dt;
    if (acc > MINUTE_MS) { acc = 0; S.mins++; }
    if (S.mins >= 1440) { S.mins = 1439; if (!S.held) { S.held = true; toast('It is almost midnight. The house waits for you.', 4800); } }
    const rm = roomAt(S.x, S.y); S.roomTime[rm] = (S.roomTime[rm] || 0) + dt;
    const p = S.path[S.path.length - 1];
    if (!p || Math.hypot(S.x - p[0], S.y - p[1]) > 14) S.path.push([Math.round(S.x), Math.round(S.y)]);
    saveAcc += dt; if (saveAcc > 5000) { saveAcc = 0; if (!S.talking) save(); }
  }
  $('player').classList.toggle('walking', moving);
  $('player').style.transform = 'translate(' + (S.x - 40) + 'px,' + (S.y - 46) + 'px)';
  if (S.started && !S.over) {
    const n = S.talking ? null : near();
    NODES.forEach(x => {
      const el = $('tag-' + x.id), on = !!n && n.id === x.id;
      el.classList.toggle('on', on);
      if (on) el.innerHTML = '<b>' + CAST[x.id].name + '</b><i>E</i>' + (S.spoke[x.id] ? '<s>✓</s>' : '');
    });
    const ch = (!n && !S.talking) ? nearChore() : -1, dg = (!n && !S.talking && ch < 0 && nearDog());
    if (dg) { $('choreTag').hidden = false; $('choreTag').style.transform = 'translate(' + S.dog.x + 'px,' + (S.dog.y - 62) + 'px) translate(-50%,-100%)'; $('choreTag').textContent = 'E · Play with Vàng'; }
    else $('choreTag').hidden = ch < 0;
    if (ch >= 0) { $('choreTag').style.transform = 'translate(' + SPOTS[ch][0] + 'px,' + (SPOTS[ch][1] - 30) + 'px) translate(-50%,-100%)'; $('choreTag').textContent = 'E · ' + REFU[ch][0]; }
    if (n && !S.hintShown) { S.hintShown = true; toast('Press E to greet ' + CAST[n.id].name, 3200); }
    $('clock').textContent = clockOf(S.mins);
    $('left').textContent = (1440 - S.mins) + ' min to giao thừa';
    const rn = roomAt(S.x, S.y);
    $('room').textContent = rn;
    if (rn !== lastRoom) { lastRoom = rn; document.querySelectorAll('.sign').forEach(e => e.classList.toggle('here', e.dataset.room === rn)); }
    $('lixi').textContent = S.envelopes;
  }
  if (S.started && (++frame % 8 === 0)) {
    const a = ROS.getBoundingClientRect(), p = $('player').getBoundingClientRect();
    ROS.classList.toggle('dim', !ROS.hidden && p.right > a.left - 20 && p.left < a.right + 20 && p.bottom > a.top - 20 && p.top < a.bottom + 20);
    if (!S.over) AMB.update(S.x, S.y, roomAt(S.x, S.y), false, !!S.talking);
  }
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
fit();

// ============ the end of the night ============
$('endBtn').hidden = true;
const AN = [
  { t: 'Thắp hương', en: 'Light the incense',
    vi: 'Người đi trước, mình đến sau.', ven: 'Those who went before; we come after.',
    body: 'Before anyone living is thanked, the dead are greeted. The ancestors are told that the family is home, and that the year is turning. In this house respect is an order: who came first, who carries whom.',
    art: '<svg viewBox="0 0 320 150" xmlns="http://www.w3.org/2000/svg"><rect width="320" height="150" fill="#2A211A"/><rect x="110" y="104" width="100" height="34" rx="5" fill="#7A3B22" stroke="#4A4034" stroke-width="2"/><ellipse cx="160" cy="104" rx="50" ry="9" fill="#9A5A32" stroke="#4A4034" stroke-width="2"/><g stroke="#C9A25E" stroke-width="3" stroke-linecap="round"><path d="M146 104V58"/><path d="M160 104V48"/><path d="M174 104V60"/></g><g fill="#E8663A"><circle cx="146" cy="57" r="3"/><circle cx="160" cy="47" r="3"/><circle cx="174" cy="59" r="3"/></g><g fill="none" stroke="#D9CBB4" stroke-width="2" opacity=".6" stroke-linecap="round"><path d="M146 52C138 40 156 32 146 18"/><path d="M160 42C152 30 170 22 160 8"/><path d="M174 54C166 42 184 34 174 20"/></g></svg>' },
  { t: 'Kính trên nhường dưới', en: 'Respect upward, give way downward',
    vi: 'Con chào bà. Cháu chào chú.', ven: 'Every greeting names who you are to them.',
    body: 'You bow your head, use both hands, and speak to elders before anyone else. The pronoun you choose is the respect: it says where you stand in the family, and it is why a single “you” never exists here. It is also why, abroad, you keep losing your place.',
    art: '<svg viewBox="0 0 320 150" xmlns="http://www.w3.org/2000/svg"><rect width="320" height="150" fill="#2A211A"/><ellipse cx="100" cy="132" rx="46" ry="7" fill="#000" opacity=".3"/><ellipse cx="220" cy="132" rx="38" ry="7" fill="#000" opacity=".3"/><g stroke="#4A4034" stroke-width="2"><path d="M70 130V70C70 56 130 56 130 70V130Z" fill="#B24A33"/><circle cx="102" cy="50" r="16" fill="#E9CDB0"/><path d="M86 46C88 30 116 30 118 46C108 40 96 40 86 46Z" fill="#6E6A66"/><path d="M196 130V92C196 82 244 82 244 92V130Z" fill="#3E6B5C"/><circle cx="224" cy="76" r="13" fill="#E9CDB0" transform="rotate(25 224 76)"/><path d="M212 72C216 60 236 62 238 72C230 68 220 68 212 72Z" fill="#2B2420"/></g><path d="M156 100C170 92 184 92 196 100" fill="none" stroke="#C9A25E" stroke-width="2" stroke-dasharray="4 5"/></svg>' },
  { t: 'Thương', en: 'Love, said sideways',
    vi: 'Ăn cơm chưa con?', ven: 'Have you eaten yet? This is how it is said.',
    body: 'Nobody here said “I love you” tonight. They filled your bowl, pressed a red envelope into your hand, asked if you were cold, asked if you had eaten. Love is shown through what is done for you, and it is expected that you will learn to read it. Now see what the night held.',
    art: '<svg viewBox="0 0 320 150" xmlns="http://www.w3.org/2000/svg"><rect width="320" height="150" fill="#2A211A"/><ellipse cx="110" cy="124" rx="52" ry="8" fill="#000" opacity=".3"/><path d="M70 82H150C150 112 134 126 110 126C86 126 70 112 70 82Z" fill="#E8E0D0" stroke="#4A4034" stroke-width="2"/><path d="M76 82C84 56 136 56 144 82Z" fill="#F4EFE4" stroke="#4A4034" stroke-width="2"/><g stroke="#4A4034" stroke-width="3" stroke-linecap="round"><path d="M122 30L144 86"/><path d="M132 28L152 80"/></g><g transform="rotate(-8 230 74)"><rect x="198" y="40" width="64" height="86" rx="4" fill="#C23A2B" stroke="#4A4034" stroke-width="2"/><path d="M198 40L230 72L262 40" fill="none" stroke="#E3B65A" stroke-width="2"/><circle cx="230" cy="86" r="10" fill="none" stroke="#E3B65A" stroke-width="2"/></g></svg>' }
];
let ANI = 0;
function showAltarNarr() {
  ANI = 0; $('altarNarr').hidden = false; renderAN();
}
function renderAN() {
  const p = AN[ANI];
  $('anArt').innerHTML = p.art; $('anT').textContent = p.t; $('anEn').textContent = p.en;
  $('anVi').textContent = p.vi; $('anVen').textContent = p.ven; $('anBody').textContent = p.body;
  $('anDots').innerHTML = AN.map((_, i) => '<i' + (i === ANI ? ' class="on"' : '') + '></i>').join('');
  $('anGo').innerHTML = ANI < AN.length - 1 ? 'Tiếp <small>Next</small>' : 'Giao thừa <small>Midnight</small>';
}
$('anGo').onclick = () => {
  if (ANI < AN.length - 1) { ANI++; renderAN(); }
  else { $('altarNarr').hidden = true; endNight(); }
};
let ENDKEY = null;
function metrics() {
  return { spoke: ORDER.filter(k => S.spoke[k]).length, stayed: Object.keys(S.stayedWith).filter(k => S.stayedWith[k]).length,
    stayedWith: S.stayedWith };
}
function endNight() {
  if (S.over || !S.started) return;
  S.over = true; S.talking = null; CAM = null;
  $('panel').hidden = true; $('hud').hidden = true; $('roster').hidden = true; $('refuse').hidden = true;
  clearTimeout(toastT); $('toast').classList.remove('on'); $('toast').hidden = true;
  $('choreTag').hidden = true;
  fit(); setWash(); save && store.del(KEY);
  AMB.midnight();
  $('clock').textContent = '00:00';
  $('mnArt').innerHTML = ART.midnight;
  $('midnight').hidden = false;
}
$('mnGo').onclick = () => { $('midnight').hidden = true; buildSelvesCard(); $('cardSelves').hidden = false; };

// --- card one: the four selves, as a diagram
function buildSelvesCard() {
  const groups = {};
  ORDER.forEach(k => { const s = SELFMAP[k]; (groups[s] = groups[s] || []).push(CAST[k].name); });
  const POS = { 'con': [350, 74], 'cháu': [552, 212], 'em': [350, 350], 'chị': [148, 212] };
  let svg = '<svg viewBox="0 0 700 424" role="img" aria-label="The four ways you were addressed tonight">';
  SELVES.forEach(s => {
    const [x, y] = POS[s], lit = !!S.selves[s];
    const dx = x - 350, dy = y - 212, len = Math.hypot(dx, dy), ux = dx / len, uy = dy / len;
    svg += '<line x1="' + (350 + ux * 46) + '" y1="' + (212 + uy * 46) + '" x2="' + (x - ux * 42) + '" y2="' + (y - uy * 42) +
      '" class="arm' + (lit ? ' lit' : '') + '"/>';
  });
  svg += '<circle cx="350" cy="212" r="42" class="hub"/><text x="350" y="219" class="hubt">?</text>';
  SELVES.forEach(s => {
    const [x, y] = POS[s], lit = !!S.selves[s];
    svg += '<g class="self' + (lit ? ' lit' : '') + '">' +
      '<text x="' + x + '" y="' + y + '" class="w">' + s + '</text>' +
      '<text x="' + x + '" y="' + (y + 20) + '" class="who">' + (groups[s] || []).join(' · ') + '</text></g>';
  });
  svg += '</svg>';
  $('selvesSvg').innerHTML = svg;
  const n = SELVES.filter(s => S.selves[s]).length;
  $('selvesCount').innerHTML = '<b>' + n + '</b> / ' + SELVES.length;
}
$('svGo').onclick = () => { $('cardSelves').hidden = true; $('cardWords').hidden = false; buildWordsCard(); };

// --- card two: everything that was said, and the word that was not
const CARE = /^(Ăn|Ngồi)|chăn|mền|rét|lạnh|gầy|ốm|nóng|Nóng|ngâm/;
function buildWordsCard() {
  const lines = [];
  Object.values(CAST).forEach(c => c.beats.forEach(b => { if (b.vi && b.vi !== '…' && b.vi[0] !== '(') lines.push(b); }));
  const box = $('wordField'); box.innerHTML = '';
  const W = box.clientWidth || 860, H = box.clientHeight || 440;
  const hole = { x: W / 2 - 118, y: H / 2 - 66, w: 236, h: 132 };
  const NR = 9, rh = H / NR;
  // row packing, with the middle left open for the word that was never said
  const segs = [];
  for (let r = 0; r < NR; r++) {
    const y0 = r * rh, y1 = y0 + rh, inHole = y1 > hole.y && y0 < hole.y + hole.h;
    if (inHole) { segs.push({ r, x0: 8, x1: hole.x - 8, items: [], used: 0 }, { r, x0: hole.x + hole.w + 8, x1: W - 8, items: [], used: 0 }); }
    else segs.push({ r, x0: 8, x1: W - 8, items: [], used: 0 });
  }
  const items = lines.map(b => {
    const en = b.en.replace(/^\(|\)$/g, '');
    const fs = 12.5 + hash('f' + b.vi) * 2.5;
    return { b, en, fs, w: Math.min(Math.max(b.vi.length * fs * 0.53 + 8, 112), 218) };
  }).sort((a, b) => b.w - a.w);
  items.forEach(it => {
    let best = null;
    segs.forEach(sg => { const free = (sg.x1 - sg.x0) - sg.used; if (free >= it.w + 12 && (!best || free > (best.x1 - best.x0) - best.used)) best = sg; });
    if (best) { best.items.push(it); best.used += it.w + 12; }
  });
  segs.forEach(sg => {
    const k = sg.items.length; if (!k) return;
    sg.items.sort((a, b) => hash('o' + a.b.vi) - hash('o' + b.b.vi));
    const gap = ((sg.x1 - sg.x0) - sg.items.reduce((t, i) => t + i.w, 0)) / (k + 1);
    let x = sg.x0 + gap;
    sg.items.forEach(it => {
      const b = it.b, el = document.createElement('div');
      el.className = 'wf' + ((b.ask || CARE.test(b.vi)) ? ' care' : '');
      el.style.left = x + 'px'; el.style.top = (sg.r * rh + (rh - 40) / 2 + (hash('y' + b.vi) - 0.5) * 8) + 'px';
      el.style.width = it.w + 'px';
      el.style.rotate = ((hash('r' + b.vi) - 0.5) * 7) + 'deg';
      el.style.setProperty('--dx', ((hash('dx' + b.vi) - 0.5) * 9) + 'px'); el.style.setProperty('--dy', ((hash('dy' + b.vi) - 0.5) * 9) + 'px');
      el.style.animationDelay = (hash('d' + b.vi) * 1.6) + 's,' + (hash('e' + b.vi) * 4) + 's';
      el.innerHTML = '<span lang="vi" style="font-size:' + it.fs.toFixed(1) + 'px">' + esc(b.vi) + '</span><small>' + esc(it.en) + '</small>';
      box.appendChild(el);
      x += it.w + gap;
    });
  });
  const n = Object.keys(S.asked || {}).length;
  $('tAsk').innerHTML = n + '<small style="font-size:18px;opacity:.6"> / 7</small>';
}
$('wfGo').onclick = () => {
  $('cardWords').hidden = true;
  const m = metrics(); ENDKEY = pickEnding(m);
  const f = endingsFound(), isNew = !f[ENDKEY]; f[ENDKEY] = true; store.set(EKEY, f);
  const card = (k, cls) => '<div class="ecard ' + cls + '"><div class="ea">' + ART[k] + '</div><div class="et"><b lang="vi">' + ENDINGS[k].vi + '</b><i>' + ENDINGS[k].en + '</i></div></div>';
  $('endBig').innerHTML = card(ENDKEY, 'big' + (isNew ? ' new' : ''));
  $('endLine').textContent = ENDINGS[ENDKEY].line;
  $('endDeck').innerHTML = Object.keys(ENDINGS).map(k => f[k]
    ? card(k, k === ENDKEY ? 'here' : '')
    : '<div class="ecard locked"><div class="ea">?</div><div class="et"><b>&nbsp;</b><i>not found yet</i></div></div>').join('');
  const n = Object.keys(ENDINGS).filter(k => f[k]).length;
  $('endFound').textContent = n + ' / ' + Object.keys(ENDINGS).length + ' cards collected';
  $('cardEnd').hidden = false;
};
$('ceGo').onclick = () => {
  $('cardEnd').hidden = true;
  const dg = S.dog.follow;
  $('lvArt').innerHTML = dg ? ART.leaveDog : ART.leave;
  $('lvDog').textContent = dg ? 'Vàng walks you to the door and sits down. Dogs do not understand airports.'
    : (S.dog.pats ? 'Vàng stays in the courtyard, wanting more.' : 'Vàng watches from the courtyard. You never played with him.');
  $('leave').hidden = false; setTimeout(() => $('lvGo').focus(), 100);
};
$('lvGo').onclick = () => {
  $('leave').hidden = true;
  $('mornArt').innerHTML = S.dog.follow ? ART.morningDog : ART.morning;
  $('mornName').textContent = CAST.me.name;
  $('mornVi').textContent = S.dia === 'nam' ? 'Ăn dọc đường nghen con.' : 'Ăn dọc đường nghe con.';
  $('morning').hidden = false; setTimeout(() => $('mornGo').focus(), 100);
};

// --- morning, and the gate
$('mornGo').onclick = () => { $('morning').hidden = true; document.body.classList.add('blackout'); $('gate').hidden = false; setTimeout(runAfter, 2800); };

// --- the house without you
function runAfter() {
  $('gate').hidden = true; $('after').hidden = false;
  const lines = DIALECTS[S.dia].after, box = $('afterLines');
  box.innerHTML = ''; let i = 0;
  (function next() {
    if (i >= lines.length) { setTimeout(() => { $('after').hidden = true; $('lastArt').innerHTML = ART.bowl; $('last').hidden = false; }, 2600); return; }
    const n = i, [who, say] = lines[i++];
    const d = document.createElement('p');
    d.className = 'al';
    d.innerHTML = '<b>' + esc(who) + '<i>' + esc(AFTER_WHO[who] || '') + '</i></b>' +
      '<span><span lang="vi">' + esc(say) + '</span><small>' + esc(AFTER_EN[n] || '') + '</small></span>';
    box.appendChild(d);
    while (box.children.length > 3) box.removeChild(box.firstChild);
    setTimeout(() => d.classList.add('en'), 1100);
    setTimeout(next, say === '…' || say === '(cười)' ? 2100 : 3100 + say.length * 26);
  })();
}
$('again').onclick = () => location.reload();
