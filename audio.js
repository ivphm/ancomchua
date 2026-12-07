// Ambient sound. The room itself - tone, kitchen, courtyard, firecrackers, the midnight bell - is
// still synthesised in the browser from nothing. The music is the one borrowed thing: a recorded
// traditional Vietnamese track in audio/music.mp3, playing in the house the way a Tet programme
// would, louder in the front room and pulled back while someone is speaking to you.
// The synthesiser that used to play that programme (sing/bau/tranh/voice/applause/mc below) is kept
// but no longer started; delete it if the recording is staying.
const AMB = (() => {
  let ctx = null, master, flat, analyser, on = true, started = false;
  let MUS = null, musVol = 0, musWant = 0;        // the recorded track, mixed outside WebAudio
                                                  // so it also works from file://
  const L = {};            // layer gains
  const TV = { x: 382, y: 196 }, KIT = { x: 800, y: 110 };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const rnd = (a, b) => a + Math.random() * (b - a);
  const SC = [0, 2, 5, 7, 9];                       // pentatonic, the dân ca line
  const hz = (deg, oct) => 146.83 * Math.pow(2, (SC[((deg % 5) + 5) % 5] + 12 * (oct + Math.floor(deg / 5))) / 12);

  function noise(kind, at) {
    const n = ctx.sampleRate * 3, b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0);
    let last = 0;
    for (let i = 0; i < n; i++) {
      const w = Math.random() * 2 - 1;
      if (kind === 'brown') { last = (last + 0.02 * w) / 1.02; d[i] = last * 3.5; } else d[i] = w;
    }
    const s = ctx.createBufferSource(); s.buffer = b; s.loop = true; s.start(at || 0); return s;
  }
  function chain(src, nodes, out) { let p = src; nodes.forEach(n => { p.connect(n); p = n; }); p.connect(out); return p; }
  function biq(type, f, q) { const b = ctx.createBiquadFilter(); b.type = type; b.frequency.value = f; if (q) b.Q.value = q; return b; }
  function gain(v) { const g = ctx.createGain(); g.gain.value = v; return g; }

  function build() {
    master = gain(0.9); flat = biq('lowpass', 18000, 0.5);
    analyser = ctx.createAnalyser(); analyser.fftSize = 1024;
    flat.connect(master); master.connect(analyser); master.connect(ctx.destination);
    // room tone
    L.room = gain(0.05); chain(noise('brown'), [biq('lowpass', 180)], L.room); L.room.connect(flat);
    // TV bus
    L.tv = gain(0); L.tvLP = biq('lowpass', 700, 0.7);
    L.tvIn = gain(1);
    const hp = biq('highpass', 240); L.tvIn.connect(hp); hp.connect(L.tvLP); L.tvLP.connect(L.tv); L.tv.connect(flat);
    // a quiet ensemble drone on the tonic and its fifth, the way a Vietnamese ensemble sits under a singer
    [73.4, 110].forEach((f, i) => {
      const o = ctx.createOscillator(); o.type = 'triangle'; o.frequency.value = f * (1 + (i - 1) * 0.002);
      const g = gain(0.014), lp = biq('lowpass', 340); o.connect(lp); lp.connect(g); g.connect(L.tvIn); o.start();
    });
    // kitchen
    L.kit = gain(0); L.kitLP = biq('lowpass', 900);
    const sz = gain(0.05); chain(noise('white'), [biq('highpass', 4200)], sz);
    const lfo = ctx.createOscillator(); lfo.frequency.value = 0.35; const lg = gain(0.025); lfo.connect(lg); lg.connect(sz.gain); lfo.start();
    sz.connect(L.kitLP); L.kitLP.connect(L.kit); L.kit.connect(flat);
    // courtyard
    L.yard = gain(0); L.yardLP = biq('lowpass', 600); L.yardLP.connect(L.yard); L.yard.connect(flat);
    L.wind = gain(0.018); chain(noise('white'), [biq('bandpass', 420, 0.6)], L.wind); L.wind.connect(flat);
    // the recording stands in for the programme the synthesiser used to play
    try {
      MUS = new Audio('audio/music.mp3');
      MUS.loop = true; MUS.preload = 'auto'; MUS.volume = 0; MUS.muted = !on;
      const go = () => MUS && MUS.play().catch(() => {});
      go(); MUS.addEventListener('canplay', go, { once: true });
    } catch (e) { MUS = null; }
    started = true;
    clink(); crackers();
  }

  // ---- the show: a Tết programme two rooms away.
  // What makes it sound Vietnamese is not the scale (plenty of music is pentatonic) but the
  // ornaments: đàn bầu slides into and out of every note, đàn tranh is struck then pushed sharp
  // (nhấn), and phrases are punctuated by a wooden phách and a trống rather than a backbeat.
  const OUT = () => L.tvIn;

  // đàn bầu, the monochord: one string, pure tone, and no note ever arrives straight
  function bau(f, t, dur) {
    const o = ctx.createOscillator(), h = ctx.createOscillator();
    o.type = h.type = 'sine';
    const up = Math.random() < 0.55, from = f * (up ? 0.84 : 1.19), tail = Math.random() < 0.5;
    [[o, 1], [h, 2]].forEach(([n, m]) => {
      n.frequency.setValueAtTime(from * m, t);
      n.frequency.exponentialRampToValueAtTime(f * m, t + Math.min(0.24, dur * 0.4));
      if (tail) {                                   // and bends away again as it dies
        n.frequency.setValueAtTime(f * m, t + dur * 0.68);
        n.frequency.exponentialRampToValueAtTime(f * m * 1.11, t + dur);
      }
    });
    const vib = ctx.createOscillator(); vib.frequency.value = 5.4;
    const vg = gain(0); vg.gain.setValueAtTime(0, t); vg.gain.linearRampToValueAtTime(f * 0.02, t + dur * 0.6);
    vib.connect(vg); vg.connect(o.frequency);
    const g = gain(0);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.09, t + 0.05);
    g.gain.exponentialRampToValueAtTime(0.0006, t + dur);
    const hg = gain(0.22); h.connect(hg); hg.connect(g); o.connect(g); g.connect(OUT());
    [o, h, vib].forEach(n => { n.start(t); n.stop(t + dur + 0.05); });
  }

  // đàn tranh, the zither: struck, then the player presses the string behind the bridge
  function tranh(f, t, dur, orn) {
    const o = ctx.createOscillator(); o.type = 'triangle';
    o.frequency.setValueAtTime(f, t);
    if (orn) { o.frequency.setValueAtTime(f, t + 0.07); o.frequency.linearRampToValueAtTime(f * 1.055, t + 0.22); }
    const g = gain(0); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.07, t + 0.004);
    g.gain.exponentialRampToValueAtTime(0.0006, t + dur);
    const lp = biq('lowpass', 3200); o.connect(lp); lp.connect(g); g.connect(OUT());
    o.start(t); o.stop(t + dur + 0.05);
  }
  const roll = (f, t, dur) => { for (let s = 0; s < dur - 0.05; s += 0.065) tranh(f, t + s, 0.19, false); };

  // đàn nhị, the two-string fiddle: bowed, always a little late to the pitch
  function nhi(f, t, dur) {
    const o = ctx.createOscillator(); o.type = 'sawtooth';
    o.frequency.setValueAtTime(f * 0.965, t); o.frequency.exponentialRampToValueAtTime(f, t + 0.14);
    const vib = ctx.createOscillator(); vib.frequency.value = 6.2;
    const vg = gain(0); vg.gain.setValueAtTime(0, t); vg.gain.linearRampToValueAtTime(f * 0.015, t + 0.3);
    vib.connect(vg); vg.connect(o.frequency);
    const bp = biq('bandpass', 1300, 2.2), g = gain(0);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.04, t + 0.14);
    g.gain.setValueAtTime(0.04, t + dur * 0.72); g.gain.linearRampToValueAtTime(0, t + dur);
    o.connect(bp); bp.connect(g); g.connect(OUT());
    [o, vib].forEach(n => { n.start(t); n.stop(t + dur + 0.05); });
  }

  // phách: a dry wooden clack that marks the end of a phrase
  function phach(t, vol) {
    const n = noise('white', t); n.stop(t + 0.07);
    const g = gain(0); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0004, t + 0.05);
    chain(n, [biq('bandpass', 2300, 2.6)], g); g.connect(OUT());
  }
  // trống: the drum under the phrase
  function trong(t, vol) {
    const o = ctx.createOscillator();
    o.frequency.setValueAtTime(168, t); o.frequency.exponentialRampToValueAtTime(56, t + 0.17);
    const g = gain(vol); g.gain.exponentialRampToValueAtTime(0.0005, t + 0.3);
    o.connect(g); g.connect(OUT()); o.start(t); o.stop(t + 0.36);
    const n = noise('white', t); n.stop(t + 0.08);
    const ng = gain(vol * 0.45); ng.gain.exponentialRampToValueAtTime(0.0004, t + 0.06);
    chain(n, [biq('bandpass', 1100, 1.2)], ng); ng.connect(OUT());
  }

  // the singer: Vietnamese is tonal, so a sung line slides between pitches rather than stepping
  function voice(f, t, dur, prev) {
    const o = ctx.createOscillator(); o.type = 'sawtooth';
    o.frequency.setValueAtTime((prev || f * 0.89) * 2, t);
    o.frequency.exponentialRampToValueAtTime(f * 2, t + Math.min(0.13, dur * 0.3));
    if (Math.random() < 0.4) {                      // a falling tone on the way out
      o.frequency.setValueAtTime(f * 2, t + dur * 0.75);
      o.frequency.exponentialRampToValueAtTime(f * 1.78, t + dur);
    }
    const vib = ctx.createOscillator(); vib.frequency.value = 5.1;
    const vg = gain(0); vg.gain.setValueAtTime(0, t); vg.gain.linearRampToValueAtTime(f * 0.026, t + dur * 0.5);
    vib.connect(vg); vg.connect(o.frequency);
    const f1 = biq('bandpass', 760, 5), f2 = biq('bandpass', 1180, 6), g = gain(0);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.075, t + 0.09);
    g.gain.setValueAtTime(0.075, t + dur * 0.7); g.gain.linearRampToValueAtTime(0, t + dur);
    o.connect(f1); o.connect(f2); f1.connect(g); f2.connect(g); g.connect(OUT());
    [o, vib].forEach(n => { n.start(t); n.stop(t + dur + 0.05); });
  }

  // phrases rather than a random walk: each one arcs and settles, the way a sung line does
  const PHRASES = [
    [0, 1, 2, 4, 2], [4, 2, 1, 0], [0, 2, 4, 5, 4], [2, 1, 0, -1, 0],
    [4, 5, 7, 5, 4, 2], [0, 2, 1, 4, 2, 0], [2, 4, 5, 4, 2, 1, 0]
  ];
  let anchor = 0;
  function sing() {
    if (!ctx) return;
    let t = ctx.currentTime + 0.1;
    const ph = PHRASES[Math.floor(Math.random() * PHRASES.length)];
    anchor = clamp(anchor + [-2, 0, 0, 2][Math.floor(Math.random() * 4)], -2, 3);
    const beat = rnd(0.42, 0.56), sung = Math.random() < 0.6;
    trong(t, 0.055);
    let prev = null;
    ph.forEach((d, i) => {
      const deg = anchor + d, last = i === ph.length - 1;
      const f = hz(deg, 1), dur = beat * (last ? rnd(2.2, 3.2) : (Math.random() < 0.25 ? 2 : 1));
      if (last || (dur > beat * 1.5 && Math.random() < 0.7)) bau(f, t, dur * 0.96);
      else tranh(f, t, dur * 1.25, Math.random() < 0.45);
      if (sung) voice(f, t, dur * 0.94, prev);
      if (!last && Math.random() < 0.35) tranh(hz(deg + 2, 1), t + dur * 0.5, beat * 0.8, false);
      if (last) { roll(hz(anchor, 0), t, dur * 0.7); nhi(hz(anchor + 4, 0), t, dur * 0.9); }
      if (i === Math.floor(ph.length / 2)) phach(t, 0.05);
      prev = f; t += dur;
    });
    phach(t - 0.04, 0.07); trong(t - 0.04, 0.04);
    setTimeout(sing, (t - ctx.currentTime + rnd(1.2, 3.4)) * 1000);
  }
  function applause() {
    if (!ctx) return;
    const t = ctx.currentTime + 0.05, dur = rnd(2.2, 3.6);
    const g = gain(0); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.1, t + 0.3);
    for (let s = 0.3; s < dur; s += 0.06) g.gain.setValueAtTime(0.06 + Math.random() * 0.06, t + s);
    g.gain.linearRampToValueAtTime(0, t + dur);
    const n = noise('white'); n.stop(t + dur + 0.1);
    chain(n, [biq('bandpass', 2600, 0.6)], g); g.connect(L.tvIn);
    setTimeout(applause, rnd(22000, 40000));
  }
  function mc() {                                     // an announcer, never intelligible
    if (!ctx) return;
    const t = ctx.currentTime + 0.05, dur = rnd(2.2, 4.5), n = noise('white'); n.stop(t + dur + 0.1);
    const g = gain(0), f1 = biq('bandpass', 650, 4), f2 = biq('bandpass', 1700, 5);
    n.connect(f1); n.connect(f2); f1.connect(g); f2.connect(g); g.connect(L.tvIn);
    for (let s = 0; s < dur; s += 0.19) g.gain.setValueAtTime(Math.random() < 0.22 ? 0.0 : rnd(0.05, 0.14), t + s);
    g.gain.setValueAtTime(0, t + dur);
    setTimeout(mc, rnd(14000, 26000));
  }
  function clink() {
    if (!ctx) return;
    const t = ctx.currentTime + 0.05;
    [2750, 3320].forEach((f, i) => {
      const o = ctx.createOscillator(); o.frequency.value = f; const g = gain(0);
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.05, t + 0.003); g.gain.exponentialRampToValueAtTime(0.0005, t + 0.35 + i * 0.1);
      o.connect(g); g.connect(L.kitLP); o.start(t); o.stop(t + 0.7);
    });
    setTimeout(clink, rnd(3500, 9000));
  }
  function pop(dest, vol) {
    const t = ctx.currentTime;
    const n = noise('white'); n.stop(t + 0.08);
    const g = gain(0); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0005, t + 0.06);
    chain(n, [biq('lowpass', 2400)], g); g.connect(dest);
    const th = ctx.createOscillator(); th.frequency.setValueAtTime(110, t); th.frequency.exponentialRampToValueAtTime(40, t + 0.12);
    const tg = gain(vol * 0.8); tg.gain.exponentialRampToValueAtTime(0.0005, t + 0.14); th.connect(tg); tg.connect(dest); th.start(t); th.stop(t + 0.2);
  }
  function crackers() {
    if (!ctx) return;
    const n = 3 + Math.floor(Math.random() * 6);
    for (let i = 0; i < n; i++) setTimeout(() => ctx && pop(L.yardLP, rnd(0.08, 0.22)), i * rnd(60, 200));
    setTimeout(crackers, rnd(7000, 15000));
  }

  // ---- one-offs
  function bell() {
    if (!ctx || !on) return; const t = ctx.currentTime;
    [880, 1318, 1760].forEach((f, i) => {
      const o = ctx.createOscillator(); o.frequency.value = f; const g = gain(0);
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.09 / (i + 1), t + 0.01); g.gain.exponentialRampToValueAtTime(0.0004, t + 3.2 - i * 0.6);
      o.connect(g); g.connect(master); o.start(t); o.stop(t + 3.4);
    });
  }
  function rustle() {
    if (!ctx || !on) return; const t = ctx.currentTime, n = noise('white'); n.stop(t + 0.3);
    const g = gain(0); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.07, t + 0.04); g.gain.exponentialRampToValueAtTime(0.0005, t + 0.25);
    chain(n, [biq('bandpass', 4000, 0.8)], g); g.connect(master);
    const o = ctx.createOscillator(); o.frequency.value = 2093; const og = gain(0);
    og.gain.setValueAtTime(0, t + 0.18); og.gain.linearRampToValueAtTime(0.05, t + 0.185); og.gain.exponentialRampToValueAtTime(0.0004, t + 0.9);
    o.connect(og); og.connect(master); o.start(t + 0.18); o.stop(t + 1);
  }
  function tick() {
    if (!ctx || !on) return; const t = ctx.currentTime, o = ctx.createOscillator(); o.type = 'sine';
    o.frequency.setValueAtTime(520, t); o.frequency.exponentialRampToValueAtTime(300, t + 0.05);
    const g = gain(0.05); g.gain.exponentialRampToValueAtTime(0.0004, t + 0.07); o.connect(g); g.connect(master); o.start(t); o.stop(t + 0.1);
  }
  function duckMusic(to, ms) {
    if (!MUS) return;
    const from = MUS.volume, t0 = performance.now();
    const step = () => {
      const k = Math.min(1, (performance.now() - t0) / ms);
      MUS.volume = Math.max(0, Math.min(1, from + (to - from) * k));
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
  function midnight() {
    duckMusic(0.22, 1400);
    if (!ctx || !on) return;
    for (let i = 0; i < 40; i++) setTimeout(() => ctx && pop(master, rnd(0.1, 0.3)), i * rnd(70, 190));
    setTimeout(bell, 600); setTimeout(bell, 2200);
  }

  // ---- control
  function start() {
    try {
      if (!ctx) { ctx = new (window.AudioContext || window.webkitAudioContext)(); build(); }
      if (ctx.state === 'suspended') ctx.resume();
    } catch (e) { ctx = null; }
  }
  function setOn(v) {
    on = v;
    if (ctx && master) master.gain.setTargetAtTime(v ? 0.9 : 0, ctx.currentTime, 0.12);
    if (MUS) { MUS.muted = !v; if (v) MUS.play().catch(() => {}); }
  }
  function update(x, y, room, sub, talking) {
    if (!ctx || !started) return;
    const t = ctx.currentTime, k = 0.25;
    const dTV = Math.hypot(x - TV.x, y - TV.y), inK = room === 'Phòng khách';
    L.tv.gain.setTargetAtTime(Math.pow(clamp(1 - dTV / 760, 0.04, 1), 1.5) * (inK ? 1 : 0.5) * 2.2, t, k);
    L.tvLP.frequency.setTargetAtTime(inK ? 3400 : 650, t, k);
    const dK = Math.hypot(x - KIT.x, y - KIT.y), inB = room === 'Bếp';
    L.kit.gain.setTargetAtTime(Math.pow(clamp(1 - dK / 620, 0, 1), 1.4) * 1.6, t, k);
    L.kitLP.frequency.setTargetAtTime(inB ? 9000 : 800, t, k);
    // the music is loudest in the front room and steps back while someone is talking to you
    musWant = (talking ? 0.16 : (room === 'Phòng khách' ? 0.52 : (room === 'Bếp' || room === 'Buồng' ? 0.3 : 0.38)));
    if (MUS) { musVol += (musWant - musVol) * 0.22; MUS.volume = Math.max(0, Math.min(1, musVol)); }
    const inYard = y > 470 || room === 'Hiên';
    L.yard.gain.setTargetAtTime(inYard ? 1.4 : 0.35, t, k);
    L.yardLP.frequency.setTargetAtTime(inYard ? 2600 : 520, t, k);
    // Intent flattens: it takes the top off the sound, and takes most of the room away while it listens
    flat.frequency.setTargetAtTime(sub ? (talking ? 1050 : 2600) : 18000, t, 0.3);
    master.gain.setTargetAtTime(on ? (sub && talking ? 0.5 : 0.9) : 0, t, 0.3);
  }
  const rms = () => {
    if (!analyser) return 0; const d = new Float32Array(analyser.fftSize); analyser.getFloatTimeDomainData(d);
    let s = 0; for (const v of d) s += v * v; return Math.sqrt(s / d.length);
  };
  return { start, update, setOn, bell, rustle, tick, midnight, rms, get on() { return on; }, get live() { return !!ctx && started; } };
})();
