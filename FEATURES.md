# OpenParticlePro — Feature Status Matrix

**Baseline:** 29 December 2026  
**Source:** `particle_software_build_spec.pdf` supplied by the project owner.  
**Status legend:** **Not started** = no verified implementation against this specification; **Partial** = some requirements implemented and tested; **Done** = complete against its acceptance criteria and tests run.

> All entries below begin as **Not started** for this specification baseline. The repository contains an earlier C++ prototype, but it has not yet been audited feature-by-feature against this Python 3.11 specification. Existing code must not be counted as Done without that audit and tests.

| ID | Feature | Target version | Status | Scope / notes |
|---|---|---:|---|---|
| F001 | LAMMPS dump | v0.1 | Partial | Text, binary and gzipped dumps; multiple frames; flexible columns; orthogonal/triclinic boxes. |
| F002 | LAMMPS data | v0.6 | Not started | Particles, bonds, angles, dihedrals, impropers, types and masses. |
| F003 | LAMMPS dump local and ReaxFF bonds | v0.6 | Not started | Time-varying bond topology and per-bond values. |
| F004 | XYZ / extended XYZ | v0.1 | Partial | Arbitrary supported columns, cell and boundary flags. |
| F005 | Simulation formats | v0.6 | Not started | GSD, GRO/XTC/TRR, DCD, NetCDF, DL_POLY, IMD, CFG, GALAMOST, oxDNA, PARCAS, MercuryDPM. |
| F006 | Ab initio and crystal formats | v0.6 | Not started | POSCAR, XDATCAR, CHGCAR, Quantum Espresso, FHI-aims, CASTEP, XSF, Cube, CIF, PDB/mmCIF. |
| F007 | Mesh and grid formats | v0.6 | Not started | VTK legacy/VTP/VTI/VTM/PVD, OBJ, STL and ParaDiS dislocations. |
| F008 | Frame sequences | v0.2 | Partial | Indexed random access and lazy frame parsing for multi-frame LAMMPS text and XYZ files. Numbered-file sequence detection and automatic format detection are not implemented. |
| F009 | Custom file reader [Pro] | v0.6 | Not started | Register user-defined Python readers; define safe extension boundary. |
| F010 | Remote access [Pro] | v0.6 | Not started | SSH/SFTP through system OpenSSH, including two-factor login; never store passwords. |
| F011 | Particles and properties | v0.2 | Not started | Arbitrary scalar/vector particle properties; types with names, colours and radii. |
| F012 | Bonds, angles, dihedrals, impropers | v0.2 | Not started | Topology and per-element properties; periodic images. |
| F013 | Global attributes and tables | v0.2 | Not started | Per-frame scalars and analysis data tables. |
| F014 | Grids, meshes, lines | v0.2 | Not started | Voxel grids, triangle/surface meshes, trajectory and dislocation lines. |
| F015 | Python script source [Pro] | v0.2 | Not started | Generate a model from a user script; user-code trust boundary required. |
| F016 | LAMMPS script source [Pro] | v0.2 | Not started | Run LAMMPS input and display resulting configurations; external executable integration. |
| F017 | Select type | v0.3 | Partial | Headless SelectType modifier selects particle types. Bond-type selection and GUI controls are not implemented. |
| F018 | Expression selection | v0.3 | Not started | Safe property expressions; no unrestricted eval. |
| F019 | Manual selection | v0.3 | Not started | Mouse picking, box and lasso selection. |
| F020 | Expand selection | v0.3 | Not started | Grow by cutoff, nearest neighbours or bonds, with iterations. |
| F021 | Invert selection | v0.3 | Partial | Headless boolean selection-mask inversion. |
| F022 | Clear selection | v0.3 | Partial | Headless selection-mask clearing. |
| F023 | Find overlapping particles | v0.3 | Not started | Select particles closer than a threshold. |
| F024 | Slice | v0.3 | Partial | Cartesian plane half-space/slab selection or deletion; no periodic minimum-image treatment or GUI editor. |
| F025 | Delete selected | v0.3 | Partial | Filters particle arrays and per-particle properties consistently; topology is not yet modelled. |
| F026 | Hide selected | v0.3 | Partial | Adds/updates a Visible property; renderer does not yet consume it. |
| F027 | Affine transformation | v0.3 | Not started | Translate, rotate, scale and shear particles and/or cell. |
| F028 | Center of mass correction | v0.3 | Not started | Remove centre-of-mass drift. |
| F029 | Combine datasets | v0.3 | Not started | Merge particles and bonds from another file. |
| F030 | Compute property | v0.3 | Not started | Formula-based properties, including neighbour sums; safe expression engine. |
| F031 | Edit simulation cell | v0.3 | Not started | Change cell geometry and boundary conditions. |
| F032 | Edit types | v0.3 | Not started | Rename types; set colour, radius and shape. |
| F033 | Freeze property | v0.3 | Not started | Preserve values from one frame for use in others. |
| F034 | Load trajectory | v0.3 | Not started | Apply positions from a trajectory file to an existing topology. |
| F035 | Remove property | v0.3 | Not started | Delete selected properties. |
| F036 | Replicate | v0.3 | Not started | Display periodic images. |
| F037 | Smooth trajectory | v0.3 | Not started | Sliding-window average and interpolated subframes. |
| F038 | Unwrap trajectories | v0.3 | Not started | Continuous paths across periodic boundaries. |
| F039 | Wrap at periodic boundaries | v0.3 | Partial | Wraps periodic fractional axes, including triclinic cells; non-periodic axes are unchanged. |
| F040 | Python script modifier [Pro] | v0.3 | Not started | User-written modifiers with automatically generated GUI controls; sandbox/trust design required. |
| F041 | Color coding | v0.3 | Partial | Normalizes a scalar property to ColorValue in [0,1]; no colour-map renderer or range UI. |
| F042 | Assign color | v0.3 | Not started | Assign colour to current selection. |
| F043 | Color by type [Pro] | v0.3 | Not started | Colour by any discrete typed property. |
| F044 | Ambient occlusion | v0.3 | Not started | Shade particles by local occlusion; backend/performance evaluation required. |
| F045 | Radial distribution function | v0.4 | Not started | g(r), partial g(r) and coordination number. |
| F046 | Cluster analysis | v0.4 | Not started | Cutoff/bond clusters; sizes, centres of mass, radius of gyration and size distribution. |
| F047 | Spatial correlation function | v0.4 | Not started | Cross-correlation C(r) of two properties; direct and FFT methods. |
| F048 | Structure factor [Pro] | v0.4 | Not started | Total and partial S(k). |
| F049 | Spatial binning [Pro] | v0.4 | Not started | Average/sum properties on 1D, 2D and 3D grids. |
| F050 | Histogram | v0.4 | Not started | Histogram of any supported property. |
| F051 | Scatter plot | v0.4 | Not started | Plot one property against another. |
| F052 | Time series [Pro] | v0.4 | Not started | Plot a global value against time. |
| F053 | Time averaging [Pro] | v0.4 | Not started | Average values, tables or particle properties over frames. |
| F054 | Reduce property [Pro] | v0.4 | Not started | Min, max, sum and mean of a property. |
| F055 | Difference between frames [Pro] | v0.4 | Not started | Calculate changes in properties between two frames. |
| F056 | Diffusion coefficient [Pro] | v0.4 | Not started | Mean-squared displacement and self-diffusion coefficient. |
| F057 | Displacement vectors | v0.4 | Not started | Displacement from a reference frame. |
| F058 | Atomic strain | v0.4 | Not started | Local strain from neighbour motion. |
| F059 | Elastic strain | v0.4 | Not started | Per-atom elastic strain in crystals; domain-specific applicability. |
| F060 | Voronoi analysis | v0.4 | Not started | Voronoi volume, neighbours and indices. |
| F061 | Dislocation analysis (DXA) | v0.4 | Not started | Extract dislocation lines and Burgers vectors; specialized validation. |
| F062 | Grain segmentation | v0.4 | Not started | Identify grains in polycrystals. |
| F063 | Wigner-Seitz defects | v0.4 | Not started | Identify vacancies and interstitials. |
| F064 | Bond angle distribution [Pro] | v0.4 | Not started | Histogram of bond angles. |
| F065 | Bond length distribution [Pro] | v0.4 | Not started | Histogram of bond lengths. |
| F066 | Bond order [Pro] | v0.4 | Not started | Assign bond orders to bonds. |
| F067 | Find rings [Pro] | v0.4 | Not started | Ring statistics of bond network. |
| F068 | Bader charge integration [Pro] | v0.4 | Not started | Atomic charges from a charge-density grid; requires grid support and reference validation. |
| F069 | Measure | v0.4 | Not started | Distances, angles and areas between picked points. |
| F070 | Common neighbor analysis | v0.7 | Not started | Identify local crystal structures. |
| F071 | Ackland-Jones analysis | v0.7 | Not started | Bond-angle-based structure identification. |
| F072 | Polyhedral template matching | v0.7 | Not started | Structure type, orientation and strain. |
| F073 | Centrosymmetry parameter | v0.7 | Not started | Per-particle centrosymmetry value. |
| F074 | CHILL+ | v0.7 | Not started | Classify water and ice structures. |
| F075 | Identify diamond structure | v0.7 | Not started | Cubic and hexagonal diamond. |
| F076 | VoroTop analysis | v0.7 | Not started | Voronoi-topology classification. |
| F077 | Steinhardt order parameters [Pro] | v0.7 | Not started | Per-particle bond-orientational order. |
| F078 | Denoise positions [Pro] | v0.7 | Not started | Reduce thermal noise; use only a model with a permitted licence. |
| F079 | Local entropy [Pro] | v0.7 | Not started | Pair-entropy fingerprint per particle. |
| F080 | FCC planar faults [Pro] | v0.7 | Not started | Distinguish stacking faults and twin boundaries. |
| F081 | Create bonds | v0.7 | Not started | Create bonds by cutoff, pair cutoffs or radii. |
| F082 | Construct surface mesh | v0.7 | Not started | Surface, volume, area and pore/void analysis. |
| F083 | Create isosurface | v0.7 | Not started | Isosurface from a grid field. |
| F084 | Coordination polyhedra | v0.7 | Not started | Draw neighbour polyhedra. |
| F085 | Generate trajectory lines | v0.7 | Not started | Draw particle paths. |
| F086 | Add text labels | v0.7 | Not started | Label elements with property values. |
| F087 | Render LAMMPS regions [Pro] | v0.7 | Not started | Display LAMMPS regions as meshes. |
| F088 | Shrink-wrap box [Pro] | v0.7 | Not started | Fit simulation cell to particles. |
| F089 | Particle display | v0.1 basic; v0.5 full | Partial | Spheres, ellipsoids, cubes, cylinders, spherocylinders and user meshes; per-type/per-particle size and transparency. |
| F090 | Bonds, vectors, cell | v0.1 basic; v0.5 full | Partial | Bond cylinders, vector arrows and simulation box. |
| F091 | Other elements | v0.5 | Not started | Surface/triangle meshes, voxel grids, trajectory/dislocation lines and biomolecular cartoon view. |
| F092 | Viewports | v0.1 basic; v0.5 full | Partial | Top/front/side, orthographic/perspective, four-view layout and adjust-camera dialog. |
| F093 | Viewport layers | v0.1 basic; v0.5 full | Not started | Colour legend, text labels, axis tripod and data-plot overlay. |
| F094 | Custom viewport layer [Pro] | v0.5 | Not started | Script-defined viewport overlays; requires trusted script execution design. |
| F095 | Multiple pipelines [Pro] | v0.5 | Not started | Display and compare multiple datasets in one scene. |
| F096 | Standard render | v0.5 | Not started | Viewport-matching image, transparent background and chosen resolution. |
| F097 | Ray tracing [Pro] | v0.8 | Not started | Open-library backend for shadows, ambient occlusion and depth of field. |
| F098 | GPU ray tracing [Pro] | v0.8 | Not started | Optional NVIDIA-compatible offline/interactive rendering; hardware dependent. |
| F099 | Materials | v0.5 | Not started | Shared materials per visual element, including glossy and physically based materials. |
| F100 | Animation | v0.5 | Not started | Timeline, playback speed, camera keyframes and MP4/AVI export. |
| F101 | Multi-viewport render [Pro] | v0.5 | Not started | Render viewport layouts into one image or video. |
| F102 | Remote rendering [Pro] | v0.5 | Not started | Package session and render as a batch/SLURM job. |
| F103 | Data inspector | v0.5 | Not started | Tables for particles, bonds, global values, plots and grids; filter and pick. |
| F104 | Particle and mesh export | v0.5 | Not started | LAMMPS data/dump, XYZ, POSCAR, IMD, FHI-aims, NetCDF, GSD and VTK. |
| F105 | Table export | v0.5 | Not started | Export global attributes and data tables as text or CSV. |
| F106 | Scene and defect export | v0.5 | Not started | glTF [Pro], POV-Ray scene and dislocation (.ca) format. |
| F107 | ASE trajectory export [Pro] | v0.5 | Not started | Write ASE trajectory files. |
| F108 | Custom file writer [Pro] | v0.5 | Not started | Register user-defined Python exporters. |
| F109 | Sessions and settings | v0.5 | Not started | Save/load full state, modifier templates, application and viewport settings. |
| F110 | Python API [Pro] | v0.9 | Not started | Import, pipeline, compute, render and export without GUI. Headless core should exist earlier as an architectural requirement. |
| F111 | Script runner [Pro] | v0.9 | Not started | Command-line interpreter for cluster batch jobs. |
| F112 | Python code generation [Pro] | v0.9 | Not started | Generate a reproducible script from a GUI session. |
| F113 | Utility applets [Pro] | v0.9 | Not started | User-defined tool panels. |
| F114 | Extensions | v0.9 | Not started | Install and manage third-party Python plugins. |
| F115 | Jupyter [Pro] | v0.9 | Not started | Notebook integration and GUI launch from notebooks. |
| F116 | AI agent (optional, last) [Pro] | v0.9 | Not started | Drive the app through Python API; require user confirmation before running code. |

## Cross-cutting requirements (not separate feature IDs)

- Lightweight implementation without cutting planned functionality.
- Lazy trajectory loading, bounded cache, background work and cancellation.
- Responsive GUI and efficient VTK rendering; adaptive quality must not alter scientific data.
- Camera position/look-at/up-vector controls, mouse navigation, perspective/orthographic modes and saved view state.
- Full colour picker (RGB/hex), discrete and continuous colour mapping, per-particle and per-type display settings.
- Tests for scientific correctness, periodic boundaries and malformed input where relevant.
- HTML documentation under `docs/`, updated with each release; no routine PDF manuals.
- Record third-party library versions and licences.
- Benchmarks must state hardware, dataset, settings, RAM, CPU/GPU and timings.

## Feasibility and validation flags

1. F061, F062, F068, F072, F076 and F078–F080 are specialized/high-effort features. They need published algorithm references, valid test structures and independent reference results.
2. F098 is hardware/driver dependent and cannot be guaranteed on all laptops.
3. F005–F010 depend on external format libraries, licences and compatibility; some should be optional extras.
4. F018, F040, F009, F015 and F110–F116 require careful handling of user code. Never use unrestricted `eval`; isolate or clearly warn about trusted code.
5. F102 requires a configured remote cluster/SLURM environment and should be tested against a real supported setup.
6. One-million-particle performance is a measured target, not a universal guarantee.

**Status policy:** Update a row only after implementation and tests. A feature is **Done** only when its acceptance tests pass and its documentation exists. Use **Partial** when only a clearly described subset is verified.

## v0.1 implementation update (branch `v0.1`)

- **Partial:** F001 — LAMMPS text custom dumps, multi-frame, orthogonal and restricted-triclinic boxes, scaled/unscaled and unwrapped coordinate columns. Binary/gzip and general-triclinic `abc origin` variants are not implemented.
- **Partial:** F004 — multi-frame standard XYZ and basic extended-XYZ `Lattice`/`Properties` subset. Not all extended-XYZ property types/encodings are supported.
- **Partial:** F089 — sphere glyphs, type-level radius/colour/visibility controls and a per-particle `radius` property. Other glyph shapes/transparency and full display editor remain future work.
- **Partial:** F090 — simulation-cell outline is displayed. Bonds and vector glyphs are not implemented.
- **Partial:** F092 — one interactive 3D viewport with mouse navigation and numerical camera-position control. Multiple layouts and full camera dialog are not implemented.

These statuses describe the current v0.1 branch implementation and must not be interpreted as complete feature parity.


## v0.2 implementation update (branch `v0.2`)

- **Partial:** F008 — a compact in-memory frame-offset index and on-demand frame parsing for multi-frame LAMMPS text and XYZ files; the viewport reads one selected frame at a time and supports play/pause. Numbered-file sequence discovery and automatic format detection remain unimplemented.
- **Partial:** Cross-cutting lazy loading — particle arrays are not retained for every frame by the indexed viewer source. Index construction is synchronous; the offset table is proportional to frame count, and no background indexing, cancellation, progress reporting or bounded frame cache is implemented.

The viewer playback interval is currently fixed at 100 ms (10 frames/s). Playback stops at the final frame; it does not loop. These are deliberate v0.2 limits, not claims of full animation support.


## v0.3 implementation update (branch `v0.3`)

The headless pipeline currently implements a tested subset of the v0.3 catalogue: F017, F021, F022, F024–F026, F039 and F041 are **Partial**. The remaining v0.3 features remain **Not started**. No item is marked Done because the GUI editor, full property/type workflows and other acceptance criteria are not complete.
