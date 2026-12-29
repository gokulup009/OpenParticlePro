# Changelog

## Python application track [0.3.0] - 2026-12-29

### Added
- Ordered, non-destructive Python modifier pipeline.
- Type selection, selection inversion/clearing, plane and slab selection/deletion, delete-selected, hide-selected, periodic wrapping and scalar property normalization for colouring.
- Tests for pipeline order, source immutability, particle-array filtering, slab selection and triclinic periodic wrapping.

### Limitations
- No interactive GUI pipeline editor, expression/manual selection, selection growth, transforms, property editing/computation, replication, trajectory unwrapping, user scripts or rendered colour-map UI.
- Evaluation is synchronous and uncached; slice uses Cartesian plane distances without periodic minimum-image treatment.
- GUI integration and rendering of ColorValue are not implemented.

## Python application track [0.2.0] - 2026-12-29

### Added
- Indexed on-demand frame access for multi-frame LAMMPS text and XYZ trajectories; the index stores frame offsets rather than particle arrays.
- Viewer frame navigation with Play/Pause controls at 10 frames per second.
- Regression tests for indexed random access, frame bounds and truncated XYZ input.

### Limitations
- Indexing is synchronous; no background indexing, cancellation or progress reporting.
- The offset index grows with frame count; no disk-backed index or bounded frame cache yet.
- Playback stops at the last frame and has no speed selector or looping.
- Numbered-file sequence detection and automatic format detection are not implemented.
- GUI runtime remains untested here because PySide6 is unavailable.

## Python application track [0.1.0] - 2026-12-29

### Added
- Python 3.11+ package layout with NumPy-based particle frame and simulation-cell model.
- Multi-frame LAMMPS text custom dump reader for orthogonal and restricted-triclinic cells.
- Multi-frame XYZ reader and a basic extended-XYZ metadata subset.
- Headless `opp inspect` CLI and optional PySide6/VTK viewport with sphere glyphs, type colour/radius/visibility controls, simulation box and numerical camera position.
- HTML documentation home, installation guide and v0.1 user guide.

### Validation and limitations
- Core test suite: 7 tests passed in Python 3.13.5. Python 3.11 was not available in the test environment.
- GUI runtime was not tested because PySide6 was not installed in the test environment.
- Binary/gzipped LAMMPS, general-triclinic dump headers, complete extended-XYZ variants, non-sphere glyphs, bonds/vectors, timeline and modifiers remain unimplemented.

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
