# Changelog

## [0.2.1] - 2026-12-29

### Fixed
- Corrected the LAMMPS `ITEM: ATOMS` header token offset. The previous offset included the final `S` of `ATOMS`, causing valid atom rows to be interpreted with shifted column indices.

## [0.2.0] - 2026-12-29

### Added
- LAMMPS trajectory frame-offset indexing and on-demand random frame access.
- CLI frame selection for LAMMPS dumps using a zero-based frame index.
- Multi-frame regression test for indexing, random access and out-of-range requests.

### Limitations
- Index construction is synchronous and stores one byte offset per frame.
- No cancellable background indexer, streaming XYZ or complete LAMMPS dump coverage yet.

## [0.1.0] - 2026-12-29

### Added
- Initial C++20/CMake foundation, particle-frame data model, simulation-cell transforms, basic XYZ and LAMMPS readers, CLI inspector and core tests.
