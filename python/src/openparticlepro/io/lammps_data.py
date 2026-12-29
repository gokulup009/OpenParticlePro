from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import numpy as np


@dataclass(frozen=True)
class LammpsTopology:
    """Atom IDs/types and bond endpoint IDs read from a LAMMPS data file."""
    atom_ids: np.ndarray
    atom_types: np.ndarray
    bonds: np.ndarray

    def __post_init__(self):
        ids = np.asarray(self.atom_ids, dtype=np.int64).reshape(-1).copy()
        types = np.asarray(self.atom_types, dtype=np.int64).reshape(-1).copy()
        bonds = np.asarray(self.bonds, dtype=np.int64).reshape((-1, 2)).copy()
        if len(ids) != len(types):
            raise ValueError("Atom ID and type counts differ")
        if len(np.unique(ids)) != len(ids):
            raise ValueError("Duplicate atom IDs in LAMMPS data file")
        ids.setflags(write=False); types.setflags(write=False); bonds.setflags(write=False)
        object.__setattr__(self, "atom_ids", ids)
        object.__setattr__(self, "atom_types", types)
        object.__setattr__(self, "bonds", bonds)


class LammpsDataTopologyReader:
    """Read Atoms and Bonds sections from a text LAMMPS data file.

    Supports common atomic, charge, molecular, bond, angle and full atom styles.
    Coordinates and other topology sections are intentionally ignored.
    """
    _TYPE_COLUMN = {"atomic": 1, "charge": 1, "molecular": 2,
                    "bond": 2, "angle": 2, "full": 2}

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def read(self) -> LammpsTopology:
        section = None
        atom_style = None
        atom_ids, atom_types, bonds = [], [], []
        with self.path.open("rt", encoding="utf-8") as stream:
            for line_no, raw in enumerate(stream, 1):
                line = raw.split("#", 1)[0].strip()
                if not line:
                    if raw.lstrip().startswith("Atoms"):
                        comment = raw.split("#", 1)[1].strip().lower() if "#" in raw else ""
                        atom_style = comment.split()[0] if comment else None
                    continue
                head = line.split()[0]
                if head in {"Atoms", "Bonds", "Angles", "Dihedrals", "Impropers",
                            "Masses", "Pair", "Velocities", "Ellipsoids", "Lines",
                            "Triangles", "Bodies"}:
                    section = head
                    if head == "Atoms":
                        comment = raw.split("#", 1)[1].strip().lower() if "#" in raw else ""
                        atom_style = comment.split()[0] if comment else atom_style
                    continue
                if section == "Atoms":
                    fields = line.split()
                    if atom_style not in self._TYPE_COLUMN:
                        raise ValueError(
                            f"{self.path}:{line_no}: cannot determine Atoms style; "
                            "add a section comment such as 'Atoms # atomic' or 'Atoms # full'"
                        )
                    type_col = self._TYPE_COLUMN[atom_style]
                    if len(fields) <= type_col:
                        raise ValueError(f"{self.path}:{line_no}: malformed Atoms row for {atom_style} style")
                    atom_ids.append(int(fields[0]))
                    atom_types.append(int(fields[type_col]))
                elif section == "Bonds":
                    fields = line.split()
                    if len(fields) < 4:
                        raise ValueError(f"{self.path}:{line_no}: malformed Bonds row")
                    bonds.append((int(fields[2]), int(fields[3])))
        if not atom_ids:
            raise ValueError(f"{self.path}: no Atoms section or no atom records found")
        if not bonds:
            raise ValueError(f"{self.path}: no Bonds records found")
        return LammpsTopology(atom_ids, atom_types, bonds)
