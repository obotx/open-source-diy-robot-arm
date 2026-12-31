# 9. Design basis

## Thin belt drives

![The front column cut across: the black belt lies in two of its slots, the front carriage rolls along the other two, and the arm passes in front](images/belt.jpg)

All three straight axes have the same drive. A 6 mm belt runs in the slots of a 20 × 20 mm profile: up on one side, round a pulley, down on the other side, round a roller. Pulley and roller sit in short pieces of square tube that slide over the ends of the profile. So the whole drive is only 25 mm wide, and the two columns can stand close to the arm.

The turn uses the same belt in another way. The large wheel stands still, and the motor on the turning plate pulls the plate round it. The wheel needs no teeth: the belt lies round it with friction, and a pin holds both ends in a slot.

## Two columns, one arm

The front carriage carries the arm and takes its weight in all directions. The rear carriage only holds it at the right angle. The columns stand on opposite sides of the arm, 91 mm apart along it and 77 mm across it. That keeps the arm stiff in both directions, and the lift motors fit side by side above it.

## Loads on the belts

Pull on the belts with a level arm. A minus sign means that the motor holds the carriage down instead of up.

| Load case | Front lift | Rear lift | Slide |
| --- | --- | --- | --- |
| Empty, arm in | −4.9 N | 16.7 N | 0 |
| 500 g, arm in | 9.6 N | 7.1 N | 0 |
| Empty, arm out | 5.5 N | 6.3 N | 0 |
| 500 g, arm out | 26.0 N | −9.3 N | 0 |
| 500 g, arm out, tilted by 37° | up to 21.4 N | up to −4.6 N | 8.1 N |

| What must hold | Force | Largest load | Reserve |
| --- | --- | --- | --- |
| Lift motor at 1.2 A | 59 N | 26.1 N | 2.3 times |
| Brake of a lift, 0.25 N m | 39 N | 26.1 N | 1.5 times |
| Slide motor at 1.0 A | 49 N | 8.1 N and 10 N of friction | 2.7 times |

The motor forces are 75 % of the holding torque at this current. That is what is usually left at the low speeds used here.

## Stiffness and strength

- If somebody leans on the claw with 100 N (10 kg) while the arm is fully out, the stress in the arm profile is 2.5 times and in the small plates 2.0 times below the limit at which they stay bent.
- 10 N from the side move the claw by 2.3 mm with the lifts at the top, 0.7 mm halfway and almost nothing at the bottom.
- Loose on a table the arm tips over at 24 N forward or 23 N backward at the stop button. That is why it is bolted down.

## Control

The Raspberry Pi plans each movement: all four motors start and stop together, and the claw follows the shortest allowed way. Klipper on the Pi turns the plan into steps, and the motor board sends them to the motors. The program always closes the brakes before it takes the power off the lift motors, and opens them only after the motors hold.

The limits of the program were compared with the CAD model: in 2,541 random positions that the program allows, no parts touch, and the smallest gap is 2.5 mm. The program also ran with the real Klipper v0.14.0 and a simulated motor board.

The numbers on this page come from [calc/loads.py](../calc/loads.py) and [calc/tipping.py](../calc/tipping.py). The stress was calculated with the finite element method in the CAD tool. All of this is calculated, nothing is measured.

## Sources

- StepperOnline, [motor 17HS19-2004D-B025 with brake](https://www.stepperonline.pl/nema-17-stepper-0-59nm-84oz-in-z-momentem-tarcia-hamulca-0-25nm-35-4oz-in-17hs19-2004d-b025) and [motor 17HS19-2004S1](https://www.stepperonline.pl/nema-17-bipolarny-59ncm-84oz-in-2a-42x48mm-4-przewody-z-kablem-1m-i-zlaczem-17hs19-2004s1): torque, current, brake, wire colours
- [BIGTREETECH SKR Pico](https://github.com/bigtreetech/SKR-Pico): manual, pin plan and circuit diagram
- [Klipper documentation](https://www.klipper3d.org/Config_Reference.html), and its [example for the SKR Pico](https://github.com/Klipper3d/klipper/blob/master/config/generic-bigtreetech-skr-pico-v1.0.cfg)
- [v-slot.pl](https://www.v-slot.pl): sizes of profiles, plates, wheels and spacers

This is an independent project. It uses OpenBuilds V-Slot parts and is not connected with OpenBuilds.

---

Previous: [Safety and open points](08-safety.md) | [All chapters](README.md) | Next: [Change the design](10-change-the-design.md)
