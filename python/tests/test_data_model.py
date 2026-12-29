import numpy as np
import pytest
from openparticlepro.data import ParticleFrame, SimulationCell

def test_triclinic_fractional_cartesian_roundtrip():
    cell=SimulationCell.restricted_triclinic([1,2,3],[11,12,13],2,-1,.5)
    frac=np.array([[0,0,0],[.2,.3,.4],[1,1,1]])
    np.testing.assert_allclose(cell.cartesian_to_fractional(cell.fractional_to_cartesian(frac)),frac)

def test_particle_frame_validates_property_lengths():
    with pytest.raises(ValueError,match="length does not match"):
        ParticleFrame(np.zeros((2,3)),properties={"density":np.ones(3)})
