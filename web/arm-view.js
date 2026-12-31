'use strict';
/* OpenBuild Stripe arm, part 2 of both web pages: draws the arm from the shapes of the CAD model, and the table it stands on (three.js). */

const ArmView = (() => {
  const T = THREE, M4 = T.Matrix4, { C, RAD } = ArmCore;
  const move = (x, y, z) => new M4().makeTranslation(x, y, z);
  const nose = (a) => new M4().makeRotationY(-a);         // nose up is positive
  const chain = (...m) => m.reduce((a, b) => a.multiply(b), new M4());

  const bytes = (b64) => {
    const s = atob(b64), a = new Uint8Array(s.length);
    for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i);
    return a.buffer;
  };

  /** Triangles of one part with soft normals over round faces, colours, and its edges. */
  function decode(p) {
    const q = new Uint16Array(bytes(p.v)), v = new Float32Array(q.length), ix = p.w === 2 ? new Uint16Array(bytes(p.i)) : new Uint32Array(bytes(p.i));
    for (let i = 0; i < q.length; i++) v[i] = p.o[i % 3] + q[i] * p.s;
    const n = ix.length / 3, flat = new Float32Array(ix.length), size = new Float32Array(n);
    for (let f = 0; f < n; f++) {
      const [a, b, c] = [ix[3 * f] * 3, ix[3 * f + 1] * 3, ix[3 * f + 2] * 3];
      const ax = v[b] - v[a], ay = v[b + 1] - v[a + 1], az = v[b + 2] - v[a + 2], bx = v[c] - v[a], by = v[c + 1] - v[a + 1], bz = v[c + 2] - v[a + 2];
      const x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx, l = Math.hypot(x, y, z) || 1;
      flat[3 * f] = x / l; flat[3 * f + 1] = y / l; flat[3 * f + 2] = z / l; size[f] = l;
    }
    const at = Array.from({ length: v.length / 3 }, () => []);
    for (let i = 0; i < ix.length; i++) at[ix[i]].push((i / 3) | 0);
    const pos = new Float32Array(ix.length * 3), nor = new Float32Array(ix.length * 3), col = new Uint8Array(ix.length * 3);
    let from = 0;
    for (const [hex, count] of p.c) {
      const rgb = [1, 3, 5].map((k) => parseInt(hex.slice(k, k + 2), 16));
      for (let f = from; f < from + count; f++) {
        for (let k = 0; k < 3; k++) {
          const i = 3 * f + k, o = i * 3, vi = ix[i];
          let x = 0, y = 0, z = 0;
          for (const g of at[vi]) {
            if (flat[3 * f] * flat[3 * g] + flat[3 * f + 1] * flat[3 * g + 1] + flat[3 * f + 2] * flat[3 * g + 2] < 0.82) continue;     // sharper than 35 degrees stays an edge
            x += flat[3 * g] * size[g]; y += flat[3 * g + 1] * size[g]; z += flat[3 * g + 2] * size[g];
          }
          const l = Math.hypot(x, y, z) || 1;
          pos.set(v.subarray(vi * 3, vi * 3 + 3), o);
          nor[o] = x / l; nor[o + 1] = y / l; nor[o + 2] = z / l;
          col.set(rgb, o);
        }
      }
      from += count;
    }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(v, 3));
    g.setIndex(new T.BufferAttribute(ix, 1));
    const edges = new T.EdgesGeometry(g, 34).attributes.position.array;
    return { pos, nor, col, edges, edgeColor: [1, 3, 5].map((k) => parseInt(p.c[0][0].slice(k, k + 2), 16) * 0.42) };
  }

  const geometry = ({ pos, nor, col }) => {
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(pos, 3));
    g.setAttribute('normal', new T.BufferAttribute(nor, 3));
    g.setAttribute('color', new T.BufferAttribute(col, 3, true));
    return g;
  };
  const outline = (edges, col) => {
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(edges, 3));
    g.setAttribute('color', new T.BufferAttribute(col, 3, true));
    return g;
  };
  const fill = (n, rgb) => { const a = new Uint8Array(n); for (let i = 0; i < n; i += 3) a.set(rgb, i); return a; };

  class View {
    /** separate: every part becomes an object of its own, so that it can be picked, hidden or moved. */
    constructor(data, separate = false) {
      const placed = data[data.length - 1].placed, shapes = {};
      for (const p of data.slice(0, -1)) shapes[p.k] = decode(p);
      this.root = new T.Group();
      this.groups = {};
      this.items = [];            // separate parts: k shape, u name of the piece, group, object, mesh, lines, rest position
      this.solid = new T.MeshPhongMaterial({ vertexColors: true, specular: 0x2a3033, shininess: 34 });
      this.lines = new T.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.62 });
      const lists = {};
      for (const it of placed) (lists[it.g] ??= []).push(it);
      for (const name in lists) {
        const g = (this.groups[name] = new T.Group());
        g.matrixAutoUpdate = false;
        this.root.add(g);
        if (separate) this.each(name, lists[name], shapes); else this.merge(g, lists[name], shapes);
      }
    }

    each(group, list, shapes) {
      this.shared ??= {};
      for (const { k, u, m } of list) {
        const s = shapes[k], geo = (this.shared[k] ??= [geometry(s), outline(s.edges, fill(s.edges.length, s.edgeColor))]);
        const o = new T.Group(), mesh = new T.Mesh(geo[0], this.solid), lines = new T.LineSegments(geo[1], this.lines);
        o.matrixAutoUpdate = false;
        o.matrix.set(...m, 0, 0, 0, 1);
        mesh.castShadow = mesh.receiveShadow = true;
        o.add(mesh, lines);
        o.userData = { k, u };
        this.groups[group].add(o);
        this.items.push({ k, u, group, object: o, mesh, lines, rest: o.matrix.clone() });
      }
    }

    /** All parts that move together become one mesh, which keeps the drawing fast. */
    merge(g, list, shapes) {
      let n = 0, e = 0;
      for (const { k } of list) { n += shapes[k].pos.length; e += shapes[k].edges.length; }
      const all = { pos: new Float32Array(n), nor: new Float32Array(n), col: new Uint8Array(n) }, ep = new Float32Array(e), ec = new Uint8Array(e);
      let o = 0, q = 0;
      for (const { k, m } of list) {
        const s = shapes[k];
        for (let i = 0; i < s.pos.length; i += 3) {
          for (let r = 0; r < 3; r++) {
            const [a, b, c, d] = [m[r * 4], m[r * 4 + 1], m[r * 4 + 2], m[r * 4 + 3]];
            all.pos[o + i + r] = a * s.pos[i] + b * s.pos[i + 1] + c * s.pos[i + 2] + d;
            all.nor[o + i + r] = a * s.nor[i] + b * s.nor[i + 1] + c * s.nor[i + 2];
          }
        }
        all.col.set(s.col, o);
        for (let i = 0; i < s.edges.length; i += 3) {
          for (let r = 0; r < 3; r++) ep[q + i + r] = m[r * 4] * s.edges[i] + m[r * 4 + 1] * s.edges[i + 1] + m[r * 4 + 2] * s.edges[i + 2] + m[r * 4 + 3];
          ec.set(s.edgeColor, q + i);
        }
        o += s.pos.length; q += s.edges.length;
      }
      const mesh = new T.Mesh(geometry(all), this.solid);
      mesh.castShadow = mesh.receiveShadow = true;
      g.add(mesh, new T.LineSegments(outline(ep, ec), this.lines));
    }

    put(name, m) { const g = this.groups[name]; g.matrix.copy(m); g.matrixWorldNeedsUpdate = true; }

    /** Shows a position. j: turn, lift_front, lift_rear, slide as in the control program; width: between the fingers. */
    pose(j, width) {
      const a = ArmCore.tiltOf(j), X = C.PIVOT_X, Z = C.PIVOT_Z, shut = (C.CLAW_OPEN_WIDTH - width) / 2, turn = new M4().makeRotationZ(j.turn * RAD);
      const up = (d) => chain(turn, move(0, 0, d)), hung = (d, x) => chain(turn, move(x, 0, Z + d), nose(a), move(-x, 0, -Z));
      const arm = chain(hung(j.lift_front, X), move(j.slide, 0, 0));
      this.put('turn', turn);
      this.put('lift_front', up(j.lift_front));
      this.put('lift_rear', up(j.lift_rear));
      this.put('plate_front', hung(j.lift_front, X));
      this.put('plate_rear', hung(j.lift_rear, -X));
      this.put('arm', arm);
      this.put('finger_left', chain(arm, move(0, -shut, 0)));
      this.put('finger_right', chain(arm, move(0, shut, 0)));
    }
  }

  // ------------------------------------------------------------------------------------------------ table
  const TABLE = { x0: -385, x1: 405, y0: -395, y1: 395, r: 30, t: 18 };

  /** Lines on the table top: squares of 10 cm, the area that the fingers reach, and the angle of the turn. */
  function drawTop(size) {
    const c = document.createElement('canvas'), W = TABLE.x1 - TABLE.x0, H = TABLE.y1 - TABLE.y0, k = size / W;
    c.width = size; c.height = Math.round(H * k);
    const d = c.getContext('2d');
    d.fillStyle = '#1f525d'; d.fillRect(0, 0, c.width, c.height);
    d.setTransform(k, 0, 0, -k, -TABLE.x0 * k, TABLE.y1 * k);        // from here on in mm, y to the left of the arm
    const r0 = C.PIVOT_X + C.CLAW_ALONG + C.SLIDE[0], r1 = C.PIVOT_X + C.CLAW_ALONG + C.SLIDE[1], a = C.TURN[1] * RAD;
    d.beginPath(); d.arc(0, 0, r1, -a, a); d.arc(0, 0, r0, a, -a, true); d.closePath(); d.fillStyle = 'rgba(160,214,214,.17)'; d.fill();
    d.strokeStyle = 'rgba(203,232,231,.30)'; d.lineWidth = 0.7;
    d.beginPath();
    for (let x = Math.ceil(TABLE.x0 / 100) * 100; x <= TABLE.x1; x += 100) { d.moveTo(x, TABLE.y0); d.lineTo(x, TABLE.y1); }
    for (let y = Math.ceil(TABLE.y0 / 100) * 100; y <= TABLE.y1; y += 100) { d.moveTo(TABLE.x0, y); d.lineTo(TABLE.x1, y); }
    d.stroke();
    d.strokeStyle = 'rgba(226,243,242,.85)'; d.lineWidth = 1.2;
    d.beginPath(); d.arc(0, 0, r1, -a, a); d.arc(0, 0, r0, a, -a, true); d.closePath(); d.stroke();
    d.beginPath();
    for (let t = -140; t <= 140; t += 10) { const s = t % 20 ? 5 : 10, q = t * RAD; d.moveTo(r1 * Math.cos(q), r1 * Math.sin(q)); d.lineTo((r1 + s) * Math.cos(q), (r1 + s) * Math.sin(q)); }
    d.stroke();
    d.fillStyle = 'rgba(226,243,242,.92)'; d.textAlign = 'center'; d.textBaseline = 'middle';
    const write = (text, r, t, px) => { d.save(); d.rotate(t * RAD); d.translate(r, 0); d.rotate(-Math.PI / 2); d.scale(1, -1); d.rotate(Math.PI); d.font = `500 ${px}px Barlow, "Segoe UI", sans-serif`; d.fillText(text, 0, 0); d.restore(); };
    for (let t = -140; t <= 140; t += 20) write((t > 0 ? '+' : t < 0 ? '−' : '') + Math.abs(t) + '°', r1 + 22, t, 13);
    write(Math.round(r0 / 10) + ' cm', r0 - 11, 10, 13); write(Math.round(r1 / 10) + ' cm', r1 - 12, 10, 13);
    return c;
  }

  function buildTable(anisotropy) {
    const { x0, x1, y0, y1, r, t } = TABLE, s = new T.Shape(), g = new T.Group();
    s.moveTo(x0 + r, y0); s.lineTo(x1 - r, y0); s.absarc(x1 - r, y0 + r, r, -Math.PI / 2, 0); s.lineTo(x1, y1 - r); s.absarc(x1 - r, y1 - r, r, 0, Math.PI / 2);
    s.lineTo(x0 + r, y1); s.absarc(x0 + r, y1 - r, r, Math.PI / 2, Math.PI); s.lineTo(x0, y0 + r); s.absarc(x0 + r, y0 + r, r, Math.PI, 1.5 * Math.PI);
    const top = new T.ShapeGeometry(s, 12), p = top.attributes.position, uv = top.attributes.uv;
    for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) - x0) / (x1 - x0), (p.getY(i) - y0) / (y1 - y0));
    const image = new T.CanvasTexture(drawTop(2048));
    image.anisotropy = anisotropy;
    const face = new T.Mesh(top, new T.MeshLambertMaterial({ map: image }));
    face.receiveShadow = true;
    // the edge shows the layers of the plywood
    const ply = document.createElement('canvas'), d = ply.getContext('2d');
    ply.width = 4; ply.height = 72;
    for (let k = 0; k < 13; k++) { d.fillStyle = k === 0 ? '#1f525d' : k % 2 ? '#e3cda4' : '#c7a877'; d.fillRect(0, Math.round((k * 72) / 13), 4, 7); }
    const wood = new T.CanvasTexture(ply), points = s.getPoints(12), side = new T.BufferGeometry(), sp = [], su = [], si = [];
    points.push(points[0]);
    points.forEach((q, i) => { sp.push(q.x, q.y, 0, q.x, q.y, -t); su.push(0, 1, 0, 0); if (i) { const b = 2 * i; si.push(b - 2, b - 1, b, b, b - 1, b + 1); } });
    side.setAttribute('position', new T.Float32BufferAttribute(sp, 3)); side.setAttribute('uv', new T.Float32BufferAttribute(su, 2)); side.setIndex(si); side.computeVertexNormals();
    g.add(face, new T.Mesh(side, new T.MeshLambertMaterial({ map: wood, side: T.DoubleSide })));
    g.position.z = -0.15;
    return g;
  }

  /** Scene, light, camera and mouse control that both pages share. */
  class Stage {
    constructor(host, label, { dark = false, shadows = true } = {}) {
      this.host = host;
      this.dirty = true;
      const scene = (this.scene = new T.Scene()), camera = (this.camera = new T.PerspectiveCamera(26, 1, 40, 9000));
      camera.up.set(0, 0, 1);
      const r = (this.renderer = new T.WebGLRenderer({ antialias: true, alpha: true }));
      r.setPixelRatio(Math.min(devicePixelRatio, 2));
      r.shadowMap.enabled = shadows;
      r.shadowMap.type = T.PCFSoftShadowMap;
      const el = r.domElement;
      el.tabIndex = 0;
      el.setAttribute('role', 'img');
      el.setAttribute('aria-label', label);
      host.prepend(el);
      scene.add(new T.HemisphereLight(0xf4fbff, 0x889da2, dark ? 0.6 : 0.66));
      const sun = new T.DirectionalLight(0xfff4e6, 0.6), fill = new T.DirectionalLight(0xdcecff, 0.2);
      sun.position.set(520, -760, 1350); sun.target.position.set(40, 0, 120);
      sun.castShadow = true;
      sun.shadow.mapSize.set(2048, 2048);
      Object.assign(sun.shadow.camera, { left: -640, right: 640, top: 640, bottom: -640, near: 300, far: 2700 });
      sun.shadow.bias = -0.0005; sun.shadow.normalBias = 1.1;
      fill.position.set(-900, 700, 500);
      scene.add(sun, sun.target, fill);
      this.table = buildTable(r.capabilities.getMaxAnisotropy());
      scene.add(this.table);
      const c = (this.controls = new T.OrbitControls(camera, el));
      c.enableDamping = !matchMedia('(prefers-reduced-motion: reduce)').matches;
      c.minDistance = 180; c.maxDistance = 4200; c.maxPolarAngle = 1.7;
      c.addEventListener('change', () => { this.dirty = true; });
      this.resize();
      new ResizeObserver(() => this.resize()).observe(host);
    }
    resize() {
      const w = this.host.clientWidth, h = this.host.clientHeight;
      if (!w || !h) return;
      this.renderer.setSize(w, h);
      this.camera.aspect = w / h;
      this.camera.fov = 26 * Math.max(1, Math.min(2, 1.25 / this.camera.aspect));      // narrow windows get a wider view
      this.camera.updateProjectionMatrix();
      this.dirty = true;
    }
    look(from, at) { this.controls.target.set(...at); this.camera.position.set(...from); this.controls.update(); this.dirty = true; }
    draw() { this.controls.update(); if (!this.dirty) return false; this.dirty = false; this.renderer.render(this.scene, this.camera); return true; }
    /** Place on the screen of a point in the scene: x, y in pixels, and whether it lies in front of the camera. */
    project(x, y, z) { const v = new T.Vector3(x, y, z).project(this.camera); return { x: ((v.x + 1) / 2) * this.host.clientWidth, y: ((1 - v.y) / 2) * this.host.clientHeight, front: v.z < 1 }; }
  }

  return { View, Stage, TABLE, drawTop };
})();
