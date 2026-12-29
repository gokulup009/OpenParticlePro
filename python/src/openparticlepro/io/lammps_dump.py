from __future__ import annotations
from pathlib import Path
import numpy as np
from openparticlepro.data import ParticleFrame, SimulationCell

class LammpsDumpReader:
    """Reader for text LAMMPS custom dumps with ITEM-based frame structure."""
    def __init__(self, path: str | Path):
        self.path = Path(path)

    def __iter__(self):
        with self.path.open("rt", encoding="utf-8", errors="strict") as stream:
            frame_index = 0
            while True:
                line = stream.readline()
                if not line: break
                if not line.strip(): continue
                if line.strip() != "ITEM: TIMESTEP":
                    raise ValueError(f"{self.path}: expected ITEM: TIMESTEP, got {line.strip()!r}")
                frame = self._read_frame(stream)
                frame_index += 1
                yield frame
            if frame_index == 0:
                raise ValueError(f"{self.path}: no LAMMPS frames found")

    def _read_frame(self, stream):
        def expect(prefix):
            line = stream.readline()
            if not line or not line.startswith(prefix):
                raise ValueError(f"{self.path}: expected {prefix!r}, got {line.strip() if line else 'EOF'!r}")
            return line.strip()
        timestep_line = stream.readline()
        if not timestep_line: raise ValueError(f"{self.path}: truncated timestep")
        timestep = int(timestep_line.strip())
        expect("ITEM: NUMBER OF ATOMS")
        count_line = stream.readline()
        if not count_line: raise ValueError(f"{self.path}: missing atom count")
        count = int(count_line.strip())
        if count < 0: raise ValueError("Negative atom count")
        box_header = expect("ITEM: BOX BOUNDS")
        header_tokens = box_header.split()[3:]
        flags = header_tokens[-3:]
        periodic = tuple(flag.startswith("p") for flag in flags)
        triclinic = all(k in box_header.split() for k in ("xy", "xz", "yz"))
        bounds = []
        for _ in range(3):
            parts = stream.readline().split()
            if len(parts) < 2: raise ValueError(f"{self.path}: malformed BOX BOUNDS row")
            bounds.append([float(v) for v in parts])
        if triclinic:
            xlb, xub, xy = bounds[0][:3]; ylb, yub, xz = bounds[1][:3]; zlo, zhi, yz = bounds[2][:3]
            xlo = xlb - min(0.0, xy, xz, xy+xz)
            xhi = xub - max(0.0, xy, xz, xy+xz)
            ylo = ylb - min(0.0, yz); yhi = yub - max(0.0, yz)
            cell = SimulationCell.restricted_triclinic([xlo,ylo,zlo],[xhi,yhi,zhi],xy,xz,yz,periodic)
        else:
            cell = SimulationCell.orthogonal([b[0] for b in bounds],[b[1] for b in bounds],periodic)
        atom_header = expect("ITEM: ATOMS")
        columns = atom_header.split()[2:]
        if not columns: raise ValueError(f"{self.path}: ITEM: ATOMS has no columns")
        raw = []
        for i in range(count):
            row = stream.readline()
            if not row: raise ValueError(f"{self.path}: truncated atom table at row {i+1}/{count}")
            values = row.split()
            if len(values) != len(columns):
                raise ValueError(f"{self.path}: atom row {i+1} has {len(values)} values; expected {len(columns)}")
            raw.append(values)
        idx = {name:i for i,name in enumerate(columns)}
        def numeric(name, dtype=float):
            return np.asarray([row[idx[name]] for row in raw], dtype=dtype)
        coordinate_sets = [("x","y","z",False),("xs","ys","zs",True),("xu","yu","zu",False),("xsu","ysu","zsu",True)]
        chosen = next((s for s in coordinate_sets if all(k in idx for k in s[:3])), None)
        if chosen is None: raise ValueError(f"{self.path}: need x/y/z, xs/ys/zs, xu/yu/zu or xsu/ysu/zsu columns")
        coords = np.column_stack([numeric(k) for k in chosen[:3]])
        if chosen[3]: coords = cell.fractional_to_cartesian(coords)
        ids = numeric("id", np.int64) if "id" in idx else None
        types = numeric("type", np.int64) if "type" in idx else None
        reserved = set(chosen[:3]) | {"id","type"}
        props = {}
        for name, j in idx.items():
            if name in reserved: continue
            try: props[name] = np.asarray([float(row[j]) for row in raw])
            except ValueError: continue
        return ParticleFrame(coords, cell, ids, types, props, timestep, str(self.path))

    def read_all(self) -> list[ParticleFrame]:
        return list(iter(self))
