from pathlib import Path
import numpy as np
import pytest
from openparticlepro.io import LammpsDumpReader, XYZReader

def write(tmp_path, name, text):
    path=tmp_path/name; path.write_text(text); return path

def test_lammps_multiframe_orthogonal_and_properties(tmp_path):
    text="""ITEM: TIMESTEP
0
ITEM: NUMBER OF ATOMS
2
ITEM: BOX BOUNDS pp pp pp
0 10
0 10
0 10
ITEM: ATOMS id type x y z vx
1 1 1 2 3 0.5
2 2 9 8 7 -0.5
ITEM: TIMESTEP
10
ITEM: NUMBER OF ATOMS
1
ITEM: BOX BOUNDS pp pp pp
0 10
0 10
0 10
ITEM: ATOMS id type xs ys zs
3 2 0.25 0.5 0.75
"""
    frames=LammpsDumpReader(write(tmp_path,"multi.dump",text)).read_all()
    assert len(frames)==2
    assert frames[0].particle_count==2 and frames[1].timestep==10
    np.testing.assert_allclose(frames[0].positions,[[1,2,3],[9,8,7]])
    np.testing.assert_allclose(frames[1].positions,[[2.5,5,7.5]])
    np.testing.assert_allclose(frames[0].properties["vx"],[.5,-.5])
    assert frames[0].cell.periodic==(True,True,True)

def test_lammps_restricted_triclinic_scaled_coordinates(tmp_path):
    text="""ITEM: TIMESTEP
5
ITEM: NUMBER OF ATOMS
1
ITEM: BOX BOUNDS xy xz yz pp pp ff
0 12 2
0 10 1
0 8 0.5
ITEM: ATOMS id type xsu ysu zsu
1 3 0.5 0.5 0.5
"""
    frame=LammpsDumpReader(write(tmp_path,"tri.dump",text)).read_all()[0]
    assert frame.cell.periodic==(True,True,False)
    np.testing.assert_allclose(frame.cell.matrix,[[9,0,0],[2,9.5,0],[1,.5,8]])
    np.testing.assert_allclose(frame.positions,[[6,5,4]])

def test_lammps_truncated_frame_is_rejected(tmp_path):
    text="""ITEM: TIMESTEP
0
ITEM: NUMBER OF ATOMS
2
ITEM: BOX BOUNDS pp pp pp
0 1
0 1
0 1
ITEM: ATOMS id type x y z
1 1 0 0 0
"""
    with pytest.raises(ValueError,match="truncated atom table"):
        LammpsDumpReader(write(tmp_path,"bad.dump",text)).read_all()

def test_xyz_multiframe_and_extxyz_cell(tmp_path):
    text="""2
Lattice="4 0 0 0 5 0 0 0 6" Properties=species:S:1:pos:R:3:id:I:1 pbc="T T F"
Ar 0 0 0 10
Ne 1 2 3 11
1
comment
Kr 2 3 4
"""
    frames=XYZReader(write(tmp_path,"multi.xyz",text)).read_all()
    assert len(frames)==2
    np.testing.assert_allclose(frames[0].positions,[[0,0,0],[1,2,3]])
    np.testing.assert_array_equal(frames[0].particle_ids,[10,11])
    assert frames[0].cell.periodic==(True,True,False)
    assert frames[1].properties["species"][0]=="Kr"

def test_xyz_rejects_truncated_frame(tmp_path):
    with pytest.raises(ValueError,match="truncated XYZ frame"):
        XYZReader(write(tmp_path,"bad.xyz","2\ncomment\nH 0 0 0\n")).read_all()
