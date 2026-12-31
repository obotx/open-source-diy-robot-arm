'use strict';
/* OpenBuild Stripe arm, script of the 3D model page. */
{
  const $ = (s) => document.querySelector(s), T = THREE;
  const { C, forward, clamp, check } = ArmCore;
  const DARK = matchMedia('(prefers-color-scheme: dark)').matches, CALM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const LIST = JSON.parse($('#parts').textContent);
  let stage, view, shapes, chosen = null, open = false, only = false, dirty = true, gap = 0;

  // ------------------------------------------------------------------------------------------------ movement
  const AXES = { // name, smallest and largest value, unit
    lift_front: ['Front lift', C.LIFT[0], C.LIFT[1], 'mm'],
    lift_rear: ['Rear lift', C.LIFT[0], C.LIFT[1], 'mm'],
    slide: ['Slide', C.SLIDE[0], C.SLIDE[1], 'mm'],
    turn: ['Turn', C.TURN[0], C.TURN[1], '°'],
    claw: ['Claw opening', 0, C.CLAW_OPEN_WIDTH, 'mm'],
  };
  const PRESETS = [
    ['Level', { lift_front: 150, lift_rear: 150, slide: 60, turn: 0, claw: 60 }],
    ['Nose up', { lift_front: 230, lift_rear: 168, slide: 90, turn: 25, claw: 40 }],
    ['Nose down', { lift_front: 120, lift_rear: 180, slide: 80, turn: -30, claw: 80 }],
    ['Parked', { lift_front: 5, lift_rear: 5, slide: 0, turn: 0, claw: 0 }],
  ];
  const now = { ...PRESETS[0][1] };
  let goal = { ...now };
  for (const [k, [name, lo, hi, unit]] of Object.entries(AXES)) {
    const d = document.createElement('div');
    d.innerHTML = `<label for="r_${k}">${name}<output id="v_${k}"></output></label><input type="range" id="r_${k}" min="${lo}" max="${hi}" step="1">`;
    $('#sliders').append(d);
    $('#r_' + k).oninput = (e) => move(k, +e.target.value);
  }
  /** One axis follows its slider directly. The lifts may differ by 68 mm at most, so one takes the other along. */
  function move(k, v) {
    goal = { ...goal, [k]: v };
    if (k === 'lift_front' || k === 'lift_rear') {
      const o = k === 'lift_front' ? 'lift_rear' : 'lift_front', d = goal[o] - v;
      if (Math.abs(d) > 68) goal[o] = v + Math.sign(d) * 68;
    }
    Object.assign(now, goal);
    dirty = true;
  }
  const buttons = PRESETS.map(([name, p]) => {
    const b = document.createElement('button');
    b.textContent = name;
    b.onclick = () => { goal = { ...p }; if (CALM) Object.assign(now, p); dirty = true; };
    $('#presets').append(b);
    return b;
  });

  function showAxes() {
    const p = forward(now), r = (v) => String(Math.round(v)).replace(/^-0$/, '0').replace('-', '−');
    for (const k in AXES) { const s = $('#r_' + k); if (document.activeElement !== s || +s.value !== Math.round(now[k])) s.value = now[k]; $('#v_' + k).textContent = r(now[k]) + (AXES[k][3] === '°' ? '°' : ' mm'); }
    $('#o_h').textContent = r(p.height) + ' mm'; $('#o_r').textContent = r(p.reach) + ' mm'; $('#o_t').textContent = r(p.tilt) + '°';
    let why = '';
    try { check(now); } catch (e) { if (typeof e !== 'string') throw e; why = `The control program does not allow this position: ${e}.`; }
    $('#why').textContent = why;
    PRESETS.forEach(([, q], i) => buttons[i].setAttribute('aria-pressed', Object.keys(q).every((k) => Math.abs(goal[k] - q[k]) < 0.5)));
  }

  // ------------------------------------------------------------------------------------------------ parts
  const LID = /^(pi_box_lid|pi_board|box_fan)/;
  const rowsOf = (title) => LIST.filter((r) => r.Model.split('; ').includes(title));
  const isMade = (title) => rowsOf(title).some((r) => r.Kind === 'make');
  const grey = new T.MeshPhongMaterial({ color: DARK ? 0x4c6770 : 0xd9e1e3, specular: 0x1c2224, shininess: 20, transparent: true, opacity: 0.42, depthWrite: false });
  const greyLines = new T.LineBasicMaterial({ color: DARK ? 0x24414a : 0xa3b3b7, transparent: true, opacity: 0.5 });

  function paint() {
    for (const it of view.items) {
      const on = !chosen || it.k === chosen;
      it.object.visible = !only || isMade(shapes[it.k].t) || it.k === chosen;
      it.mesh.material = on ? view.solid : grey;
      it.lines.material = on ? view.lines : greyLines;
      it.mesh.castShadow = on;
      it.object.renderOrder = on ? 0 : 1;
    }
    document.querySelectorAll('#lists button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.k === chosen));
    stage.dirty = true;
  }

  function choose(k) {
    chosen = k;
    paint();
    const box = $('#info');
    box.hidden = !k;
    box.textContent = '';
    if (!k) return;
    const add = (parent, tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; parent.append(e); return e; };
    const link = (parent, text, href, out) => { const a = add(parent, 'a', text); a.href = href; if (out) { a.target = '_blank'; a.rel = 'noopener'; } return a; };
    const title = shapes[k].t, rows = rowsOf(title), n = view.items.filter((i) => i.k === k).length;
    add(box, 'h2', title);
    add(box, 'p', n === 1 ? 'Once in the arm' : `${n} times in the arm`, 'n');
    const ul = add(box, 'ul');
    for (const r of rows) {
      const li = add(ul, 'li');
      add(li, 'b', r.Part + (r.Kind === 'make' ? ': made' : ''));
      const s = add(li, 'span', r.What);
      if (r.Link) { s.append(r.What ? '. ' : '', r.Kind === 'make' && !r.Price ? 'Cut by ' : ''); link(s, r.Shop, r.Link, true); if (r.Price) s.append(`, ${r.Price} zł` + (r.Pack > 1 ? ` for ${r.Pack}` : '')); }
      if (r.Drawing) { s.append('. '); link(s, 'Drawing', `images/drawing-${r.Drawing}.png`); }
    }
    const steps = [...new Set(rows.flatMap((r) => r.Step.split(', ')))].filter(Boolean).sort((a, b) => a - b), own = stepsOf(k), list = own.length ? own : steps, to = add(box, 'p', '', 'to');
    for (const s of list) link(to, `Assembly step ${s}`, `assembly.html#${s}`);
    const x = add(box, 'button', '×');
    x.id = 'close'; x.setAttribute('aria-label', 'Close'); x.onclick = () => choose(null);
  }
  const USED = JSON.parse($('#parts').dataset.steps || '{}');
  const stepsOf = (k) => [...new Set(view.items.filter((i) => i.k === k).map((i) => USED[i.u.replace(/ \d+$/, '')]).filter(Boolean))].sort((a, b) => a - b);

  function fillLists() {
    const count = {};
    for (const it of view.items) count[it.k] = (count[it.k] || 0) + 1;
    const all = Object.keys(count).sort((a, b) => shapes[a].t.localeCompare(shapes[b].t, 'en', { numeric: true }));
    for (const [name, made] of [['Made from the drawings', true], ['Bought', false]]) {
      const h = document.createElement('h3'), ul = document.createElement('ul');
      h.textContent = name;
      for (const k of all.filter((q) => isMade(shapes[q].t) === made)) {
        const li = document.createElement('li'), b = document.createElement('button'), s = document.createElement('span'), c = document.createElement('span');
        s.textContent = shapes[k].t; c.textContent = count[k] + ' ×';
        b.append(s, c); b.dataset.k = k; b.onclick = () => choose(chosen === k ? null : k);
        li.append(b); ul.append(li);
      }
      $('#lists').append(h, ul);
    }
  }

  // ------------------------------------------------------------------------------------------------ page
  function resetView() {
    const w = $('#view').clientWidth / $('#view').clientHeight, k = w < 0.9 ? 1.2 : 1;
    if (open) stage.look([-60 * k, -790 * k, 470 * k], [-14, -120, 90]); else stage.look([850 * k, -1480 * k, 890 * k], [14, 0, w < 0.9 ? 230 : 250]);
  }
  function build(data) {
    stage = new ArmView.Stage($('#view'), '3D model of the arm', { dark: DARK });
    view = new ArmView.View(data, true);
    shapes = Object.fromEntries(data.slice(0, -1).map((p) => [p.k, p]));
    stage.scene.add(view.root);
    const el = stage.renderer.domElement, ray = new T.Raycaster();
    let down = null;
    el.addEventListener('pointerdown', (e) => { down = [e.clientX, e.clientY]; });
    el.addEventListener('pointerup', (e) => {
      if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
      const b = el.getBoundingClientRect();
      ray.setFromCamera(new T.Vector2(((e.clientX - b.left) / b.width) * 2 - 1, 1 - ((e.clientY - b.top) / b.height) * 2), stage.camera);
      const hits = ray.intersectObjects(view.items.filter((i) => i.object.visible).map((i) => i.mesh), false);
      const hit = hits.find((h) => h.object.material === view.solid) && chosen ? hits[0] : hits[0];
      choose(hit ? hit.object.parent.userData.k : null);
    });
    fillLists();
    resetView();
  }
  const toggle = (id, f) => { $(id).onclick = (e) => { const on = e.currentTarget.getAttribute('aria-pressed') !== 'true'; e.currentTarget.setAttribute('aria-pressed', on); f(on); }; };
  toggle('#t_box', (on) => { open = on; if (on) goal = { ...goal, turn: 0 }; dirty = true; resetView(); });
  toggle('#t_made', (on) => { only = on; paint(); });
  $('#look').onclick = resetView;

  let last = performance.now();
  function frame(t) {
    requestAnimationFrame(frame);
    const f = 1 - Math.exp(-Math.min(0.1, (t - last) / 1000) * 7);
    last = t;
    for (const k in now) {
      const d = goal[k] - now[k];
      if (!d) continue;
      now[k] = Math.abs(d) < 0.05 ? goal[k] : now[k] + d * f;
      dirty = true;
    }
    const want = open ? 130 : 0;
    if (gap !== want) { gap = CALM || Math.abs(want - gap) < 0.3 ? want : gap + (want - gap) * f; dirty = true; for (const it of view.items) if (LID.test(it.u)) { it.object.matrix.copy(it.rest).premultiply(new T.Matrix4().makeTranslation(-gap * 0.25, -gap * 1.25, -gap * 0.3)); it.object.matrixWorldNeedsUpdate = true; } }
    if (dirty) { dirty = false; view.pose(now, now.claw); showAxes(); stage.dirty = true; }
    stage.draw();
  }
  function start() {
    try { build(JSON.parse($('#model').textContent)); } catch (e) { $('#wait').textContent = 'This browser cannot show the 3D picture (WebGL is off or not supported).'; console.error(e); return; }
    $('#wait').remove();
    paint();
    window.model = { stage, view, choose, goal(p) { goal = { ...goal, ...p }; Object.assign(now, goal); dirty = true; } }; // for tests in the console
    frame((last = performance.now()));
  }
  const fonts = document.fonts ? Promise.race([document.fonts.load('600 20px Barlow'), new Promise((r) => setTimeout(r, 800))]) : Promise.resolve();
  fonts.catch(() => {}).then(() => setTimeout(start, 30)); // first show the page, then prepare the model
}
