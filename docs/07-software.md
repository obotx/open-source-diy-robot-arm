# 7. Software

The control program runs on the Raspberry Pi. It is plain Python 3 without extra packages. [Klipper](https://www.klipper3d.org), a well-known program for 3D printers, turns its movements into motor steps with exact timing on the motor board.

| File | Purpose |
| --- | --- |
| [main.py](../software/main.py) | Starts the control and its web page |
| [stripe_arm/config.py](../software/stripe_arm/config.py) | Geometry, limits, speeds and claw angles |
| [stripe_arm/kinematics.py](../software/stripe_arm/kinematics.py) | Converts positions, refuses those in which the arm would touch something, and plans the way there |
| [stripe_arm/arm.py](../software/stripe_arm/arm.py) | Homing, movements, brakes, claw and faults |
| [stripe_arm/motion.py](../software/stripe_arm/motion.py) | Speed and acceleration of the four motors together |
| [stripe_arm/klipper.py](../software/stripe_arm/klipper.py) | Talks to Klipper |
| [stripe_arm/sim.py](../software/stripe_arm/sim.py) | Simulated motor board that answers the same commands |
| [stripe_arm/web.py](../software/stripe_arm/web.py), [page.html](../software/stripe_arm/page.html) | Control page for phone and PC |
| [klipper/printer.cfg](../software/klipper/printer.cfg) | Sockets, currents and settings of the motor board |
| [klipper/stripe_arm.py](../software/klipper/stripe_arm.py) | Small addition to Klipper that moves the four motors together and can stop them on the way |
| [tools](../software/tools) | Find the claw angles, pick and place example |
| [tests](../software/tests) | 26 tests with the simulated motor board |
| [setup_pi.sh](../software/setup_pi.sh) | Prepares the Raspberry Pi |

## Try it without an arm

On any PC with Python 3:

```bash
cd software
python3 main.py --sim
```

Then open `http://localhost:8080` and press Home. The tests run with `python3 -m unittest discover -s tests`.

## Control page

![The control page with sliders for height, reach, tilt and turn, the claw, the speed and the positions of the motors](images/control-page.png)

| Button | What it does |
| --- | --- |
| Stop | Slows all axes down and holds them. It does not replace the red button on the arm |
| Home | Switches the motors on, opens the claw and finds the zero points |
| Park | Moves to the lowest level position with the arm pulled in |
| Motors off | Closes the brakes, then takes the power off the motors |
| Reset | Starts the motor board again after a fault or after the red button. Then press Home |
| Emergency stop | Takes the power off the motors at once and closes the brakes |

Move a slider and let go: the arm drives there. If a target is not possible, the page says why and the arm stays where it is.

After two minutes without a movement the brakes take the load and the lift motors rest, so that they do not get hot. The next command wakes them up.

## Your own programs

Save this in the software folder. It runs beside the control page, but send commands from one place only:

```python
from stripe_arm import Arm

arm = Arm()
arm.connect(wait=20)
arm.home()
arm.goto(height=200, reach=300, wait=True)    # mm
arm.goto(turn=90, tilt=15, wait=True)         # degrees
arm.grip(55)                                  # mm between the fingers
arm.park(wait=True)
arm.shutdown()
```

A complete example that moves a can is in [tools/pick_and_place.py](../software/tools/pick_and_place.py). With `--sim` it runs without an arm.

| Command | Effect |
| --- | --- |
| `connect(wait)` | Connects to the motor board. Waits up to `wait` seconds for it |
| `home()` | Finds the zero points. Before: empty claw, arm about level, 40 cm of free space |
| `goto(height, reach, tilt, turn, speed, wait)` | Moves the claw. What you leave out stays. Without a tilt the arm stays as level as the place allows |
| `goto_xy(x, y, height, tilt, speed, wait)` | The same with x forward and y to the left of the turning axis |
| `move_motors(turn, lift_front, lift_rear, slide, speed, wait)` | Moves the axes directly |
| `grip(width)`, `open()`, `close()` | Moves the claw. To hold something, give about 10 mm less than its size |
| `stop()` | Slows down and holds |
| `wait(timeout)` | Waits until arm and claw stand still |
| `park()`, `off()`, `shutdown()` | Lowest position; brakes closed and motors off; end of the program |
| `emergency_stop()`, `reset()` | Motors off at once; start again after a fault |
| `info()` | State, position, target and temperature of the motor board |

The movements answer with `None`, or with the reason why the arm cannot go there.

| Value | Range | Top speed |
| --- | --- | --- |
| `height` of the middle of the fingers | 80 to 385 mm with a level arm, 20 to 565 mm tilted | 70 mm/s |
| `reach` from the turning axis | 225 to 335 mm with a level arm, from 169 mm tilted | 90 mm/s |
| `tilt`, + is nose up | −37 to 37° | Follows from the two lifts |
| `turn`, + is left | −140 to 140° | 50°/s |
| `grip` | 0 to 90 mm | 0.6 s for the full way |
| `speed` | 0.05 to 1, part of the top speed | |

## What the program watches

- **Before a movement** it checks the whole way. The arm may not come closer than 4.5 mm to the turning plate and the legs or 1.5 mm to the table. If a leg is in the way, the arm goes over it.
- **During a movement** it can stop at any point: from the full turning speed within 0.6 s and 20° further, from the full speed of a lift within 0.4 s and 22 mm further.
- **If the motor board, the Raspberry Pi or the USB cable fails,** Klipper switches the motors off and the brakes close.
- **It cannot feel an obstacle.** The motors have no encoders. If something blocks the arm, the motors lose steps and the position is wrong until the next homing. Only homing uses the resistance of the stops.

## Simulation in the browser

[![The simulation in the browser: the arm carries a can over the table, the pull on the belts runs along below](images/simulation.png)](https://obotx.github.io/open-source-diy-robot-arm/simulation.html)

The [simulation](https://obotx.github.io/open-source-diy-robot-arm/simulation.html) uses the same limits, detours, speeds and homing steps as the control program. The pull on the belts is calculated from the weights in the CAD model.

You can

- start the demo: the arm puts a 500 g can from the table onto a stand and back,
- move every axis with sliders or keys,
- put 200 g or 500 g into the claw and watch the belts,
- press the red button and see how far the arm sinks until the brakes hold.

It leaves out bending, play, belts that skip teeth and what the real brakes and claw do.

---

Previous: [First start](06-first-start.md) | [All chapters](README.md) | Next: [Safety and open points](08-safety.md)
