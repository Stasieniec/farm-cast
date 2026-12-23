# Mushroom bed sketch

Scroll sketch for the redesign: a block of growing bed that fills with mycelium, pins and
champignons. Rendered in Blender (Cycles, CPU), played back as image frames on a canvas.

- `block.py`: the bed. `python block.py -- <growth 0..3> <out.png> <width> <samples> <rotation>`
- `potato.py`: the potato field block, same arguments. `macro.py`: close-up of one cap.
- `seq.sh`: renders the 42 growth frames. Set `PYTHON` to a Python 3.13 with `pip install bpy==5.3.1`.
- `page/`: the sketch itself. Text, sizes and the curve are placeholders.

Each render also writes a `.json` with every cap's screen position and diameter, used for the rings.
Not part of the Astro build.
