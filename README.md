# OpenParticle Pro

Independent C++ scientific visualization software for particle-based simulations.

**Status:** early development. This repository is a versioned foundation, not an OVITO Pro equivalent yet. The long-term target is a full scientific workflow with trajectory I/O, a non-destructive pipeline, analysis modifiers, interactive rendering, scripting, and scalable processing.

## Version 0.1.0 baseline

- C++20 and CMake project.
- Structure-of-arrays particle frame.
- Orthogonal/triclinic simulation-cell coordinate transforms.
- First-frame XYZ reader.
- First-frame LAMMPS dump reader for common ITEM atom tables.
- Command-line frame inspector and dependency-free unit tests.

Not implemented yet: Qt desktop GUI, OpenGL viewport, background trajectory engine, advanced analysis modifiers, GPU acceleration, Python API, or OVITO Pro parity.

## Build

Requirements: CMake 3.20+ and a C++20 compiler.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DOPP_BUILD_TESTS=ON
cmake --build build --parallel
ctest --test-dir build --output-on-failure
```

## Inspect a file

```bash
./build/opp-inspect xyz frame.xyz
./build/opp-inspect lammps dump.lammpstrj
```

The current CLI reads the first frame only. See VERSION, CHANGELOG.md and docs/ROADMAP.md. Every meaningful update will advance the version, update the changelog and roadmap, and include tests.
