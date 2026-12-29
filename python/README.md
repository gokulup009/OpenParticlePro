# OpenParticlePro Python application — v0.3

This is the new Python 3.11 application track. The existing C++ prototype at the repository root is retained unchanged.

## v0.1 and v0.2 scope

- Multi-frame LAMMPS text dump reader (orthogonal and restricted-triclinic cells).
- Multi-frame XYZ reader, including a useful subset of extended XYZ metadata.
- Particle IDs/types, coordinates, cell geometry, periodic flags and numeric per-particle columns.
- Optional PySide6 + VTK desktop viewport with sphere glyphs, type colours, type radii, simulation box, mouse camera controls and numerical camera positioning.
- Headless command-line inspection.

Binary LAMMPS dumps, gzip streaming, arbitrary extxyz schema variants, non-spherical glyphs  v0.2 adds indexed on-demand frame access and basic playback. v0.3 adds a headless modifier pipeline.

## v0.3 modifier pipeline

```python
from openparticlepro.pipeline import Pipeline, SelectType, Slice, DeleteSelected, WrapPeriodic

pipeline = Pipeline([
    SelectType([2]),
    Slice(origin=(50, 0, 0), normal=(1, 0, 0), thickness=10),
    DeleteSelected(),
    WrapPeriodic(),
])
result = pipeline.evaluate(frame)
```

See [the v0.3 modifier guide](../docs/user-guide/v0.3.html). The pipeline is synchronous and headless; it does not yet provide a GUI editor or the complete v0.3 feature catalogue.

## Install on Linux without root

```bash
cd python
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[gui,test]'
```

For headless parsing and inspection only:

```bash
python -m pip install -e '.[test]'
```

## Run

```bash
opp inspect path/to/trajectory.dump --format lammps
opp inspect path/to/trajectory.xyz --format xyz
opp view path/to/trajectory.dump --format lammps
opp view path/to/trajectory.xyz --format xyz
```

The viewer requires the `gui` extra. Parser and CLI tests do not require Qt or VTK.

## Supported coordinate columns

LAMMPS: `x y z`, `xs ys zs`, `xu yu zu`, or `xsu ysu zsu`; `id` and `type` are retained when present. Other numeric atom columns are exposed as particle properties. Restricted-triclinic `xy xz yz` bounds are supported. General-triclinic `abc origin` dump headers and binary dumps are not supported in this release.

XYZ: standard multi-frame XYZ with element/species in column 1 and Cartesian coordinates in columns 2–4. Extended XYZ supports `Lattice`, `Properties` (basic scalar/vector columns) and `pbc` header attributes. Quoted metadata is supported; exotic property encodings may be rejected with a clear parse error.

## v0.2: indexed trajectories and playback

The viewer builds a compact index of frame offsets, then parses only the requested frame. This avoids retaining every particle array in memory. The frame control supports direct navigation; Play advances at 10 frames/s and Pause stops playback. Playback stops at the final frame. Index creation is currently synchronous and the offset table grows with the number of frames; there is no background indexing, cancellation or progress display yet.

The `IndexedTrajectory` API is also available without the GUI:

```python
from openparticlepro.io import IndexedTrajectory
trajectory = IndexedTrajectory("run.dump", "lammps")
print(trajectory.frame_count)
frame_20 = trajectory.read_frame(20)  # zero-based; only this frame is parsed
```


## Linux Wayland rendering note

On Linux Wayland sessions, the desktop viewer registers VTK's OpenGL2
rendering backend before creating the Qt render window. When Qt has not been
explicitly configured, the viewer selects the XWayland `xcb` platform plugin
as a compatibility workaround. An explicit `QT_QPA_PLATFORM` setting is
respected. This workaround is limited to the GUI; headless readers and the
modifier API are unaffected.

The initial scene is rendered after the top-level Qt window is shown. If the
viewport is still blank, run `QT_QPA_PLATFORM=xcb opp view ...` and report
the terminal output together with the VTK and Qt versions. The GUI has one
control panel; multiple visible panels may indicate multiple viewer processes.


## Per-type particle display shapes

The desktop viewer lets each particle type independently choose a display shape:
Sphere, Cube, Cylinder or Ellipsoid. Shape selection is a visual setting only;
it does not modify particle coordinates, physical model, or trajectory data.
Each type retains its own colour, visibility and radius controls.


## LAMMPS bond visualization

The desktop viewer can display bonds from a separate LAMMPS data file while
animating a LAMMPS text dump. The data file must contain `Atoms` and `Bonds`
sections. Add an atom-style comment to the Atoms section (for example,
`Atoms # atomic`, `Atoms # molecular` or `Atoms # full`) so the reader can
identify the atom-type column.

```bash
opp view trajectory.dump --format lammps --topology system.data
```

Use the **Show bonds** control, select an atom type (default 3), and choose
whether both bond endpoints or at least one endpoint must have that atom type.
Bond endpoints are matched to each trajectory frame by atom ID, so atom row
ordering does not need to be identical. Bonds whose atom IDs are absent from a
frame are skipped. This initial implementation draws straight line segments;
periodic-image bond reconstruction and cylindrical bond rendering are not yet
included.
