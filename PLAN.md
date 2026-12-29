# OpenParticlePro — Approved-scope proposal

**Status:** Proposed; awaiting project-owner approval  
**Specification basis:** `particle_software_build_spec.pdf`, supplied 29 December 2026  
**Project:** Original, open scientific particle visualization and analysis software

## 1. Product goal

Build a dependable, full-featured scientific visualization and analysis application for molecular dynamics and soft-matter simulation data. The primary workload is LAMMPS output from colloid–polymer systems, with a design target of trajectories containing up to one million particles.

The product goal is not to make a stripped-down viewer. The goal is broad functionality with efficient implementation: retain the planned scientific and visualization options while minimizing unnecessary memory use, startup time, CPU work, GPU transfers, and installation burden.

OVITO Basic-style workflows are the minimum functional benchmark; selected advanced workflows are planned as later milestones. This is a feature target, not a claim of exact parity.

## 2. Governing rules

1. Write original code. Do not copy OVITO source code, name, branding, icons, manual wording, or proprietary assets.
2. Follow the supplied stack: Python 3.11, PySide6, VTK, NumPy, SciPy and pytest. Use C++/pybind11 or Numba only when profiling demonstrates a bottleneck and the added build/maintenance cost is justified.
3. Linux first, user-level installation without root; Windows support follows.
4. Keep scientific analysis usable without the GUI through a Python API and command-line interface.
5. Use a non-destructive pipeline: source data followed by ordered modifiers that can be reordered, disabled, enabled, edited or removed.
6. For every feature ID in `FEATURES.md`, implement it, add a test with a known answer (including periodic-boundary cases where applicable), and record its status as **Done**, **Partial**, or **Not started**.
7. Never claim a feature or test works unless it has actually been run. No placeholder results.
8. Work only on the explicitly approved version, use a version-specific branch, open a pull request, report actual test output and stop for review.
9. Maintain the application and its HTML documentation together. Documentation belongs in a separate `docs/` site folder, is versioned with the code, and should be suitable for eventual public hosting (for example, GitHub Pages). Do not use PDF as the routine documentation format.
10. Do not reduce the feature scope merely to reduce resource use. Optimize data structures, algorithms, caching, rendering and dependency loading instead.

## 3. Architecture

### Main layers

- **Data model:** frames, cells, periodicity, particle and bond properties, topology, attributes, tables, grids and meshes.
- **IO:** format readers/writers, frame indexing, lazy access and validation.
- **Pipeline:** source plus ordered, non-destructive modifiers; explicit parameter state and cache invalidation.
- **Analysis:** numerical routines independent of GUI and VTK, exposed through Python API and CLI.
- **Rendering:** VTK-backed viewport, display objects, camera, materials, overlays and render/export paths.
- **GUI:** PySide6 application, viewport, pipeline editor, property panels, inspector, timeline, plots and settings.
- **CLI/API:** headless inspection, analysis, scripting and batch operations.
- **Documentation:** standalone HTML documentation site in `docs/`, with user guide, installation, tutorials, reference and developer guide.

### Dependency direction

GUI and CLI call the core APIs. IO, data model, pipeline and analysis must not depend on GUI. Analysis must not depend on VTK. Rendering consumes model data and does not own scientific algorithms.

## 4. Version roadmap

The supplied specification is the source of the feature IDs and release allocation. The following roadmap preserves its version sequence.

### v0.1 — LAMMPS/XYZ input and basic 3D view
- F001 and F004, plus the basic portion of F089–F093.
- Multi-frame LAMMPS text and XYZ/extended XYZ; orthogonal and triclinic cells; arbitrary supported columns.
- 3D particle viewport, simulation box, mouse camera interaction, numerical camera controls, particle types, per-type and per-particle display size, colour and transparency foundations.
- Initial tests for parsing, cell geometry, coordinate conventions and viewport smoke testing.
- State unsupported LAMMPS variants explicitly.

### v0.2 — Data model, timeline and large files
- F011–F016 and remaining trajectory foundations in F008.
- Typed scalar/vector properties, type metadata (names/colours/radii), topology, global attributes, tables, grids/meshes/lines, timeline, playback and lazy frame access.
- Bounded cache, background loading, cancellation and memory/performance measurements.

### v0.3 — Pipeline, selection, modification and colouring
- F017–F044.
- Safe expression selection (no unrestricted eval), mouse/box/lasso selection, selection growth/inversion/clear, slice, delete, hide, transforms, compute/edit/remove properties, type editing, replication, trajectory wrapping/unwrapping and colour mapping.
- Ordered editable modifier panel, deterministic evaluation and non-destructive source data.

### v0.4 — Scientific analysis
- F045–F069.
- Start with g(r), partial g(r), coordination, clusters, C(r), S(k), MSD/diffusion, displacement and common distributions; implement the other listed methods within the milestone only when their definitions and validation data are clear.
- Each estimator must document dimensionality, binning, normalization, units, cutoff and periodic-boundary conventions.
- Include GUI plots plus headless Python/CLI use.

### v0.5 — Full viewport, rendering, animation, inspector and export
- Complete F089–F109, including the remaining visual elements and viewport layouts, materials, standard rendering, animation, data inspector, exports, sessions and settings.
- Ray tracing remains v0.8, not v0.5.

### v0.6 — Additional file formats
- F005–F007 and F009–F010, subject to library availability, file-format specifications and licence review.
- Prioritize common, testable formats; publish an explicit support matrix. Remote access must use system OpenSSH/SFTP and must not store passwords.

### v0.7 — Structure identification and geometry
- F070–F088.
- Implement structure identification and geometric/annotation modifiers with reference configurations and published-method citations.
- Some crystallographic methods are not meaningful for every soft-matter system; expose them as domain-specific tools, not universal analyses.

### v0.8 — Ray tracing
- F097–F098.
- Use permitted open libraries. NVIDIA-only GPU ray tracing is optional and hardware-dependent; keep standard rendering available on systems without compatible NVIDIA hardware.

### v0.9 — Scripting and extensions
- F110–F116.
- Python API, script runner, GUI-to-script reproducibility, utility panels, plugin management and Jupyter integration.
- Optional AI agent is last, disabled by default, uses the documented API and asks before executing user code.

### v1.0 — Performance, documentation and packaging
- Reproducible profiling, optimization, stable Linux user installation, Windows validation, tutorials, API/CLI docs, examples, release checklist and public documentation hosting.
- Do not claim one-million-particle performance without benchmark data that records hardware, data size, settings, memory and frame/analysis timings.

## 5. Performance and lightweight design

Full functionality is the goal; lightweight operation is an implementation constraint, not a reason to remove options.

- Use contiguous arrays and avoid per-particle Python objects in hot paths.
- Load trajectory frames on demand; use bounded, observable caches.
- Avoid unnecessary copies and repeated conversions between NumPy and VTK.
- Use VTK point/glyph instancing and efficient batching; benchmark rendering paths.
- Keep GUI responsive with background IO/analysis, progress and cancellation.
- Use multithreading/vectorization where it improves measured performance.
- Load optional integrations and expensive rendering features only when requested.
- Provide adaptive rendering for weaker laptops without silently changing scientific data.
- Measure startup, indexing, frame loading, RAM, CPU, GPU memory and render latency.
- Do not promise that every laptop can render one million detailed spheres smoothly; document measured limits and graceful fallback modes.

## 6. Scientific validation

- Tiny deterministic test fixtures with known expected values.
- Orthogonal and triclinic cell coordinate transforms.
- Minimum-image and periodic-boundary tests, including pairs on opposite faces.
- Explicit definitions for neighbour cutoff equality, self-pair exclusion, cluster connectivity and directed/undirected bonds.
- Document g(r) shell normalization and finite-size/cutoff limits.
- Document C(r)/S(k) field construction, mean subtraction, Fourier convention, dimensionality and normalization.
- Compare scientific routines to analytical examples and/or independent reference implementations.
- Separate correctness tests from performance benchmarks.

## 7. Feasibility flags and risks

The feature catalogue is broad and should be treated as a multi-release roadmap, not a promise that every item can be delivered immediately.

- **High effort / specialized validation:** DXA, elastic strain, grain segmentation, Wigner–Seitz defects, PTM, VoroTop, Bader integration, dislocation analysis, and several crystal-structure classifiers. They require domain-specific reference data and may be inapplicable to non-crystalline soft-matter configurations.
- **Format/licence risk:** broad support for GROMACS, AMBER, VASP, Quantum Espresso and specialist formats should use established libraries only after checking maintenance, compatibility and licences. Some formats may require optional dependencies.
- **GPU ray tracing:** F098 depends on compatible hardware, drivers and permitted libraries; it cannot be a universal requirement for all laptops.
- **Remote access:** F010 must delegate authentication to system OpenSSH and avoid storing secrets.
- **Safe expressions:** F018 requires a restricted parser/AST or another sandboxed expression language; never unrestricted Python eval.
- **User scripts/plugins/AI:** F009, F015, F040 and F110–F116 execute user code and need clear trust boundaries, permissions and warnings. The AI agent is optional and last.
- **One-million-particle target:** achievable performance depends on attributes, shapes, transparency, GPU, RAM and algorithms. Benchmarks are required before claims.
- **Video export and ray tracing:** optional external encoders or hardware backends may limit portability.
- **Exact OVITO parity:** not guaranteed; each feature will have an explicit scope and compatibility note.

## 8. Documentation plan

Maintain a standalone, browsable HTML site under `docs/`, updated in the same pull request as each feature. Planned sections: installation, quick start, file formats, viewport/camera, particle display and materials, selection, modifiers, analysis methods, rendering/export, scripting, troubleshooting, API reference and developer guide. Include version labels, screenshots made from our own software, reproducible examples and a feature-status link to `FEATURES.md`.

## 9. Approval gate

This branch proposes the roadmap and feature-status matrix only. No application implementation is included. Review `PLAN.md` and `FEATURES.md`; after approval, request a specific version (starting with v0.1). The implementation must then be limited to that version, tested, documented, submitted as a pull request and stopped for review.
