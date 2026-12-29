# Changelog

## [0.2.0] - 2026-12-29

### Added
- LAMMPS trajectory frame-offset indexing.
- On-demand random access to an indexed frame without loading the entire trajectory into memory.
- CLI frame selection for LAMMPS dumps: `opp-inspect lammps file.dump 12`.
- Regression test for multi-frame indexing, random access and out-of-range requests.

### Limitations
- Index construction is currently synchronous and stores one byte offset per frame.
- This is not yet a background worker, cancellable indexer, streaming XYZ reader or complete LAMMPS dump implementation.

## [0.1.0] - 2026-12-29

### Added
- Initial C++20/CMake foundation, particle-frame data model, simulation-cell transforms, basic XYZ and LAMMPS first-frame readers, CLI inspector and core tests.
