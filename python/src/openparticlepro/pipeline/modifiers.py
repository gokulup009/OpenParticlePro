from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

import numpy as np

from openparticlepro.data import ParticleFrame


class Modifier(Protocol):
    """A deterministic transformation of a particle frame."""

    def apply(self, frame: ParticleFrame) -> ParticleFrame: ...


def _properties(frame: ParticleFrame) -> dict[str, np.ndarray]:
    return {name: value.copy() for name, value in frame.properties.items()}


def _selection(frame: ParticleFrame) -> np.ndarray:
    value = frame.properties.get("Selection")
    if value is None:
        return np.zeros(frame.particle_count, dtype=bool)
    if value.shape != (frame.particle_count,):
        raise ValueError("Selection property must be a one-dimensional particle mask")
    return np.asarray(value, dtype=bool).copy()


def _replace(frame: ParticleFrame, *, positions=None, properties=None, cell=None) -> ParticleFrame:
    return ParticleFrame(
        positions=frame.positions if positions is None else positions,
        cell=frame.cell if cell is None else cell,
        particle_ids=frame.particle_ids,
        types=frame.types,
        properties=frame.properties if properties is None else properties,
        timestep=frame.timestep,
        source=frame.source,
    )


@dataclass(frozen=True)
class SelectType:
    types: tuple[int, ...]

    def __init__(self, types):
        object.__setattr__(self, "types", tuple(int(v) for v in types))

    def apply(self, frame: ParticleFrame) -> ParticleFrame:
        if frame.types is None:
            raise ValueError("SelectType requires particle types")
        props = _properties(frame)
        props["Selection"] = np.isin(frame.types, self.types)
        return _replace(frame, properties=props)


@dataclass(frozen=True)
class InvertSelection:
    def apply(self, frame: ParticleFrame) -> ParticleFrame:
        props = _properties(frame)
        props["Selection"] = ~_selection(frame)
        return _replace(frame, properties=props)


@dataclass(frozen=True)
class ClearSelection:
    def apply(self, frame: ParticleFrame) -> ParticleFrame:
        props = _properties(frame)
        props["Selection"] = np.zeros(frame.particle_count, dtype=bool)
        return _replace(frame, properties=props)


@dataclass(frozen=True)
class Slice:
    """Select or delete particles by signed distance from a plane.

    A zero thickness keeps the chosen half-space. A positive thickness
    selects a symmetric slab centred on the plane.
    """

    origin: tuple[float, float, float]
    normal: tuple[float, float, float]
    thickness: float = 0.0
    keep: str = "positive"
    action: str = "select"

    def __post_init__(self):
        normal = np.asarray(self.normal, dtype=float)
        if normal.shape != (3,) or not np.all(np.isfinite(normal)) or np.linalg.norm(normal) == 0:
            raise ValueError("normal must be a finite non-zero 3-vector")
        if len(self.origin) != 3 or not np.all(np.isfinite(self.origin)):
            raise ValueError("origin must be a finite 3-vector")
        if not np.isfinite(self.thickness) or self.thickness < 0:
            raise ValueError("thickness must be finite and non-negative")
        if self.keep not in {"positive", "negative"}:
            raise ValueError("keep must be 'positive' or 'negative'")
        if self.action not in {"select", "delete"}:
            raise ValueError("action must be 'select' or 'delete'")

    def apply(self, frame: ParticleFrame) -> ParticleFrame:
        normal = np.asarray(self.normal, dtype=float)
        normal /= np.linalg.norm(normal)
        distance = (frame.positions - np.asarray(self.origin, dtype=float)) @ normal
        if self.thickness > 0:
            mask = np.abs(distance) <= self.thickness / 2
        elif self.keep == "positive":
            mask = distance >= 0
        else:
            mask = distance <= 0
        if self.action == "select":
            props = _properties(frame)
            props["Selection"] = mask
            return _replace(frame, properties=props)
        return _filter(frame, ~mask)


@dataclass(frozen=True)
class DeleteSelected:
    def apply(self, frame: ParticleFrame) -> ParticleFrame:
        return _filter(frame, ~_selection(frame))


@dataclass(frozen=True)
class HideSelected:
    def apply(self, frame: ParticleFrame) -> ParticleFrame:
        props = _properties(frame)
        visible = np.asarray(props.get("Visible", np.ones(frame.particle_count)), dtype=bool).copy()
        visible[_selection(frame)] = False
        props["Visible"] = visible
        return _replace(frame, properties=props)


@dataclass(frozen=True)
class WrapPeriodic:
    def apply(self, frame: ParticleFrame) -> ParticleFrame:
        if frame.cell is None:
            raise ValueError("WrapPeriodic requires a simulation cell")
        fractional = frame.cell.cartesian_to_fractional(frame.positions)
        for axis, periodic in enumerate(frame.cell.periodic):
            if periodic:
                fractional[:, axis] -= np.floor(fractional[:, axis])
        return _replace(frame, positions=frame.cell.fractional_to_cartesian(fractional))


@dataclass(frozen=True)
class ColorByProperty:
    property_name: str
    minimum: float | None = None
    maximum: float | None = None

    def apply(self, frame: ParticleFrame) -> ParticleFrame:
        if self.property_name not in frame.properties:
            raise KeyError(f"Unknown particle property: {self.property_name}")
        values = np.asarray(frame.properties[self.property_name], dtype=float)
        if values.ndim != 1 or not np.all(np.isfinite(values)):
            raise ValueError("ColorByProperty requires a finite scalar property")
        lo = float(np.min(values)) if self.minimum is None and len(values) else float(self.minimum or 0.0)
        hi = float(np.max(values)) if self.maximum is None and len(values) else float(self.maximum if self.maximum is not None else lo)
        if not np.isfinite(lo) or not np.isfinite(hi) or hi < lo:
            raise ValueError("colour range must be finite with maximum >= minimum")
        normalized = np.zeros_like(values) if hi == lo else np.clip((values - lo) / (hi - lo), 0.0, 1.0)
        props = _properties(frame)
        props["ColorValue"] = normalized
        return _replace(frame, properties=props)


def _filter(frame: ParticleFrame, mask: np.ndarray) -> ParticleFrame:
    mask = np.asarray(mask, dtype=bool)
    if mask.shape != (frame.particle_count,):
        raise ValueError("particle filter mask has the wrong shape")
    return ParticleFrame(
        positions=frame.positions[mask],
        cell=frame.cell,
        particle_ids=None if frame.particle_ids is None else frame.particle_ids[mask],
        types=None if frame.types is None else frame.types[mask],
        properties={name: values[mask] for name, values in frame.properties.items()},
        timestep=frame.timestep,
        source=frame.source,
    )


@dataclass
class Pipeline:
    """Ordered, non-destructive modifier pipeline."""

    modifiers: list[Modifier] = field(default_factory=list)

    def add(self, modifier: Modifier) -> None:
        if not callable(getattr(modifier, "apply", None)):
            raise TypeError("modifier must provide apply(frame)")
        self.modifiers.append(modifier)

    def remove(self, index: int) -> Modifier:
        return self.modifiers.pop(index)

    def evaluate(self, source: ParticleFrame) -> ParticleFrame:
        result = source
        for modifier in self.modifiers:
            result = modifier.apply(result)
        return result
