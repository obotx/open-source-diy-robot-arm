"""All numbers of the arm in one place. Lengths in mm, angles in degrees, forces in N.

Axes, seen from the table: x points forward along the arm at turn 0, y to the left, z up from the table.
"""

# ---------------------------------------------------------------- geometry (from the CAD model, change only with the design)
PIVOT_X = 45.5          # the two pivots stand this far in front of and behind the turning axis
PIVOT_Z = 113.5         # height of a pivot above the table with its lift at 0
CLAW_ALONG = 179.0      # from the front pivot to the middle of the fingers, along the arm, slide at 0
CLAW_BELOW = 33.5       # the middle of the fingers lies this far below the pivots, square to the arm

# Travel that the program uses. The mechanical stops lie a little further out, see STOPS
TURN = (-140.0, 140.0)
LIFT = (0.0, 305.0)
SLIDE = (0.0, 110.0)
TILT = (-37.0, 37.0)

# Where the axes stand when they touch their stops. Homing pushes against the first one
STOPS = {
    'turn': (-141.1, 141.1),
    'lift_front': (-1.0, 306.0),
    'lift_rear': (-1.0, 306.0),
    'slide': (-4.0, 114.0),
}

# Outline of the arm's underside: distance along the arm from the front pivot (slide at 0), height over the pivots,
# half the width of the arm there. The claw is taken with its fingers open
UNDERSIDE = [
    (-325, -2.5, 21), (-324, -27.5, 21), (-294, -29, 21), (-252, -29, 21), (-251, -25, 13), (23, -25, 13),
    (24, -29, 13), (59, -29, 13), (60, -37.5, 15), (69, -37.5, 15), (70, -33.2, 15), (112, -33.2, 22),
    (120, -33.2, 30), (143, -36.5, 49), (150, -45.5, 57), (204, -45.5, 57),
]
# What stands under the arm: the turning plate with the parts on it, then the legs, then the table
PLATE_R, PLATE_TOP = 135.0, 46.5
ON_PLATE = [(69.0, 90.0, 56.5), (-90.0, -69.0, 56.5), (-8.0, 28.0, 61.5)]    # from, to, top: ring bolts and cable
LEG_R, LEG_HALF, LEG_TOP = 238.0, 21.0, 26.0                                  # legs at 45, 135, -45 and -135 degrees
LEG_ANGLES = (45.0, 135.0, -45.0, -135.0)

GAP = 4.5               # smallest free height over plate and legs that the program allows
TABLE_GAP = 1.5         # and over the table

# ---------------------------------------------------------------- speeds
# axis: (top speed, acceleration), in mm or degrees per second
SPEED = {
    'turn': (50.0, 90.0),
    'lift_front': (70.0, 300.0),
    'lift_rear': (70.0, 300.0),
    'slide': (90.0, 400.0),
}
HOMING_SPEED = {'turn': 25.0, 'lift_front': 30.0, 'lift_rear': 30.0, 'slide': 30.0}
HOMING_STEP = 15.0      # the lifts go down in turns, by this much, so that the arm stays nearly level

# ---------------------------------------------------------------- claw
CLAW_OPEN_WIDTH = 90.0  # between the fingers when they are open
CLAW_ANGLE_OPEN = 30.0  # servo angle with the claw open. Find both angles with tools/claw.py
CLAW_ANGLE_SHUT = 120.0 # servo angle with the fingers closed
CLAW_TIME = 0.6         # seconds that a full movement of the claw takes

# ---------------------------------------------------------------- running
IDLE_REST = 120.0       # after this many seconds without a movement the brakes take the lifts and their motors go off. 0 = never
KLIPPER_SOCKET = '/tmp/klippy_uds'
WEB_PORT = 8080
