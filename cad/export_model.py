"""Writes the 3D model for the web pages: every part as a compact triangle mesh with its colours, plus the placed parts.

  python3 export_model.py      reads ../step/openbuild_stripe_arm.step, writes ../web/model.json; then run ../web/build.py"""
import base64
import json
import os
import re

import numpy as np

from step_reader import load

# (deviation in mm, angle in radians) of the triangles: large round parts need smaller angles to look round
FINE = {'Fixed wheel': (.1, .12), 'Turning plate': (.1, .12), 'Turntable ring, outer half': (.1, .12), 'Turntable ring, inner half': (.1, .12), 'Turning belt': (.1, .1),
        'Stop button': (.1, .25), 'Motor board SKR Pico': (.2, .7), 'Raspberry Pi Zero 2 W': (.2, 1.1), 'Supply cable': (.2, .5), 'Cable of the stop button': (.2, .6),
        'Supply cable on the turning plate': (.2, .5), 'Fan 40 mm': (.2, .5), 'Lid of the electronics box': (.15, .45), 'Electronics box': (.15, .45)}
GROUP = {'Base': 'base', 'Turning column': 'turn', 'Front lift carriage': 'lift_front', 'Rear lift carriage': 'lift_rear', 'Front arm carriage': 'plate_front',
         'Rear arm carriage': 'plate_rear', 'Sliding arm': 'arm', 'Left finger': 'finger_left', 'Right finger': 'finger_right'}


def key(name):
    return re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')


def pack(part):
    """Points as 16-bit steps of the part's box, triangles sorted by colour."""
    pts, by_color, n = [], {}, 0
    for color, p, t in part.mesh(*FINE.get(part.name, (.15, .42))):
        pts += p
        by_color.setdefault(color, []).extend((a + n, b + n, c + n) for a, b, c in t)
        n += len(p)
    q, inverse = np.unique(np.round(np.array(pts), 3), axis=0, return_inverse=True)
    inverse = inverse.reshape(-1)
    tri, colors = [], []
    for color, t in sorted(by_color.items(), key=lambda kv: -len(kv[1])):
        f = inverse[np.array(t)]
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        tri.append(f)
        colors.append([color, len(f)])
    f = np.concatenate(tri)
    lo, hi = q.min(0), q.max(0)
    step = float((hi - lo).max()) / 65535
    steps, index = np.round((q - lo) / step).astype('<u2'), f.astype('<u2' if len(q) < 65536 else '<u4')
    text = lambda a: base64.b64encode(a.tobytes()).decode()
    return dict(k=key(part.name), t=part.name.replace(' x ', ' × '), c=colors, o=[round(float(v), 4) for v in lo], s=step, v=text(steps), i=text(index), w=2 if index.dtype == '<u2' else 4)


if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'model.json')
    parts, groups = load()
    records = [pack(p) for p in parts.values()]
    placed = [dict(k=key(name), u=piece, g=GROUP[g], m=[round(v, 5) + 0.0 for v in m]) for g, rows in groups.items() for name, piece, m in rows]
    with open(out, 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(r, separators=(',', ':'), ensure_ascii=False) for r in records + [dict(placed=placed)]) + '\n]\n')
    total = {r['k']: sum(n for _, n in r['c']) for r in records}
    print(len(records), 'parts,', sum(total.values()), 'triangles,', len(placed), 'placed with', sum(total[p['k']] for p in placed), 'triangles,', round(os.path.getsize(out) / 1e6, 2), 'MB')
    if os.environ.get('LONG'):
        for k, n in sorted(total.items(), key=lambda kv: -kv[1])[:16]:
            print(f'  {n:6d} {k}')
