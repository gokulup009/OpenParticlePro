# Roadmap: capability targets

This is a multi-release target, not a claim of existing feature parity with OVITO Pro.

## Data model
- [x] Particle positions, IDs and types in SoA storage.
- [x] Basic simulation cell.
- [ ] Typed arbitrary particle properties.
- [ ] Bonds, vectors, meshes, surfaces, grids, dislocations and tables.

## File I/O
- [x] Basic single-frame XYZ.
- [x] First-frame LAMMPS dump with common coordinate columns.
- [ ] Streaming multi-frame readers and indexed random access.
- [ ] Robust handling of all LAMMPS dump variants, image flags and triclinic cases.
- [ ] POSCAR, CIF, PDB, GSD, DCD, VTK and additional formats.

## Pipeline and analysis
- [ ] Non-destructive modifier pipeline, editable parameters, ordering and caching.
- [ ] Progress, cancellation, background execution and bounded memory.
- [ ] RDF, coordination, cluster analysis, MSD/diffusion, binning and correlation functions.
- [ ] CNA, PTM, Voronoi, dislocation analysis and selections.

## Visualization and application
- [ ] Qt 6 desktop shell, dock panels and timeline.
- [ ] OpenGL instanced rendering for particles, bonds, vectors and meshes.
- [ ] Camera, picking, selection, color mapping, legends, annotations and export.
- [ ] Multiple viewports and high-resolution rendering.

## Extensibility and scaling
- [ ] Python API and custom readers/modifiers/writers.
- [ ] GPU backends with CPU fallback.
- [ ] Out-of-core large-trajectory processing.
- [ ] Remote data and HPC workflow support.

Every completed item requires implementation, tests, documentation and a reproducible validation record.
