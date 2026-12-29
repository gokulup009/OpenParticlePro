from openparticlepro.io.lammps_data import LammpsDataTopologyReader


def test_reads_atomic_atoms_and_bonds(tmp_path):
    path = tmp_path / "system.data"
    path.write_text("""LAMMPS data file

3 atoms
2 bonds

Atoms # atomic

10 3 0.0 0.0 0.0
11 1 1.0 0.0 0.0
12 3 2.0 0.0 0.0

Bonds

1 1 10 11
2 1 11 12
""")
    topology = LammpsDataTopologyReader(path).read()
    assert topology.atom_ids.tolist() == [10, 11, 12]
    assert topology.atom_types.tolist() == [3, 1, 3]
    assert topology.bonds.tolist() == [[10, 11], [11, 12]]


def test_reads_full_atom_style(tmp_path):
    path = tmp_path / "full.data"
    path.write_text("""LAMMPS data file

2 atoms
1 bonds

Atoms # full

1 7 3 -0.2 0.0 0.0 0.0
2 7 1  0.2 1.0 0.0 0.0

Bonds

1 2 1 2
""")
    topology = LammpsDataTopologyReader(path).read()
    assert topology.atom_types.tolist() == [3, 1]
    assert topology.bonds.tolist() == [[1, 2]]
