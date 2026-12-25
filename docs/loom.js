/*
 * A small Jamdani loom.
 *
 * Jamdani, the figured muslin of Dhaka, is woven stitch by stitch on a counted grid, so a
 * motif is a bitmap. This file turns words into such bitmaps and weaves them on a canvas.
 * It draws the cloth in the hero, the "two cloths sewn into one" and "ending comes loose" demos, the page
 * borders and the poster.
 */
const Loom = (() => {
  const FACE = '"Anek Bangla", "Noto Sans Bengali", sans-serif';
  const COTTON = 1, ZARI = 2, FAINT = 3, ALTA = 4;
  const THREAD = {
    [COTTON]: ['#fbf8ef', '#d9d6cf'],
    [ZARI]: ['#ffc53d', '#d99a17'],
    [FAINT]: ['#6f83d8', '#5a6cc0'],
    [ALTA]: ['#ff6a4d', '#d64a30'],
  };
  const CLOTH = '#1a2a78';
  const pad = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const font = (px, weight = 700) => `${weight} ${px}px ${FACE}`;

  const ready = text => Promise.race([
    document.fonts ? document.fonts.load(font(40), text || 'শব্দ') : Promise.resolve(),
    new Promise(done => setTimeout(done, 2500)),
  ]).catch(() => {});

  /** Largest font size at which the text is at most rows tall and cols wide. */
  function fit(text, rows, cols) {
    pad.font = font(100);
    const m = pad.measureText(text);
    const tall = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent;
    return Math.floor(Math.min(rows / tall, cols / Math.max(m.width, 1)) * 100);
  }

  const widthOf = (text, px) => { pad.font = font(px); return text ? pad.measureText(text).width : 0; };

  /** Rasterises text to the thread grid. Row 0 is the top of the tallest letter. */
  function raster(text, px) {
    pad.font = font(px);
    const m = pad.measureText(text);
    const top = Math.ceil(m.actualBoundingBoxAscent);
    const w = Math.max(1, Math.ceil(m.width) + 2), h = Math.max(1, top + Math.ceil(m.actualBoundingBoxDescent));
    pad.canvas.width = w;
    pad.canvas.height = h;
    pad.font = font(px);
    pad.fillStyle = '#000';
    pad.fillText(text, 0, top);
    const data = pad.getImageData(0, 0, w, h).data;
    const cells = [];
    for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) if (data[(r * w + c) * 4 + 3] > 115) cells.push([c, r]);
    return { w, h, top, cells };
  }

  /** One raised weft stitch. Alternate rows sit half a tone darker, as twisted thread does. */
  function stitch(ctx, x, y, size, kind, row) {
    ctx.fillStyle = THREAD[kind][row & 1];
    ctx.fillRect(x + size * 0.06, y + size * 0.14, size * 0.9, size * 0.72);
  }

  /** Bare cloth: fine warp and weft over indigo. */
  function ground(ctx, x, y, w, h, size) {
    ctx.fillStyle = CLOTH;
    ctx.fillRect(x, y, w, h);
    ctx.fillStyle = 'rgba(160,178,255,.13)';
    for (let i = 0; i < w; i += size) ctx.fillRect(x + i, y, Math.max(1, size * 0.22), h);
    ctx.fillStyle = 'rgba(8,14,60,.28)';
    for (let i = 0; i < h; i += size) ctx.fillRect(x, y + i, w, Math.max(1, size * 0.22));
  }

  // --- Motifs, each a function of its position on the grid ---
  const BORDER = 11, TEETH = 7;

  /** The par: a band of stepped diamonds between two zari lines. */
  function border(r, c) {
    if (r === 0 || r === BORDER - 1) return ZARI;
    if (r === 1 || r === BORDER - 2) return 0;
    const x = Math.abs((c % 16) - 8), y = Math.abs(r - 5), d = x + y;
    if (d === 0) return ALTA;
    if (d === 2 || d === 3) return COTTON;
    if (d === 5) return ZARI;
    return x === 8 && y < 2 || x === 7 && y === 0 ? COTTON : 0;
  }

  /** Temple teeth that point from the border into the field. */
  const teeth = (r, c) => Math.abs((c % 16) - 8) <= TEETH - 1 - r && (r + c) % 2 === 0 ? COTTON : 0;

  /** The buti: small flowers scattered in a half drop. */
  function buti(r, c, stepX = 30, stepY = 22) {
    const band = Math.floor(r / stepY);
    const x = Math.abs(((c + (band % 2) * stepX / 2) % stepX) - stepX / 2), y = Math.abs((r % stepY) - stepY / 2), d = x + y;
    if (d === 0) return ZARI;
    return d === 2 || (d === 4 && x !== 0 && y !== 0) || (d === 5 && x * y === 0) ? FAINT : 0;
  }

  function sharp(canvas, w, h) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return ctx;
  }

  const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

  // --- Hero cloth: weaves any text, row by row ---
  function cloth(canvas, shuttle, opts) {
    let run = 0;

    function plan(text) {
      const w = canvas.clientWidth, size = w < 600 ? 3 : w < 1100 ? 4 : 5;
      const cols = Math.ceil(w / size);
      const left = Math.round(opts.left() / size), room = Math.round(opts.room() / size);
      const tall = w < 600 ? 34 : 42;
      const word = raster(text, fit(text, tall, room));
      const wordTop = BORDER + 6 + Math.round((tall - word.h) / 2);
      const rows = BORDER + 6 + tall + 6 + TEETH + BORDER;
      const grid = new Uint8Array(rows * cols);
      for (let r = 0; r < rows; r++) {
        const up = rows - 1 - r;
        for (let c = 0; c < cols; c++) {
          let k = 0;
          if (r < BORDER) k = border(r, c);
          else if (up < BORDER) k = border(up, c);
          else if (up < BORDER + TEETH) k = teeth(up - BORDER, c);
          else if (c > left + word.w + 6 || c < left - 6) k = buti(r - BORDER, c);
          grid[r * cols + c] = k;
        }
      }
      for (const [c, r] of word.cells) if (left + c < cols) grid[(wordTop + r) * cols + left + c] = COTTON;
      return { w, size, cols, rows, grid };
    }

    function weave(text, { instant = false, onProgress = () => {} } = {}) {
      const id = ++run, { w, size, cols, rows, grid } = plan(text);
      canvas.style.height = `${rows * size}px`;
      const ctx = sharp(canvas, w, rows * size);
      // The bare warp, waiting for its weft
      ctx.fillStyle = 'rgba(160,178,255,.2)';
      for (let c = 0; c < cols; c++) ctx.fillRect(c * size, 0, 1, rows * size);

      const pass = (r, from, to) => {
        ground(ctx, from * size, r * size, (to - from) * size, size, size);
        for (let c = from; c < to; c++) { const k = grid[r * cols + c]; if (k) stitch(ctx, c * size, r * size, size, k, r); }
      };
      if (instant || still()) {
        for (let r = 0; r < rows; r++) pass(r, 0, cols);
        shuttle.style.opacity = 0;
        onProgress(1);
        return;
      }
      const total = rows * cols, length = 3600;
      let done = 0, start = 0;
      shuttle.style.opacity = 1;
      const frame = now => {
        if (id !== run) return;
        start = start || now;
        const goal = Math.min(total, Math.floor(total * (now - start) / length));
        while (done < goal) {
          const r = Math.floor(done / cols), at = done % cols, end = Math.min(cols, at + goal - done);
          if (r % 2) pass(r, cols - end, cols - at); else pass(r, at, end);
          done += end - at;
        }
        const r = Math.min(rows - 1, Math.floor(done / cols)), across = (done % cols) / cols;
        shuttle.style.transform = `translate(${(r % 2 ? 1 - across : across) * w - 48}px, ${r * size - 8}px)`;
        onProgress(done / total);
        if (done < total) requestAnimationFrame(frame); else shuttle.style.opacity = 0;
      };
      requestAnimationFrame(frame);
    }
    return { weave };
  }

  // --- The ending comes loose ---
  /*
   * word.parts splits the tapped word where its ending starts:
   *   { t: 'ভা' }              stays
   *   { t: 'তে', keep: 'ত' }   only ত stays; the ে drawn before it goes
   *   { t: 'র', end: true }    goes
   * word.base is the headword. Whatever it has beyond the parts that stay is woven in at the end.
   */
  function dissect(word, rows, cols) {
    const full = word.parts.map(p => p.t).join('');
    const px = Math.min(fit(full, rows, cols), fit(word.base, rows, cols));
    const whole = raster(full, px), base = raster(word.base, px);
    const x0 = Math.round((cols - whole.w) / 2), b0 = Math.round((cols - base.w) / 2);
    const spans = [];
    let text = '', kept = '';
    for (const p of word.parts) {
      const from = widthOf(text, px), to = widthOf(text + p.t, px);
      if (p.end) spans.push({ from, to, end: true });
      else {
        const gone = p.keep ? widthOf(p.t, px) - widthOf(p.keep, px) : 0;
        if (gone) spans.push({ from, to: from + gone, end: true });
        spans.push({ from: from + gone, to, shift: b0 + widthOf(kept, px) - (x0 + from + gone) });
        kept += p.keep || p.t;
      }
      text += p.t;
    }
    const cells = whole.cells.map(([c, r]) => {
      const s = spans.find(s => c < s.to) || spans[spans.length - 1];
      return { c: x0 + c, r: r - whole.top, end: !!s.end, shift: s.shift || 0 };
    });
    const from = widthOf(kept, px);
    const added = base.cells.filter(([c]) => c >= from).map(([c, r]) => ({ c: b0 + c, r: r - base.top }));
    const settled = base.cells.map(([c, r]) => ({ c: b0 + c, r: r - base.top }));
    return { cells, added, settled, top: Math.max(whole.top, base.top), h: Math.max(whole.h, base.h) };
  }

  const ease = t => t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t);
  const noise = n => { const v = Math.sin(n * 127.1) * 43758.5453; return v - Math.floor(v); };

  function unraveller(canvas) {
    let run = 0, last = null;

    function show(word, { play = false, end = false, onSettle = () => {} } = {}) {
      const id = ++run;
      last = { word, end: play || end };
      const w = canvas.clientWidth, h = canvas.clientHeight, size = w < 600 ? 4 : 6;
      const cols = Math.ceil(w / size), rows = Math.ceil(h / size);
      const ctx = sharp(canvas, w, h);
      const margin = 6, d = dissect(word, Math.round(rows * 0.5), cols - margin * 2);
      for (const list of [d.cells, d.added, d.settled]) for (const p of list) p.c += margin;
      const y0 = Math.round((rows - d.h) / 2) + d.top;
      const bare = document.createElement('canvas');
      const bctx = sharp(bare, w, h);
      ground(bctx, 0, 0, w, h, size);
      const clear = () => { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(bare, 0, 0); ctx.restore(); };
      const rest = () => { clear(); for (const p of d.settled) stitch(ctx, p.c * size, (y0 + p.r) * size, size, COTTON, p.r & 1); };
      const start = () => { clear(); for (const p of d.cells) stitch(ctx, p.c * size, (y0 + p.r) * size, size, p.end ? ZARI : COTTON, p.r & 1); };

      if (play && still() || end) { rest(); onSettle(); return; }
      if (!play) { start(); return; }

      let t0 = 0;
      const frame = now => {
        if (id !== run) return;
        t0 = t0 || now;
        const t = now - t0;
        clear();
        const slide = ease((t - 1500) / 600);
        for (const p of d.cells) if (!p.end) stitch(ctx, (p.c + p.shift * slide) * size, (y0 + p.r) * size, size, COTTON, p.r & 1);
        d.cells.forEach((p, i) => {
          if (!p.end) return;
          const age = (t - 500 - noise(i) * 700) / 1000;
          if (age <= 0) { stitch(ctx, p.c * size, (y0 + p.r) * size, size, ZARI, p.r & 1); return; }
          const x = (p.c + (noise(i + 9) - 0.5) * 16 * age) * size, y = (y0 + p.r) * size + 420 * age * age + 20 * age;
          if (y > h) return;
          // A loose thread hangs longer than the stitch it came from
          ctx.strokeStyle = THREAD[ZARI][i & 1];
          ctx.lineWidth = size * 0.5;
          ctx.beginPath();
          ctx.moveTo(x, y);
          ctx.quadraticCurveTo(x + size * (1 + 3 * Math.sin(age * 9 + i)), y - size * 2 * age, x + size, y - size * (1 + 7 * age));
          ctx.stroke();
        });
        const grown = ease((t - 2000) / 500) * d.added.length;
        for (let i = 0; i < grown; i++) stitch(ctx, d.added[i].c * size, (y0 + d.added[i].r) * size, size, COTTON, d.added[i].r & 1);
        if (t < 2700) requestAnimationFrame(frame); else { rest(); onSettle(); }
      };
      requestAnimationFrame(frame);
    }
    const redraw = () => { if (last) show(last.word, { end: last.end }); };
    return { show, redraw };
  }

  // --- Two cloths sewn into one ---
  const SEAM = 2600;

  /** One half of the join: bare cloth with a word on it and a zari line along the edge that gets sewn. */
  function panel(w, h, size, text, kind, edge) {
    const canvas = document.createElement('canvas'), ctx = sharp(canvas, w, h);
    const cols = Math.ceil(w / size), rows = Math.ceil(h / size);
    ground(ctx, 0, 0, w, h, size);
    const word = raster(text, fit(text, rows * 0.55, cols - 14));
    const x = Math.round((cols - word.w) / 2), y = Math.round((rows - word.h) / 2);
    for (const [c, r] of word.cells) stitch(ctx, (x + c) * size, (y + r) * size, size, kind, r);
    const across = edge === 'left' || edge === 'right';
    for (let i = 0; i < (across ? rows : cols); i++) {
      const c = edge === 'left' ? 1 : edge === 'right' ? Math.floor(w / size) - 2 : i;
      const r = edge === 'top' ? 1 : edge === 'bottom' ? Math.floor(h / size) - 2 : i;
      stitch(ctx, c * size, r * size, size, ZARI, i);
    }
    return canvas;
  }

  /** Prepares the join of a Bangla word and its English meaning. The result draws any moment t of it, in ms. */
  function join(w, h, size, pair, stack) {
    const half = Math.round((stack ? h : w) / 2 / size) * size;
    const first = stack ? panel(w, half, size, pair.bangla, COTTON, 'bottom') : panel(half, h, size, pair.bangla, COTTON, 'right');
    const second = stack ? panel(w, h - half, size, pair.english, ZARI, 'top') : panel(w - half, h, size, pair.english, ZARI, 'left');
    const length = stack ? w : h, pitch = size * 7, count = Math.floor((length - size * 4) / pitch), reach = size * 4;

    return (ctx, t) => {
      const gap = Math.round((1 - ease(t / 800)) * Math.min(w, h) * 0.11);
      const shift = (canvas, x, y, cw, ch) => ctx.drawImage(canvas, x, y, cw, ch);
      ctx.clearRect(0, 0, w, h);
      if (stack) { shift(first, 0, -gap, w, half); shift(second, 0, half + gap, w, h - half); }
      else { shift(first, -gap, 0, half, h); shift(second, half + gap, 0, w - half, h); }

      const sewn = Math.max(0, Math.min(1, (t - 800) / (SEAM - 800))) * count;
      const point = (along, off) => stack ? [along, half + off] : [half + off, along];
      ctx.lineCap = 'round';
      ctx.strokeStyle = THREAD[ALTA][0];
      ctx.lineWidth = size * 0.95;
      const start = i => size * 3 + i * pitch;
      for (let i = 0; i < sewn; i++) {
        const part = Math.min(1, sewn - i);
        ctx.beginPath();
        ctx.moveTo(...point(start(i), -reach));
        ctx.lineTo(...point(start(i) + size * 3 * part, -reach + reach * 2 * part));
        ctx.stroke();
      }
      if (sewn <= 0 || sewn >= count) return;
      // The needle leads, trailing its thread
      const part = sewn % 1, along = start(Math.floor(sewn)) + size * 3 * part, off = -reach + reach * 2 * part;
      const eye = point(along + size * 7, off + size * 6), tip = point(along + size * 15, off + size * 13);
      ctx.lineWidth = size * 0.6;
      ctx.beginPath();
      ctx.moveTo(...point(along, off));
      ctx.quadraticCurveTo(...point(along + size * 8, off - size * 4), ...eye);
      ctx.stroke();
      ctx.strokeStyle = '#e4e8f5';
      ctx.lineWidth = size * 0.75;
      ctx.beginPath();
      ctx.moveTo(...eye);
      ctx.lineTo(...tip);
      ctx.stroke();
    };
  }

  function joiner(canvas) {
    let run = 0, last = null;

    function show(pair, { play = false, onSettle = () => {} } = {}) {
      const id = ++run;
      last = pair;
      const w = canvas.clientWidth, h = canvas.clientHeight, stack = w < 600;
      const ctx = sharp(canvas, w, h), draw = join(w, h, stack ? 3 : 4, pair, stack);
      if (!play || still()) { draw(ctx, SEAM); onSettle(); return; }
      let t0 = 0;
      const frame = now => {
        if (id !== run) return;
        t0 = t0 || now;
        draw(ctx, Math.min(SEAM, now - t0));
        if (now - t0 < SEAM) requestAnimationFrame(frame); else onSettle();
      };
      requestAnimationFrame(frame);
    }
    return { show, redraw: () => { if (last) show(last); } };
  }

  /** The border as an image, for section edges. */
  function borderImage(size = 3) {
    const c = document.createElement('canvas');
    c.width = 16 * size;
    c.height = BORDER * size;
    const ctx = c.getContext('2d');
    ground(ctx, 0, 0, c.width, c.height, size);
    for (let r = 0; r < BORDER; r++) for (let x = 0; x < 16; x++) { const k = border(r, x); if (k) stitch(ctx, x * size, r * size, size, k, r); }
    return c.toDataURL();
  }

  /** The letters and signs of a text with their code points; signs are shown on a dotted circle. */
  const letters = text => Array.from(text.normalize('NFC')).filter(ch => ch.trim()).map(ch => ({
    glyph: /\p{M}/u.test(ch) ? `◌${ch}` : ch,
    code: `U+${ch.codePointAt(0).toString(16).toUpperCase().padStart(4, '0')}`,
  }));

  /** Consonant clusters, for example ব্দ from ব + ্ + দ. */
  const conjuncts = text => [...new Set(text.normalize('NFC').match(/[\u0995-\u09b9](?:\u09cd[\u0995-\u09b9\u09af])+/g) || [])];

  return { ready, cloth, unraveller, join, joiner, borderImage, letters, conjuncts, still, fit, raster, dissect, stitch, ground, border, teeth, buti, noise, BORDER, TEETH, COTTON, ZARI, FAINT, ALTA, THREAD };
})();
