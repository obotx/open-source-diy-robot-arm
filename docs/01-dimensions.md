# 1. Dimensions

The arm is 64 cm tall, weighs about 10 kg and lifts 500 g. The middle of its fingers reaches up to 33 cm from the turning axis.

![Side view, front view and top view of the arm with all dimensions](images/dimensions.png)

| Property | Value |
| --- | --- |
| Height, from the table to the top of the stop button | 637 mm |
| Base, over the ends of the four legs | 337 × 337 mm |
| Holes for the table | 4 × Ø 7 mm at the corners of a square, 276 mm apart |
| Weight, worked out from the CAD model | 9.9 kg |
| Load | 500 g in every position |
| Reach, turning axis to the middle of the fingers | 225 to 335 mm with a level arm |
| Height of the middle of the fingers | 80 to 385 mm with a level arm, 20 to 565 mm with a tilted arm |
| Turn | 140° to each side |
| Tilt | 37° up and down |
| Claw opening | 0 to 90 mm |
| Free space around the turning axis | 40 cm |

## What the claw reaches

![Side view of the arm with the area that the middle of the fingers reaches, coloured by the tilt that the place needs](images/reach.png)

The dark field needs no tilt. Above and below it both lifts stand at an end of their travel, so the arm has to tilt to get further. The control program picks the smallest tilt by itself.

| Place | How the arm gets there |
| --- | --- |
| 2 cm over the table | 25 to 32 cm from the axis, with the claw pointing 13 to 16° down |
| 2 cm over the table, beyond a leg | 28 to 32 cm from the axis |
| 3 cm over the table | 17 to 32 cm from the axis, beyond a leg from 26 cm |
| Highest point, 56 cm | 30 cm from the axis, tilted 37° up |

## How the axes move

![The complete arm with the names of its main parts](images/overview.png)

| Axis | Moves | Driven by | Top speed |
| --- | --- | --- | --- |
| Turn | The turning plate with everything on it | A pulley with 30 teeth that climbs round the belt on the fixed wheel, 11.6 motor turns per turn | 50° per second |
| Front lift | The front carriage, 305 mm up and down | A belt in the slots of the front column | 70 mm per second |
| Rear lift | The rear carriage, 305 mm up and down | A belt in the slots of the rear column | 70 mm per second |
| Slide | The arm, 110 mm in and out | A belt in the slots of the arm | 90 mm per second |
| Claw | Both fingers | A servo motor | 0.6 s from open to closed |

The arm runs through two carriages. Each one hangs in a pivot, 91 mm apart along the arm. When both lifts move together, the arm goes up and down. When they move by different distances, it tilts:

$$\tan(\text{tilt}) = \frac{\text{front lift} - \text{rear lift}}{91\ \text{mm}}$$

So the arm needs no separate tilt motor. Move the sliders in the [3D model](https://obotx.github.io/open-source-diy-robot-arm/3d-model.html) to see it.

---

[All chapters](README.md) | Next: [Parts to make](02-parts-to-make.md)
