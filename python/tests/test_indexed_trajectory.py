import numpy as np
import pytest
from openparticlepro.io import IndexedTrajectory

def test_indexed_lammps_random_access_and_lazy_frames(tmp_path):
    path=tmp_path/"many.dump"
    path.write_text("""ITEM: TIMESTEP
0
ITEM: NUMBER OF ATOMS
1
ITEM: BOX BOUNDS pp pp pp
0 10
0 10
0 10
ITEM: ATOMS id type x y z
1 1 1 2 3
ITEM: TIMESTEP
10
ITEM: NUMBER OF ATOMS
2
ITEM: BOX BOUNDS pp pp pp
0 10
0 10
0 10
ITEM: ATOMS id type x y z
2 2 4 5 6
3 2 7 8 9
ITEM: TIMESTEP
20
ITEM: NUMBER OF ATOMS
1
ITEM: BOX BOUNDS pp pp pp
0 10
0 10
0 10
ITEM: ATOMS id type x y z
4 3 8 8 8
""")
    traj=IndexedTrajectory(path,"lammps")
    assert len(traj)==3
    assert len(traj._offsets)==3
    assert traj.read_frame(2).timestep==20
    assert traj.read_frame(0).particle_count==1
    assert traj[1].particle_count==2
    with pytest.raises(IndexError): traj.read_frame(3)

def test_indexed_xyz_random_access(tmp_path):
    path=tmp_path/"many.xyz"
    path.write_text("1\nfirst\nAr 0 0 0\n2\nsecond\nNe 1 2 3\nKr 4 5 6\n")
    traj=IndexedTrajectory(path,"xyz")
    assert traj.frame_count==2
    np.testing.assert_allclose(traj[1].positions,[[1,2,3],[4,5,6]])
    assert traj[0].properties["species"][0]=="Ar"

def test_index_rejects_truncated_file(tmp_path):
    path=tmp_path/"bad.xyz"; path.write_text("2\ncomment\nH 0 0 0\n")
    with pytest.raises(ValueError,match="truncated XYZ"):
        IndexedTrajectory(path,"xyz")
