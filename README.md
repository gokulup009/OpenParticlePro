# OpenParticle Pro

Independent C++ scientific visualization software for particle-based simulations.

**Current version: 0.2.1 — early development.** This is not yet equivalent to OVITO Pro; the capability roadmap describes the target, not completed parity.

## Python application track — v0.2

v0.2 adds indexed, on-demand frame access for multi-frame LAMMPS text and XYZ trajectories, plus basic frame navigation and playback in the desktop viewer. See the [Python README](python/README.md) and [v0.2 guide](docs/user-guide/v0.2.html).

## Python application track — v0.1

A Python 3.11 / PySide6 / VTK implementation is being developed in [`python/`](python/). The v0.1 branch adds multi-frame LAMMPS text and XYZ readers, a headless inspection CLI, and an optional sphere-glyph desktop viewport. See the [HTML documentation](docs/index.html) and [Python README](python/README.md). This track is kept alongside the earlier C++ prototype; the root C++ project is not overwritten.

## v0.2.1
- Fixes LAMMPS `ITEM: ATOMS` header tokenization discovered by the CI regression test.

## v0.2.0
- Builds a lightweight index of LAMMPS frame byte offsets.
- Reads a selected frame on demand without retaining the complete trajectory in memory.
- CLI supports zero-based LAMMPS frame selection.
- Includes multi-frame random-access and bounds tests.

Index construction is synchronous for now. Background indexing, cancellation, progress reporting, streaming XYZ and full LAMMPS format coverage remain future work.

## Build

Requirements: CMake 3.20+ and a C++20 compiler.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DOPP_BUILD_TESTS=ON
cmake --build build --parallel
ctest --test-dir build --output-on-failure
```

## Inspect trajectories

```bash
./build/opp-inspect lammps dump.lammpstrj
./build/opp-inspect lammps dump.lammpstrj 12
./build/opp-inspect xyz frame.xyz
```

Frame indices are zero-based. XYZ currently reads only its first frame.

See [docs/ROADMAP.md](docs/ROADMAP.md) and [CHANGELOG.md](CHANGELOG.md).
