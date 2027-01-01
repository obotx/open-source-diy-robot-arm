"""Writes docs/simulation.html, docs/3d-model.html and docs/assembly.html: libraries, font, model data and scripts in one file each, so that
the pages also open from the disk without internet. The numbers of the simulation come from the control program and the
weight table, so change them there.

  python3 build.py"""
import base64
import csv
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
TOP = HERE.parent
V = HERE / 'vendor'
sys.path[:0] = [str(TOP / 'software'), str(TOP / 'calc')]
import loads                                            # noqa: E402  ../calc/loads.py
from stripe_arm import config                           # noqa: E402  ../software/stripe_arm/config.py

THREE_NOTE = '/*! three.js r147, MIT License, Copyright 2010-2022 three.js authors, https://threejs.org */\n'
FONT_NOTE = '/* Font: Barlow, SIL Open Font License 1.1, Copyright 2017 The Barlow Project Authors, https://github.com/jpt/barlow */\n'
NAMES = '''PIVOT_X PIVOT_Z CLAW_ALONG CLAW_BELOW TURN LIFT SLIDE TILT STOPS UNDERSIDE PLATE_R PLATE_TOP ON_PLATE LEG_R LEG_HALF LEG_TOP
           LEG_ANGLES GAP TABLE_GAP SPEED HOMING_SPEED HOMING_STEP CLAW_OPEN_WIDTH CLAW_TIME'''.split()


def read(p):
    return pathlib.Path(p).read_text(encoding='utf-8')


def settings():
    """The numbers of the control program, the weights and the pulls of motors and brakes for arm-core.js."""
    rows, weights = loads.table(), {}
    for name, groups in dict(arm=('arm', 'finger_left', 'finger_right'), plate_front=('plate_front',), plate_rear=('plate_rear',),
                             lift_front=('lift_front',), lift_rear=('lift_rear',)).items():
        part = [r for r in rows if r['group'] in groups]
        m = sum(r['m'] for r in part)
        weights[name] = {k: round(sum(r['m'] * f(r) for r in part) / m, 3) for k, f in dict(
            u=lambda r: r['x'] - loads.CX, uu=lambda r: (r['x'] - loads.CX) ** 2, w=lambda r: r['z'] - loads.PZ).items()}
        weights[name]['m'] = round(m, 5)
    c = {n: getattr(config, n) for n in NAMES}
    c.update(WEIGHTS=weights, BRAKE_PULL=round(loads.BRAKE_PULL, 3), BRAKE_DELAY=0.05, MOTOR_LIFT=round(loads.MOTOR_LIFT, 1), MOTOR_SLIDE=round(loads.MOTOR_SLIDE, 1))
    return json.dumps(c)


def core():
    text = read(HERE / 'arm-core.js')
    assert text.count('/*CONFIG*/ null') == 1
    return text.replace('/*CONFIG*/ null', settings())


def parts_info():
    """The parts list for the 3D model page."""
    with open(TOP / 'parts-list.csv', encoding='utf-8') as f:
        rows = [r for r in csv.DictReader(f) if r['Model']]
    return json.dumps([dict({k: r[k] for k in ('Model', 'Part', 'Kind', 'What', 'Shop', 'Link', 'Drawing', 'Step')}, Pack=int(r['Pieces in a pack'] or 1), Price=r['Price of a pack (zł)']) for r in rows], ensure_ascii=False)


def step_of_piece():
    """In which assembly step a piece of the model comes in for the first time."""
    out, steps = {}, json.loads(read(HERE / 'steps.json'))
    for n, s in enumerate(steps, 1):
        for u in s.get('also', []):                     # built in this step like the ones in the picture
            out[u] = n
    for n, s in enumerate(steps, 1):
        for u in s['add']:
            out.setdefault(u.rstrip('0123456789 '), n)
    return json.dumps(out)


def fonts():
    return FONT_NOTE + ''.join(
        f"@font-face{{font-family:Barlow;font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,"
        f"{base64.b64encode((V / f'barlow-latin-{w}-normal.woff2').read_bytes()).decode()}) format('woff2')}}\n" for w in (400, 500, 600))


def build(src, out, scripts):
    page = read(src)
    parts = {'/*FONTS*/': fonts(), '/*THREE*/': THREE_NOTE + read(V / 'three.min.js'), '/*ORBIT*/': THREE_NOTE + read(V / 'OrbitControls.js'),
             '/*MODEL*/': read(HERE / 'model.json').strip(), **scripts}
    for mark, text in parts.items():
        assert page.count(mark) == 1, (str(src), mark)
        if mark != '/*FONTS*/':
            assert '</script' not in text.lower(), mark
        page = page.replace(mark, text)
    gtm_id = (TOP / 'GTM_CONTAINER_ID').read_text(encoding='utf-8').strip()
    checked = page.replace(parts['/*THREE*/'], '').replace(
        f'src="https://www.googletagmanager.com/ns.html?id={gtm_id}"', '')  # GTM noscript iframe
    for word in ('src="http', "src='http", '<link rel="stylesheet"', 'fetch(', '@import'):
        assert word not in checked, word       # the library itself contains loaders that are not used here
    pathlib.Path(out).write_text(page, encoding='utf-8')
    print(out, round(len(page.encode()) / 1e6, 2), 'MB')


if __name__ == '__main__':
    docs = TOP / 'docs'
    docs.mkdir(exist_ok=True)
    script = lambda name: read(HERE / name).strip()
    build(HERE / 'simulation.html', docs / 'simulation.html', {'/*CORE*/': core(), '/*VIEW*/': script('arm-view.js'), '/*PAGE*/': script('sim-page.js')})
    build(HERE / 'model.html', docs / '3d-model.html', {'/*CORE*/': core(), '/*VIEW*/': script('arm-view.js'), '/*PAGE*/': script('model-page.js'), '/*PARTS*/': parts_info(), '{STEPS}': step_of_piece()})
    build(HERE / 'assembly.html', docs / 'assembly.html', {'/*CORE*/': core(), '/*VIEW*/': script('arm-view.js'), '/*PAGE*/': script('build-page.js'), '/*STEPS*/': script('steps.json')})
