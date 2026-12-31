# 5. Wiring

![Wiring diagram: the 24 V supply feeds the 5 V converter of the Raspberry Pi directly and, through the stop button, the motor board and the 6 V converter of the claw. Four motors, two brakes and the fan are plugged into the motor board, a USB cable joins it to the Raspberry Pi](images/wiring.png)

The stop button switches off the motor board and the claw. The brakes of both lifts are closed without power, so they hold the arm. The Raspberry Pi stays on. After you release the button, nothing moves until you press Reset and Home on the control page.

> [!WARNING]
> Pull the supply out of the wall socket before you change any wire. A motor that is plugged in or out while the board has power destroys its driver.

## Motor board

| Socket | Connect | Notes |
| --- | --- | --- |
| E | Turning motor | |
| X | Front lift motor | |
| Y | Rear lift motor | |
| Z1 | Arm motor | |
| Z2 | Nothing, and no jumpers | It has the same contacts as Z1, so a jumper here makes a short circuit |
| FAN1 | Brake of the front lift | 24 V. If its two wires are red and black, red to + |
| FAN2 | Brake of the rear lift | The same |
| FAN3 | Fan in the lid | 24 V, red to + |
| SERVOS | Signal wire of the claw, orange | Only the pin IO29. The pins 5V and GND stay empty |
| USB-C | Raspberry Pi | |
| POWER | 24 V behind the stop button | Follow the letters beside the terminal: 12/24V and GND |

- **Motor plugs:** 2B blue, 1B red, 1A black, 2A green. These are the colours of the StepperOnline motors. With another motor, find the two pairs with a multimeter: two wires of one coil have a few ohms between them. One pair belongs to 1A and 2A, the other to 1B and 2B.
- **Jumpers:** put one on each of the four pairs marked DIAG. The arm feels its stops with them. Take the jumper USB Power (JP3, beside the USB socket) off, so that the board gets its power only through the stop button.
- **Heat:** leave the heat sink on the board. The maker asks for a fan above 0.8 A, and this arm uses up to 1.2 A.

The place of every socket is in the maker's [pin plan](https://github.com/bigtreetech/SKR-Pico/tree/master/Hardware).

## Power

1. Cut the round plug off the cable of the 24 V supply and strip both wires. Find plus and minus with a multimeter and mark them.
2. Three lever terminals in the box share the power out: **1** supply plus, stop button and 5 V converter; **2** the wire that comes back from the stop button, motor board and 6 V converter; **3** all minus wires.
3. The stop button needs its opening contact (NC, usually marked 1 and 2, or 11 and 12). Use the 2 × 0.75 mm² cable.
4. The fuse sits in the red wire between the 6 V converter and the claw. It keeps the servo cool when the claw squeezes for a long time.
5. The claw gets its minus from the 6 V converter. Check with a multimeter that the minus wires on both sides of this converter are connected. If they are not, connect them, otherwise the signal has no common reference.

## Where the cables run

![The open electronics box on the turning plate: motor board on the left, 5 V converter on top, 6 V converter at the right end. The lid with the fan and the Raspberry Pi lies in front of it](images/box.jpg)

1. **Supply:** under the fixed wheel, tied to its underside with a cable tie through the two slots, up through the middle and into the lower wall of the box on the right. Leave some slack in the middle, because the cable twists by 140° each way.
2. **Turning motor:** into the lower wall of the box on the left.
3. **Stop button:** down the outer side of the rear column with three stick-on clips and into the notch at the top of the box.
4. **Lift motors and brakes:** their wires are only 0.5 m long. Extend them with the 6-core cable, four wires for the motor and two for the brake. Lead them under the head plate to the rear column and down beside the cable of the stop button.
5. **Arm motor and claw:** along the arm to its rear end and from there in one loose loop into the notch of the box. The loop must be long enough for every position of the arm.

> [!NOTE]
> The routes of the last two are a proposal. Nobody has tried them yet. Move the arm by hand to all its ends before you fix a cable. None may touch a wheel, a belt or the table.

## Measure before you plug in

Leave motors, brakes, claw, motor board and Raspberry Pi unplugged and switch the supply on:

| Measure | Released button | Pressed button |
| --- | --- | --- |
| Wires to the POWER terminal | 24 V, right way round | 0 V |
| Behind the fuse of the claw | 6 V, right way round | 0 V |
| Plug for the Raspberry Pi | 5 V | 5 V |

Only then switch off and plug everything in.

---

Previous: [Assembly](04-assembly.md) | [All chapters](README.md) | Next: [First start](06-first-start.md)
