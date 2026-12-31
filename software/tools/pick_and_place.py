"""Example: takes a can (66 mm wide) from the table and puts it down 90 degrees further. Works with --sim too."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from stripe_arm import Arm

if '--sim' in sys.argv:
    from stripe_arm.sim import SimKlipper
    arm = Arm(SimKlipper())
else:
    arm = Arm()


def do(refused):
    """Every command answers with None, or with the reason why it is not possible."""
    if refused:
        sys.exit(refused)


arm.connect(wait=20)
if input('Is the space around the arm free, the claw empty and the arm about level? Then type yes: ') != 'yes':
    sys.exit()
arm.home()
do(arm.goto(height=200, reach=300, turn=0, wait=True))      # above the can
do(arm.grip(90))
do(arm.goto(height=60, reach=300, wait=True))               # down, the fingers left and right of it
do(arm.grip(55))                                            # about 10 mm less than the can
do(arm.goto(height=200, reach=300, speed=0.5, wait=True))
do(arm.goto(turn=90, speed=0.5, wait=True))
do(arm.goto(height=60, reach=300, speed=0.5, wait=True))
do(arm.grip(90))
do(arm.goto(height=200, reach=300, wait=True))
do(arm.park(wait=True))
arm.shutdown()
