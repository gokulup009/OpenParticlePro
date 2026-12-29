# OpenParticle Pro

Independent C++ scientific visualization software for particle-based simulations.

**Current version: 0.2.1 — early development.** This is not yet equivalent to OVITO Pro; the capability roadmap describes the target, not completed parity.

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
