# OpenParticlePro — Architecture and Development Plan

## 1. Project goal

Build an original, Linux-first desktop application for interactive particle-trajectory visualization and reproducible analysis. The primary workload is molecular and soft-matter simulation data, especially LAMMPS trajectories for colloid–polymer mixtures, with target systems up to approximately one million particles.

The application will provide an OVITO-inspired *workflow*—load data, inspect it, apply an editable modifier pipeline, analyze, and export—without copying OVITO source code, implementation, name, icons, visual assets, or branding.

This document is a proposal for approval. It does not implement application features.

## 2. Design principles

1. **Headless core:** file readers, data model, pipeline, analysis, and batch execution must work without importing or starting Qt or VTK rendering.
2. **Non-destructive processing:** source frames remain immutable; modifiers produce derived data or well-defined views, with explicit parameter state and deterministic ordering.
3. **Large-trajectory awareness:** avoid loading an entire trajectory by default. Index frames, load on demand, bound caches, and make expensive work cancellable.
4. **Numerical correctness first:** periodic-boundary conventions, cell geometry, units/normalization, and estimator definitions must be explicit and tested against analytically known small systems.
5. **Separation of concerns:** GUI code must not contain scientific algorithms; rendering must consume data-model objects rather than own simulation data.
6. **Portable user installation:** Python 3.11 environment and application installable in a user-owned environment on Linux without root. Windows follows after Linux packaging is stable.
7. **Observable performance:** benchmark representative particle counts and memory use; do not claim one-million-particle responsiveness without measurements.

## 3. Proposed architecture

### Dependency direction

```text
CLI / GUI
   |       \
   |        +----> Rendering (VTK) ----> Data Model
   v
Pipeline ----> Data Model <---- IO
   |
   v
Analysis ----> Data Model

IO, Data Model, Pipeline and Analysis do not depend on GUI.
Analysis does not depend on VTK.
Rendering does not implement scientific analysis.
```

### Package responsibilities

- **io** — format detection, LAMMPS dump and XYZ readers, trajectory indexing, frame metadata, lazy frame access, and clear parse errors.
- **data model** — typed particle properties, particle count, simulation cell, periodicity, coordinate conventions, immutable/read-only frame interfaces, and validation.
- **pipeline** — source plus ordered modifiers, parameter validation, enable/disable, deterministic evaluation, and cache invalidation.
- **analysis** — numerical routines callable directly from Python and through CLI; no GUI dependency. Use NumPy/SciPy and document definitions and normalization.
- **rendering** — VTK scene construction, particle glyphs, simulation cell, property-based colour/radius, camera interaction, and conversion of model data to renderable arrays.
- **gui** — PySide6 main window, file opening, viewport, timeline, playback, pipeline editor, analysis controls, and plot panels.
- **cli** — inspect, analyze, export, and batch commands using the same core APIs as the GUI.

## 4. Proposed repository layout

```text
OpenParticlePro/
├── pyproject.toml
├── README.md
├── CHANGELOG.md
├── PLAN.md
├── LICENSE
├── src/
│   └── openparticlepro/
│       ├── __init__.py
│       ├── data/
│       │   ├── __init__.py
│       │   ├── frame.py
│       │   ├── cell.py
│       │   └── properties.py
│       ├── io/
│       │   ├── __init__.py
│       │   ├── lammps_dump.py
│       │   ├── xyz.py
│       │   └── trajectory.py
│       ├── pipeline/
│       │   ├── __init__.py
│       │   ├── pipeline.py
│       │   ├── cache.py
│       │   └── modifiers/
│       ├── analysis/
│       │   ├── __init__.py
│       │   ├── coordination.py
│       │   ├── rdf.py
│       │   ├── clusters.py
│       │   ├── domains.py
│       │   ├── correlation.py
│       │   └── structure_factor.py
│       ├── rendering/
│       │   ├── __init__.py
│       │   ├── scene.py
│       │   └── vtk_view.py
│       ├── gui/
│       │   ├── __init__.py
│       │   ├── app.py
│       │   ├── main_window.py
│       │   ├── viewport.py
│       │   ├── timeline.py
│       │   └── panels/
│       └── cli/
│           ├── __init__.py
│           └── main.py
├── tests/
│   ├── data/
│   ├── test_lammps_dump.py
│   ├── test_xyz.py
│   ├── test_cell_periodic.py
│   ├── test_pipeline.py
│   └── analysis/
├── examples/
├── docs/
│   ├── architecture.md
│   ├── formats.md
│   └── analysis-methods.md
└── benchmarks/
```

The exact module split may be refined while implementing a milestone, but package boundaries and the headless-core rule will be preserved.

## 5. Version milestones and acceptance criteria

Only the version explicitly requested by the project owner will be implemented in a work session. After that version is implemented, tested, documented, committed to its version branch, and submitted as a pull request, work stops for review. No later milestone will be started without approval.

### v0.1 — Multi-frame input and 3D inspection

**Scope**
- Read multi-frame LAMMPS dump and XYZ files.
- Represent orthogonal and supported triclinic simulation cells, periodic flags, particle IDs/types, and coordinates.
- Basic VTK 3D viewport with rotate, zoom, and pan.
- Display simulation box.
- Colour and radius mapped by particle type.

**Acceptance**
- Unit tests for single- and multi-frame LAMMPS/XYZ examples, including malformed/truncated input and varying particle counts where supported.
- Cell and coordinate tests for orthogonal and triclinic cases.
- A small example can be opened and inspected through the GUI.
- Document currently supported LAMMPS column conventions and unsupported variants.

### v0.2 — Timeline and lazy trajectory access

**Scope**
- Timeline, frame selection, playback, and playback-rate control.
- Frame-offset indexing and on-demand frame loading.
- Bounded frame cache and background loading so file access does not block the GUI.
- Progress and cancellation for indexing/loading where practical.

**Acceptance**
- Tests for frame count, random frame access, cache eviction, cancellation, and malformed frame boundaries.
- Demonstrate memory use does not scale as if all frames were simultaneously retained.
- GUI remains interactive during a representative indexing/loading operation; record the test dataset and observed timings.

### v0.3 — Non-destructive modifier pipeline

**Scope**
- Select particles using documented property/range predicates.
- Slice by a plane and configurable side/thickness.
- Delete selected particles as a derived pipeline result.
- Colour by a numeric or categorical property.
- Periodic wrap using the simulation cell.
- Ordered modifiers with enable/disable and parameter editing.

**Acceptance**
- Deterministic pipeline tests and tests for modifier ordering and cache invalidation.
- Periodic wrapping tests for orthogonal and triclinic cells, including particles outside the primary cell.
- Source frame remains unchanged after evaluation.

### v0.4 — Scientific analysis

**Scope**
- Coordination number.
- Radial distribution function (g(r)).
- Cluster analysis.
- Domain-size distribution.
- Spatial correlation function (C(r)).
- Structure factor (S(k)).
- Reusable analysis API, CLI entry points, and GUI plots.

**Acceptance**
- Each estimator has a documented mathematical definition, dimensional assumptions, binning, normalization, and periodic-boundary treatment.
- Compare results against small analytically known configurations and/or independently computed reference values.
- Include periodic-boundary test cases, including particles close across opposite box faces.
- Test edge cases: empty selections, zero/one particle, degenerate cells, and insufficient sample sizes as applicable.
- Plotting and analysis are usable without launching the GUI.

### v0.5 — Export, sessions, and batch processing

**Scope**
- Export viewport images and video.
- Export analysis data to CSV.
- Save/load application sessions (source, pipeline parameters, view state, and analysis configuration as applicable).
- Batch execution from CLI without GUI.

**Acceptance**
- Round-trip session tests and CSV schema tests.
- Export tests for image and video paths supported by the selected Linux environment.
- Batch commands return non-zero status and actionable messages on failure.

### v1.0 — Performance, documentation, and packaging

**Scope**
- Profile and optimize representative workloads up to one million particles.
- Document memory/performance limits and supported formats.
- Linux user-space packaging/install instructions without root; then Windows packaging.
- Example datasets, tutorials, API/CLI documentation, and release checklist.

**Acceptance**
- Reproducible benchmark scripts and published hardware/software context.
- Clean user-level install in a fresh environment on supported Linux.
- Automated tests pass in the documented environment.
- Windows support is claimed only after a real Windows build/install/test run.

## 6. Numerical and scientific validation strategy

- Use tiny deterministic fixtures whose expected results can be calculated by hand.
- Test minimum-image distances across periodic boundaries, including pairs on opposite faces.
- For triclinic cells, transform between Cartesian and fractional coordinates and apply periodicity in fractional space.
- For (g(r)), explicitly test shell-volume normalization and finite-size/cutoff constraints.
- For coordination and clusters, define whether self-pairs are excluded, how cutoff equality is handled, and whether bonds are directed or undirected.
- For (C(r)) and (S(k)), document field construction, mean subtraction, dimensionality, Fourier convention, binning, and normalization before implementation.
- Keep correctness tests separate from performance benchmarks.
- Record actual test commands and output in each pull request; never infer a pass from code inspection.

## 7. Performance strategy for up to one million particles

- Prefer contiguous NumPy arrays and avoid per-particle Python objects in hot paths.
- Use spatial indexing / cell lists or suitable SciPy neighbour-search methods for local-neighbour analyses; benchmark alternatives on representative densities.
- Use VTK glyph/point rendering paths designed for large point sets and avoid creating one heavyweight Python/VTK object per particle.
- Keep trajectory frames lazy and cache size bounded by both frame count and memory budget.
- Move indexing, loading, and expensive analysis off the GUI thread with explicit cancellation and progress reporting.
- Benchmark CPU, memory, and frame latency. GPU acceleration is not assumed in the initial milestones.

## 8. Dependencies and packaging

- Python: 3.11.
- Runtime stack: NumPy, SciPy, PySide6, VTK.
- Tests: pytest.
- Build/install metadata: `pyproject.toml`; use a virtual environment or another user-owned Python environment so Linux installation requires no root privileges.
- Keep optional GUI/rendering dependencies isolated enough that headless analysis installation and execution remain possible.
- Pin or constrain dependency versions only after checking wheel availability and compatibility on the target platforms.
- Linux is the first supported platform. Windows support follows after Linux packaging and tests are stable.

## 9. Risks and explicit non-goals

- VTK/PySide6 wheel size and platform compatibility may complicate installation; validate early.
- Triclinic LAMMPS box conventions and dump variants require careful parsing and explicit tests.
- One-million-particle performance depends on hardware, rendering mode, particle attributes, and analysis; it is a target, not a guarantee.
- Some analyses (especially correlation functions and structure factors) have multiple legitimate definitions. Their conventions must be agreed and documented rather than silently chosen.
- Video export may depend on external encoders and will be documented as an optional capability if it cannot be made portable.
- Exact feature parity with any other application is not promised. This project will implement the listed original capabilities and validate them independently.

## 10. Approval gates and delivery workflow

For each requested version:

1. Confirm the scope is the approved milestone in this plan.
2. Create/use a branch named `vX.Y` (for example, `v0.1`) from the agreed base.
3. Implement only that milestone.
4. Add and run focused unit/integration tests; capture real output.
5. Update README and CHANGELOG with implemented features and known limitations.
6. Open a pull request against `main`; do not merge it without approval.
7. Report commits, PR link, test commands/results, and incomplete or untested items.
8. Stop and wait for approval before starting the next version.
