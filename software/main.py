#!/usr/bin/env python3
"""Starts the arm's control program and its web page.

  python3 main.py            the real arm, through Klipper on this Raspberry Pi
  python3 main.py --sim      a simulated arm on any PC, no hardware needed
"""
import argparse
import signal
import sys

from stripe_arm import Arm
from stripe_arm import config as C
from stripe_arm.web import serve

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('--sim', action='store_true', help='simulated arm')
p.add_argument('--port', type=int, default=C.WEB_PORT)
a = p.parse_args()

if a.sim:
    from stripe_arm.sim import SimKlipper
    arm = Arm(SimKlipper())
else:
    arm = Arm()
arm.connect()
server = serve(arm, a.port, a.sim)
signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
print(f'Control page: http://localhost:{a.port}', flush=True)
try:
    server.serve_forever()
except (KeyboardInterrupt, SystemExit):
    pass
finally:
    arm.shutdown()
    print('Program ended. The brakes hold the lifts, all motors are off.')
