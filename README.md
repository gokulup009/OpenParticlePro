# OpenParticle Pro

Independent C++ scientific visualization software for particle-based simulations.

**Current version: 0.2.0 — early development.** The project is not yet equivalent to OVITO Pro. Our goal is to build a comparable independent workflow through tested, incremental releases.

## v0.2.0: indexed LAMMPS trajectories
- Builds a lightweight index of frame byte offsets.
- Reads a selected frame on demand; does not retain the full trajectory in memory.
- CLI supports selecting a LAMMPS frame by zero-based index.
- Adds a multi-frame random-access regression test.

The index is currently built synchronously. Background indexing, cancellation, progress reporting, streaming XYZ and full LAMMPS format coverage remain future work.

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

Frame indices are zero-based. The XYZ reader currently reads only its first frame.

## Roadmap

See [docs/ROADMAP.md](docs/ROADMAP.md) for the capability targets and [CHANGELOG.md](CHANGELOG.md) for version history.
