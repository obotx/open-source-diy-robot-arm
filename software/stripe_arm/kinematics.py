"""Where the claw is for given motor positions, the way back, and which positions the arm may take."""
from math import asin, atan2, cos, degrees, hypot, radians, sin, sqrt, tan
from typing import NamedTuple, Optional

from . import config as C

MAX_STEP = 68.5         # the lifts may never differ by more than this: it is the steepest tilt, 37 degrees


class Joints(NamedTuple):
    """Positions of the four motors."""
    turn: float = 0.0
    lift_front: float = 0.0
    lift_rear: float = 0.0
    slide: float = 0.0


class Pose(NamedTuple):
    """Position of the claw: height and reach of the middle between the fingers, tilt (+ is nose up) and turn (+ is left)."""
    height: float
    reach: float
    tilt: float = 0.0
    turn: float = 0.0


class NotPossible(ValueError):
    """The arm can't take this position. The text says why."""


def tilt_of(j: Joints) -> float:
    return degrees(atan2(j.lift_front - j.lift_rear, 2 * C.PIVOT_X))


def forward(j: Joints) -> Pose:
    a = atan2(j.lift_front - j.lift_rear, 2 * C.PIVOT_X)
    along = C.CLAW_ALONG + j.slide
    return Pose(C.PIVOT_Z + j.lift_front + along * sin(a) - C.CLAW_BELOW * cos(a),
                C.PIVOT_X + along * cos(a) + C.CLAW_BELOW * sin(a), degrees(a), j.turn)


def inverse(p: Pose) -> Joints:
    """Motor positions for a position of the claw. Raises NotPossible if an axis would have to go beyond its end."""
    if not C.TILT[0] - 1e-6 <= p.tilt <= C.TILT[1] + 1e-6:
        raise NotPossible(f'the arm tilts by {C.TILT[1]:.0f} degrees at most')
    a = radians(p.tilt)
    along = (p.reach - C.PIVOT_X - C.CLAW_BELOW * sin(a)) / cos(a)
    front = p.height - C.PIVOT_Z - along * sin(a) + C.CLAW_BELOW * cos(a)
    j = Joints(p.turn, front, front - 2 * C.PIVOT_X * tan(a), along - C.CLAW_ALONG)
    check_ends(j)
    return j


def check_ends(j: Joints):
    e = 1e-6
    if not C.TURN[0] - e <= j.turn <= C.TURN[1] + e:
        raise NotPossible(f'the arm turns by {C.TURN[1]:.0f} degrees to each side at most')
    if j.slide < C.SLIDE[0] - e:
        raise NotPossible('too close: the slide is all the way in')
    if j.slide > C.SLIDE[1] + e:
        raise NotPossible('too far: the slide is all the way out')
    if min(j.lift_front, j.lift_rear) < C.LIFT[0] - e:
        raise NotPossible('too low for this tilt: a lift is at its lower end')
    if max(j.lift_front, j.lift_rear) > C.LIFT[1] + e:
        raise NotPossible('too high for this tilt: a lift is at its upper end')
    if abs(j.lift_front - j.lift_rear) > MAX_STEP + .1:
        raise NotPossible(f'the arm tilts by {C.TILT[1]:.0f} degrees at most')


def _outline():
    """Points of the underside, close enough together that nothing fits in between."""
    out = []
    for (u0, w0, b0), (u1, w1, b1) in zip(C.UNDERSIDE, C.UNDERSIDE[1:]):
        n = max(1, int((u1 - u0) / 6))
        out += [(u0 + (u1 - u0) * k / n, w0 + (w1 - w0) * k / n, max(b0, b1)) for k in range(n)]
    return out + [C.UNDERSIDE[-1]]


_POINTS = _outline()


def _over_leg(x: float, half: float, turn: float) -> bool:
    """Does a strip of the arm, x from the turning axis and 2 * half wide, lie over one of the legs?"""
    r = hypot(x, half)
    if min(abs(x), r) > C.LEG_R:
        return False
    for leg in C.LEG_ANGLES:
        d = radians(turn - leg + (180 if x < 0 else 0))
        ax, c, s = abs(x), cos(d), sin(d)
        if ax * c + half * abs(s) > 0 and abs(ax * s) - half * abs(c) < C.LEG_HALF and ax * c - half * abs(s) < C.LEG_R:
            return True
    return False


def clearance(j: Joints):
    """Smallest free height under the arm and what lies there: ('plate' | 'legs' | 'table')."""
    a = atan2(j.lift_front - j.lift_rear, 2 * C.PIVOT_X)
    c, s = cos(a), sin(a)
    best = (1e9, 'table', 0.0)
    for u, w, half in _POINTS:
        u += j.slide
        x = C.PIVOT_X + u * c - w * s
        z = C.PIVOT_Z + j.lift_front + u * s + w * c
        if abs(x) <= C.PLATE_R:
            top = C.PLATE_TOP
            for lo, hi, t in C.ON_PLATE:
                if lo <= x <= hi:
                    top = t
            found = (z - top, 'plate', C.GAP)
        elif z < C.LEG_TOP + C.GAP + 1 and _over_leg(x, half, j.turn):
            found = (z - C.LEG_TOP, 'legs', C.GAP)
        else:
            found = (z, 'table', C.TABLE_GAP)
        if found[0] - found[2] < best[0] - best[2]:
            best = found
    return best


WHY = {'plate': 'the arm would touch the turning plate', 'legs': 'the claw would touch a leg of the base', 'table': 'the claw would touch the table'}


def check(j: Joints):
    """Raises NotPossible if the arm may not stand like this."""
    check_ends(j)
    free, what, needed = clearance(j)
    if free < needed:
        raise NotPossible(WHY[what])


def between(a: Joints, b: Joints, t: float) -> Joints:
    return Joints(*(p + (q - p) * t for p, q in zip(a, b)))


def way_is_free(a: Joints, b: Joints) -> bool:
    """All axes start and stop together, so the way is a straight line between two sets of motor positions."""
    n = max(1, int(max(abs(p - q) for p, q in zip(a, b)) / 3))
    try:
        for k in range(1, n + 1):
            check(between(a, b, k / n))
    except NotPossible:
        return False
    return True


def plan(a: Joints, b: Joints):
    """Way from a to b: straight if possible, else up, across and down. Raises NotPossible if b or the way is blocked."""
    check(b)
    if way_is_free(a, b):
        return [b]
    room = lambda j: C.LIFT[1] - max(j.lift_front, j.lift_rear)
    up = lambda j, h: j._replace(lift_front=j.lift_front + min(h, room(j)), lift_rear=j.lift_rear + min(h, room(j)))
    for h in range(20, 320, 20):
        p, q = up(a, h), up(b, h)
        if way_is_free(a, p) and way_is_free(p, q) and way_is_free(q, b):
            return [p, q, b]
    raise NotPossible('the way there is blocked. Raise the arm first')


def flattest(height: float, reach: float, turn: float = 0.0, wanted: Optional[float] = None) -> Joints:
    """Motor positions for a height and reach, with the given tilt or else with as little tilt as possible."""
    if wanted is not None:
        j = inverse(Pose(height, reach, wanted, turn))
        check(j)
        return j
    first = None
    for k in range(0, int(C.TILT[1]) + 1):
        for tilt in ((-k, k) if k else (0,)):
            try:
                j = inverse(Pose(height, reach, tilt, turn))
                check(j)
                return j
            except NotPossible as e:
                first = first or e
    raise first
