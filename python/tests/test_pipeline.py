import numpy as np
import pytest

from openparticlepro.data import ParticleFrame, SimulationCell
from openparticlepro.pipeline import (
    ClearSelection, ColorByProperty, DeleteSelected, HideSelected,
    InvertSelection, Pipeline, SelectType, Slice, WrapPeriodic,
)


def sample_frame():
    cell = SimulationCell.orthogonal([0, 0, 0], [10, 10, 10], periodic=(True, False, True))
    return ParticleFrame(
        positions=[[1, 1, 1], [9, 2, 9], [5, 8, 5]],
        cell=cell,
        particle_ids=[11, 12, 13],
        types=[1, 2, 1],
        properties={"rho": np.array([0.0, 5.0, 10.0]), "tag": np.array([7, 8, 9])},
        timestep=42,
        source="fixture",
    )


def test_select_type_and_invert_and_clear_are_non_destructive():
    source = sample_frame()
    pipe = Pipeline([SelectType([1])])
    selected = pipe.evaluate(source)
    np.testing.assert_array_equal(selected.properties["Selection"], [True, False, True])
    np.testing.assert_array_equal(source.positions, [[1, 1, 1], [9, 2, 9], [5, 8, 5]])
    inverted = InvertSelection().apply(selected)
    np.testing.assert_array_equal(inverted.properties["Selection"], [False, True, False])
    cleared = ClearSelection().apply(inverted)
    assert not np.any(cleared.properties["Selection"])


def test_delete_selected_filters_all_particle_arrays_and_preserves_source():
    source = sample_frame()
    selected = SelectType([2]).apply(source)
    result = DeleteSelected().apply(selected)
    np.testing.assert_array_equal(result.particle_ids, [11, 13])
    np.testing.assert_array_equal(result.types, [1, 1])
    np.testing.assert_array_equal(result.properties["rho"], [0.0, 10.0])
    assert result.timestep == 42
    assert source.particle_count == 3


def test_slice_selects_plane_half_space_and_slab():
    source = sample_frame()
    positive = Slice((5, 0, 0), (1, 0, 0), keep="positive").apply(source)
    np.testing.assert_array_equal(positive.properties["Selection"], [False, True, True])
    slab = Slice((5, 0, 0), (1, 0, 0), thickness=4).apply(source)
    np.testing.assert_array_equal(slab.properties["Selection"], [True, False, True])


def test_slice_delete_removes_particles_outside_slab():
    result = Slice((5, 0, 0), (1, 0, 0), thickness=4, action="delete").apply(sample_frame())
    np.testing.assert_array_equal(result.particle_ids, [11, 13])


def test_hide_selected_sets_visibility_without_removing_particles():
    source = sample_frame()
    result = HideSelected().apply(SelectType([2]).apply(source))
    np.testing.assert_array_equal(result.properties["Visible"], [True, False, True])
    assert result.particle_count == 3


def test_wrap_periodic_uses_fractional_coordinates_and_keeps_nonperiodic_axis():
    cell = SimulationCell.restricted_triclinic([1, 2, 3], [11, 12, 13], 2, -1, .5,
                                                periodic=(True, False, True))
    fractional = np.array([[-.2, 1.4, 2.3], [1.2, -.3, -.4]])
    positions = cell.fractional_to_cartesian(fractional)
    frame = ParticleFrame(positions, cell=cell)
    wrapped = WrapPeriodic().apply(frame)
    expected = fractional.copy()
    expected[:, 0] %= 1
    expected[:, 2] %= 1
    np.testing.assert_allclose(cell.cartesian_to_fractional(wrapped.positions), expected)
    np.testing.assert_allclose(cell.cartesian_to_fractional(frame.positions), fractional)


def test_color_by_property_maps_scalar_range_to_zero_one():
    result = ColorByProperty("rho", minimum=2, maximum=8).apply(sample_frame())
    np.testing.assert_allclose(result.properties["ColorValue"], [0, .5, 1])
    assert "ColorValue" not in sample_frame().properties


def test_pipeline_order_and_remove():
    source = sample_frame()
    pipe = Pipeline()
    pipe.add(SelectType([1]))
    pipe.add(InvertSelection())
    assert len(pipe.modifiers) == 2
    removed = pipe.remove(1)
    assert isinstance(removed, InvertSelection)
    np.testing.assert_array_equal(pipe.evaluate(source).properties["Selection"], [True, False, True])


def test_invalid_modifier_inputs_are_rejected():
    with pytest.raises(ValueError):
        Slice((0, 0, 0), (0, 0, 0))
    with pytest.raises(ValueError):
        Slice((0, 0, 0), (1, 0, 0), thickness=-1)
    with pytest.raises(ValueError):
        ColorByProperty("rho", minimum=5, maximum=2).apply(sample_frame())
