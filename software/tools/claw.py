"""Finds the two servo angles of the claw. Run on the Raspberry Pi while the motor board has power:  python3 tools/claw.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from stripe_arm import config as C
from stripe_arm.klipper import Klipper, KlipperError

link, angle = Klipper(C.KLIPPER_SOCKET), 90.0
print('The servo starts at 90 degrees. Type a new angle (0 to 180) or +5, -5 and so on. Empty line: end.')
print('Go in small steps. When the claw stops moving but the servo hums, go back a little at once.')
try:
    while True:
        link.call('gcode/script', script=f'SET_SERVO SERVO=claw ANGLE={angle:.1f}')
        text = input(f'{angle:.0f} degrees > ').strip()
        if not text:
            break
        try:
            angle = max(0.0, min(180.0, angle + float(text) if text[0] in '+-' else float(text)))
        except ValueError:
            print('Please type a number.')
except KlipperError as e:
    sys.exit(f'Not possible: {e}')
finally:
    try:
        link.call('gcode/script', script='SET_SERVO SERVO=claw WIDTH=0')
    except KlipperError:
        pass
print('Write the angle of the open claw into CLAW_ANGLE_OPEN and that of the closed one into CLAW_ANGLE_SHUT, in stripe_arm/config.py.')
