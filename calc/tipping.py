"""When the arm tips over while it stands loose on a table. It is meant to be bolted down with its four M6 bolts.

  python3 calc/tipping.py
"""
from loads import BELOW, CLAW, CX, G, PZ, table

EDGE = 155.0            # from the middle to the line between two feet, mm
BUTTON = 600.0          # height of the stop button over the table, mm


def centre(rows, lift, slide):
    m = x = y = 0.0
    for r in rows:
        dx = slide if r['group'] in ('arm', 'finger_left', 'finger_right') else 0.0
        m, x, y = m + r['m'], x + r['m'] * (r['x'] + dx), y + r['m'] * r['y']
    return m, x / m, y / m


if __name__ == '__main__':
    t, reach = table(), CX + CLAW + 110
    m, x, y = centre(t, 305, 110)
    _, back, _ = centre(t, 305, 0)
    print(f'{m:.2f} kg, middle {x:.0f} mm in front of the turning axis with the arm out, {back:.0f} mm with the arm in')
    forward = m * G * (EDGE - x) - .5 * G * (reach - EDGE)
    print(f'Push at the stop button that tips it forward, arm out with 0.5 kg: {forward / BUTTON:.0f} N. Backward, arm in: {m * G * (EDGE + back) / BUTTON:.0f} N')
    print(f'Weight at the claw that tips it, arm out: {m * (EDGE - x) / (reach - EDGE):.1f} kg')
