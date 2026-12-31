# Moves the four motors of the OpenBuild Stripe arm together, and slows them down at once when asked to stop.
# Klipper extra for Klipper v0.14.0: setup_pi.sh links it into klippy/extras.
#
# Copyright (C) 2026  obotx
#
# This file uses functions of Klipper. So, unlike the rest of the arm, it may be distributed
# under the terms of the GNU GPLv3 license.
from math import sqrt

SEGMENT = 0.050     # the step pulses are worked out in portions of this many seconds
AHEAD = 0.200       # and sent this long before they are due. A stop begins after this time
HARDER = 2.         # a stop brakes this many times harder than a normal movement


class Leg:
    """Straight way from a to b. All motors start and stop together and keep their speed limits."""

    def __init__(self, a, b, speeds, accels):
        self.a, self.d = list(a), [q - p for p, q in zip(a, b)]
        used = [(abs(d), v, c) for d, v, c in zip(self.d, speeds, accels) if abs(d) > 1e-6]
        self.time = self.ramp = self.top = self.accel = self.start = 0.
        if used:                                    # the way runs from 0 to 1, top and accel are per second of that
            self.top, self.accel = min(v / d for d, v, c in used), min(c / d for d, v, c in used)
            self.top = min(self.top, sqrt(self.accel))
            self.ramp = self.top / self.accel
            self.time = 1. / self.top + self.ramp

    def at(self, t):
        """Part of the way and speed, t seconds after its start."""
        t = min(max(t, 0.), self.time)
        if t < self.ramp:
            return .5 * self.accel * t * t, self.accel * t
        if t > self.time - self.ramp:
            r = self.time - t
            return 1. - .5 * self.accel * r * r, self.accel * r
        return self.top * (t - .5 * self.ramp), self.top

    def where(self, t):
        s = self.at(t)[0]
        return [a + s * d for a, d in zip(self.a, self.d)]

    def parts(self):
        return self.ramp, self.time - 2. * self.ramp, self.ramp, 0., self.top


class Braking(Leg):
    """Rest of a leg after a stop: slows down from its speed at that moment."""

    def __init__(self, leg, t):
        s, v = leg.at(t - leg.start)
        self.a, self.d, self.accel = leg.where(t - leg.start), leg.d, HARDER * leg.accel
        self.start, self.v0 = t, v
        self.time = self.ramp = v / self.accel if v else 0.

    def at(self, t):
        t = min(max(t, 0.), self.time)
        return self.v0 * t - .5 * self.accel * t * t, self.v0 - self.accel * t

    def parts(self):
        return 0., 0., self.time, self.v0, self.v0


class StripeArm:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.reactor = self.printer.get_reactor()
        self.names = config.getlist('motors')
        self.queuing = self.printer.load_object(config, 'motion_queuing')
        self.motors, self.legs = [], []
        self.moving = self.stopping = False
        self.wake = None
        self.printer.register_event_handler('klippy:connect', self._connect)
        self.printer.register_event_handler('klippy:shutdown', self._stop)
        hooks = self.printer.lookup_object('webhooks')
        hooks.register_endpoint('stripe_arm/move', self._handle_move)
        hooks.register_endpoint('stripe_arm/stop', self._handle_stop)

    def _connect(self):
        self.motors = [self.printer.lookup_object('manual_stepper ' + n) for n in self.names]
        self.mcu = self.printer.lookup_object('mcu')

    # ---------------------------------------------------------------- requests of the control program
    def _handle_stop(self, request):
        self._stop()

    def _stop(self):
        self.stopping = True
        if self.wake is not None:
            self.wake.complete(True)

    def _handle_move(self, request):
        way, speeds, accels = [request.get(k, types=(list,)) for k in ('way', 'speeds', 'accelerations')]
        if [n for n in way + [speeds, accels] if len(n) != len(self.names)] or min(speeds + accels) <= 0.:
            raise request.error('Wrong numbers for stripe_arm/move')
        with self.printer.lookup_object('gcode').get_mutex():
            done = self._move(way, speeds, accels)
        request.send({'done': done, 'position': [m.commanded_pos for m in self.motors]})

    def get_status(self, eventtime):
        t = self.mcu.estimated_print_time(eventtime) if self.motors else 0.
        now = [m.commanded_pos for m in self.motors]
        for leg in self.legs:
            if t >= leg.start or leg is self.legs[0]:
                now = leg.where(t - leg.start)
        return {'moving': self.moving, 'position': [round(v, 3) for v in now]}

    # ---------------------------------------------------------------- movement
    def _queue(self, legs):
        append = self.queuing.lookup_trapq_append()
        for leg in legs:
            up, even, down, v0, top = leg.parts()
            for m, a, d in zip(self.motors, leg.a, leg.d):
                if d:
                    append(m.trapq, leg.start, up, even, down, a, 0., 0., 1., 0., 0., v0 * d, top * d, leg.accel * d)

    def _move(self, way, speeds, accels):
        here, legs = [m.commanded_pos for m in self.motors], []
        for p in way:
            for m, v in zip(self.motors, p):
                if not (m.pos_min is None or m.pos_min <= v) or not (m.pos_max is None or v <= m.pos_max):
                    raise self.printer.command_error('%s: %.1f is out of range' % (m.get_name().split()[-1], v))
            leg = Leg(here, p, speeds, accels)
            if leg.time:
                legs.append(leg)
                here = p
        if not legs:
            return True
        q, toolhead = self.queuing, self.printer.lookup_object('toolhead')
        start = end = toolhead.get_last_move_time()
        for leg in legs:
            leg.start, end = end, end + leg.time
        self._queue(legs)
        self.legs, self.moving, self.stopping, self.wake = legs, True, False, self.reactor.completion()
        # From here on like Klipper's own homing moves: the step pulses go out in small portions
        q.drip_start_times.append(start)
        q._await_flush_time(start)
        self.reactor.update_timer(q.flush_timer, self.reactor.NEVER)
        q.do_kick_flush_timer = False
        q._advance_flush_time(start - .001, start)
        sent, cut = start, False
        while sent < end:
            if self.stopping and not cut:           # forget the rest of the way, slow down from here
                cut = True
                now = [g for g in legs if g.start <= sent][-1]
                rest = Braking(now, sent)
                for m in self.motors:
                    q.wipe_trapq(m.trapq)
                self._queue([rest] if rest.time else [])
                self.legs = [g for g in legs if g.start < sent and g is not now] + [now, rest]
                end = sent + rest.time
                continue
            clock = self.reactor.monotonic()
            early = sent - self.mcu.estimated_print_time(clock) - AHEAD
            if early > 0. and q.can_pause:
                if cut:
                    self.reactor.pause(clock + early)
                else:
                    self.wake.wait(clock + early)
                continue
            sent = min(sent + SEGMENT, end)
            q.note_mcu_movequeue_activity(sent)
            q._advance_flush_time(sent - .001, sent)
        self.reactor.update_timer(q.flush_timer, self.reactor.NOW)
        q._advance_flush_time(sent + q.kin_flush_delay)
        q.drip_start_times.remove(start)
        last = self.legs[-1]
        final = last.where(last.time)
        for m, v in zip(self.motors, final):
            q.wipe_trapq(m.trapq)
            m.commanded_pos = v
        toolhead.dwell(max(0., end - toolhead.get_last_move_time()))
        while q.can_pause:                          # answer when the arm stands still
            clock = self.reactor.monotonic()
            left = end - self.mcu.estimated_print_time(clock)
            if left <= 0.:
                break
            self.reactor.pause(clock + left + .001)
        self.legs, self.moving, self.wake = [], False, None
        return not cut


def load_config(config):
    return StripeArm(config)
