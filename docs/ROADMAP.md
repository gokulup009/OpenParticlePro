# Roadmap: capability targets

This is a multi-release target, not a claim of existing feature parity with OVITO Pro.

## Data model
- [x] Particle positions, IDs and types in SoA storage.
- [x] Basic simulation cell.
- [ ] Typed arbitrary particle properties, bonds, vectors, meshes, surfaces, grids, dislocations and tables.

## File I/O
- [x] Basic single-frame XYZ.
- [x] First-frame LAMMPS dump reader.
- [x] Lightweight LAMMPS frame-offset index and on-demand random frame access (v0.2.0).
- [ ] Background index construction, progress, cancellation and file-change detection.
- [ ] Streaming multi-frame XYZ and robust coverage of LAMMPS dump variants, image flags and triclinic edge cases.
- [ ] POSCAR, CIF, PDB, GSD, DCD, VTK and additional formats.

## Pipeline and analysis
- [ ] Non-destructive modifier pipeline, editable parameters, ordering and caching.
- [ ] RDF, coordination, cluster analysis, MSD/diffusion, binning and correlation functions.
- [ ] CNA, PTM, Voronoi, dislocation analysis and selections.

## Visualization and application
- [ ] Qt 6 desktop shell, dock panels and timeline.
- [ ] OpenGL rendering, camera, picking, selection, color mapping, legends, annotations and export.
- [ ] Multiple viewports and high-resolution rendering.

## Extensibility and scaling
- [ ] Python API and custom readers/modifiers/writers.
- [ ] GPU backends with CPU fallback.
- [ ] Out-of-core processing, remote data and HPC workflow support.

Every completed item requires tests, documentation and a reproducible validation record.
