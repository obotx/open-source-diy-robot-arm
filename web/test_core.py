"""Compares the simulation's JavaScript with the control program and the load calculation in Python. Needs Node.js.

  python3 test_core.py"""
import json
import random
import subprocess
import sys
import tempfile

import build                                            # sets the paths too
import loads
from stripe_arm import kinematics as K
from stripe_arm.kinematics import Joints, NotPossible
from stripe_arm.motion import AXES, duration

RUN = '''
const A = require(process.argv[2]), T = JSON.parse(require('fs').readFileSync(process.argv[3])), out = [];
const j = (v) => Object.fromEntries(A.AXES.map((n, i) => [n, v[i]])), list = (p) => A.AXES.map((n) => p[n]);
const tried = (f) => { try { return f(); } catch (e) { if (typeof e !== 'string') throw e; return e; } };
for (const [what, ...v] of T) {
  if (what === 'forward') { const p = A.forward(j(v[0])); out.push([p.height, p.reach, p.tilt, p.turn]); }
  if (what === 'clearance') out.push(A.clearance(j(v[0])));
  if (what === 'check') out.push(tried(() => { A.check(j(v[0])); return null; }));
  if (what === 'plan') out.push(tried(() => A.plan(j(v[0]), j(v[1])).map(list)));
  if (what === 'flattest') out.push(tried(() => list(A.flattest(v[0], v[1], 0, v[2]))));
  if (what === 'loads') out.push(A.loads(v[0], v[1] * A.RAD, v[2]));
  if (what === 'time') { const s = new A.Simulation(); s.machine.j = j(v[0]); s.aim = j(v[0]); s.go(j(v[1])); let t = 0; while (s.machine.moving() && t < 60) { s.step(); t += A.DT; } out.push([t, ...list(s.machine.j)]); }
  if (what === 'off') { const s = new A.Simulation(), m = s.machine; m.j = { turn: 0, lift_front: 200, lift_rear: 200, slide: 110 }; m.payload = 0.5; m.v.lift_front = m.v.lift_rear = -70; m.cut(); for (let k = 0; k < 2000; k++) m.step(); out.push([200 - m.j.lift_front, 200 - m.j.lift_rear]); }
}
console.log(JSON.stringify(out));
'''
rnd = random.Random(7)


def some(free=True):
    while True:
        lf = rnd.uniform(0, 305)
        j = Joints(rnd.uniform(-140, 140), lf, max(0, min(305, lf + rnd.uniform(-68, 68))), rnd.uniform(0, 110))
        if not free:
            return j
        try:
            K.check(j)
            return j
        except NotPossible:
            pass


def tried(f):
    try:
        return f()
    except NotPossible as e:
        return str(e)


tasks, want = [], []
for _ in range(400):
    j = some(False)
    tasks += [('forward', j), ('clearance', j), ('check', j)]
    want += [list(K.forward(j)), list(K.clearance(j)), tried(lambda: K.check(j))]
for _ in range(120):
    a, b = some(), some()
    tasks.append(('plan', a, b))
    want.append(tried(lambda: [list(p) for p in K.plan(a, b)]))
    h, r, t = rnd.uniform(10, 580), rnd.uniform(200, 350), rnd.choice([None, rnd.uniform(-37, 37)])
    tasks.append(('flattest', h, r, t))
    want.append(tried(lambda: list(K.flattest(h, r, 0, t))))
arm = loads.Arm()
for _ in range(100):
    s, t, m = rnd.uniform(0, 110), rnd.uniform(-37, 37), rnd.uniform(0, .5)
    tasks.append(('loads', s, t, m))
    want.append(list(arm.loads(s, t, m)))
for _ in range(30):
    a, b = some(), some()
    if K.way_is_free(a, b):
        tasks.append(('time', a, b))
        want.append([duration([a, b]), *b])
tasks.append(('off',))
want.append(loads.after_power_off()[0])

with tempfile.TemporaryDirectory() as d:
    for name, text in (('core.js', build.core()), ('run.js', RUN), ('tasks.json', json.dumps(tasks))):
        open(f'{d}/{name}', 'w', encoding='utf-8').write(text)
    got = json.loads(subprocess.run(['node', f'{d}/run.js', f'{d}/core.js', f'{d}/tasks.json'], check=True, capture_output=True, text=True).stdout)

room = dict(forward=1e-6, clearance=1e-6, plan=1e-6, flattest=1e-6, loads=.15, time=.12, off=1.5)     # largest difference that is all right
worst, bad = {}, 0


def flat(v):
    return [x for q in v for x in flat(q)] if isinstance(v, (list, tuple)) else [v]


for task, w, g in zip(tasks, want, got):
    what, w, g = task[0], flat(w), flat(g)
    same = len(w) == len(g)
    for p, q in zip(w, g) if same else ():
        if isinstance(p, float) or isinstance(p, int):
            d = abs(p - q) if isinstance(q, (int, float)) else 1e9
            worst[what] = max(worst.get(what, 0), d)
            same = same and d <= room.get(what, 1e-6)
        else:
            same = same and p == q
    if not same:
        bad += 1
        if bad < 9:
            print('different:', task, w, g)
print(len(tasks), 'comparisons,', bad, 'different. Largest differences:', {k: round(v, 5) for k, v in worst.items()})
sys.exit(bool(bad))
