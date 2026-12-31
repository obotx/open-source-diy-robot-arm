"""The arm: switching on, finding the zero points, moving, holding and stopping."""
import threading
from math import atan2, degrees, hypot, radians, cos, sin

from . import config as C
from .kinematics import Joints, NotPossible, check, flattest, forward, plan
from .klipper import Klipper, KlipperError
from .motion import AXES

LIFTS = ('lift_front', 'lift_rear')
BRAKES = ('brake_front', 'brake_rear')
START = Joints(0, 100, 100, 20)         # goes here after homing
PARK = Joints(0, 5, 5, 0)               # and here before switching off


class ArmError(Exception):
    pass


def _plain(text):
    """Klipper's messages in the words of this arm."""
    t = text.lower()
    if 'lost communication' in t or 'unable to connect' in t or 'unable to open serial' in t or 'timeout with mcu' in t:
        return 'The motor board does not answer. Is the stop button released and the 24 V supply plugged in?'
    if 'tmc' in t and ('unable to read' in t or 'reset' in t or 'undervoltage' in t or 'uv_cp' in t):
        return 'The motor drivers have no 24 V. Is the stop button released?'
    if 'tmc' in t and ('ot=' in t or 'otpw' in t or 'overtemp' in t):
        return 'A motor driver is too hot. Check the fan in the box'
    if 'tmc' in t and ('s2g' in t or 'shorted' in t or 'ola' in t):
        return 'A motor driver reports a short circuit or a loose motor cable'
    if 'm112' in t or 'emergency' in t or 'webhooks request' in t:
        return 'Emergency stop'
    return text.split('\n')[0]


class Arm:
    """state: 'offline' no motor board | 'off' motors without power | 'homing' | 'ready' | 'fault'"""

    def __init__(self, link=None):
        self.link = link or Klipper(C.KLIPPER_SOCKET)
        self.state, self.message = 'offline', 'Connecting'
        self.moving = False
        self.resting = False            # the brakes hold the lifts and their motors are off
        self.joints = START             # where the arm stands
        self.aim = START                # last target
        self.claw = C.CLAW_OPEN_WIDTH
        self.temperature = None
        self.claw_until = 0.0
        self.last_move = 0.0
        self._stop = threading.Event()
        self._busy = threading.RLock()  # one movement at a time
        self._order = threading.Lock()  # one new target at a time
        self._zeroed = set()
        self._closing = False
        self._watcher = None

    # ------------------------------------------------------------------ connection
    def connect(self, wait=0.0):
        """Starts watching the motor board. With wait, raises ArmError if it isn't there after so many seconds."""
        if not self._watcher:
            self._watcher = threading.Thread(target=self._watch, daemon=True)
            self._watcher.start()
        end = self.link.now() + wait
        while wait and self.state == 'offline':
            if self.link.now() > end:
                raise ArmError(self.message)
            self.link.sleep(0.1)
        return self

    def _watch(self):
        n = 0
        while not self._closing:
            state, text = self.link.state()
            if state == 'ready':
                if self.state in ('offline', 'fault'):
                    self._set('off', 'Connected. Press Home')
                if n % 10 == 0:
                    self.temperature = self.link.board_temperature()
            elif state == 'startup':
                self._lost('offline', 'Klipper is starting')
            elif state in ('shutdown', 'error'):
                self._lost('fault', _plain(text))
            else:
                self._lost('offline', _plain(text))
            self._rest_when_idle()
            if n % 240 == 239 and self.state == 'ready' and not self.moving and self._busy.acquire(blocking=False):
                try:
                    self._gcode('G4 P1')        # tells Klipper's idle timer that this program is still there
                except ArmError:
                    pass
                finally:
                    self._busy.release()
            n += 1
            self.link.sleep(0.25)

    def _set(self, state, message):
        self.state, self.message = state, message

    def _lost(self, state, message):
        if self.state != state or self.message != message:
            self._stop.set()
            self.moving, self.resting, self._zeroed = False, False, set()
            self._set(state, message)

    def _gcode(self, *lines, timeout=60.0):
        self._call('gcode/script', timeout, script='\n'.join(lines))

    def reset(self, wait=30.0):
        """Starts the motor board again after a stop or a fault. The arm has to be homed afterwards."""
        with self._busy:
            self._set('offline', 'Starting the motor board again')
            try:
                self.link.call('gcode/firmware_restart', 10.0)
            except KlipperError:
                pass                    # the answer is often lost in the restart
            end = self.link.now() + wait
            self.link.sleep(1.0)
            while self.link.now() < end:
                state, text = self.link.state()
                if state == 'ready':
                    self._set('off', 'Connected. Press Home')
                    return
                if state in ('error', 'shutdown'):
                    self._lost('fault', _plain(text))
                    raise ArmError(self.message)
                self.link.sleep(0.25)
            raise ArmError(self.message)

    # ------------------------------------------------------------------ motors and brakes
    def _motors(self, on, names=AXES):
        self._gcode(*[f'SET_STEPPER_ENABLE STEPPER="manual_stepper {n}" ENABLE={int(on)}' for n in names])

    def _brakes(self, open_):
        self._gcode(*[f'SET_PIN PIN={b} VALUE={int(open_)}' for b in BRAKES])

    def _power_on(self):
        """Motors first, then the brakes let go."""
        self._motors(True)
        self._gcode('G4 P300')
        self._brakes(True)
        self._gcode('G4 P200')

    def off(self):
        """Brakes first, then the motors go off. Turn and slide can then be moved by hand, so home again afterwards."""
        self.stop()
        with self._busy:
            if self.state not in ('off', 'ready'):
                return
            self._brakes(False)
            self._gcode('G4 P400')
            self._motors(False)
            self._gcode('SET_SERVO SERVO=claw WIDTH=0')
            self._zeroed, self.resting = set(), False
            self._set('off', 'Motors off, the brakes hold the lifts. Press Home to continue')

    def _rest_when_idle(self):
        if not C.IDLE_REST or self.state != 'ready' or self.resting or self.moving:
            return
        if self.link.now() - self.last_move > C.IDLE_REST and self._busy.acquire(blocking=False):
            try:
                self._brakes(False)
                self._gcode('G4 P400')
                self._motors(False, LIFTS)
                self.resting = True
            except ArmError:
                pass
            finally:
                self._busy.release()

    def _wake(self):
        if self.resting:
            self._motors(True, LIFTS)
            self._gcode('G4 P300')
            self._brakes(True)
            self._gcode('G4 P200')
            self.resting = False

    # ------------------------------------------------------------------ zero points
    def _touch(self, name, start, end):
        """Moves one motor from start towards end until it feels its stop. True if it did."""
        speed, accel = C.HOMING_SPEED[name], C.SPEED[name][1]
        try:
            self._gcode(f'MANUAL_STEPPER STEPPER={name} SET_POSITION={start:.3f}',
                        f'MANUAL_STEPPER STEPPER={name} SPEED={speed} ACCEL={accel} MOVE={end:.3f} STOP_ON_ENDSTOP=home')
            return True
        except ArmError as e:
            if 'no trigger' in str(e).lower():
                return False
            raise

    def home(self):
        """Finds the zero points: both lifts down in turns, the arm in, then the turn to the right until each axis feels its stop.

        Before: level the arm by eye, empty the claw, and keep everything and everybody 40 cm away from the column."""
        with self._busy:
            if self.state not in ('off', 'ready'):
                raise ArmError(self.message)
            self._stop.clear()
            self._set('homing', 'Homing: lifts')
            try:
                self._power_on()
                self.resting = False
                self.open(wait=False)
                left = list(LIFTS)
                at = dict.fromkeys(LIFTS, C.STOPS['lift_front'][1])
                while left:
                    for n in list(left):
                        if self._stop.is_set():
                            raise ArmError('Homing stopped')
                        low = C.STOPS[n][0]
                        end = max(low, at[n] - C.HOMING_STEP)
                        if self._touch(n, at[n], end):
                            left.remove(n)
                        elif end <= low:
                            raise ArmError(f'{n} did not feel its stop. See "Homing" in the chapter First start')
                        at[n] = end
                for n, what in (('slide', 'Homing: arm in'), ('turn', 'Homing: turn')):
                    if self._stop.is_set():
                        raise ArmError('Homing stopped')
                    self.message = what
                    low, high = C.STOPS[n]
                    if not self._touch(n, high, low):
                        raise ArmError(f'{n} did not feel its stop. See "Homing" in the chapter First start')
                self._gcode(*[f'MANUAL_STEPPER STEPPER={n} SET_POSITION={C.STOPS[n][0]}' for n in AXES])
                self._begin_ready(Joints(*[C.STOPS[n][0] for n in AXES]))
            except ArmError as e:
                if self.state == 'homing':
                    self._brakes(False)
                    self._gcode('G4 P400')
                    self._motors(False)
                    self._set('off', str(e))
                raise

    def _begin_ready(self, where):
        """The zero points are known: go up level, then to the starting position."""
        self.joints, self.aim = where, START
        self._zeroed = set(AXES)
        up = Joints(min(max(where.turn, C.TURN[0]), C.TURN[1]), 60, 60, max(0.0, where.slide))
        self.message = 'Homing: starting position'
        self._follow([up, START])
        self._set('ready', 'Ready')
        self.last_move = self.link.now()

    def jog(self, name, distance):
        """Setting up only: moves one motor a little without zero points, 10 mm or 10 degrees at most."""
        if name not in AXES:
            raise ArmError('unknown motor')
        with self._busy:
            if self.state != 'off':
                raise ArmError('Only possible before homing. Press Motors off first' if self.state == 'ready' else self.message)
            d = max(-10.0, min(10.0, float(distance)))
            mid = sum(C.STOPS[name]) / 2
            self._zeroed.discard(name)
            self._power_on()
            self._gcode(f'MANUAL_STEPPER STEPPER={name} SET_POSITION={mid}',
                        f'MANUAL_STEPPER STEPPER={name} SPEED={C.HOMING_SPEED[name] / 2} ACCEL={C.SPEED[name][1]} MOVE={mid + d}')
            self.message = 'Setting up'

    def zero_here(self, name):
        """Setting up only: this axis stands at its lower, inner or right stop now. With all four set, the arm is ready."""
        with self._busy:
            if self.state != 'off' or name not in AXES:
                raise ArmError('Only possible before homing')
            self._gcode(f'MANUAL_STEPPER STEPPER={name} SET_POSITION={C.STOPS[name][0]}')
            self._zeroed.add(name)
            if len(self._zeroed) < 4:
                self.message = 'Zero set for ' + ', '.join(sorted(self._zeroed)) + '. Still open: ' + ', '.join(n for n in AXES if n not in self._zeroed)
                return
            self._stop.clear()
            self._power_on()
            self._set('homing', 'Homing: starting position')
            self._begin_ready(Joints(*[C.STOPS[n][0] for n in AXES]))

    # ------------------------------------------------------------------ movements
    def _call(self, method, timeout, **params):
        try:
            return self.link.call(method, timeout, **params)
        except KlipperError as e:
            state, text = self.link.state()
            if state != 'ready':
                self._lost('fault' if state in ('shutdown', 'error') else 'offline', _plain(text))
                raise ArmError(self.message) from e
            raise ArmError(_plain(str(e))) from e

    def _follow(self, points, speed=1.0):
        """Moves through the given points and stops at each of them. False if a stop came in between."""
        self.moving = True
        try:
            r = self._call('stripe_arm/move', 180.0, way=[[round(v, 4) for v in p] for p in points],
                           speeds=[C.SPEED[n][0] * speed for n in AXES], accelerations=[C.SPEED[n][1] for n in AXES])
            self.joints = Joints(*r['position'])
            return r['done']
        finally:
            self.moving, self.last_move = False, self.link.now()

    def _go(self, target: Joints, speed=1.0, wait=True):
        """Starts a movement. A running one is stopped first."""
        with self._order:
            if self.state != 'ready':
                return self.message if self.state != 'off' else 'Press Home first'
            try:
                check(target)
                self._halt()
                way = plan(self.joints, target)
            except NotPossible as e:
                return str(e)
            self._stop.clear()
            self.aim, self.moving = target, True

            def run():
                with self._busy:
                    try:
                        self._wake()
                        if not self._stop.is_set():
                            self._follow(way, speed)
                    except ArmError as e:
                        if self.state == 'ready':
                            self.message = str(e)
                    finally:
                        self.moving = False
            threading.Thread(target=run, daemon=True).start()
        if wait:
            self.wait()
        return None

    def goto(self, height=None, reach=None, tilt=None, turn=None, speed=1.0, wait=False):
        """New position of the claw; what isn't given stays. Without a tilt the arm stays as level as the place allows.

        height: middle of the fingers over the table, mm. reach: from the turning axis, mm. tilt: + is nose up, degrees.
        turn: + is left, degrees. Returns None, or the reason why the arm can't go there."""
        now = forward(self.aim)
        try:
            if height is None and reach is None and tilt is None:
                j = self.aim._replace(turn=now.turn if turn is None else float(turn))
                check(j)
            else:
                h, r = now.height if height is None else float(height), now.reach if reach is None else float(reach)
                a = now.turn if turn is None else float(turn)
                j = flattest(h, r, a, None if tilt is None else float(tilt))
        except NotPossible as e:
            return str(e)
        return self._go(j, max(0.05, min(1.0, speed)), wait)

    def goto_xy(self, x, y, height, tilt=None, speed=1.0, wait=False):
        """Like goto, with x forward and y to the left of the turning axis, in mm."""
        return self.goto(height, hypot(x, y), tilt, degrees(atan2(y, x)), speed, wait)

    def move_motors(self, turn=None, lift_front=None, lift_rear=None, slide=None, speed=1.0, wait=False):
        """Moves the axes directly."""
        new = dict(turn=turn, lift_front=lift_front, lift_rear=lift_rear, slide=slide)
        return self._go(self.aim._replace(**{k: float(v) for k, v in new.items() if v is not None}), speed, wait)

    def park(self, wait=False):
        """Lowest level position with the arm pulled in."""
        return self._go(PARK, 1.0, wait)

    def stop(self):
        """Slows down and holds, within half a second or a little more. In an emergency press the red button on the arm."""
        self._halt()
        self.aim = self.joints

    def _halt(self):
        self._stop.set()
        end = self.link.now() + 5.0
        while self.moving and self.link.now() < end:
            self._call('stripe_arm/stop', 5.0)
            self.link.sleep(0.05)

    def emergency_stop(self):
        """Motors off and brakes closed at once. Reset and homing are needed afterwards."""
        self._stop.set()
        try:
            self.link.call('emergency_stop', 5.0)
        except KlipperError:
            pass

    def wait(self, timeout=60.0):
        """Waits until arm and claw stand still. True if the arm is ready then."""
        end = self.link.now() + timeout
        while self.link.now() < end:
            if not self.moving and self.link.now() >= self.claw_until:
                return self.state == 'ready'
            self.link.sleep(0.02)
        return False

    # ------------------------------------------------------------------ claw
    def grip(self, width, wait=True):
        """Width between the fingers in mm. To hold something, give about 10 mm less than its size."""
        w = max(0.0, min(C.CLAW_OPEN_WIDTH, float(width)))
        angle = C.CLAW_ANGLE_SHUT + (C.CLAW_ANGLE_OPEN - C.CLAW_ANGLE_SHUT) * w / C.CLAW_OPEN_WIDTH
        if self.state not in ('ready', 'homing', 'off'):
            return self.message
        self._gcode(f'SET_SERVO SERVO=claw ANGLE={angle:.1f}')
        self.claw_until = self.link.now() + C.CLAW_TIME * abs(w - self.claw) / C.CLAW_OPEN_WIDTH + 0.2
        self.claw, self.last_move = w, self.link.now()
        if wait:
            while self.link.now() < self.claw_until:
                self.link.sleep(0.02)
        return None

    def open(self, wait=True):
        return self.grip(C.CLAW_OPEN_WIDTH, wait)

    def close(self, wait=True):
        return self.grip(0, wait)

    # ------------------------------------------------------------------ reading
    def position(self) -> Joints:
        """Where the motors are now, also during a movement."""
        if self.moving:
            try:
                return Joints(*self.link.position())
            except (KlipperError, KeyError, TypeError):
                pass
        return self.joints

    def info(self):
        j = self.position()
        p = forward(j)
        q = forward(self.aim)
        return dict(state=self.state, message=self.message, target=dict(height=round(q.height, 1), reach=round(q.reach, 1), tilt=round(q.tilt, 1), turn=round(q.turn, 1)), moving=self.moving, resting=self.resting, claw=self.claw, temperature=self.temperature,
                    motors={n: round(v, 1) for n, v in zip(AXES, j)}, zeroed=sorted(self._zeroed),
                    height=round(p.height, 1), reach=round(p.reach, 1), tilt=round(p.tilt, 1), turn=round(p.turn, 1),
                    x=round(p.reach * cos(radians(p.turn)), 1), y=round(p.reach * sin(radians(p.turn)), 1))

    def shutdown(self):
        """Ends the program's part: brakes closed, motors off."""
        try:
            self.off()
        except ArmError:
            pass
        self._closing = True
