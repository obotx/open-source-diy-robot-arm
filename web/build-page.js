'use strict';
/* OpenBuild Stripe arm, script of the assembly page: shows one step after the other, new parts come in from the side.
   assembly.html#7 opens step 7. assembly.html#7/print shows only the picture, taken apart, for the manual. */
{
  const $ = (s) => document.querySelector(s), T = THREE;
  const DARK = matchMedia('(prefers-color-scheme: dark)').matches, CALM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const STEPS = JSON.parse($('#steps').textContent);
  const PRINT = /\/print/.test(location.hash);
  const BENCH = { turn: 0, lift_front: 0, lift_rear: 0, slide: 0 }, POSE = { turn: 0, lift_front: 130, lift_rear: 130, slide: 55 };
  let stage, view, now = 0, apart = 1, goal = 1, start = 0, items = {}, guides, names = true, detail, fly = null;

  const grey = new T.MeshPhongMaterial({ color: DARK && !PRINT ? 0x54707a : 0xd3dcde, specular: 0x1c2224, shininess: 20 });
  const greyLines = new T.LineBasicMaterial({ color: DARK && !PRINT ? 0x1c343c : 0x93a5aa, transparent: true, opacity: 0.8 });

  function build(data) {
    stage = new ArmView.Stage($('#view'), '3D view of the parts of this step', { dark: DARK && !PRINT });
    view = new ArmView.View(data, true);
    stage.table.visible = false;
    stage.controls.maxPolarAngle = Math.PI;
    for (const it of view.items) items[it.u] = it;
    guides = new T.LineSegments(new T.BufferGeometry(), new T.LineDashedMaterial({ color: DARK && !PRINT ? 0x86aab2 : 0x6c868d, dashSize: 5, gapSize: 4, transparent: true, opacity: 0.9 }));
    detail = wheelDetail();
    stage.scene.add(view.root, guides, detail);
  }

  /** The parts of one wheel in a row. The model has them as one piece. */
  function wheelDetail() {
    const g = new T.Group(), steel = 0xb9bec4, alu = 0xc9ced3;
    const round = (points, color, y) => {
      const m = new T.Mesh(new T.LatheGeometry(points.map(([r, h]) => new T.Vector2(r, h)), 48), new T.MeshPhongMaterial({ color, specular: 0x2a3033, shininess: 34, side: T.DoubleSide }));
      m.position.y = y;
      m.add(new T.LineSegments(new T.EdgesGeometry(m.geometry, 34), new T.LineBasicMaterial({ color: 0x4a5459, transparent: true, opacity: 0.6 })));
      g.add(m);
      return m;
    };
    const ring = (a, b, h) => [[a, 0], [b, 0], [b, h], [a, h], [a, 0]];
    round([[0, 0], [4.5, 0], [4.5, 1.5], [2.5, 1.5], [2.5, 28.5], [0, 28.5]], steel, 0);
    round(ring(2.55, 5, 6), alu, 34); round(ring(2.55, 5, 1), alu, 45); round(ring(2.55, 5, 1), alu, 49);
    round(ring(2.5, 5, 4), steel, 56); round(ring(4.95, 5, 1), alu, 63);
    round([[5, 0], [5.8, 0], [7.6, 1.8], [7.6, 7], [5.8, 8.8], [5, 8.8], [5, 0]], 0xeef2f4, 68);
    round(ring(2.55, 4, 1), alu, 81); round(ring(2.5, 5, 4), steel, 86);
    const nut = new T.Mesh(new T.CylinderGeometry(4.6, 4.6, 5, 6), new T.MeshPhongMaterial({ color: steel, specular: 0x2a3033, shininess: 34 }));
    nut.position.y = 97; nut.add(new T.LineSegments(new T.EdgesGeometry(nut.geometry, 34), new T.LineBasicMaterial({ color: 0x4a5459, transparent: true, opacity: 0.6 }))); g.add(nut);
    g.position.set(-2, 70, 62); g.scale.setScalar(1.15);
    g.userData.labels = [[14, 'Low screw M5 × 27', -2.4], [37, 'Spacer 6 mm, plain or eccentric', -4.6], [47.5, '2 shims', 0.8], [58, 'Bearing'], [73, 'Wheel'], [81.5, 'Thin shim'], [88, 'Bearing'], [97, 'Lock nut']];
    return g;
  }

  // ------------------------------------------------------------------------------------------------ one step
  const center = {};
  /** Middle of a piece in the scene. */
  function middle(it) {
    const c = (center[it.k] ??= (() => { it.mesh.geometry.computeBoundingBox(); return it.mesh.geometry.boundingBox.getCenter(new T.Vector3()); })());
    it.object.updateWorldMatrix(true, false);
    return c.clone().applyMatrix4(it.object.matrixWorld);
  }

  function show(k, jump) {
    now = Math.max(0, Math.min(STEPS.length - 1, k));
    const s = STEPS[now], old = new Set(s.show.flatMap((i) => Object.keys(STEPS[i - 1].add)));
    view.pose(now < 8 ? BENCH : POSE, ArmCore.C.CLAW_OPEN_WIDTH);
    for (const it of view.items) {
      const fresh = it.u in s.add;
      it.object.matrix.copy(it.rest); it.object.matrixWorldNeedsUpdate = true;
      it.object.visible = fresh || old.has(it.u);
      it.mesh.material = fresh ? view.solid : grey;
      it.lines.material = fresh ? view.lines : greyLines;
      it.mesh.castShadow = it.mesh.receiveShadow = fresh || !PRINT;
    }
    detail.visible = s.extra === 'wheel';
    stage.table.visible = now === STEPS.length - 1;
    if (!PRINT) write(s);
    const { eye, at } = fit(s);
    if (jump || CALM) stage.look(eye, at); else fly = { t: 0, from: stage.camera.position.toArray(), at: stage.controls.target.toArray(), to: eye, aim: at };
    apart = goal = 1; start = performance.now() + (CALM || PRINT ? Infinity : 1500);
    place();
    if (location.hash !== '#' + (now + 1) && !PRINT) history.replaceState(null, '', '#' + (now + 1));
  }

  /** Camera place from which all new parts can be seen, taken apart and together, with room for the names. */
  function fit(s) {
    const pts = [], d = new T.Vector3(...s.dir).normalize(), r = new T.Vector3(0, 0, 1).cross(d).normalize(), up = d.clone().cross(r), W = $('#view').clientWidth, H = $('#view').clientHeight;
    view.root.updateMatrixWorld(true);
    for (const u in s.add) {
      if (s.skip && s.skip.includes(u)) continue;
      const it = items[u], b = (it.mesh.geometry.boundingBox || (it.mesh.geometry.computeBoundingBox(), it.mesh.geometry.boundingBox));
      for (let k = 0; k < 8; k++) { const p = new T.Vector3(k & 1 ? b.max.x : b.min.x, k & 2 ? b.max.y : b.min.y, k & 4 ? b.max.z : b.min.z).applyMatrix4(it.object.matrixWorld); pts.push(p, p.clone().add(new T.Vector3(...s.add[u]))); }
    }
    if (s.extra === 'wheel') { detail.updateMatrixWorld(true); for (const y of [0, 100]) pts.push(new T.Vector3(8, y, 8).applyMatrix4(detail.matrixWorld), new T.Vector3(-8, y, -14).applyMatrix4(detail.matrixWorld)); }
    const names = PRINT || W >= 620, ty = Math.tan((stage.camera.fov * Math.PI) / 360), mx = ty * (W / H) * (names ? 0.66 : 0.9), my = ty * (PRINT ? 0.9 : 0.78), at = new T.Vector3();
    let far = 1000;
    for (const p of pts) at.addScaledVector(p, 1 / pts.length);
    for (let k = 0; k < 6; k++) {
      let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
      far = 0;
      for (const p of pts) { const q = p.clone().sub(at), x = q.dot(r), y = q.dot(up), z = q.dot(d); far = Math.max(far, Math.abs(x) / mx + z, Math.abs(y) / my + z); }
      for (const p of pts) { const q = p.clone().sub(at), z = far - q.dot(d), x = (q.dot(r) / z) * far, y = (q.dot(up) / z) * far; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
      at.addScaledVector(r, (x0 + x1) / 2).addScaledVector(up, (y0 + y1) / 2);
    }
    far *= s.zoom || 1;
    at.z += s.lift || 0;
    if (!PRINT) at.addScaledVector(up, -far * ty * 0.05);       // the buttons need some room below
    return { eye: at.clone().addScaledVector(d, far).toArray(), at: at.toArray() };
  }

  /** Puts the new parts at their distance: apart = 1 taken apart, 0 together. */
  function place() {
    const s = STEPS[now], line = [], e = apart * apart * (3 - 2 * apart);
    for (const u in s.add) {
      const it = items[u], o = s.add[u];
      it.object.matrix.copy(it.rest);
      const a = middle(it);
      it.object.matrix.premultiply(new T.Matrix4().makeTranslation(o[0] * e, o[1] * e, o[2] * e));
      it.object.matrixWorldNeedsUpdate = true;
      if (Math.hypot(...o) * e > 6 && (!s.lines || s.lines.includes(u))) line.push(a, a.clone().add(new T.Vector3(...o).multiplyScalar(e)));
    }
    guides.geometry.dispose();
    guides.geometry = new T.BufferGeometry().setFromPoints(line);
    guides.computeLineDistances();
    guides.visible = line.length > 0;
    stage.dirty = true;
    if (!PRINT && document.activeElement !== $('#apart')) $('#apart').value = Math.round(apart * 100);
  }

  const tidy = (t) => t.replace(/ × /g, '\u00a0×\u00a0').replace(/(\d) (mm|cm|V|A|N)\b/g, '$1\u00a0$2');
  /** Text of the step in the panel. */
  function write(s) {
    $('#no').textContent = now + 1;
    $('#title').textContent = s.title;
    const fill = (id, rows, make) => { const el = $(id); el.textContent = ''; for (const r of rows) { const li = document.createElement('li'); make(li, r); el.append(li); } };
    fill('#need', s.need, (li, r) => { const b = document.createElement('b'); b.textContent = r.n + ' ×'; li.append(b, ' ' + tidy(r.part + (r.note ? ', ' + r.note : ''))); });
    $('#needs').hidden = !s.need.length;
    $('#tools').textContent = tidy(s.tools);
    fill('#text', s.text, (li, r) => { li.textContent = tidy(r); });
    $('#check').textContent = tidy(s.check);
    $('#back').disabled = now === 0;
    $('#next').textContent = now === STEPS.length - 1 ? 'From the start' : 'Next step';
    for (const a of $('#bar').children) a.setAttribute('aria-current', +a.dataset.k === now ? 'step' : 'false');
    $('aside').scrollTop = 0;
  }

  // ------------------------------------------------------------------------------------------------ names with lines to the parts
  function label() {
    const box = $('#labels'), s = STEPS[now], W = $('#view').clientWidth, H = $('#view').clientHeight, px = PRINT ? Math.round(W / 74) : 15;
    box.textContent = '';
    if (!names || (W < 620 && !PRINT)) return;
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('width', W); svg.setAttribute('height', H);
    box.append(svg);
    const list = s.labels.filter(([u]) => items[u].object.visible).map(([u, text, off = [0, 0, 0], put]) => ({ text, put, ...stage.project(...middle(items[u]).add(new T.Vector3(...off)).toArray()) }));
    if (detail.visible) for (const [y, text, aside = 0] of detail.userData.labels) list.push({ text, aside, ...stage.project(...new T.Vector3(0, y, 0).applyMatrix4(detail.matrixWorld).toArray()), row: 1 });
    const free = list.filter((l) => l.front && !l.row && !l.put), gap = px * 1.55, edge = PRINT ? px * 1.6 : 18, top = PRINT ? px * 2 : 74, low = H - (PRINT ? px * 2 : 84);
    const mid = free.reduce((a, l) => a + l.x, 0) / (free.length || 1);
    for (const side of [-1, 1]) {
      const col = free.filter((l) => (side < 0 ? l.x < mid : l.x >= mid)).sort((a, b) => a.y - b.y);
      let y = top;
      col.forEach((l) => { l.at = Math.max(y, l.y - gap * 0.9); y = l.at + gap; });
      let max = low;
      for (const l of [...col].reverse()) { l.at = Math.min(l.at, max); max = l.at - gap; }
      for (const l of col) add(l, side, l.at);
    }
    // the parts of the wheel get their names above and below in turn
    list.filter((l) => l.row).forEach((l, i) => {
      const up = i % 2 ? 1 : -1, d = (i % 4 < 2 ? 3.4 : 5.6) * px;
      const t = document.createElement('span');
      t.textContent = l.text; t.style.fontSize = px + 'px'; box.append(t);
      t.style.left = l.x + l.aside * px + 'px'; t.style.top = l.y + up * d + 'px'; t.style.transform = 'translate(-50%,-50%)';
      line(l.x, l.y, l.x, l.y + up * (d - px * 0.8));
    });
    // some names stand straight above or below their part, where there is nothing else
    list.filter((l) => l.front && l.put).forEach((l) => {
      const up = l.put === 'above' ? -1 : 1, d = 7.2 * px, t = document.createElement('span');
      t.textContent = l.text; t.style.fontSize = px + 'px'; box.append(t);
      t.style.left = l.x + 'px'; t.style.top = l.y + up * d + 'px'; t.style.transform = 'translate(-50%,-50%)';
      line(l.x, l.y, l.x, l.y + up * (d - px * 0.8));
    });
    function line(x0, y0, x1, y1) {
      const make = (tag) => document.createElementNS('http://www.w3.org/2000/svg', tag), h = make('path'), p = make('path'), c = make('circle');
      for (const q of [h, p]) q.setAttribute('d', `M${x0} ${y0}L${x1} ${y1}`);
      h.setAttribute('class', 'halo'); c.setAttribute('cx', x0); c.setAttribute('cy', y0); c.setAttribute('r', px / 4.6);
      svg.append(h, p, c);
    }
    function add(l, side, y) {
      const t = document.createElement('span');
      t.textContent = l.text; t.style.fontSize = px + 'px'; box.append(t);
      const w = t.offsetWidth, reach = (PRINT ? 0.3 : 0.26) * W, x = side < 0 ? Math.max(edge, Math.min(l.x - reach * 0.55 - w, edge + W * 0.12)) : Math.min(W - edge - w, Math.max(l.x + reach * 0.55, W - edge - W * 0.12 - w));
      t.style.left = x + 'px'; t.style.top = y + 'px'; t.style.transform = 'translate(0,-50%)';
      line(l.x, l.y, side < 0 ? x + w + 5 : x - 5, y);
    }
  }

  // ------------------------------------------------------------------------------------------------ page
  let last = performance.now();
  function frame(t) {
    requestAnimationFrame(frame);
    const dt = Math.min(0.1, (t - last) / 1000);
    last = t;
    if (t > start) { goal = 0; start = Infinity; }
    if (apart !== goal) { const d = goal - apart, m = dt / 1.7; apart = Math.abs(d) < m ? goal : apart + Math.sign(d) * m; place(); }
    if (fly) {
      fly.t = Math.min(1, fly.t + dt / 0.9);
      const e = fly.t * fly.t * (3 - 2 * fly.t), m = (a, b) => a.map((v, i) => v + (b[i] - v) * e);
      stage.look(m(fly.from, fly.to), m(fly.at, fly.aim));
      if (fly.t === 1) fly = null;
    }
    if (stage.draw()) label();
  }
  function go(k) { show((k + STEPS.length) % STEPS.length); }

  function begin() {
    try { build(JSON.parse($('#model').textContent)); } catch (e) { $('#wait').textContent = 'This browser cannot show the 3D picture (WebGL is off or not supported). The steps are in the build guide too.'; console.error(e); return; }
    $('#wait').remove();
    if (!PRINT) {
      STEPS.forEach((s, k) => { const a = document.createElement('button'); a.dataset.k = k; a.textContent = k + 1; a.title = s.title; a.setAttribute('aria-label', `Step ${k + 1}: ${s.title}`); a.onclick = () => go(k); $('#bar').append(a); });
      $('#next').onclick = () => go(now + 1);
      $('#back').onclick = () => go(now - 1);
      $('#again').onclick = () => { goal = 1; start = performance.now() + 2300; };
      $('#apart').oninput = (e) => { start = Infinity; goal = apart = e.target.value / 100; place(); };
      $('#names').onclick = (e) => { names = !names; e.currentTarget.setAttribute('aria-pressed', names); stage.dirty = true; };
      addEventListener('keydown', (e) => { if (e.target.matches('input,canvas') || e.altKey || e.ctrlKey || e.metaKey) return; if (e.key === 'ArrowRight') go(now + 1); if (e.key === 'ArrowLeft') go(now - 1); });
      addEventListener('hashchange', () => { const k = parseInt(location.hash.slice(1), 10); if (k && k - 1 !== now) show(k - 1); });
      stage.renderer.domElement.addEventListener('pointerdown', () => { fly = null; });
    } else document.body.classList.add('print');
    stage.resize();
    show((parseInt(location.hash.slice(1), 10) || 1) - 1, true);
    window.assembly = { stage, show, place, set apart(v) { start = Infinity; goal = apart = v; place(); }, items, get now() { return now; } }; // for tests in the console
    frame((last = performance.now()));
  }
  const fonts = document.fonts ? Promise.race([document.fonts.load('600 20px Barlow'), new Promise((r) => setTimeout(r, 800))]) : Promise.resolve();
  fonts.catch(() => {}).then(() => setTimeout(begin, 30));
}
