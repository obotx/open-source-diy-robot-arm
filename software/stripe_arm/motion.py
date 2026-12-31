"""Timing of a movement: all four motors start together, stop together and keep their speed limits.

On the arm the Klipper extra does this. Here it serves the simulation, and to tell how long a movement takes."""
from math import sqrt

from . import config as C
from .kinematics import Joints, between

AXES = ('turn', 'lift_front', 'lift_rear', 'slide')


class Leg:
    """Straight way from a to b with speeding up and slowing down. The way runs from 0 to 1."""

    def __init__(self, a: Joints, b: Joints, speed=1.0):
        self.a, self.b = a, b
        used = [(abs(q - p), C.SPEED[n][0] * speed, C.SPEED[n][1]) for n, p, q in zip(AXES, a, b) if abs(q - p) > 1e-6]
        self.time = self.ramp = 0.0
        if used:
            self.accel = min(c / d for d, _, c in used)
            self.top = min(min(v / d for d, v, _ in used), sqrt(self.accel))
            self.ramp = self.top / self.accel
            self.time = 1 / self.top + self.ramp

    def at(self, t) -> Joints:
        if t >= self.time:
            return self.b
        t = max(0.0, t)
        if t < self.ramp:
            s = self.accel * t * t / 2
        elif t > self.time - self.ramp:
            s = 1 - self.accel * (self.time - t) ** 2 / 2
        else:
            s = self.top * (t - self.ramp / 2)
        return between(self.a, self.b, s)


def duration(points, speed=1.0):
    """Seconds for a way through several points with a stop at each."""
    return sum(Leg(a, b, speed).time for a, b in zip(points, points[1:]))
