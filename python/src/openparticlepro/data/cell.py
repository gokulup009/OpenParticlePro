from __future__ import annotations
from dataclasses import dataclass
import numpy as np

@dataclass(frozen=True)
class SimulationCell:
    """Cell vectors are rows of matrix; Cartesian = origin + fractional @ matrix."""
    origin: np.ndarray
    matrix: np.ndarray
    periodic: tuple[bool, bool, bool] = (True, True, True)

    def __post_init__(self) -> None:
        origin = np.asarray(self.origin, dtype=float).reshape(3).copy()
        matrix = np.asarray(self.matrix, dtype=float).reshape(3, 3).copy()
        if not np.all(np.isfinite(origin)) or not np.all(np.isfinite(matrix)):
            raise ValueError("Cell origin and matrix must be finite")
        if abs(float(np.linalg.det(matrix))) < 1e-14:
            raise ValueError("Simulation cell matrix is singular")
        origin.setflags(write=False); matrix.setflags(write=False)
        object.__setattr__(self, "origin", origin)
        object.__setattr__(self, "matrix", matrix)
        if len(self.periodic) != 3:
            raise ValueError("periodic must contain three flags")

    def fractional_to_cartesian(self, positions: np.ndarray) -> np.ndarray:
        return self.origin + np.asarray(positions, dtype=float) @ self.matrix

    def cartesian_to_fractional(self, positions: np.ndarray) -> np.ndarray:
        return (np.asarray(positions, dtype=float) - self.origin) @ np.linalg.inv(self.matrix)

    @classmethod
    def orthogonal(cls, lo, hi, periodic=(True, True, True)) -> "SimulationCell":
        lo = np.asarray(lo, dtype=float); hi = np.asarray(hi, dtype=float)
        return cls(lo, np.diag(hi - lo), tuple(periodic))

    @classmethod
    def restricted_triclinic(cls, lo, hi, xy, xz, yz, periodic=(True, True, True)) -> "SimulationCell":
        lo = np.asarray(lo, dtype=float); hi = np.asarray(hi, dtype=float)
        matrix = np.array([[hi[0]-lo[0], 0., 0.], [xy, hi[1]-lo[1], 0.], [xz, yz, hi[2]-lo[2]]])
        return cls(lo, matrix, tuple(periodic))
