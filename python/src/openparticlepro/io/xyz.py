from __future__ import annotations
from pathlib import Path
import shlex
import numpy as np
from openparticlepro.data import ParticleFrame, SimulationCell

class XYZReader:
    """Multi-frame XYZ reader; supports common extended-XYZ Lattice/Properties metadata."""
    def __init__(self, path: str | Path): self.path = Path(path)

    def __iter__(self):
        with self.path.open("rt", encoding="utf-8", errors="strict") as stream:
            frame_index = 0
            while True:
                line = stream.readline()
                if not line: break
                if not line.strip(): continue
                try: count = int(line.strip())
                except ValueError as exc: raise ValueError(f"{self.path}: expected atom count, got {line.strip()!r}") from exc
                if count < 0: raise ValueError("Negative XYZ atom count")
                comment = stream.readline()
                if not comment: raise ValueError(f"{self.path}: missing XYZ comment line")
                frame = self._read_atoms(stream, count, comment.strip())
                frame_index += 1
                yield frame
            if frame_index == 0: raise ValueError(f"{self.path}: no XYZ frames found")

    def _read_atoms(self, stream, count, comment):
        meta = {}
        for token in shlex.split(comment):
            if "=" in token:
                k,v = token.split("=",1); meta[k] = v
        schema = None
        if "Properties" in meta:
            bits = meta["Properties"].split(":")
            if len(bits) % 3: raise ValueError("Invalid extxyz Properties schema")
            schema=[]
            for i in range(0,len(bits),3): schema.append((bits[i],bits[i+1],int(bits[i+2])))
        rows=[]
        for i in range(count):
            line=stream.readline()
            if not line: raise ValueError(f"{self.path}: truncated XYZ frame at atom {i+1}/{count}")
            rows.append(line.split())
        if schema is None:
            if count and len(rows[0]) < 4: raise ValueError("XYZ atom rows need species and x y z")
            names=[("species","S",1),("pos","R",3)]
        else: names=schema
        expected=sum(n for _,_,n in names)
        if any(len(row)!=expected for row in rows): raise ValueError(f"{self.path}: XYZ atom column count does not match Properties schema ({expected})")
        data={}; offset=0
        for name,kind,ncomp in names:
            cols=[row[offset+j] for row in rows for j in range(ncomp)]
            if kind in ("R","I","L"):
                dtype=float if kind=="R" else (int if kind=="I" else bool)
                arr=np.asarray(cols,dtype=dtype).reshape((count,ncomp))
            else: arr=np.asarray(cols,dtype=str).reshape((count,ncomp))
            data[name]=arr[:,0] if ncomp==1 else arr
            offset += ncomp
        pos_key = "pos" if "pos" in data else ("position" if "position" in data else None)
        if pos_key is None or data[pos_key].shape != (count,3): raise ValueError("XYZ schema must define a three-component pos/position field")
        positions=np.asarray(data.pop(pos_key),dtype=float)
        species=data.pop("species",None)
        ids=data.pop("id",None); types=data.pop("type",None)
        props={k:v for k,v in data.items()}
        if species is not None: props["species"]=species
        cell=None
        if "Lattice" in meta:
            vals=np.fromstring(meta["Lattice"],sep=" ")
            if vals.size!=9: raise ValueError("Extended XYZ Lattice must contain 9 numbers")
            pbc=meta.get("pbc","T T T").split()
            if len(pbc)!=3: raise ValueError("Extended XYZ pbc must contain three flags")
            cell=SimulationCell(np.zeros(3),vals.reshape((3,3)),tuple(c.lower() in ("t","true","1") for c in pbc))
        return ParticleFrame(positions,cell,ids,types,props,None,str(self.path))

    def read_all(self): return list(iter(self))
