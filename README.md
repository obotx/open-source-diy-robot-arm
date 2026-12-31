# OpenBuild Stripe: a belt-driven robot arm for your table

[![Release 1.0](https://img.shields.io/badge/release-1.0-1f525d)](https://github.com/obotx/open-source-diy-robot-arm/releases)
[![Try the simulation](https://img.shields.io/badge/try_it-simulation-e8742a)](https://obotx.github.io/open-source-diy-robot-arm/simulation.html)
[![Open the 3D model](https://img.shields.io/badge/open-3D_model-e8742a)](https://obotx.github.io/open-source-diy-robot-arm/3d-model.html)
[![Assembly in 3D](https://img.shields.io/badge/build_it-in_3D-e8742a)](https://obotx.github.io/open-source-diy-robot-arm/assembly.html)
[![Licence CC BY-NC-SA 4.0](https://img.shields.io/badge/licence-CC_BY--NC--SA_4.0-555)](LICENSE)

![The arm in three positions: tilted up, carrying a 500 g can, tilted down to the table](docs/images/hero.jpg)

An open-source robot arm for pick and place with objects up to 500 g. It is built from OpenBuilds V-Slot profiles, NEMA 17 motors, GT2 belts, a claw that you buy ready-made and a Raspberry Pi. You need a saw, a drill press and a laser cutting service, but no 3D printer.

**You can try it right now, without building anything:**

| [Move it in the simulation](https://obotx.github.io/open-source-diy-robot-arm/simulation.html) | [Turn the 3D model](https://obotx.github.io/open-source-diy-robot-arm/3d-model.html) |
| :---: | :---: |
| [![Moving picture of the simulation: the arm takes a can from the table, puts it on a stand and brings it back](docs/images/simulation.gif)](https://obotx.github.io/open-source-diy-robot-arm/simulation.html) | [![The 3D model page with sliders for every axis](docs/images/3d-model.png)](https://obotx.github.io/open-source-diy-robot-arm/3d-model.html) |
| Start the demo, move every axis, press the red button | Move the arm, open the electronics box, click any part |
| [![The simulation page with the demo running and the pull on the belts below](docs/images/simulation.png)](https://obotx.github.io/open-source-diy-robot-arm/simulation.html) | [![Moving picture of the assembly page: the parts of the turning plate, the columns and the lift drives fly into their places](docs/images/assembly.gif)](https://obotx.github.io/open-source-diy-robot-arm/assembly.html) |
| The pull on every belt runs along live | [Watch the assembly](https://obotx.github.io/open-source-diy-robot-arm/assembly.html): 15 steps, the parts fly into place |

All three pages run in any current browser on PC and phone. Nothing has to be installed.

> [!NOTE]
> **Release 1.0 is a finished design, but nobody has built it yet.** It is checked in CAD, in calculations and in simulation only. Let someone with experience check it before you use it, and read [Safety and open points](docs/08-safety.md). If you build one, please share your results in the [issues](https://github.com/obotx/open-source-diy-robot-arm/issues).

## What it can do

| Property | Value |
| --- | --- |
| Load | 500 g in every position |
| Reach | 33 cm from the turning axis to the middle of the fingers |
| Height of the claw | 2 to 56 cm above the table |
| Turn | 140° to each side |
| Tilt | 37° up and down |
| Claw | Closes from the left and right, opens to 90 mm |
| Size | 64 cm tall, 34 × 34 cm on the table |
| Weight | About 10 kg |
| Motors | 4 × NEMA 17, two of them with a brake, and one servo in the claw |
| Computer | Raspberry Pi Zero 2 W and a motor board BIGTREETECH SKR Pico |
| Power | 24 V, 5 A from a plug-in supply, red stop button |
| Cost | About 2,250 zł (roughly €530) without shipping |

![Side view, front view and top view of the arm with all dimensions](docs/images/dimensions.png)

## How it works

<img src="docs/images/belt.jpg" width="49%" alt="The front column cut across: the black belt lies in two of its slots, the front carriage rolls along the other two, and the arm passes in front"> <img src="docs/images/claw.jpg" width="49%" alt="The claw holds a can between its two fingers">

- **The belts hide in the profiles.** Each straight axis is one 20 × 20 mm profile with a 6 mm belt in its slots. A drive is only 25 mm wide.
- **Two columns tilt the arm.** When both lifts move together, the arm rises. When they move by different distances, it tilts. No extra motor is needed for that.
- **The columns stand on both sides of the arm.** That keeps it stiff and leaves the front free for the claw.
- **The motor turns itself round.** The large wheel stands still, and the turning motor pulls the plate with both columns round it on a belt.
- **The brakes hold without power.** Both lift motors have a brake that closes when you press the red button or the power fails. A falling arm sinks a little until they grip.
- **It feels its own zero points.** Homing pushes each axis gently against a stop. There are no switches and no switch cables.

![The complete arm with the names of its main parts](docs/images/overview.png)

## 28 pieces to make, the rest from the shop

![All parts of the arm side by side](docs/images/parts.jpg)

Six plates come from a laser cutting service. The other 22 pieces are sawn, drilled or milled from profiles, tube, angle steel, ready-made plates and a plastic box. Every piece has a [drawing](docs/02-parts-to-make.md), and every bought part has a [shop link and a price](docs/03-shopping-list.md).

## Build one

| Step | Guide |
| --- | --- |
| 1. Order the plates, saw and drill the rest | [Parts to make](docs/02-parts-to-make.md), [drawings as PDF](docs/drawings.pdf) |
| 2. Buy motors, wheels, belts, electronics and screws | [Shopping list](docs/03-shopping-list.md) |
| 3. Put it together in 15 steps | [Assembly](docs/04-assembly.md), [the same in 3D](https://obotx.github.io/open-source-diy-robot-arm/assembly.html) |
| 4. Connect supply, stop button, motors and Raspberry Pi | [Wiring](docs/05-wiring.md) |
| 5. Check directions, set the claw, press Home | [First start](docs/06-first-start.md) |

Read [Safety and open points](docs/08-safety.md) before you switch it on. All ten chapters are in the [documentation](docs/README.md), also as one [PDF](docs/build-guide.pdf).

| Base | Carriages | Arm |
| :---: | :---: | :---: |
| [![Step 3: turning plate above the base with the belt](docs/images/step-03.png)](docs/04-assembly.md#3-turning-plate-on-the-base-turning-belt) | [![Step 4: small plate with its four wheels](docs/images/step-04.png)](docs/04-assembly.md#4-four-carriages) | [![Step 8: arm with carriages, motor and belt](docs/images/step-08.png)](docs/04-assembly.md#8-carriages-motor-and-belt-on-the-arm) |
| **Columns** | **Electronics** | **Wiring** |
| [![Step 6: columns with sleeves and foot angles](docs/images/step-06.png)](docs/04-assembly.md#6-columns) | [![Step 12: electronics box with motor board and converters](docs/images/step-12.png)](docs/04-assembly.md#12-electronics-box) | [![Wiring diagram](docs/images/wiring.png)](docs/05-wiring.md) |

## Run the control program

The arm has a control page for phone and PC. It also runs without an arm, on any PC with Python 3:

```bash
git clone https://github.com/obotx/open-source-diy-robot-arm.git
cd open-source-diy-robot-arm/software
python3 main.py --sim
```

Open `http://localhost:8080` and press Home.

![The control page with sliders for height, reach, tilt and turn, the claw, the speed and the positions of the motors](docs/images/control-page.png)

A few lines of Python move the real arm:

```python
arm.goto(height=60, reach=300, wait=True)   # mm
arm.grip(55)                                # mm between the fingers
arm.goto(height=200, turn=90, wait=True)    # degrees
```

The program refuses every target in which the arm would touch the base, a leg or the table, and it plans the way around them. More in [Software](docs/07-software.md).

## Files

| Folder | Content |
| --- | --- |
| [step](step) | The complete arm and every made part for CAD programs |
| [cutting](cutting) | DXF files for the laser cutting service |
| [parts-list.csv](parts-list.csv) | All parts with shops, prices and assembly steps |
| [docs](docs) | Documentation, drawings and the web pages |
| [software](software) | Control program for the Raspberry Pi, with tests |
| [cad](cad) | Draws the drawings and exports the 3D model from the STEP files |
| [calc](calc) | Loads, brakes and tipping |
| [web](web) | Source of the simulation, the 3D model and the assembly page |

**Download:** [everything](https://github.com/obotx/open-source-diy-robot-arm/archive/refs/heads/main.zip), [CAD files](https://github.com/obotx/open-source-diy-robot-arm/raw/main/docs/downloads/openbuild-stripe-cad.zip), [cutting files and drawings](https://github.com/obotx/open-source-diy-robot-arm/raw/main/docs/downloads/openbuild-stripe-workshop.zip) or the [build guide as PDF](https://github.com/obotx/open-source-diy-robot-arm/raw/main/docs/build-guide.pdf)

After unpacking "everything", open `docs/index.html` with a double click. The simulation, the 3D model and the assembly page also work without internet.

The older arm from 2024, with its ROS and SolidWorks files, is still here: [arm-2024](https://github.com/obotx/open-source-diy-robot-arm/tree/arm-2024).

## Licence

© 2026 obotx, [CC BY-NC-SA 4.0](LICENSE). You may build, change and share this arm if you name obotx, share your changes under the same licence and do not make money with it.

The web pages use [three.js](https://threejs.org) and the font [Barlow](https://github.com/jpt/barlow). The file [software/klipper/stripe_arm.py](software/klipper/stripe_arm.py) extends [Klipper](https://www.klipper3d.org) and is under the GPLv3, see [licenses](licenses). This is an independent project. It uses OpenBuilds V-Slot parts and is not connected with OpenBuilds.
