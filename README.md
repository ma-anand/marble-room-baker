# Marble room baker

Build scripts for the realistic room viewer. Blender builds each room (living room, bedroom,
bathroom, staircase & lobby, kitchen) in three sizes and bakes daylight + evening lighting into
lightmaps. The viewer then shows any stone/tile on the floor, walls and counters with that light.

- `d8lib.py` - room toolkit (walls with windows/doors, ceiling, spots, baking)
- `rooms/*.py` - one script per room, sizes S / M / L
- `run.py` - entry: `blender -b --factory-startup --python run.py -- <room> <S|M|L> <mode> <out> models/sky.hdr models [samples]`
- `.github/workflows/bake.yml` - bakes every room x size in parallel (Actions tab -> bake -> Run workflow)

Everything here is CC0: furniture models from Poly Haven, sky HDR "Borghese Gardens" by Poly Haven.
