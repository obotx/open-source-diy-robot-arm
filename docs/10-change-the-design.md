# 10. Change the design

The STEP files are the source of all parts. Open them in any CAD program, for example [FreeCAD](https://www.freecad.org), Fusion or SolidWorks:

- [openbuild_stripe_arm.step](../step/openbuild_stripe_arm.step) is the complete arm with names and colours. Its nine groups move against each other: base, turning column, two lifts, two arm carriages, sliding arm and two fingers.
- [step/parts](../step/parts) holds every part that you make yourself.

## Update drawings, model and pages

```bash
pip install cadquery-ocp ezdxf matplotlib numpy
python cad/drawings.py         # drawings, pictures and cutting files, from step/parts
python cad/export_model.py     # web/model.json, from the complete arm
python web/build.py            # the simulation, the 3D model and the assembly page in docs
```

Keep the file names and the names of the parts. The drawings measure every dimension in the CAD model. If you move an edge, change its position in [cad/sheets.py](../cad/sheets.py) too; the script stops at every dimension that no longer ends on an edge or a hole.

| File | Content |
| --- | --- |
| [parts-list.csv](../parts-list.csv) | All parts with shops and prices |
| [cutting](../cutting) | DXF files for the laser cutting service |
| [cad](../cad) | Reads the STEP files, draws the drawings, exports the model |
| [calc](../calc) | Loads, brakes and tipping, with the weight of every piece in [masses.csv](../calc/masses.csv) |
| [software](../software) | Control program |
| [web](../web) | Source of the three web pages. The assembly steps are in [steps.json](../web/steps.json) |

## Other lengths

| Change | Also change |
| --- | --- |
| Longer columns | `LIFT`, `STOPS` in [config.py](../software/stripe_arm/config.py), `position_max` of both lifts in [printer.cfg](../software/klipper/printer.cfg), length of the lift belts |
| Longer arm | `SLIDE`, `STOPS`, `UNDERSIDE`, `CLAW_ALONG` in config.py, `position_max` of the slide, length of the arm belt |
| Other claw | `CLAW_ALONG`, `CLAW_BELOW`, `UNDERSIDE`, the claw values in config.py, weights in masses.csv |
| Heavier load | Run `python calc/loads.py`. The brakes are the limit: they hold at most 0.82 kg |

Longer belts: every millimetre of travel needs two millimetres of belt.

## Check the result

```bash
python calc/loads.py          # pull on motors and brakes
python calc/tipping.py        # when the loose arm tips over
python web/test_core.py       # simulation against control program, needs Node.js
cd software
python -m unittest discover -s tests    # 26 tests of the control program
```

---

Previous: [Design basis](09-design-basis.md) | [All chapters](README.md)
