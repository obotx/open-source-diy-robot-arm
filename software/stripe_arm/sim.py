"""Stands in for Klipper and the motor board, so that the program runs on any PC without an arm (main.py --sim, tests)."""
import re
import threading
import time

from . import config as C
from .kinematics import Joints
from .klipper import KlipperError
from .motion import AXES, Leg


class SimKlipper:
    def __init__(self, rate=1.0, where=None):
        self.rate = rate                # the clock runs this many times faster than real time
        self.where = dict(where or dict(turn=25.0, lift_front=118.0, lift_rear=109.0, slide=42.0))      # real positions
        self.shown = dict(self.where)   # positions that the board believes
        self.enabled = dict.fromkeys(AXES, False)
        self.pins = dict(brake_front=0, brake_rear=0)
        self.servo = None
        self.power = True
        self.trouble = None             # (state, text)
        self.log = []
        self.legs, self.stopping = [], False
        self.mutex = threading.Lock()

    def now(self):
        return time.monotonic() * self.rate

    def sleep(self, t):
        time.sleep(max(0.0, t) / self.rate)

    # ------------------------------------------------------------------ the methods of klipper.Klipper
    def connect(self):
        pass

    def close(self):
        pass

    def state(self):
        return self.trouble or ('ready', 'Printer is ready')

    def board_temperature(self):
        return 41.0

    def position(self):
        t = self.now()
        for t0, leg in reversed(self.legs):
            if t >= t0:
                return list(leg.at(t - t0))
        return [self.shown[n] for n in AXES]

    def call(self, method, timeout=30.0, **params):
        if method == 'emergency_stop':
            self.fail('Shutdown due to webhooks request')
        elif method == 'gcode/firmware_restart':
            self.sleep(1.0)
            self.trouble = None if self.power else ('error', "mcu 'mcu': Unable to connect")
        elif self.trouble:
            raise KlipperError(self.trouble[1])
        elif method == 'stripe_arm/stop':
            self.stopping = True
        elif method == 'stripe_arm/move':
            with self.mutex:
                return self._move(**params)
        elif method == 'gcode/script':
            with self.mutex:
                for line in params['script'].split('\n'):
                    if self.trouble:
                        raise KlipperError(self.trouble[1])
                    self.log.append(line)
                    word, *rest = re.findall(r'(?:[^\s"]|"[^"]*")+', line)
                    p = dict(r.split('=', 1) for r in rest if '=' in r)
                    getattr(self, '_' + word.lower(), self._unknown)(line, rest, p)
        return {}

    # ------------------------------------------------------------------ what the board does
    def press_stop(self):
        """The red button: no 24 V, so the brakes close and the board is gone."""
        self.power = False
        self.fail("Lost communication with MCU 'mcu'")

    def release_stop(self):
        self.power = True

    def fail(self, text):
        self.trouble = ('shutdown', text)
        self.stopping = True
        self.pins = dict.fromkeys(self.pins, 0)
        self.enabled = dict.fromkeys(self.enabled, False)
        self.servo = None

    def _unknown(self, line, *_):
        raise KlipperError(f'Unknown command:"{line.split()[0]}"')

    def _may_move(self, name):
        if not self.enabled[name] or (name.startswith('lift') and not self.pins['brake_' + name[5:]]):
            raise KlipperError(f'test: {name} moves without power or with its brake closed')

    def _move(self, way, speeds, accelerations):
        part, self.stopping = speeds[0] / C.SPEED['turn'][0], False
        here, t = Joints(*[self.shown[n] for n in AXES]), self.now() + 0.25
        for p in way:
            p = Joints(*p)
            for n, a, b in zip(AXES, here, p):
                if abs(a - b) > 1e-6:
                    self._may_move(n)
                if not C.STOPS[n][0] - 0.5 <= b <= C.STOPS[n][1] + 0.5:
                    raise KlipperError(f'{n}: {b:.1f} is out of range')
            self.legs.append((t, Leg(here, p, part)))
            t += self.legs[-1][1].time
            here = p
        while self.now() < t and not self.stopping:
            self.sleep(0.01)
        done = not self.stopping
        if self.stopping and not self.trouble:
            self.sleep(0.25)            # the board stops a little later. The real one also slows down softly
        now = self.position() if not done else list(here)
        self.legs = []
        for n, v in zip(AXES, now):
            self.where[n] += v - self.shown[n]
            self.shown[n] = v
        if self.trouble:
            raise KlipperError(self.trouble[1])
        return {'done': done, 'position': list(now)}

    def _g4(self, line, rest, p):
        self.sleep(float(rest[0][1:]) / 1000)

    def _set_servo(self, line, rest, p):
        self.servo = float(p['ANGLE']) if 'ANGLE' in p else None

    def _set_pin(self, line, rest, p):
        self.pins[p['PIN']] = int(p['VALUE'])

    def _set_stepper_enable(self, line, rest, p):
        name = p['STEPPER'].strip('"').split()[-1]
        on = p['ENABLE'] == '1'
        if name.startswith('lift') and not on and self.pins['brake_' + name[5:]]:
            raise KlipperError('test: a lift would fall, its brake is open')
        self.enabled[name] = on

    def _manual_stepper(self, line, rest, p):
        name = p['STEPPER']
        if 'SET_POSITION' in p:
            self.shown[name] = float(p['SET_POSITION'])
        if 'MOVE' not in p:
            return
        self._may_move(name)
        d, (low, high) = float(p['MOVE']) - self.shown[name], C.STOPS[name]
        real = min(high, max(low, self.where[name] + d))
        hit = abs(real - self.where[name] - d) > 1e-6
        travel = real - self.where[name] if 'STOP_ON_ENDSTOP' in p else d
        self.sleep(abs(travel) / float(p['SPEED']))
        self.where[name], self.shown[name] = real, self.shown[name] + travel
        if 'STOP_ON_ENDSTOP' in p and not hit:
            raise KlipperError(f'No trigger on {name} after full movement')
