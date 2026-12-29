"""Indexed, on-demand trajectory access for large text trajectories."""
from __future__ import annotations
from pathlib import Path
from typing import Literal
from .lammps_dump import LammpsDumpReader
from .xyz import XYZReader

class IndexedTrajectory:
    """Build a small frame-offset index; parse only the requested frame.

    The index stores one text-stream offset per frame, not particle arrays.
    A frame is parsed into memory only when read_frame() is called.
    """
    def __init__(self, path: str | Path, format: Literal["lammps", "xyz"]):
        self.path = Path(path)
        if format not in ("lammps", "xyz"):
            raise ValueError("format must be 'lammps' or 'xyz'")
        self.format = format
        self._offsets: list[int] = []
        self._build_index()

    @property
    def frame_count(self) -> int:
        return len(self._offsets)

    def _build_index(self) -> None:
        with self.path.open("rt", encoding="utf-8", errors="strict", newline="") as stream:
            while True:
                offset = stream.tell()
                line = stream.readline()
                if not line:
                    break
                if not line.strip():
                    continue
                if self.format == "lammps":
                    if line.strip() != "ITEM: TIMESTEP":
                        raise ValueError(f"{self.path}: expected ITEM: TIMESTEP while indexing")
                    self._skip_lammps_frame(stream)
                else:
                    try:
                        count = int(line.strip())
                    except ValueError as exc:
                        raise ValueError(f"{self.path}: expected XYZ atom count while indexing") from exc
                    if count < 0:
                        raise ValueError(f"{self.path}: negative XYZ atom count")
                    if not stream.readline():
                        raise ValueError(f"{self.path}: missing XYZ comment while indexing")
                    for atom in range(count):
                        if not stream.readline():
                            raise ValueError(f"{self.path}: truncated XYZ frame at atom {atom+1}/{count}")
                self._offsets.append(offset)
        if not self._offsets:
            raise ValueError(f"{self.path}: no {self.format} frames found")

    @staticmethod
    def _skip_lammps_frame(stream) -> None:
        def expect(prefix):
            line = stream.readline()
            if not line or not line.startswith(prefix):
                raise ValueError(f"Malformed LAMMPS frame: expected {prefix}")
            return line
        expect("ITEM: TIMESTEP")
        if not stream.readline(): raise ValueError("Truncated LAMMPS timestep")
        expect("ITEM: NUMBER OF ATOMS")
        count_line = stream.readline()
        if not count_line: raise ValueError("Missing LAMMPS atom count")
        count = int(count_line.strip())
        if count < 0: raise ValueError("Negative LAMMPS atom count")
        box_header = expect("ITEM: BOX BOUNDS")
        nbox = 3
        for _ in range(nbox):
            if not stream.readline(): raise ValueError("Truncated LAMMPS box bounds")
        expect("ITEM: ATOMS")
        for atom in range(count):
            if not stream.readline(): raise ValueError(f"Truncated LAMMPS atom table at row {atom+1}/{count}")

    def read_frame(self, index: int):
        if not isinstance(index, int) or isinstance(index, bool):
            raise TypeError("frame index must be an integer")
        if index < 0 or index >= self.frame_count:
            raise IndexError(f"frame index {index} outside [0, {self.frame_count})")
        with self.path.open("rt", encoding="utf-8", errors="strict", newline="") as stream:
            stream.seek(self._offsets[index])
            if self.format == "lammps":
                stream.readline()  # ITEM: TIMESTEP
                return LammpsDumpReader(self.path)._read_frame(stream)
            count = int(stream.readline().strip())
            comment = stream.readline().strip()
            return XYZReader(self.path)._read_atoms(stream, count, comment)

    def __len__(self) -> int:
        return self.frame_count

    def __getitem__(self, index: int):
        return self.read_frame(index)
