"""Tests of the control program with a simulated motor board. Run in the software folder:  python3 -m unittest discover -s tests"""
import json
import os
import random
import re
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from stripe_arm import Arm, ArmError, Joints, NotPossible, Pose
from stripe_arm import config as C
from stripe_arm.kinematics import between, check, clearance, flattest, forward, inverse, plan, tilt_of, way_is_free
from stripe_arm.motion import AXES, Leg, duration
from stripe_arm.sim import SimKlipper
from stripe_arm.web import serve

RATE = 40       # the simulated clock runs this much faster


def ready(**where):
    board = SimKlipper(RATE, where or None)
    arm = Arm(board).connect(wait=20)
    arm.home()
    return arm, board


class Geometry(unittest.TestCase):
    def test_positions_from_the_cad_model(self):
        for joints, height, reach in ((Joints(0, 0, 0, 0), 80.0, 224.5), (Joints(0, 0, 0, 110), 80.0, 334.5), (Joints(0, 305, 305, 0), 385.0, 224.5)):
            p = forward(joints)
            self.assertAlmostEqual(p.height, height, 6)
            self.assertAlmostEqual(p.reach, reach, 6)

    def test_there_and_back(self):
        random.seed(1)
        for _ in range(500):
            front = random.uniform(0, 305)
            j = Joints(random.uniform(-140, 140), front, min(305, max(0, front + random.uniform(-68, 68))), random.uniform(0, 110))
            for a, b in zip(j, inverse(forward(j))):
                self.assertAlmostEqual(a, b, 6)

    def test_one_lift_tilts_the_arm(self):
        self.assertAlmostEqual(tilt_of(Joints(0, 168.5, 100, 0)), 36.97, 1)
        self.assertLess(tilt_of(Joints(0, 100, 120, 0)), 0)

    def test_ends(self):
        for pose, word in ((Pose(50, 280), 'too low'), (Pose(450, 280), 'too high'), (Pose(200, 400), 'too far'), (Pose(200, 200), 'too close'),
                           (Pose(200, 280, 45), 'tilts'), (Pose(200, 280, 0, 150), 'turns')):
            with self.assertRaisesRegex(NotPossible, word):
                inverse(pose)

    def test_never_into_the_table_or_the_plate(self):
        with self.assertRaisesRegex(NotPossible, 'table'):
            check(Joints(0, 0, 60, 110))
        with self.assertRaisesRegex(NotPossible, 'plate'):
            check(Joints(0, 68, 0, 60))
        with self.assertRaisesRegex(NotPossible, 'leg'):
            check(inverse(Pose(25, 230, -18, 45)))
        check(inverse(Pose(25, 230, -18, 0)))       # the same height between two legs is fine

    def test_level_unless_the_place_needs_tilt(self):
        self.assertAlmostEqual(tilt_of(flattest(200, 300)), 0)
        self.assertLess(tilt_of(flattest(25, 300)), -8)
        self.assertGreater(tilt_of(flattest(450, 300)), 5)

    def test_way_goes_over_the_legs(self):
        a, b = flattest(25, 230, 0), flattest(25, 230, 90)
        self.assertFalse(way_is_free(a, b))
        way = plan(a, b)
        self.assertEqual(len(way), 3)
        for p, q in zip([a] + way, way):
            for k in range(41):
                free, _, needed = clearance(between(p, q, k / 40))
                self.assertGreaterEqual(free, needed - 1e-6)

    def test_every_allowed_target_can_be_reached(self):
        random.seed(2)
        n = 0
        while n < 150:
            ends = []
            while len(ends) < 2:
                f = random.uniform(0, 305)
                j = Joints(random.uniform(-140, 140), f, min(305, max(0, f + random.uniform(-68, 68))), random.uniform(0, 110))
                try:
                    check(j)
                    ends.append(j)
                except NotPossible:
                    pass
            self.assertEqual(plan(*ends)[-1], ends[1])
            n += 1


class Motion(unittest.TestCase):
    def test_speed_limits(self):
        random.seed(3)
        for _ in range(100):
            a, b = (Joints(random.uniform(-140, 140), random.uniform(0, 300), random.uniform(0, 300), random.uniform(0, 110)) for _ in range(2))
            leg, dt = Leg(a, b), 1e-3
            for k in range(1, 60):
                t = leg.time * k / 60
                for n, p, q in zip(AXES, leg.at(t), leg.at(t + dt)):
                    self.assertLessEqual(abs(q - p) / dt, C.SPEED[n][0] * 1.001)
            self.assertEqual(leg.at(leg.time), b)

    def test_slower(self):
        a, b = Joints(0, 0, 0, 0), Joints(90, 100, 100, 50)
        self.assertGreater(duration([a, b], 0.25), 2.5 * duration([a, b]))


class Program(unittest.TestCase):
    def test_homing_from_anywhere(self):
        random.seed(4)
        for _ in range(6):
            front = random.uniform(20, 280)
            arm, board = ready(turn=random.uniform(-135, 135), lift_front=front, lift_rear=front + random.uniform(-12, 12), slide=random.uniform(5, 105))
            self.assertEqual(arm.state, 'ready')
            for n in AXES:                                      # what the board believes is true
                self.assertAlmostEqual(board.where[n], board.shown[n], 3)
            self.assertAlmostEqual(board.where['lift_front'], 100, 3)

    def test_the_arm_stays_level_while_homing(self):
        board = SimKlipper(RATE, dict(turn=0, lift_front=150, lift_rear=150, slide=50))
        arm = Arm(board).connect(wait=20)
        most = [0.0]

        def watch():
            while arm.state != 'ready':
                most[0] = max(most[0], abs(board.where['lift_front'] - board.where['lift_rear']))
        t = threading.Thread(target=watch, daemon=True)
        t.start()
        arm.home()
        t.join(5)
        self.assertLessEqual(most[0], C.HOMING_STEP + 2)

    def test_goto(self):
        arm, board = ready()
        self.assertIsNone(arm.goto(height=150, reach=300, turn=40, wait=True))
        self.assertAlmostEqual(board.where['turn'], 40, 2)
        i = arm.info()
        self.assertAlmostEqual(i['height'], 150, 0)
        self.assertAlmostEqual(i['reach'], 300, 0)
        self.assertIsNone(arm.goto(turn=-40, wait=True))        # the rest stays
        self.assertAlmostEqual(arm.info()['height'], 150, 0)
        self.assertIsNone(arm.goto_xy(0, 280, 100, wait=True))
        self.assertAlmostEqual(arm.info()['turn'], 90, 0)
        self.assertIn('too far', arm.goto(reach=400))
        self.assertAlmostEqual(arm.info()['reach'], 280, 0)     # a refused target changes nothing

    def test_new_target_during_a_movement(self):
        arm, board = ready()
        arm.goto(turn=130)
        board.sleep(1.5)
        self.assertTrue(arm.moving)
        self.assertIsNone(arm.goto(turn=-20, wait=True))
        self.assertAlmostEqual(board.where['turn'], -20, 2)

    def test_stop_holds_and_goes_on(self):
        arm, board = ready()
        arm.goto(turn=130)
        board.sleep(1.5)
        arm.stop()
        self.assertFalse(arm.moving)
        self.assertEqual(arm.state, 'ready')
        self.assertTrue(5 < board.where['turn'] < 120)
        self.assertAlmostEqual(board.where['turn'], arm.joints.turn, 3)
        self.assertIsNone(arm.goto(turn=0, wait=True))
        self.assertAlmostEqual(board.where['turn'], 0, 2)

    def test_brakes_and_motors_in_the_right_order(self):
        arm, board = ready()                                    # the simulated board refuses to move a braked lift
        self.assertEqual(board.pins, dict(brake_front=1, brake_rear=1))
        board.log.clear()
        arm.off()
        self.assertEqual(board.pins, dict(brake_front=0, brake_rear=0))
        text = ' '.join(board.log)
        self.assertLess(text.index('PIN=brake_rear VALUE=0'), text.index('lift_front" ENABLE=0'))
        self.assertEqual(arm.goto(height=200), 'Press Home first')

    def test_rest(self):
        arm, board = ready()
        old, C.IDLE_REST = C.IDLE_REST, 5.0
        try:
            for _ in range(200):
                board.sleep(0.5)
                if arm.resting:
                    break
            self.assertTrue(arm.resting)
            self.assertFalse(board.enabled['lift_front'])
            self.assertTrue(board.enabled['turn'])
            self.assertIsNone(arm.goto(height=220, wait=True))
            self.assertAlmostEqual(arm.info()['height'], 220, 0)
        finally:
            C.IDLE_REST = old

    def wait_for(self, arm, state):
        for _ in range(400):
            if arm.state == state:
                return
            arm.link.sleep(0.1)
        self.fail(f'{arm.state} instead of {state}: {arm.message}')

    def test_red_button(self):
        arm, board = ready()
        arm.goto(turn=120)
        board.sleep(1.0)
        board.press_stop()
        self.wait_for(arm, 'fault')
        self.assertIn('stop button', arm.message)
        self.assertEqual(board.pins, dict(brake_front=0, brake_rear=0))
        self.assertIsNotNone(arm.goto(turn=0))
        with self.assertRaises(ArmError):                       # still pressed
            arm.reset()
        board.release_stop()
        board.sleep(3)
        self.assertNotEqual(arm.state, 'ready')                 # nothing moves by itself
        arm.reset()
        self.assertEqual(arm.goto(turn=0), 'Press Home first')
        arm.home()
        self.assertEqual(arm.state, 'ready')

    def test_emergency_stop(self):
        arm, board = ready()
        arm.goto(height=350)
        board.sleep(0.8)
        arm.emergency_stop()
        self.wait_for(arm, 'fault')
        self.assertEqual(arm.message, 'Emergency stop')
        self.assertFalse(any(board.enabled.values()))

    def test_homing_without_a_stop(self):
        board = SimKlipper(RATE)
        arm = Arm(board).connect(wait=20)
        old, C.STOPS['slide'] = C.STOPS['slide'], (-500.0, 114.0)      # a stop that is never felt
        real = board._manual_stepper

        def deaf(line, rest, p):
            if p['STEPPER'] == 'slide' and 'MOVE' in p:
                p = dict(p, MOVE='100')
            return real(line, rest, p)
        board._manual_stepper = deaf
        try:
            with self.assertRaisesRegex(ArmError, 'slide did not feel its stop'):
                arm.home()
        finally:
            C.STOPS['slide'] = old
        self.assertEqual(arm.state, 'off')
        self.assertEqual(board.pins, dict(brake_front=0, brake_rear=0))

    def test_set_up_by_hand(self):
        board = SimKlipper(RATE, dict(turn=-141.1, lift_front=-1, lift_rear=-1, slide=-4))
        arm = Arm(board).connect(wait=20)
        arm.jog('turn', 5)
        arm.jog('turn', -5)
        self.assertAlmostEqual(board.where['turn'], -141.1, 3)
        for n in AXES:
            arm.zero_here(n)
        self.assertEqual(arm.state, 'ready')
        self.assertAlmostEqual(board.where['turn'], 0, 2)

    def test_claw(self):
        arm, board = ready()
        arm.grip(C.CLAW_OPEN_WIDTH)
        self.assertAlmostEqual(board.servo, C.CLAW_ANGLE_OPEN, 1)
        arm.close()
        self.assertAlmostEqual(board.servo, C.CLAW_ANGLE_SHUT, 1)
        arm.grip(500)
        self.assertEqual(arm.claw, C.CLAW_OPEN_WIDTH)

    def test_page(self):
        arm, _ = ready()
        server = serve(arm, 0, True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f'http://127.0.0.1:{server.server_port}'
        ask = urllib.request.build_opener(urllib.request.ProxyHandler({})).open

        def post(body, kind='application/json'):
            return json.load(ask(urllib.request.Request(base + '/cmd', json.dumps(body).encode(), {'Content-Type': kind})))
        self.assertIn(b'<title>', ask(base + '/').read())
        self.assertEqual(json.load(ask(base + '/state'))['state'], 'ready')
        self.assertIsNone(post(dict(cmd='goto', height=250))['error'])
        self.assertTrue(arm.wait())
        self.assertAlmostEqual(arm.info()['height'], 250, 0)
        self.assertIn('Bad command', post(dict(cmd='goto', height='x'))['error'])
        self.assertIn('Unknown', post(dict(cmd='x'))['error'])
        with self.assertRaises(urllib.error.HTTPError):         # requests from other web pages are refused
            post(dict(cmd='stop'), 'text/plain')
        server.shutdown()
        server.server_close()


class Configuration(unittest.TestCase):
    """printer.cfg and config.py describe the same arm."""

    def setUp(self):
        with open(os.path.join(os.path.dirname(__file__), '..', 'klipper', 'printer.cfg'), encoding='utf-8') as f:
            text = re.sub(r'\s*#.*', '', f.read())
        self.parts = {m.group(1): dict(re.findall(r'(?m)^(\w+): *(.+)$', m.group(2))) for m in re.finditer(r'(?ms)^\[([^\]]+)\](.*?)(?=^\[|\Z)', text)}
        self.order = list(self.parts)

    def test_axes(self):
        self.assertEqual(self.parts['stripe_arm']['motors'], ', '.join(AXES))
        for n in AXES:
            motor = self.parts['manual_stepper ' + n]
            self.assertLessEqual(float(motor['position_min']), C.STOPS[n][0])
            self.assertGreaterEqual(float(motor['position_max']), C.STOPS[n][1])
            self.assertLess(self.order.index('tmc2209 manual_stepper ' + n), self.order.index('manual_stepper ' + n))
        self.assertAlmostEqual(float(self.parts['manual_stepper turn']['rotation_distance']), 360 * 60 / (2 * 3.14159265 * 111.0), 2)

    def test_no_pin_twice(self):
        pins = [re.sub(r'[!^ ]', '', v) for s, p in self.parts.items() for k, v in p.items() if k.endswith('pin') or k == 'pin']
        single = [v for v in pins if v.startswith('gpio') and v not in ('gpio8', 'gpio9')]
        self.assertEqual(len(single), len(set(single)))
        self.assertEqual(sorted(self.parts[f'tmc2209 manual_stepper {n}']['uart_address'] for n in AXES), list('0123'))

    def test_brakes_close_by_themselves(self):
        for b in ('brake_front', 'brake_rear'):
            self.assertEqual((self.parts['output_pin ' + b]['value'], self.parts['output_pin ' + b]['shutdown_value']), ('0', '0'))


if __name__ == '__main__':
    unittest.main()
