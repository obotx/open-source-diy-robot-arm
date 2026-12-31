'use strict';
/* OpenBuild Stripe arm, simulation part 1: geometry, limits, movements and forces. No graphics in here.

   It follows the control program in software/stripe_arm: the same numbers (written in by build.py from config.py),
   the same limits, the same ways round obstacles and the same order when homing. Lengths in mm, angles in degrees,
   forces in N. The weights come from calc/masses.csv. */

const ArmCore = (() => {
  const C = /*CONFIG*/ null;
  const RAD = Math.PI / 180, G = 9.81, LEVER = 2 * C.PIVOT_X;
  const AXES = ['turn', 'lift_front', 'lift_rear', 'slide'];
  const MAX_STEP = 68.5;          // the lifts may never differ by more than this: 37 degrees
  const START = { turn: 0, lift_front: 100, lift_rear: 100, slide: 20 };
  const PARK = { turn: 0, lift_front: 5, lift_rear: 5, slide: 0 };
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const mix = (a, b, t) => Object.fromEntries(AXES.map((n) => [n, a[n] + (b[n] - a[n]) * t]));

  // ------------------------------------------------------------------------------------------------ geometry
  const tiltOf = (j) => Math.atan2(j.lift_front - j.lift_rear, LEVER);

  /** Where the middle between the fingers is. */
  function forward(j) {
    const a = tiltOf(j), along = C.CLAW_ALONG + j.slide;
    return {
      height: C.PIVOT_Z + j.lift_front + along * Math.sin(a) - C.CLAW_BELOW * Math.cos(a),
      reach: C.PIVOT_X + along * Math.cos(a) + C.CLAW_BELOW * Math.sin(a),
      tilt: a / RAD,
      turn: j.turn,
    };
  }

  /** Motor positions for a position of the claw. Throws the reason if an axis would have to go beyond its end. */
  function inverse(p) {
    if (Math.abs(p.tilt) > C.TILT[1] + 1e-6) throw `the arm tilts by ${C.TILT[1]} degrees at most`;
    const a = p.tilt * RAD, along = (p.reach - C.PIVOT_X - C.CLAW_BELOW * Math.sin(a)) / Math.cos(a);
    const front = p.height - C.PIVOT_Z - along * Math.sin(a) + C.CLAW_BELOW * Math.cos(a);
    const j = { turn: p.turn, lift_front: front, lift_rear: front - LEVER * Math.tan(a), slide: along - C.CLAW_ALONG };
    checkEnds(j);
    return j;
  }

  function checkEnds(j) {
    const e = 1e-6, lo = Math.min(j.lift_front, j.lift_rear), hi = Math.max(j.lift_front, j.lift_rear);
    if (Math.abs(j.turn) > C.TURN[1] + e) throw `the arm turns by ${C.TURN[1]} degrees to each side at most`;
    if (j.slide < C.SLIDE[0] - e) throw 'too close: the slide is all the way in';
    if (j.slide > C.SLIDE[1] + e) throw 'too far: the slide is all the way out';
    if (lo < C.LIFT[0] - e) throw 'too low for this tilt: a lift is at its lower end';
    if (hi > C.LIFT[1] + e) throw 'too high for this tilt: a lift is at its upper end';
    if (hi - lo > MAX_STEP + 0.1) throw `the arm tilts by ${C.TILT[1]} degrees at most`;
  }

  // points of the arm's underside, close enough together that nothing fits in between
  const POINTS = [];
  C.UNDERSIDE.forEach(([u0, w0, b0], i) => {
    if (i === C.UNDERSIDE.length - 1) return POINTS.push([u0, w0, b0]);
    const [u1, w1, b1] = C.UNDERSIDE[i + 1], n = Math.max(1, Math.trunc((u1 - u0) / 6));
    for (let k = 0; k < n; k++) POINTS.push([u0 + ((u1 - u0) * k) / n, w0 + ((w1 - w0) * k) / n, Math.max(b0, b1)]);
  });

  /** Does a strip of the arm, x from the turning axis and 2 * half wide, lie over one of the legs? */
  function overLeg(x, half, turn) {
    const ax = Math.abs(x);
    if (Math.min(ax, Math.hypot(x, half)) > C.LEG_R) return false;
    return C.LEG_ANGLES.some((leg) => {
      const d = (turn - leg + (x < 0 ? 180 : 0)) * RAD, c = Math.cos(d), s = Math.sin(d);
      return ax * c + half * Math.abs(s) > 0 && Math.abs(ax * s) - half * Math.abs(c) < C.LEG_HALF && ax * c - half * Math.abs(s) < C.LEG_R;
    });
  }

  /** Smallest free height under the arm, what lies there, and how much the program wants to keep free. */
  function clearance(j) {
    const a = tiltOf(j), c = Math.cos(a), s = Math.sin(a);
    let best = [1e9, 'table', 0];
    for (const [u0, w, half] of POINTS) {
      const u = u0 + j.slide, x = C.PIVOT_X + u * c - w * s, z = C.PIVOT_Z + j.lift_front + u * s + w * c;
      let found;
      if (Math.abs(x) <= C.PLATE_R) {
        let top = C.PLATE_TOP;
        for (const [lo, hi, t] of C.ON_PLATE) if (lo <= x && x <= hi) top = t;
        found = [z - top, 'plate', C.GAP];
      } else if (z < C.LEG_TOP + C.GAP + 1 && overLeg(x, half, j.turn)) found = [z - C.LEG_TOP, 'legs', C.GAP];
      else found = [z, 'table', C.TABLE_GAP];
      if (found[0] - found[2] < best[0] - best[2]) best = found;
    }
    return best;
  }
  const WHY = { plate: 'the arm would touch the turning plate', legs: 'the claw would touch a leg of the base', table: 'the claw would touch the table' };

  function check(j) {
    checkEnds(j);
    const [free, what, needed] = clearance(j);
    if (free < needed) throw WHY[what];
  }
  const allowed = (j) => { try { check(j); return true; } catch (e) { if (typeof e !== 'string') throw e; return false; } };

  function wayIsFree(a, b) {
    const n = Math.max(1, Math.trunc(Math.max(...AXES.map((k) => Math.abs(a[k] - b[k]))) / 3));
    for (let k = 1; k <= n; k++) if (!allowed(mix(a, b, k / n))) return false;
    return true;
  }

  /** Way from a to b: straight if possible, else up, across and down. Throws the reason if there is none. */
  function plan(a, b) {
    check(b);
    if (wayIsFree(a, b)) return [b];
    const up = (j, h) => { const d = Math.min(h, C.LIFT[1] - Math.max(j.lift_front, j.lift_rear)); return { ...j, lift_front: j.lift_front + d, lift_rear: j.lift_rear + d }; };
    for (let h = 20; h < 320; h += 20) {
      const p = up(a, h), q = up(b, h);
      if (wayIsFree(a, p) && wayIsFree(p, q) && wayIsFree(q, b)) return [p, q, b];
    }
    throw 'the way there is blocked. Raise the arm first';
  }

  /** Motor positions for a height and reach, with the given tilt or else with as little tilt as possible. */
  function flattest(height, reach, turn = 0, wanted = null) {
    const at = (tilt) => { const j = inverse({ height, reach, tilt, turn }); check(j); return j; };
    if (wanted !== null) return at(wanted);
    let first = null;
    for (let k = 0; k <= C.TILT[1]; k++) {
      for (const tilt of k ? [-k, k] : [0]) {
        try { return at(tilt); } catch (e) { if (typeof e !== 'string') throw e; first = first || e; }
      }
    }
    throw first;
  }

  // ------------------------------------------------------------------------------------------------ forces
  const W = C.WEIGHTS;            // each: m = mass in kg, u = its middle from the front pivot along the arm, uu = mean square of that, w = height over the pivots
  const RUB = 10;                 // N, the two nylon washers in the claw sleeve brake the slide

  /** Pull on front lift, rear lift and slide at rest. */
  function loads(slide, tilt, payload) {
    const c = Math.cos(tilt), s = Math.sin(tilt);
    const items = [[W.arm.m, W.arm.u + slide, W.arm.w], [W.plate_front.m, W.plate_front.u, W.plate_front.w], [payload, C.CLAW_ALONG + slide, -C.CLAW_BELOW]];
    let weight = 0, moment = 0;
    for (const [m, u, w] of items) { weight += m * G; moment += m * G * (u * c - w * s); }
    const rear = -moment / (LEVER / c);
    return [weight - rear * c + W.lift_front.m * G, rear * c + (W.lift_front.m + W.plate_rear.m) * G, (W.arm.m + payload) * G * s];
  }

  /** Both lifts carry one arm. How much each one pushes back when they speed up: [a, b, d] of the matrix [[a, b], [b, d]]. */
  function inertia(slide, payload) {
    let a = 0, b = 0, d = 0;
    const add = (m, q, qq) => { a += m * (1 + 2 * q + qq); b -= m * (q + qq); d += m * qq; };   // every mass moves with (1 + q) front - q rear
    for (const g of ['plate_front', 'lift_front', 'plate_rear', 'lift_rear']) add(W[g].m, W[g].u / LEVER, W[g].uu / LEVER ** 2);
    add(W.arm.m, (W.arm.u + slide) / LEVER, (W.arm.uu + 2 * slide * W.arm.u + slide * slide) / LEVER ** 2);
    const q = (C.CLAW_ALONG + slide) / LEVER;
    add(payload, q, q * q);
    return [a, b, d];
  }

  // ------------------------------------------------------------------------------------------------ the arm
  const DT = 0.001;
  const zero = () => Object.fromEntries(AXES.map((n) => [n, 0]));

  /** Four motors, brakes and claw. Step motors follow their commands exactly as long as they are strong enough, and these are. */
  class Machine {
    constructor() {
      this.j = { ...START };
      this.v = zero();
      this.acc = zero();
      this.power = true;
      this.brakes = false;        // true: closed
      this.sinceCut = 0;
      this.payload = 0;           // kg in the claw
      this.width = C.CLAW_OPEN_WIDTH;
      this.wide = C.CLAW_OPEN_WIDTH;    // commanded width
      this.stopWidth = 0;         // the fingers can't close further than this: something is between them
      this.way = [];              // points that the arm goes through
      this.limit = null;          // speed limits other than the normal ones
      this.braking = -1;          // counts down to a stop, then the arm slows down
      this.pull = [0, 0, 0];
      this.sunk = 0;
    }
    moving() { return this.way.length > 0 || AXES.some((n) => this.v[n] !== 0); }
    clawMoving() { return this.power && Math.abs(this.width - Math.max(this.wide, this.stopWidth)) > 0.01; }

    /** The arm stops after 0.2 s, because that much is already on its way to the motors. It slows down twice as hard as usual. */
    halt() { if (this.moving() && this.braking < 0) this.braking = 0.2; }

    cut() {
      if (!this.power) return;
      this.power = false; this.sinceCut = 0; this.way = []; this.braking = -1;
      this.from = { ...this.j };
    }

    step() {
      if (this.power) this.drive(); else this.coast();
      // the servo moves the claw at its own speed
      if (this.power) {
        const goal = Math.max(this.wide, this.stopWidth), d = goal - this.width, most = (C.CLAW_OPEN_WIDTH / C.CLAW_TIME) * DT;
        this.width += clamp(d, -most, most);
      }
      this.forces();
    }

    drive() {
      const speed = this.limit || C.SPEED, hard = this.braking === 0 ? 2 : 1;
      let want = zero();
      if (this.braking > 0) this.braking = Math.max(0, this.braking - DT);
      if (this.braking !== 0 && this.way.length) {
        // one pace for all axes, so that they arrive together: r = part of the full speed, left = seconds at full speed
        const to = this.way[0];
        let left = 0, most = Infinity;
        for (const n of AXES) left = Math.max(left, Math.abs(to[n] - this.j[n]) / speed[n][0]);
        if (left < 1e-5) {
          this.j = { ...to }; this.way.shift();
          for (const n of AXES) this.v[n] = 0;
          this.acc = zero();
          return;
        }
        for (const n of AXES) { const u = Math.abs(to[n] - this.j[n]) / left; if (u > 1e-9) most = Math.min(most, speed[n][1] / u); }
        const r = Math.min(1, Math.sqrt(2 * most * left), left / DT);
        for (const n of AXES) want[n] = (r * (to[n] - this.j[n])) / left;
      }
      let still = true;
      for (const n of AXES) {
        const a = speed[n][1] * hard, near = Math.abs(want[n]) < a * DT * 1.5 && Math.abs(this.v[n]) < a * DT * 1.5;
        const dv = near ? want[n] - this.v[n] : clamp(want[n] - this.v[n], -a * DT, a * DT);
        this.v[n] += dv; this.acc[n] = near ? 0 : dv / DT;
        this.j[n] += this.v[n] * DT;
        if (this.v[n] !== 0) still = false;
      }
      if (this.braking === 0 && still) { this.way = []; this.braking = -1; }
    }

    /** Without power: turn and slide run out by friction, the brakes catch both lifts after 50 ms. */
    coast() {
      this.sinceCut += DT;
      const { j, v } = this, hold = this.sinceCut >= C.BRAKE_DELAY ? C.BRAKE_PULL : 0;
      this.brakes = hold > 0;
      v.turn -= clamp(v.turn, -90 * DT, 90 * DT);
      const [pf, pr, ps] = loads(j.slide, tiltOf(j), this.payload), [a, b, d] = inertia(j.slide, this.payload), det = a * d - b * b, ms = W.arm.m + this.payload;
      // friction h works against the movement w; at rest it holds as much as is needed. What is left moves the arm
      const left = (p, w, h) => (Math.abs(w) > 1e-4 ? -p - Math.sign(w) * h : -p + Math.sign(p) * Math.min(h, Math.abs(p)));
      const n = 100, dt = DT / n;
      let vf = v.lift_front / 1000, vr = v.lift_rear / 1000, vs = v.slide / 1000, f = 0, r = 0;
      for (let k = 0; k < n; k++) {
        f = left(pf, vf, hold); r = left(pr, vr, hold);
        vf += ((d * f - b * r) / det) * dt; vr += ((a * r - b * f) / det) * dt;
        vs += (left(ps, vs, RUB) / ms) * dt;
        j.lift_front += vf * 1000 * dt; j.lift_rear += vr * 1000 * dt; j.slide += vs * 1000 * dt;
      }
      this.held = hold ? [pf + f, pr + r] : [0, 0];
      const rest = (w, s) => (Math.abs(w) < 2e-3 && s ? 0 : w * 1000);
      v.lift_front = rest(vf, hold && Math.abs(vr) < 2e-3); v.lift_rear = rest(vr, hold && Math.abs(vf) < 2e-3); v.slide = rest(vs, Math.abs(ps) < RUB);
      j.turn += v.turn * DT;
      for (const k of AXES) {
        const [lo, hi] = C.STOPS[k];
        if (j[k] < lo || j[k] > hi) { j[k] = clamp(j[k], lo, hi); v[k] = 0; }
      }
      // the arm can't tilt further than about 40 degrees
      const over = Math.abs(j.lift_front - j.lift_rear) - MAX_STEP - 6;
      if (over > 0) { const k = j.lift_front < j.lift_rear ? 'lift_front' : 'lift_rear'; j[k] += over; v[k] = 0; }
      this.sunk = Math.max(0, this.from.lift_front - j.lift_front, this.from.lift_rear - j.lift_rear);
    }

    /** Pull of the three belts, for the chart. */
    forces() {
      const { j, v, acc } = this;
      if (!this.power) {
        const s = loads(j.slide, tiltOf(j), this.payload);
        const quiet = AXES.every((n) => v[n] === 0);
        this.pull = quiet && this.brakes ? [s[0], s[1], 0] : [this.held ? this.held[0] : 0, this.held ? this.held[1] : 0, 0];
        return;
      }
      const s = loads(j.slide, tiltOf(j), this.payload), [a, b, d] = inertia(j.slide, this.payload), af = acc.lift_front / 1000, ar = acc.lift_rear / 1000;
      this.pull = [s[0] + a * af + b * ar, s[1] + b * af + d * ar, s[2] + (W.arm.m + this.payload) * (acc.slide / 1000) + (Math.abs(v.slide) > 0.5 ? Math.sign(v.slide) * RUB : 0)];
    }
  }

  // ------------------------------------------------------------------------------------------------ things on the table
  const CAN = { r: 33, h: 122, m: 0.5 };
  const PLACE_A = { x: 326.5, y: 0, z: 0 };                                                      // the can's first place, on the table
  const STAND = { x: 326.5 * Math.cos(-137 * RAD), y: 326.5 * Math.sin(-137 * RAD), top: 150, r: 48, post: 14, foot: 60 };
  const CUBES = { 0: 0, 0.2: 40, 0.5: 58 };                                                      // edge of the block that stands for a weight
  // the claw seen from above, from the middle of the fingers: [from, to, half width] of plate and guide, and the fingers
  const BODY = [[-102, -58, 14], [-58, -28, 31], [-36, -25, 50]], FINGER = [-25, 25, 12];

  class World {
    constructor(machine) { this.m = machine; this.can = { x: PLACE_A.x, y: PLACE_A.y, z: 0, lean: 0, yaw: 0, held: false, vz: 0 }; this.weight = 0; }
    /** Middle of the fingers and the directions along, across and up from the arm. */
    claw() {
      const p = forward(this.m.j), t = p.turn * RAD, a = p.tilt * RAD;
      return { x: p.reach * Math.cos(t), y: p.reach * Math.sin(t), z: p.height, turn: p.turn, tilt: p.tilt,
        e: [Math.cos(a) * Math.cos(t), Math.cos(a) * Math.sin(t), Math.sin(a)], s: [-Math.sin(t), Math.cos(t), 0], n: [-Math.sin(a) * Math.cos(t), -Math.sin(a) * Math.sin(t), Math.cos(a)] };
    }
    step() {
      const c = this.can, g = this.claw(), m = this.m, across = CAN.r * 2;
      if (c.held) {
        if (m.width > across + 1.5 || !m.power) { c.held = false; c.vz = 0; m.payload = this.weight; m.stopWidth = 0; } else {
          const [du, dw] = this.grip;
          c.x = g.x + g.e[0] * du + g.n[0] * dw; c.y = g.y + g.e[1] * du + g.n[1] * dw; c.z = g.z + g.e[2] * du + g.n[2] * dw;
          c.lean = g.tilt; c.yaw = g.turn;
          return;
        }
      }
      if (this.weight) { m.stopWidth = CUBES[this.weight]; m.payload = m.power ? this.weight : 0; if (!m.power || m.width > CUBES[this.weight] + 1.5) { this.weight = 0; m.payload = 0; m.stopWidth = 0; } return; }
      // where the can stands, seen from the claw
      const dx = c.x - g.x, dy = c.y - g.y, t = g.turn * RAD, flat = c.lean < 45;
      let u = dx * Math.cos(t) + dy * Math.sin(t), w = -dx * Math.sin(t) + dy * Math.cos(t);
      const mid = g.z - c.z, low = flat ? 0 : 0, high = flat ? CAN.h : 2 * CAN.r;
      const beside = flat && mid + 12 > low && mid - 12 < high;
      const between = beside && Math.abs(w) < 14 && Math.abs(u) < 20 && Math.abs(g.tilt) < 12 && mid > 14 && mid < high - 6;
      m.stopWidth = between ? across : 0;
      if (between && m.width <= across + 0.05 && m.wide < across) {
        // the fingers take hold, and pull the can to their middle
        const k = -w; c.x += -Math.sin(t) * k; c.y += Math.cos(t) * k;
        const rx = c.x - g.x, ry = c.y - g.y, rz = c.z - g.z;
        this.grip = [rx * g.e[0] + ry * g.e[1] + rz * g.e[2], rx * g.n[0] + ry * g.n[1] + rz * g.n[2]];
        c.held = true; c.vz = 0; m.payload = CAN.m;
        return;
      }
      if (beside) this.push(u, w, t, g);
      // falls until something is under it
      const onStand = Math.hypot(c.x - STAND.x, c.y - STAND.y) < STAND.r - 4 && c.z >= STAND.top - 1;
      const ground = onStand ? STAND.top : 0;
      if (c.z > ground) {
        c.vz -= G * 1000 * DT; c.z = Math.max(ground, c.z + c.vz * DT);
        if (c.z === ground) { if (Math.abs(c.lean) > 12 || c.vz < -1600) { c.fallen = true; } else c.lean = 0; c.vz = 0; }
      }
      if (c.fallen && c.lean !== 90) c.lean = Math.min(90, Math.abs(c.lean) + 300 * DT);
    }
    /** The claw pushes the can aside: moves it out of every part of the claw by the shortest way. */
    push(u, w, t, g) {
      const half = this.m.width / 2, c = this.can, R = CAN.r;
      const boxes = [...BODY.map(([a, b, h]) => [a, b, -h, h]), [FINGER[0], FINGER[1], half, half + FINGER[2]], [FINGER[0], FINGER[1], -half - FINGER[2], -half]];
      let mu = 0, mw = 0;
      for (const [a, b, lo, hi] of boxes) {
        const pu = u + mu, pw = w + mw, nu = clamp(pu, a, b), nw = clamp(pw, lo, hi), d = Math.hypot(pu - nu, pw - nw);
        if (d < R && d > 1e-6) { mu += ((pu - nu) / d) * (R - d); mw += ((pw - nw) / d) * (R - d); } else if (d <= 1e-6) mu += b + R - pu;
      }
      if (!mu && !mw) return;
      c.x += mu * Math.cos(t) - mw * Math.sin(t); c.y += mu * Math.sin(t) + mw * Math.cos(t);
    }
    /** Does the claw, or the can in it, stand in the stand? */
    touchesStand() {
      const g = this.claw(), t = g.turn * RAD, dx = STAND.x - g.x, dy = STAND.y - g.y, u = dx * Math.cos(t) + dy * Math.sin(t), w = Math.abs(-dx * Math.sin(t) + dy * Math.cos(t));
      const low = this.can.held ? Math.min(g.z - 12, this.can.z) : g.z - 12;
      return u > -(110 + STAND.r) && u < 25 + STAND.r && w < STAND.r + this.m.width / 2 && low < STAND.top - 0.5;
    }
  }

  // ------------------------------------------------------------------------------------------------ control program
  class Simulation {
    constructor() {
      this.machine = new Machine();
      this.world = new World(this.machine);
      this.t = 0; this.rest = 0;
      this.state = 'ready'; this.message = 'Ready';
      this.job = null; this.jobName = ''; this.wait = null;
      this.aim = { ...START };
      this.part = null;           // what a tour shows at the moment
    }
    pose() { return forward(this.machine.j); }

    /** New position of the claw. What isn't given stays. Returns null, or why the arm can't go there. */
    goto({ height = null, reach = null, tilt = null, turn = null }) {
      const now = forward(this.aim);
      try {
        const j = height === null && reach === null && tilt === null ? { ...this.aim, turn: turn ?? now.turn } : flattest(height ?? now.height, reach ?? now.reach, turn ?? now.turn, tilt);
        return this.go(j);
      } catch (e) { if (typeof e !== 'string') throw e; return e; }
    }
    /** New positions of the motors. */
    motors(change) { return this.go({ ...this.aim, ...change }); }
    go(j) {
      if (this.state !== 'ready') return this.state === 'off' ? 'press Home first' : 'the arm is not ready';
      try {
        check(j);
        const m = this.machine;
        m.way = plan(m.j, j).map((p) => ({ ...p }));
        m.braking = -1; m.limit = null; this.aim = { ...j };
        return null;
      } catch (e) { if (typeof e !== 'string') throw e; return e; }
    }
    grip(width) { this.machine.wide = clamp(width, 0, C.CLAW_OPEN_WIDTH); return null; }

    // jobs are written as a sequence of commands with waits in between
    start(name, steps) { this.job = steps; this.jobName = name; this.wait = null; }
    cancel() { this.job = null; this.jobName = ''; this.wait = null; this.part = null; }
    stop() {
      const homing = this.state === 'homing', busy = !!this.job;
      this.cancel(); this.machine.halt();
      if (homing) { this.state = 'off'; this.message = 'Homing stopped. Press Home to start again'; this.machine.way = []; } else if (this.state === 'ready') { this.halted = true; this.message = busy ? 'Demo stopped' : 'Stopped'; }
    }
    *still() { yield () => !this.machine.moving() && !this.machine.clawMoving(); }
    *pause(s) { const end = this.t + s; yield () => this.t >= end; }
    *to(p) { const why = this.goto(p); if (why) { this.message = 'Stopped: ' + why; this.cancel(); yield () => false; } yield* this.still(); }
    *hand(w) { this.grip(w); yield* this.still(); yield* this.pause(0.15); }

    home() { if (this.machine.power && this.state !== 'homing') this.start('home', this.homing()); }
    *homing() {
      const m = this.machine, touch = (n, end) => { m.limit = { ...C.SPEED, [n]: [C.HOMING_SPEED[n], C.SPEED[n][1]] }; m.way = [{ ...m.j, [n]: end }]; };
      this.state = 'homing'; this.message = 'Homing: lifts';
      m.halt(); yield () => !m.moving();
      if (!this.world.can.held) this.grip(C.CLAW_OPEN_WIDTH);
      m.brakes = false; yield* this.pause(0.5);
      const low = C.STOPS.lift_front[0];
      while (m.j.lift_front > low || m.j.lift_rear > low) {
        for (const n of ['lift_front', 'lift_rear']) if (m.j[n] > low) { touch(n, Math.max(low, m.j[n] - C.HOMING_STEP)); yield () => !m.moving(); }
      }
      for (const [n, text] of [['slide', 'Homing: arm in'], ['turn', 'Homing: turn']]) { this.message = text; touch(n, C.STOPS[n][0]); yield () => !m.moving(); }
      this.message = 'Homing: starting position';
      m.limit = null;
      m.way = [{ turn: C.TURN[0], lift_front: 60, lift_rear: 60, slide: 0 }, { ...START }];
      yield () => !m.moving();
      this.aim = { ...START }; this.state = 'ready'; this.message = 'Ready'; this.cancel();
    }
    park() { const why = this.go(PARK); if (!why) { this.cancel(); this.message = 'Parking'; } return why; }

    /** Takes the can from the table, puts it on the stand and brings it back. */
    demo() { if (this.state === 'ready') this.start('demo', this.demonstration()); }
    *demonstration() {
      const w = this.world, grip = 80;
      if (w.weight) { w.weight = 0; this.machine.payload = 0; this.machine.stopWidth = 0; }
      if (w.can.held) yield* this.hand(C.CLAW_OPEN_WIDTH);
      this.message = 'Taking the can'; yield* this.hand(C.CLAW_OPEN_WIDTH);
      if (Math.hypot(w.can.x - PLACE_A.x, w.can.y - PLACE_A.y) > 3 || w.can.z > 0 || w.can.lean) { yield* this.to({ height: 330, reach: 244.5 }); Object.assign(w.can, { ...PLACE_A, lean: 0, fallen: false, held: false, vz: 0 }); }
      const reach = PLACE_A.x - 12, spots = [[0, 0], [-137, STAND.top]];
      for (const [from, to] of [spots, [...spots].reverse()]) {
        this.message = 'Taking the can';
        yield* this.to({ height: from[1] + 165, reach, turn: from[0] });
        yield* this.to({ height: from[1] + grip }); yield* this.hand(CAN.r * 2 - 10);
        this.message = 'Carrying the can';
        yield* this.to({ height: Math.max(from[1], to[1]) + grip + 35 }); yield* this.to({ turn: to[0] });
        this.message = 'Putting it down';
        yield* this.to({ height: to[1] + grip }); yield* this.hand(C.CLAW_OPEN_WIDTH);
        yield* this.to({ height: to[1] + 165 }); yield* this.pause(0.6);
      }
      yield* this.to({ height: 180, reach: 244.5, turn: 0 });
      this.message = 'Ready'; this.cancel();
    }
    /** Shows every movement by itself. */
    tour() { if (this.state === 'ready') this.start('tour', this.showing()); }
    *showing() {
      const say = (part, text) => { this.part = part; this.message = text; };
      this.message = 'Starting position'; yield* this.to({ height: 230, reach: 244.5, tilt: 0, turn: 0 });
      const J = (c) => { this.motors(c); return this.still(); };
      say('turn', 'Turn: the motor pulls the column round the fixed wheel'); yield* J({ turn: 60 }); yield* J({ turn: -60 }); yield* J({ turn: 0 });
      say('lifts', 'Both lifts together: up and down'); yield* J({ lift_front: 290, lift_rear: 290 }); yield* J({ lift_front: 120, lift_rear: 120 });
      say('slide', 'Slide: the whole arm goes out and in'); yield* J({ slide: 110 }); yield* J({ slide: 0 }); yield* J({ slide: 55 });
      say('tilt', 'One lift further than the other: the arm tilts'); yield* J({ lift_front: 188, lift_rear: 120 }); yield* J({ lift_front: 120, lift_rear: 188 }); yield* J({ lift_front: 120, lift_rear: 120 });
      say('claw', 'Claw: one servo moves both fingers'); yield* this.hand(5); yield* this.hand(90); yield* this.hand(5); yield* this.hand(90);
      this.part = null; yield* this.to({ height: 180, reach: 244.5, tilt: 0, turn: 0 });
      this.message = 'Ready'; this.cancel();
    }

    /** The red button: 24 V off for all motors and the claw. */
    cutPower() { this.cancel(); this.machine.cut(); this.state = 'cut'; this.message = 'Stop button pressed: no power'; }
    /** Turn the button to release it, then the motor board has to start again. */
    release() {
      if (this.state !== 'cut') return;
      this.start('reset', (function* (s) {
        s.state = 'offline'; s.message = 'Starting the motor board again';
        yield* s.pause(2.5);
        s.machine.power = true; s.machine.brakes = true; s.machine.acc = zero();
        s.machine.wide = s.machine.width; s.state = 'off'; s.message = 'Connected. Press Home'; s.cancel();
      })(this));
    }

    step() {
      this.t += DT;
      if (this.job && (!this.wait || this.wait())) { const r = this.job.next(); if (!r.done) this.wait = r.value; else if (this.job) this.cancel(); }
      this.machine.step(); this.world.step();
      if (this.halted && !this.machine.moving()) { this.halted = false; this.aim = { ...this.machine.j }; }
      if (this.message === 'Parking' && !this.machine.moving()) this.message = 'Parked';
    }
    advance(dt, each) {
      this.rest = Math.min(this.rest + dt, 0.6);
      while (this.rest >= DT) { this.rest -= DT; this.step(); if (each) each(); }
    }
  }

  return { C, RAD, AXES, START, PARK, CAN, STAND, CUBES, DT, forward, inverse, clearance, check, allowed, wayIsFree, plan, flattest, loads, inertia, tiltOf, clamp, Machine, World, Simulation };
})();
if (typeof module !== 'undefined') module.exports = ArmCore;
