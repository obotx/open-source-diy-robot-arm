# 6. First start

You can try the arm before anything is built. Open the [simulation](https://obotx.github.io/open-source-diy-robot-arm/simulation.html): it moves with the same limits, speeds and homing steps as the control program. The real control page also runs without an arm, see [Software](07-software.md#try-it-without-an-arm).

Keep the stop button within reach during all of this chapter, and your hands out of the arm.

## Prepare the Raspberry Pi

1. Write *Raspberry Pi OS Lite (64-bit)* onto the memory card with the [Raspberry Pi Imager](https://www.raspberrypi.com/software/). In its settings give the Pi a name, for example `arm`, a user with a password, and your Wi-Fi, and switch SSH on.
2. Put the card in, plug the supply in, release the stop button and wait two minutes.
3. Log in from your PC with `ssh <user>@arm.local` and run:

```bash
sudo apt-get install -y git
git clone --depth 1 https://github.com/obotx/open-source-diy-robot-arm.git
cd open-source-diy-robot-arm/software
bash setup_pi.sh
```

The script installs [Klipper](https://www.klipper3d.org), the program that times the motor steps, and builds its firmware for the motor board. On the small Raspberry Pi Zero this takes a while. When it asks for it, put a jumper on the two BOOT pins of the motor board, press the RST button, and take the jumper off again when it says so. At the end it prints the address of the control page, for example `http://arm.local:8080`.

## Set up the arm

### 1. Check the directions

Let the arm rest level on two blocks, about 10 cm high, with the claw pointing forward and 40 cm of free space all round. Open the control page, unfold *Set up without homing* and press **+10** for each axis:

| Axis | What + must do |
| --- | --- |
| Front lift, rear lift | Go up |
| Slide | Push the claw outwards |
| Turn | Turn the claw to the left, seen from above |

Keep the two lifts within 10 mm of each other. If an axis goes the wrong way, open the settings with `nano ~/stripe_arm.cfg`, add or remove the `!` in front of its `dir_pin`, and run `sudo systemctl restart arm-klipper`.

### 2. Test the stop button

Raise both lifts to 20 mm over the blocks, then press the red button. The arm must stay where it is. If a lift slides down, its brake does not hold: check the plugs FAN1 and FAN2 and the grub screws of the pulleys before you go on. Release the button and press **Reset**.

### 3. Find the two angles of the claw

Run `python3 tools/claw.py`, move the servo in small steps and write both angles into `stripe_arm/config.py`. Then run `sudo systemctl restart arm-page`.

### 4. Home the arm

Empty the claw, level the arm by eye, keep 40 cm free and press **Home**. Both lifts go down in turns, the arm slides in and the columns turn to the right until each axis feels its stop. Then the arm goes to its starting position, 10 cm up. This takes about half a minute.

## If homing does not work

The motors have no position switches. They feel a stop because the motor meets a resistance. How early they feel it depends on friction and belt tension, so this is a value that you have to find on your own arm: `driver_SGTHRS` in `~/stripe_arm.cfg`.

| What happens | Change |
| --- | --- |
| An axis stops too early, far from its stop | Lower `driver_SGTHRS` of this axis by 10 |
| An axis pushes against its stop and rattles | Raise it by 10 |

Run `sudo systemctl restart arm-klipper` after every change and home again. If you find no good value, use *Set up without homing*: move each axis to its stop in small steps and press **Zero** there. With all four set, the arm is ready too.

## First movements

1. Move every slider without a load, at 30 % speed. Check that no cable gets tight.
2. Set the height to 200 mm and measure from the table to the middle of the fingers. If it is not 200 mm, change `PIVOT_Z` in `stripe_arm/config.py` by the difference.
3. Go on with 100 g, then 500 g. First lift them by 2 cm only and watch whether the claw slips and a brake holds with the button pressed.
4. Set the claw about 10 mm narrower than the object. A tighter grip only heats the servo.

Before you switch off, press **Park**, then **Motors off**, and end the Raspberry Pi with `sudo poweroff`.

---

Previous: [Wiring](05-wiring.md) | [All chapters](README.md) | Next: [Software](07-software.md)
