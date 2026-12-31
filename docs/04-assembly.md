# 4. Assembly

The arm goes together in 15 steps. The [assembly page](https://obotx.github.io/open-source-diy-robot-arm/assembly.html) shows every step in 3D: the new parts fly into their places, and you can turn the picture.

[![The assembly page: the parts of a step fly into their places, with parts, tools and text beside them](images/assembly.png)](https://obotx.github.io/open-source-diy-robot-arm/assembly.html)

**Tools:** hex keys 2, 2.5, 3 and 4 mm, spanners 7, 8 and 10 mm, a small screwdriver, pliers, a drill. One 2.5 mm hex key must be at least 100 mm long.

**Threadlocker:** a drop of medium threadlocker on the two pivot screws and on the grub screws of all pulleys.

| Step | |
| --- | --- |
| 1 | [Legs and fixed wheel](#1-legs-and-fixed-wheel) |
| 2 | [Turning plate, ring and turning motor](#2-turning-plate-ring-and-turning-motor) |
| 3 | [Turning plate on the base, turning belt](#3-turning-plate-on-the-base-turning-belt) |
| 4 | [Four carriages](#4-four-carriages) |
| 5 | [Join the carriages in pairs](#5-join-the-carriages-in-pairs) |
| 6 | [Columns](#6-columns) |
| 7 | [Claw sleeve and front roller](#7-claw-sleeve-and-front-roller) |
| 8 | [Carriages, motor and belt on the arm](#8-carriages-motor-and-belt-on-the-arm) |
| 9 | [Arm onto the columns](#9-arm-onto-the-columns) |
| 10 | [Lift drives](#10-lift-drives) |
| 11 | [Head plate and stop button](#11-head-plate-and-stop-button) |
| 12 | [Electronics box](#12-electronics-box) |
| 13 | [Lid with Raspberry Pi and fan](#13-lid-with-raspberry-pi-and-fan) |
| 14 | [Claw](#14-claw) |
| 15 | [Onto the table](#15-onto-the-table) |

## 1. Legs and fixed wheel

![Step 1: four legs, the fixed wheel, screws, tee nuts and end caps](images/step-01.png)

**Parts:** 1 × fixed wheel; 4 × base leg; 4 × end cap 20 × 40; 8 × tee nut M5; 8 × countersunk screw M5 × 16; 2 × cap screw M5 × 16; 2 × lock nut M5.

**Tools:** hex keys 3 and 4 mm, spanner 8 mm.

1. Push two tee nuts into the upper side of each leg, one into each slot.
2. Lay the wheel on the legs, countersinks up. Turn the eight countersunk screws into the tee nuts, loosely at first.
3. Line up the legs: their inner ends stand 45 mm from the middle of the wheel. Then tighten the screws crosswise.
4. Put the two cap screws into the two single holes near the rim, heads up, lock nuts below. They stop the turn later.
5. Press the end caps on.

**Check:** The base stands flat on a table and does not rock.

## 2. Turning plate, ring and turning motor

![Step 2: the turning plate upside down with the turntable ring, the turning motor, its pulley and screws](images/step-02.png)

**Parts:** 1 × turning plate; 1 × turntable ring 200 mm; 4 × countersunk screw M4 × 25; 4 × lock nut M4; 1 × cap screw M5 × 16; 1 × lock nut M5; 1 × stepper motor; 4 × screw M3 × 12; 1 × pulley, 30 teeth.

**Tools:** hex keys 2.5 and 4 mm, spanners 7 and 8 mm, key for the grub screws of the pulley.

1. Work with the underside of the plate up, as in the picture. Measure your ring first: its holes must match the plate.
2. Bolt the inner half of the ring to the plate, heads in the ring, lock nuts on the other side. The outer half stays loose on its balls.
3. Put the cap screw through the single hole near the rim, head on the side of the ring.
4. Set the motor on the other side, shaft through the slot, cable pointing outwards. Turn in its four screws from this side, only hand-tight for now.
5. Push the pulley onto the shaft, its smooth end towards the motor. The middle of the teeth stands 12 mm from the plate. Tighten the grub screws, one of them on the flat of the shaft.

**Check:** The outer half of the ring turns freely and touches no screw.

## 3. Turning plate on the base, turning belt

![Step 3: the turning plate above the base, with the belt and four screws](images/step-03.png)

**Parts:** 4 × countersunk screw M4 × 25; 4 × lock nut M4; 1 × Belt GT2, 6 mm wide (800 mm); 1 × dowel pin 5 × 24.

**Tools:** hex key 2.5 mm, at least 100 mm long, spanner 7 mm.

1. Lower the plate onto the wheel. The motor stands opposite the slot in the rim of the wheel.
2. Turn the plate until its 11 mm hole stands over a hole of the outer ring. Drop a countersunk screw in, tighten it with a lock nut from below, and go on to the next hole. Do this four times.
3. Push one end of the belt into the slot of the wheel. Lay the belt round the wheel and the pulley, teeth inwards, and push the other end into the same slot. Wedge both ends with the pin.
4. Push the motor outwards until the belt is tight, then tighten its four screws from below.

**Check:** The plate turns by about 140° to each side until the stop screws meet, and the belt stays on the rim.

## 4. Four carriages

![Step 4: a small plate with its four wheels, and one wheel with all its parts in a row](images/step-04.png)

**Parts:** 4 × small plate; 16 × V-wheel kit; 16 × low screw M5 × 27; 8 × spacer 6 mm; 8 × eccentric spacer 6 mm; 32 × shim 10 × 5 × 1.

**Tools:** hex key 3 mm, spanners 8 and 10 mm.

1. Every small plate gets four wheels. The screw heads lie in the milled pockets.
2. The two 5 mm holes take a plain spacer, the two 7 mm holes an eccentric spacer with its collar in the hole.
3. On every screw follow two shims, the wheel with its two bearings and the thin shim between them, and the lock nut.
4. Set each plate on a piece of profile. Turn the eccentric spacers until all four wheels roll without play. The wheels must still turn easily when the nuts are tight.

**Check:** Each carriage rolls along a profile without rattling and without sticking.

## 5. Join the carriages in pairs

![Step 5: two small plates back to back with the plastic washer and the pivot screw](images/step-05.png)

**Parts:** 2 × low screw M5 × 20; 2 × pivot washer 20 × 5.2 × 1; 2 × thin nut M5.

**Tools:** hex key 3 mm, spanner 8 mm, threadlocker.

1. Do this before the carriages go onto their profiles, because the head of this screw cannot be reached later.
2. Lay two plates back to back with the plastic washer between them. One is the lift plate, the other the arm plate.
3. Push the screw through the middle hole of the lift plate, head on the side of the wheels. Turn it into the thread of the arm plate that lies 15 mm beside its middle.
4. Turn it in until the play is just gone and both plates still swing easily. Lock it with the thin nut and a drop of threadlocker.
5. Make both pairs alike.

**Check:** The plates swing by more than 40° each way without a wobble.

## 6. Columns

![Step 6: both columns with foot sleeves, rollers, pins and foot angles above the turning plate](images/step-06.png)

**Parts:** 2 × column; 2 × foot sleeve; 2 × roller, 20 teeth; 4 × spacer 6 mm; 2 × dowel pin 5 × 24; 4 × foot angle; 8 × low screw M5 × 12; 8 × tee nut M5; 8 × cap screw M5 × 12.

**Tools:** hex keys 3 and 4 mm, thin strips of 0.5 mm sheet.

1. Put a roller with one spacer on each side into the end of each foot sleeve that has the 5 mm holes, and push the pin through.
2. Push the sleeve 30 mm over the lower end of the column. Fill the gap with strips of 0.5 mm sheet so that the column cannot rock, but keep the two slots beside the roller free for the belt.
3. Fix two foot angles to each sleeve with two low screws each, into tee nuts in the column. The angles cover both ends of the pin.
4. Stand the sleeves in the two square holes of the turning plate and bolt every angle down with two cap screws. The pins point along the arm.

**Check:** Both columns stand upright, 91 mm apart along the arm and 77.4 mm across it, from middle to middle.

## 7. Claw sleeve and front roller

![Step 7: the arm profile with the claw sleeve, the front roller and its washers](images/step-07.png)

**Parts:** 1 × arm; 1 × claw sleeve; 1 × roller, 20 teeth; 2 × spacer 6 mm; 1 × low screw M5 × 35; 1 × lock nut M5; 2 × nylon washer 10.5 × 18 × 1.6; 2 × wave washer 18.6 × 14.3 × 0.3; 4 × low screw M5 × 8; 4 × tee nut M5.

**Tools:** hex key 3 mm, spanner 8 mm.

1. Into the sleeve goes from below to above: a spacer, the roller, the second spacer. Round the upper spacer lay a nylon washer, a wave washer, a nylon washer and a wave washer.
2. Push the long low screw through from above. Tighten the lock nut only until it touches, so that the sleeve does not bend.
3. Push the sleeve 30 mm over the front end of the arm and fix it with four low screws in tee nuts, two above and two below.

**Check:** The roller turns against light friction. That is meant to keep a tilted arm from sliding without power, so never oil it.

## 8. Carriages, motor and belt on the arm

![Step 8: the arm with both pairs of carriages, drive sleeve, motor and belt](images/step-08.png)

**Parts:** 1 × drive sleeve; 1 × motor plate; 1 × stepper motor; 4 × screw M3 × 8; 1 × pulley, 20 teeth; 2 × low screw M5 × 8; 2 × low screw M5 × 12; 4 × tee nut M5; 1 × Belt GT2, 6 mm wide (850 mm); 2 × belt clamp.

**Tools:** hex keys 2.5 and 3 mm, key for the grub screws, pliers for the clamps.

1. Slide both pairs of carriages onto the arm from the rear, first the front pair with its arm plate on the left of the arm, then the rear pair with its arm plate on the right. The pivots lie above the arm.
2. Screw the motor to the motor plate with four M3 × 8 from below. Push the pulley onto the shaft, its smooth end towards the motor, the middle of the teeth 16.5 mm from the motor.
3. Push the drive sleeve 38 mm over the rear end of the arm, round hole up. Put the motor in and fix it with two low screws M5 × 12 from above and two M5 × 8 from below, all into tee nuts.
4. Clamp one end of the belt to the front notch of the front carriage. Lay it in the slot to the front roller, back through the slot on the other side, round the pulley and forward to the rear notch. Pull it tight and clamp it.
5. To tighten the belt later, loosen the claw sleeve, pull it forward and fix it again.

**Check:** The arm slides by 110 mm through both carriages. Only the front carriage hangs on the belt, the rear one rolls freely.

## 9. Arm onto the columns

![Step 9: the arm with its carriages above the two columns](images/step-09.png)

**Tools:** a second pair of hands.

1. Hold the arm level above the columns, the claw sleeve on the side that points away from the turning motor. Turn both lift plates upright.
2. Thread both carriages onto the columns at the same time. Their wheels run in the slots on the left and right of each column.
3. Let the arm down onto two blocks, about 10 cm high.

**Check:** Both carriages roll over the whole column. The arm passes between the columns without touching them.

## 10. Lift drives

![Step 10: both lift motors with their sleeves, plates and pulleys at the top of the columns, and both belts](images/step-10.png)

**Parts:** 2 × drive sleeve; 2 × motor plate; 2 × stepper motor with brake; 8 × screw M3 × 8; 2 × pulley, 20 teeth; 4 × low screw M5 × 12; 4 × tee nut M5; 2 × Belt GT2, 6 mm wide (1,074 mm); 4 × belt clamp.

**Tools:** hex keys 2.5 and 3 mm, key for the grub screws, pliers, thin wire.

1. Screw each motor to its motor plate and fit its pulley, as in step 8.
2. Push a drive sleeve 38 mm over the upper end of each column, round hole towards the other column. Put the motor in and fix plate and sleeve with two low screws into tee nuts. The motors lie side by side.
3. Clamp one end of the belt to the upper notch of the lift plate. Lead it up in the slot, over the pulley, down through the slot on the other side, round the roller in the foot and up to the lower notch. A piece of thin wire helps to pull it round the roller.
4. Pull the belt tight and clamp it. Step 11 tightens it fully.

**Check:** The brakes are closed without power. To move a lift by hand, connect its brake to 24 V.

## 11. Head plate and stop button

![Step 11: the stop button and the head plate above the columns](images/step-11.png)

**Parts:** 1 × head plate; 4 × low screw M5 × 12; 4 × tee nut M5; 1 × stop button in a box; 2 × button-head screw M5 × 16; 2 × lock nut M5.

**Tools:** hex keys 3 mm, spanner 8 mm, drill 5.3 mm.

1. Drill two 5.3 mm holes into the floor of the button box, 20 mm to each side of its middle. Bolt the box onto the head plate, heads inside the box.
2. Set the plate on top. Its flaps lie on the outer sides of the drive sleeves. Fix each flap with two low screws into tee nuts.
3. Tighten both lift belts: loosen the screws in the flaps and in the motor plates a little, push the head plate up with both sleeves, and tighten all screws again.
4. Lead the cable of the button down the outer side of the rear column with three stick-on clips.

**Check:** Both belts sound alike when you pluck them, and the columns stand parallel.

## 12. Electronics box

![Step 12: the open electronics box with the motor board, two converters, screws and spacers](images/step-12.png)

**Parts:** 1 × electronics box; 8 × spacer 6 mm (two on each screw); 4 × low screw M5 × 20; 1 × motor board SKR Pico V1.0; 4 × screw M2.5 × 12 with 5 mm spacer and nut; 1 × converter 24 V to 5 V; 1 × converter 24 V to 6 V; 1 × power supply 24 V, 5 A.

**Tools:** hex key 3 mm, screwdriver, double-sided tape.

1. Drill the box as shown in the drawing. Push the four M2.5 screws through the back wall from behind and put a spacer on each. Later nobody can reach their heads.
2. Set the box on two spacers for each of its four holes and fix it with four low screws from inside.
3. Lead the supply cable under the wheel, tie it to the underside with a cable tie through the two slots, and bring it up through the middle. It enters the box from below on the right, the cable of the turning motor on the left. All other cables come in through the notch at the top.
4. Fit the plugs to the cables, then set the motor board on its four screws, motor sockets up, and add the nuts.
5. Stick the 6 V converter for the claw on the right end of the box and the 5 V converter for the Raspberry Pi on top. Connect everything as in the chapter [Wiring](05-wiring.md).

**Check:** Turn the columns slowly by hand to both ends. The supply cable twists in the middle and catches nowhere.

## 13. Lid with Raspberry Pi and fan

![Step 13: the lid with fan, Raspberry Pi and screws](images/step-13.png)

**Parts:** 1 × Raspberry Pi Zero 2 W; 4 × screw M2.5 × 12 with 5 mm spacer and nut; 1 × memory card 32 GB; 1 × fan 40 × 40 × 10, 24 V; 4 × button-head screw M3 × 16 with nut; 1 × USB cable A to C, 0.3 m; 1 × adapter micro-USB to USB-A.

**Tools:** screwdriver, hex key 2 mm.

1. Screw the fan to the inside of the lid behind the 19 holes. It blows into the box: the arrow on its side points away from the lid.
2. Screw the Raspberry Pi to the lid on four spacers, sockets down, with the memory card already written.
3. Connect the USB cable with its adapter to the data socket, the plug of the 5 V converter to the power socket, and the fan to the motor board. Close the lid with its four screws.

**Check:** No cable lies in front of the fan.

## 14. Claw

![Step 14: the claw with its servo and two screws in front of the claw sleeve](images/step-14.png)

**Parts:** 1 × claw with servo; 2 × button-head screw M5 × 12; 2 × lock nut M5; 1 × servo extension 1 m.

**Tools:** hex key 3 mm, spanner 8 mm.

1. Bolt the claw under the claw sleeve, nuts inside the tube. If its holes do not match, drill the sleeve to fit the claw.
2. Lead the cables of claw and arm motor along the arm to its rear end and from there in a loose loop into the box. Move the arm to all its ends by hand before you fix the loop.

**Check:** No cable gets tight or touches a wheel, a belt or the table in any position.

## 15. Onto the table

![Step 15: the finished arm on a table with four bolts](images/step-15.png)

**Parts:** 4 × hex bolt M6 × 50.

**Tools:** drill 7 mm, two spanners 10 mm.

1. Drill four 7 mm holes into the table top, at the corners of a square with 276 mm long sides.
2. Bolt the legs down with one large washer above and one below the table. Turn the arm so that its middle position points into free space.
3. Keep 40 cm around the columns free, also of hands, whenever the arm has power.

**Check:** Lean on the head plate with your hand: the base does not lift off the table.

---

Previous: [Shopping list](03-shopping-list.md) | [All chapters](README.md) | Next: [Wiring](05-wiring.md)
