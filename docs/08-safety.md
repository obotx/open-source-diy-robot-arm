# 8. Safety and open points

> [!CAUTION]
> Nobody has built this arm yet. All results come from CAD and calculations. Let someone with experience in machines and electronics check the design before you use it, and read this page before you switch it on.

## Safety

- **Keep everybody out of reach while the arm has power.** The arm sweeps 36 cm round its turning axis and does not feel people. Keep 40 cm free.
- **Fingers can get crushed** at the pivots of the carriages, at both ends of the slide (the gap is only 4 mm), between the lifts and the electronics box, under the claw, and under the turning plate, where the pulley passes 2 mm over the legs. The slide pushes with up to about 60 N, the lifts with a little more.
- **The red button is not a certified safety device.** Its maker only gives a rating for alternating current, and it sits on top of the arm, where you reach over the moving parts. Pull the supply out of the wall socket if you can reach that more easily.
- **The arm sinks a little after the red button.** If the brakes need 0.05 s to close, a falling lift with 500 g goes about 25 mm further; if they need 0.1 s, about 90 mm. The claw loses its power too and can drop its load.
- **The brakes hold only the lifts,** with about 1.5 times the largest load. A belt that slips or a loose pulley is behind the brake and cannot be held by it. Never put a hand under the arm.
- **The slide has no brake.** Two friction washers keep a tilted arm from sliding without power. Never oil them.
- **Bolt the arm to the table.** Loose on a table it tips over at about 23 N (2.3 kg) of push at the stop button.
- **Load limit:** 500 g. No liquids, nothing hot, sharp or breakable.
- **The lift motors get hot,** hotter than you want to touch, when they hold for a long time.
- **The control page has no password.** Anyone in the same network can move the arm, so use a network you trust.
- **Clamp the small plates** when you mill them, see [Parts to make](02-parts-to-make.md#mill-the-small-plates).

## Test these points first

These points cannot be checked on a computer. Test them in this order on your arm:

| Open point | Estimate | Test |
| --- | --- | --- |
| Holes of ring, claw and small plates | Taken from pictures and typical sizes | Measure the parts before you order the plates and drill the sleeve |
| Directions of the motors | Derived from the drawings | [First start](06-first-start.md#1-check-the-directions) |
| Do the brakes hold? | 1.5 times the largest load | Red button with 0, 200 and 500 g, first 2 cm over two blocks |
| How long the brakes need | 0.02 to 0.1 s | Press the red button while a lift goes down slowly, and measure the way |
| Feeling the stops while homing | Unknown, value 80 to begin with | [First start](06-first-start.md#if-homing-does-not-work) |
| Play of the wheels and the pivots | None after setting | Shake the claw by hand |
| Movement of the claw at 10 N from the side | 2.3 mm with the lifts at the top, 0.7 mm halfway | Spring scale and ruler |
| Does the claw hold 500 g? | Not known | Lift 2 cm first. Glue rubber onto the fingers if it slips |
| Friction of the slide | 10 N, enough for a tilt of 37° with 500 g | Tilt the arm up and down without power |
| Cables of claw and arm motor | Proposal without a test | Move all axes by hand to all ends |
| Temperature in the electronics box | Not calculated | Watch the value on the control page for an hour. If the fan stops, the motor drivers switch off when they get too hot |
| The turning belt | Slips or skips at a hard knock | Turn the arm by hand against its stop and home again |

---

Previous: [Software](07-software.md) | [All chapters](README.md) | Next: [Design basis](09-design-basis.md)
