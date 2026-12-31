'use strict';
/* OpenBuild Stripe arm, simulation part 3: scene, buttons and the chart of the belt pulls. */
{
  const $ = (s) => document.querySelector(s);
  const { C, RAD, CAN, STAND, CUBES, forward, clamp } = ArmCore;
  const T = THREE, DARK = matchMedia('(prefers-color-scheme: dark)').matches;
  const setText = (el, text) => { if (el.textContent !== text) el.textContent = text; };

  let sim = new ArmCore.Simulation(), speed = 1, paused = false;

  // ------------------------------------------------------------------------------------------------ scene
  let stage, arm, can, cube, stand, knob;

  function withEdges(geometry, material, dark) {
    const m = new T.Mesh(geometry, material);
    m.castShadow = m.receiveShadow = true;
    m.add(new T.LineSegments(new T.EdgesGeometry(geometry, 30), new T.LineBasicMaterial({ color: dark, transparent: true, opacity: 0.7 })));
    return m;
  }

  /** A stand: a round top for the can, a post and a round foot. */
  function buildStand() {
    const g = new T.Group(), m = new T.MeshPhongMaterial({ color: 0xc6cbd0, specular: 0x2a3033, shininess: 34 });
    const disc = (r, z0, z1) => { const d = withEdges(new T.CylinderGeometry(r, r, z1 - z0, 56), m, 0x545b61); d.rotation.x = Math.PI / 2; d.position.z = (z0 + z1) / 2; g.add(d); };
    disc(STAND.foot, 0, 8); disc(STAND.post, 8, STAND.top - 8); disc(STAND.r, STAND.top - 8, STAND.top);
    g.position.set(STAND.x, STAND.y, 0);
    g.userData.material = m;
    return g;
  }

  /** The can stands on z = 0 of its group. */
  function buildCan() {
    const label = document.createElement('canvas'), d = label.getContext('2d');
    label.width = 1024; label.height = 600;
    d.fillStyle = '#f3e9d6'; d.fillRect(0, 0, 1024, 600);
    d.fillStyle = '#c4381f'; d.fillRect(0, 150, 1024, 300);
    d.fillStyle = '#f3e9d6'; d.font = '600 170px Barlow, "Segoe UI", sans-serif'; d.textAlign = 'center'; d.textBaseline = 'middle';
    for (const x of [171, 512, 853]) d.fillText('500 g', x, 304, 300);
    const image = new T.CanvasTexture(label), side = new T.MeshPhongMaterial({ map: image, specular: 0x222222, shininess: 40 }), end = new T.MeshPhongMaterial({ color: 0xd6dbdf, specular: 0x444444, shininess: 60 });
    image.anisotropy = 4;
    const g = new T.Group(), body = new T.Mesh(new T.CylinderGeometry(CAN.r, CAN.r, CAN.h - 8, 56, 1, true), side);
    const ring = (z0, z1, r) => { const m = new T.Mesh(new T.CylinderGeometry(r, r, z1 - z0, 56), end); m.rotation.x = Math.PI / 2; m.position.z = (z0 + z1) / 2; m.castShadow = m.receiveShadow = true; g.add(m); };
    body.rotation.x = Math.PI / 2; body.rotation.y = Math.PI; body.position.z = CAN.h / 2; body.castShadow = body.receiveShadow = true;
    g.add(body); ring(0, 4, CAN.r + 0.6); ring(CAN.h - 4, CAN.h, CAN.r + 0.6); ring(4, CAN.h - 4, CAN.r - 1);
    return g;
  }

  function buildScene(data) {
    stage = new ArmView.Stage($('#view'), '3D view of the simulated arm on its table', { dark: DARK });
    arm = new ArmView.View(data);
    stand = buildStand(); can = buildCan();
    cube = withEdges(new T.BoxGeometry(1, 1, 1), new T.MeshPhongMaterial({ color: 0x8e979d, specular: 0x333333, shininess: 40 }), 0x3c4347);
    // the red button can be pressed in the picture
    knob = new T.Mesh(new T.CylinderGeometry(23, 23, 30, 16), new T.MeshBasicMaterial());
    knob.rotation.x = Math.PI / 2; knob.position.z = 625; knob.visible = false;
    stage.scene.add(arm.root, stand, can, cube, knob);
    const el = stage.renderer.domElement, ray = new T.Raycaster();
    const hits = (e) => { const b = el.getBoundingClientRect(); ray.setFromCamera(new T.Vector2(((e.clientX - b.left) / b.width) * 2 - 1, 1 - ((e.clientY - b.top) / b.height) * 2), stage.camera); return ray.intersectObject(knob).length > 0; };
    let down = null;
    el.addEventListener('pointerdown', (e) => { down = [e.clientX, e.clientY]; });
    el.addEventListener('pointerup', (e) => { if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 5 && hits(e)) press(); down = null; });
    el.addEventListener('pointermove', (e) => $('#view').classList.toggle('button', !e.buttons && hits(e)));
    resetView();
  }
  function resetView() {
    const wide = $('#view').clientWidth / $('#view').clientHeight, k = wide < 0.8 ? 1.25 : 1;
    stage.look([850 * k, -1480 * k, 890 * k], [14, 0, wide < 0.8 ? 225 : 246]);
  }

  let lastKey = '';
  /** Copies the simulated state into the scene. */
  function showState() {
    const m = sim.machine, w = sim.world, c = w.can, size = CUBES[w.weight] || 0;
    const touch = w.touchesStand();
    $('#touch').hidden = !touch;
    const key = [...Object.values(m.j), m.width, c.x, c.y, c.z, c.lean, w.weight, touch].map((v) => (+v).toFixed(2)).join();
    if (key === lastKey) return;
    lastKey = key;
    stage.dirty = true;
    arm.pose(m.j, m.width);
    stand.userData.material.color.set(touch ? 0xd8504a : 0xc6cbd0);
    // a can that has fallen over lies on its side
    const lies = Math.min(1, Math.abs(c.lean) / 90);
    can.position.set(c.x, c.y, c.z + (c.held ? 0 : CAN.r * lies));
    can.rotation.set(0, -c.lean * RAD, c.yaw * RAD, 'ZYX');
    cube.visible = size > 0;
    if (size) {
      const g = w.claw();
      cube.position.set(g.x, g.y, g.z);
      cube.rotation.set(0, -g.tilt * RAD, g.turn * RAD, 'ZYX');
      cube.scale.setScalar(size);
    }
  }

  /** Puts the names next to the moving parts. */
  function placeTags() {
    const el = $('#tags');
    if (el.hidden) return;
    const j = sim.machine.j, t = j.turn * RAD, a = ArmCore.tiltOf(j), g = sim.world.claw(), W = $('#view').clientWidth, H = $('#view').clientHeight;
    const at = (x, y, z) => [x * Math.cos(t) - y * Math.sin(t), x * Math.sin(t) + y * Math.cos(t), z];
    const along = (u, w) => at(C.PIVOT_X + u * Math.cos(a) - w * Math.sin(a), 0, C.PIVOT_Z + j.lift_front + u * Math.sin(a) + w * Math.cos(a));
    const spots = { turn: at(-81, 97, 62), front: at(46, 60, j.lift_front + 113), rear: at(-46, -58, j.lift_rear + 113), slide: along(j.slide - 268, 44), claw: along(j.slide + 150, 48) };
    for (const tag of el.children) {
      const name = tag.dataset.t, p = stage.project(...spots[name]), part = sim.part;
      const on = part === name || (part === 'lifts' && (name === 'front' || name === 'rear')) || (part === 'tilt' && (name === 'front' || name === 'rear'));
      tag.classList.toggle('on', on);
      tag.style.transform = `translate(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px) translate(-50%,-50%)`;
      tag.style.visibility = p.front && p.x > 30 && p.x < W - 30 && p.y > 10 && p.y < H - 10 ? 'visible' : 'hidden';
    }
  }

  // ------------------------------------------------------------------------------------------------ panel
  const SLIDERS = { // name, unit, smallest and largest value, step
    height: ['Height over the table', 'mm', 20, 560, 5],
    reach: ['Reach from the turning axis', 'mm', 170, 336, 2],
    tilt: ['Tilt, + is up', '°', C.TILT[0], C.TILT[1], 1],
    turn: ['Turn, + is left', '°', C.TURN[0], C.TURN[1], 1],
    claw: ['Claw opening', 'mm', 0, C.CLAW_OPEN_WIDTH, 1],
  };
  const PRESETS = [
    ['At the table', { height: 85, reach: 330, tilt: 0 }],
    ['High', { height: 380, reach: 300, tilt: 0 }],
    ['Nose up', { height: 480, reach: 280, tilt: 32 }],
    ['Nose down', { height: 90, reach: 240, tilt: -30 }],
  ];
  let refusedUntil = 0;
  function refuse(why) {
    setText($('#why'), why ? `Not possible: ${why}.` : '');
    refusedUntil = why ? performance.now() + 5000 : 0;
  }
  function manual() {
    if (sim.state !== 'ready') { refuse(sim.state === 'off' ? 'press Home first' : 'the arm is not ready'); return false; }
    if (sim.job) { sim.cancel(); sim.machine.way = []; }
    sim.message = 'Ready'; sim.halted = false;
    return true;
  }
  /** New target from a slider, a preset or a key. A running demo ends. */
  function command(change) {
    if (!manual()) return;
    if ('claw' in change) { sim.grip(change.claw); return refuse(null); }
    if ('tilt' in change && !('height' in change)) { const q = forward(sim.aim); change = { height: q.height, reach: q.reach, ...change }; }
    refuse(sim.goto(change));
  }

  for (const [key, [name, unit, min, max, step]] of Object.entries(SLIDERS)) {
    const div = document.createElement('div');
    div.innerHTML = `<label for="r_${key}">${name}<output id="v_${key}"></output></label><input type="range" id="r_${key}" min="${min}" max="${max}" step="${step}">`;
    $('#sliders').append(div);
    const r = $('#r_' + key);
    r.oninput = () => { r.dataset.drag = '1'; command({ [key]: +r.value }); };
    r.onchange = r.onblur = () => { delete r.dataset.drag; delete r.dataset.v; };
  }
  PRESETS.forEach(([name, pose]) => {
    const b = document.createElement('button');
    b.textContent = name;
    b.onclick = () => command(pose);
    $('#presets').append(b);
  });

  /** The red button, on the page or in the picture. */
  function press() { if (sim.machine.power) sim.cutPower(); else sim.release(); refuse(null); }
  $('#demo').onclick = () => { refuse(null); sim.demo(); };
  $('#tour').onclick = () => { refuse(null); sim.tour(); };
  $('#stop').onclick = () => sim.stop();
  $('#home').onclick = () => { refuse(null); sim.home(); };
  $('#park').onclick = () => { sim.cancel(); refuse(sim.park()); };
  $('#cut').onclick = press;
  $('#look').onclick = resetView;
  $('#again').onclick = () => { sim = new ArmCore.Simulation(); samples.length = 0; refuse(null); resetView(); };
  const toggle = (id, f) => { $(id).onclick = (e) => { const on = e.currentTarget.getAttribute('aria-pressed') !== 'true'; e.currentTarget.setAttribute('aria-pressed', on); f(on); stage.dirty = true; }; };
  toggle('#fast', (on) => { speed = on ? 3 : 1; });
  toggle('#names', (on) => { $('#tags').hidden = !on; });
  for (const b of $('#weights').children) {
    b.onclick = () => {
      const kg = +b.dataset.kg, w = sim.world, m = sim.machine;
      if (w.can.held) return refuse('the claw holds the can');
      if (!manual()) return;
      w.weight = kg; m.payload = kg; m.stopWidth = CUBES[kg];
      if (kg) { m.wide = CUBES[kg] - 8; m.width = CUBES[kg]; } else m.wide = C.CLAW_OPEN_WIDTH;
      refuse(null);
    };
  }

  // keys move the arm as long as they are held down
  const KEYS = { a: ['turn', 45], d: ['turn', -45], w: ['reach', 60], s: ['reach', -60], r: ['height', 60], f: ['height', -60], q: ['claw', 60], e: ['claw', -60] }, held = new Set();
  addEventListener('keydown', (e) => { const k = e.key.toLowerCase(); if (KEYS[k] && !e.ctrlKey && !e.metaKey && !e.altKey) { if (!e.repeat && !held.has(k) && sim.state !== 'ready') manual(); held.add(k); } });
  addEventListener('keyup', (e) => held.delete(e.key.toLowerCase()));
  addEventListener('blur', () => held.clear());
  function useKeys(dt) {
    if (!held.size || sim.state !== 'ready') return;
    if (sim.job) manual();
    const p = forward(sim.aim), change = {};
    let any = false;
    for (const k of held) {
      const [what, rate] = KEYS[k];
      if (what === 'claw') { sim.grip(sim.machine.wide + rate * dt); continue; }
      change[what] = p[what] + rate * dt; any = true;
    }
    if (any) refuse(sim.goto(change));
  }

  function showPanel(now) {
    const { state, machine: m } = sim, ready = state === 'ready', p = sim.pose(), cut = !m.power;
    let text = sim.message;
    if (state === 'cut') text = m.moving() || m.sinceCut < 0.4 ? 'Power off: the brakes catch the arm' : `Power off. The brakes hold, the arm sank ${Math.round(m.sunk)} mm`;
    else if (ready && !sim.job && text === 'Ready' && (m.moving() || m.clawMoving())) text = 'Moving';
    setText($('#state'), text);
    $('#state').dataset.s = cut || state === 'offline' ? 'fault' : ready && !sim.job && text !== 'Moving' ? 'ready' : 'work';
    if (refusedUntil && now > refusedUntil) refuse(null);
    const aim = forward(sim.aim), shown = { ...p, claw: m.width }, target = { ...aim, claw: m.wide };
    for (const [key, [, unit]] of Object.entries(SLIDERS)) {
      const s = $('#r_' + key);
      s.disabled = !ready;
      if (!s.dataset.drag) { const v = String(Math.round(ready && !sim.job ? target[key] : shown[key])); if (s.dataset.v !== v) { s.value = v; s.dataset.v = v; } }
      setText($('#v_' + key), String(Math.round(shown[key])).replace(/^-0$/, '0').replace('-', '−') + (unit === '°' ? '°' : ' ' + unit));
    }
    $('#demo').disabled = $('#tour').disabled = !ready || !!sim.job;
    $('#home').disabled = cut || state === 'homing' || state === 'offline';
    $('#home').classList.toggle('main2', state === 'off');
    $('#park').disabled = !ready;
    $('#stop').disabled = cut || state === 'offline' || (!m.moving() && !sim.job);
    $('#cut').disabled = state === 'offline';
    setText($('#cut'), cut ? 'Turn it to release' : 'Press: power off');
    for (const b of $('#presets').children) b.disabled = !ready;
    for (const b of $('#weights').children) { b.disabled = !ready || !!sim.job; b.setAttribute('aria-pressed', !sim.world.can.held && +b.dataset.kg === sim.world.weight); }
  }

  // ------------------------------------------------------------------------------------------------ chart
  const SHOWN = 20, LOW = -20, TOP = 65;
  const BELTS = [['Front lift', '--s2', C.MOTOR_LIFT], ['Rear lift', '--s1', C.MOTOR_LIFT], ['Slide', '--s3', C.MOTOR_SLIDE]];
  const samples = []; // [time, front, rear, slide]
  let count = 0, hover = null, chartDirty = true, mean = [0, 0, 0];
  function sample() {
    const p = sim.machine.pull;
    mean = mean.map((v, i) => v + p[i] / 50);
    if (++count % 50) return;
    samples.push([sim.t, ...mean]);
    mean = [0, 0, 0];
    while (samples.length && samples[0][0] < sim.t - SHOWN - 0.2) samples.shift();
    chartDirty = true;
  }
  const svg = (tag, attrs, parent) => { const e = document.createElementNS('http://www.w3.org/2000/svg', tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.append(e); return e; };
  const plot = { root: svg('svg', {}, $('#plot')), lines: [], names: [], leads: [], cells: [] };
  const L = 34, R = 82, PAD = 8, BOTTOM = 22;
  const sign = (v) => v.toFixed(0).replace(/^-0$/, '0').replace('-', '−');

  function buildChart() {
    const { root } = plot;
    root.textContent = '';
    const W = (plot.w = $('#plot').clientWidth), H = (plot.h = $('#plot').clientHeight);
    plot.x = (age) => W - R - (age / SHOWN) * (W - L - R);
    plot.y = (v) => PAD + ((TOP - clamp(v, LOW, TOP)) / (TOP - LOW)) * (H - PAD - BOTTOM);
    for (const v of [-20, 0, 20, 40, 60]) {
      svg('line', { x1: L, x2: W - R, y1: plot.y(v), y2: plot.y(v), stroke: v ? 'var(--hair)' : 'var(--mute)', 'stroke-width': v ? 1 : 1.2 }, root);
      svg('text', { x: L - 8, y: plot.y(v) + 4, 'text-anchor': 'end' }, root).textContent = sign(v);
    }
    [[20, 'start', '20 s ago'], [10, 'middle', '10 s ago'], [0, 'end', 'now']].forEach(([a, anchor, t]) => { svg('text', { x: plot.x(a), y: H - 4, 'text-anchor': anchor }, root).textContent = t; });
    svg('line', { x1: L, x2: W - R, y1: plot.y(C.BRAKE_PULL), y2: plot.y(C.BRAKE_PULL), stroke: 'var(--mute)', 'stroke-width': 1.5, 'stroke-dasharray': '6 4' }, root);
    svg('text', { x: L + 6, y: plot.y(C.BRAKE_PULL) - 6 }, root).textContent = `A brake holds ${Math.round(C.BRAKE_PULL)} N`;
    plot.cross = svg('line', { y1: PAD, y2: H - BOTTOM, stroke: 'var(--mute)', visibility: 'hidden' }, root);
    BELTS.forEach(([, color], i) => {
      plot.lines[i] = svg('path', { fill: 'none', stroke: `var(${color})`, 'stroke-width': 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }, root);
      plot.leads[i] = svg('path', { fill: 'none', stroke: 'var(--mute)', 'stroke-width': 1 }, root);
      plot.names[i] = svg('text', { x: W - R + 13, class: 'name' }, root);
    });
    chartDirty = true;
  }
  BELTS.forEach(([name, color, gives], i) => {
    const tr = document.createElement('tr');
    tr.innerHTML = `<th scope="row"><span class="key" style="background:var(${color})"></span>${name}</th><td></td><td></td><td>${Math.round(gives)}</td>`;
    $('#rows').append(tr);
    plot.cells[i] = tr.children;
  });
  const tip = document.createElement('div');
  tip.id = 'tip';
  tip.hidden = true;
  $('#plot').append(tip);

  function drawChart() {
    chartDirty = false;
    const now = sim.t, last = samples[samples.length - 1];
    BELTS.forEach(([name], i) => {
      plot.lines[i].setAttribute('d', last ? 'M' + samples.filter((s) => s[0] >= now - SHOWN).map((s) => plot.x(now - s[0]).toFixed(1) + ' ' + plot.y(s[i + 1]).toFixed(1)).join('L') : '');
      plot.names[i].textContent = last ? name : '';
      plot.leads[i].setAttribute('d', '');
      if (!last) return;
      setText(plot.cells[i][1], sign(last[i + 1]));
      setText(plot.cells[i][2], sign(samples.reduce((a, s) => (Math.abs(s[i + 1]) > Math.abs(a) ? s[i + 1] : a), 0)));
    });
    if (!last) return;
    // names at the ends of the lines, kept apart and joined to them
    const ends = BELTS.map((_, i) => ({ i, y: plot.y(last[i + 1]) })).sort((a, b) => a.y - b.y);
    ends.forEach((e, k) => { e.at = k ? Math.max(e.y, ends[k - 1].at + 15) : e.y; });
    const floor = plot.h - BOTTOM + 2;
    for (let k = 2, limit = floor; k >= 0; k--, limit -= 15) ends[k].at = Math.min(ends[k].at, limit);
    for (const e of ends) {
      plot.names[e.i].setAttribute('y', e.at + 4);
      plot.leads[e.i].setAttribute('d', `M${plot.x(0) + 2} ${e.y}L${plot.x(0) + 10} ${e.at}`);
    }
    showTip();
  }
  function showTip() {
    const now = sim.t, s = hover === null || !samples.length ? null : samples.reduce((a, b) => (Math.abs(now - b[0] - hover) < Math.abs(now - a[0] - hover) ? b : a), samples[0]);
    tip.hidden = !s;
    plot.cross.setAttribute('visibility', s ? 'visible' : 'hidden');
    if (!s) return;
    const x = plot.x(now - s[0]);
    plot.cross.setAttribute('x1', x); plot.cross.setAttribute('x2', x);
    tip.textContent = '';
    const head = document.createElement('div');
    head.textContent = `${(now - s[0]).toFixed(1)} s ago`;
    tip.append(head);
    BELTS.forEach(([name, color], i) => {
      const row = document.createElement('div'), key = document.createElement('span'), val = document.createElement('b'), label = document.createElement('span');
      key.className = 'key'; key.style.background = `var(${color})`;
      val.textContent = sign(s[i + 1]) + ' N'; label.textContent = name;
      row.append(key, val, label);
      tip.append(row);
    });
    const w = tip.offsetWidth;
    tip.style.left = clamp(x + 12 + w > plot.w ? x - 12 - w : x + 12, 0, plot.w - w) + 'px';
  }
  $('#plot').onpointermove = (e) => { const b = $('#plot').getBoundingClientRect(); hover = clamp(((b.right - R - e.clientX) / (b.width - L - R)) * SHOWN, 0, SHOWN); showTip(); };
  $('#plot').onpointerleave = $('#plot').onblur = () => { hover = null; showTip(); };
  $('#plot').onkeydown = (e) => {
    const d = { ArrowLeft: 0.5, ArrowRight: -0.5 }[e.key];
    if (!d) return;
    e.preventDefault();
    hover = clamp((hover ?? 0) + d, 0, SHOWN);
    showTip();
  };

  // ------------------------------------------------------------------------------------------------ main loop
  function step(dt) { useKeys(dt * speed); sim.advance(dt * speed, sample); }
  function draw(now) {
    showState();
    showPanel(now);
    if (chartDirty) drawChart();
    if (stage.draw()) placeTags(); else if (sim.part !== step.part) { step.part = sim.part; placeTags(); }
  }
  let last = performance.now(), slow = 0;
  function frame(now) {
    requestAnimationFrame(frame);
    const dt = Math.min(0.2, (now - last) / 1000);
    last = now;
    if (paused) return;
    // a slow graphics card gets a simpler picture
    const r = stage.renderer;
    if (r.shadowMap.enabled && dt > 0.07 && dt < 0.2 && ++slow > 25) { r.shadowMap.enabled = false; r.setPixelRatio(1); stage.resize(); stage.scene.traverse((o) => { if (o.material) [].concat(o.material).forEach((m) => { m.needsUpdate = true; }); }); }
    step(dt);
    draw(now);
  }

  function start() {
    try {
      buildScene(JSON.parse($('#model').textContent));
    } catch (e) {
      setText($('#wait'), 'This browser cannot show the 3D picture (WebGL is off or not supported).');
      console.error(e);
      return;
    }
    $('#wait').remove();
    buildChart();
    new ResizeObserver(buildChart).observe($('#plot'));
    window.simulation = { get sim() { return sim; }, step, draw, stage, set paused(v) { paused = v; } }; // for tests in the console
    frame((last = performance.now()));
  }
  const fonts = document.fonts ? Promise.race([document.fonts.load('600 20px Barlow'), new Promise((r) => setTimeout(r, 800))]) : Promise.resolve();
  fonts.catch(() => {}).then(() => setTimeout(start, 30)); // first show the page, then prepare the model
}
