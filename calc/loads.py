"""What the motors, the brakes and the slide have to hold. Weights and places come from the CAD model (masses.csv).

  python3 calc/loads.py            prints the table of the chapter "Design basis"
"""
import csv
import math
import os

G = 9.81
CX, PZ = 45.5, 113.5            # pivots: half their distance along the arm, height with the lifts at 0
CLAW, BELOW = 179.0, 33.5       # middle of the fingers from the front pivot, slide at 0, and under it
PULLEY = 20 * 2 / math.pi / 2   # belt radius of the 20-tooth pulleys, mm

HOLDING = 0.59                  # N m, motor 17HS19-2004 at 2 A
LIFT_A, OTHER_A = 1.2, 1.0      # effective current that the motor board gives, A
USABLE = 0.75                   # part of the holding torque that is left at working speed
BRAKE = 0.25                    # N m


def force(torque):
    """Pull of a belt for a torque at its pulley."""
    return torque / (PULLEY / 1000)


MOTOR_LIFT = force(HOLDING * LIFT_A * math.sqrt(2) / 2.0 * USABLE)
MOTOR_SLIDE = force(HOLDING * OTHER_A * math.sqrt(2) / 2.0 * USABLE)
BRAKE_PULL = force(BRAKE)


def table():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'masses.csv'), encoding='utf-8') as f:
        return [dict(r, m=float(r['mass_g']) / 1000, x=float(r['x_mm']), y=float(r['y_mm']), z=float(r['z_mm'])) for r in csv.DictReader(f)]


def body(rows, *groups):
    """Mass and centre of some groups: kg, distance along the arm from the front pivot, height over the pivots."""
    r = [q for q in rows if q['group'] in groups]
    m = sum(q['m'] for q in r)
    return m, sum(q['m'] * q['x'] for q in r) / m - CX, sum(q['m'] * q['z'] for q in r) / m - PZ


class Arm:
    def __init__(self):
        t = table()
        self.arm = body(t, 'arm', 'finger_left', 'finger_right')
        self.plate = body(t, 'plate_front')
        self.rear_plate = body(t, 'plate_rear')[0]
        self.lift = body(t, 'lift_front')[0]
        self.total = sum(q['m'] for q in t)

    def loads(self, slide, tilt, payload):
        """Pull on the front lift, the rear lift and the slide in N, for a tilt in degrees (+ is nose up) and a payload in kg.

        The front pivot takes forces in all directions. The rear one rolls along the arm, so it only pushes across it."""
        a = math.radians(tilt)
        c, s = math.cos(a), math.sin(a)
        m, u, w = self.arm
        items = [(m, u + slide, w), (self.plate[0], self.plate[1], self.plate[2]), (payload, CLAW + slide, -BELOW)]
        weight = sum(i[0] for i in items) * G
        moment = sum(i[0] * G * (i[1] * c - i[2] * s) for i in items)
        rear = -moment / (2 * CX / c)                       # across the arm, + presses the rear plate down
        front = weight - rear * c
        along = (m + payload) * G * s
        return front + self.lift * G, rear * c + (self.lift + self.rear_plate) * G, along


def extremes(arm, payload):
    rows = [(*arm.loads(x, t, payload), x, t) for x in range(0, 111, 5) for t in range(-37, 38)]
    front = max(rows, key=lambda r: abs(r[0]))
    rear = max(rows, key=lambda r: abs(r[1]))
    slide = max(rows, key=lambda r: abs(r[2]))
    return front, rear, slide


def heaviest(arm, limit):
    """Payload that both lifts can just hold everywhere, for a given pull."""
    m = 0.0
    while max(abs(v) for r in extremes(arm, m)[:2] for v in r[:2]) <= limit:
        m += 0.01
    return m - 0.01


def after_power_off(payload=0.5, speed=70.0, delay=0.05, slide=110):
    """How far both lifts still go down after the red button, mm. The brakes slip with their holding force until all stands still.

    Both lifts carry one level arm, so they are calculated together: every mass moves with (1 + q) front - q rear."""
    lever = 2 * CX
    items = [(q['m'], (q['x'] - CX + slide) / lever) for q in table() if q['group'] in ('arm', 'finger_left', 'finger_right')]
    items += [(q['m'], (q['x'] - CX) / lever) for q in table() if q['group'] in ('plate_front', 'lift_front', 'plate_rear', 'lift_rear')]
    items.append((payload, (CLAW + slide) / lever))
    a, b, d = (sum(m * f for m, f in ((m, g(q)) for m, q in items)) for g in (lambda q: (1 + q) ** 2, lambda q: -q * (1 + q), lambda q: q * q))
    pull = (sum(m * (1 + q) for m, q in items) * G, -sum(m * q for m, q in items) * G)
    det, dt, t = a * d - b * b, 1e-5, 0.0
    v, way = [-speed / 1000] * 2, [0.0, 0.0]
    while t < 2.0:
        hold = BRAKE_PULL if t >= delay else 0.0
        f = [-p - math.copysign(hold, w) if abs(w) > 1e-4 else (-p - math.copysign(min(hold, abs(p)), -p)) for p, w in zip(pull, v)]
        acc = ((d * f[0] - b * f[1]) / det, (a * f[1] - b * f[0]) / det)
        v = [w + q * dt for w, q in zip(v, acc)]
        way = [x + w * dt for x, w in zip(way, v)]
        t += dt
        if t > delay and max(abs(w) for w in v) < 2e-3:
            break
    return [-1000 * x for x in way], t


if __name__ == '__main__':
    a = Arm()
    print(f'Arm {a.total:.2f} kg. The sliding arm with claw and motor {a.arm[0]:.2f} kg, its middle {a.arm[1]:.0f} mm from the front pivot with the slide in')
    print(f'Pull of a lift motor {MOTOR_LIFT:.0f} N, of the slide motor {MOTOR_SLIDE:.0f} N, of a brake {BRAKE_PULL:.0f} N')
    for name, slide, tilt, kg in (('empty, arm in, level', 0, 0, 0), ('0.5 kg, arm in, level', 0, 0, .5), ('empty, arm out, level', 110, 0, 0), ('0.5 kg, arm out, level', 110, 0, .5),
                                  ('0.5 kg, arm out, 37 up', 110, 37, .5), ('0.5 kg, arm out, 37 down', 110, -37, .5)):
        f, r, s = a.loads(slide, tilt, kg)
        print(f'  {name:26s} front lift {f:6.1f} N   rear lift {r:6.1f} N   slide {s:6.1f} N')
    f, r, s = extremes(a, 0.5)
    top = max(abs(f[0]), abs(r[1]))
    print(f'Largest pull with 0.5 kg: {top:.1f} N. The motor has {MOTOR_LIFT / top:.1f} times that, the brake {BRAKE_PULL / top:.1f} times. Slide {abs(s[2]):.1f} N, motor {MOTOR_SLIDE / abs(s[2]):.1f} times')
    print(f'The brakes hold up to {heaviest(a, BRAKE_PULL):.2f} kg in the claw, the motors {heaviest(a, MOTOR_LIFT):.2f} kg')
    for delay in (0.02, 0.05, 0.1):
        (f, r), t = after_power_off(delay=delay)
        print(f'Red button while going down at full speed with 0.5 kg, brakes closed after {delay * 1000:.0f} ms: the front lift goes {f:.0f} mm further, the rear one {r:.0f} mm, in {t:.2f} s')
