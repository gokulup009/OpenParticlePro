from __future__ import annotations
from dataclasses import dataclass, field
import numpy as np
from .cell import SimulationCell

@dataclass(frozen=True)
class ParticleFrame:
    positions: np.ndarray
    cell: SimulationCell | None = None
    particle_ids: np.ndarray | None = None
    types: np.ndarray | None = None
    properties: dict[str, np.ndarray] = field(default_factory=dict)
    timestep: int | None = None
    source: str | None = None

    def __post_init__(self) -> None:
        pos = np.asarray(self.positions, dtype=float).reshape((-1, 3)).copy()
        if not np.all(np.isfinite(pos)):
            raise ValueError("Particle positions must be finite")
        pos.setflags(write=False); object.__setattr__(self, "positions", pos)
        n = len(pos)
        for name in ("particle_ids", "types"):
            value = getattr(self, name)
            if value is not None:
                arr = np.asarray(value).reshape(-1).copy()
                if len(arr) != n: raise ValueError(f"{name} length does not match particle count")
                arr.setflags(write=False); object.__setattr__(self, name, arr)
        clean = {}
        for key, value in self.properties.items():
            arr = np.asarray(value).copy()
            if arr.shape[0] != n: raise ValueError(f"Property {key!r} length does not match particle count")
            arr.setflags(write=False); clean[str(key)] = arr
        object.__setattr__(self, "properties", clean)

    @property
    def particle_count(self) -> int:
        return len(self.positions)
