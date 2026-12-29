from __future__ import annotations
import argparse
from pathlib import Path
from openparticlepro.io import LammpsDumpReader, XYZReader, IndexedTrajectory
from openparticlepro.io.lammps_data import LammpsDataTopologyReader

def main(argv=None):
    parser=argparse.ArgumentParser(prog="opp",description="OpenParticlePro trajectory tools")
    sub=parser.add_subparsers(dest="command",required=True)
    inspect=sub.add_parser("inspect",help="inspect a trajectory")
    inspect.add_argument("file",type=Path); inspect.add_argument("--format",choices=("lammps","xyz"),required=True)
    view=sub.add_parser("view",help="open the desktop particle viewer")
    view.add_argument("file",type=Path); view.add_argument("--format",choices=("lammps","xyz"),required=True); view.add_argument("--topology",type=Path,help="LAMMPS data file containing Atoms and Bonds sections")
    args=parser.parse_args(argv)
    reader=LammpsDumpReader(args.file) if args.format=="lammps" else XYZReader(args.file)
    if args.command=="inspect":
        frames=reader.read_all()
        print(f"File: {args.file}\nFrames: {len(frames)}")
        for i,f in enumerate(frames):
            print(f"Frame {i}: particles={f.particle_count}, timestep={f.timestep}, properties={','.join(f.properties) or '(none)'}")
            if f.cell is not None: print(f"  origin={f.cell.origin.tolist()}\n  cell_vectors={f.cell.matrix.tolist()}\n  periodic={f.cell.periodic}")
        return 0
    from openparticlepro.gui.app import run_viewer
    trajectory=IndexedTrajectory(args.file,args.format)
    topology=LammpsDataTopologyReader(args.topology).read() if args.topology else None
    return run_viewer(trajectory,str(args.file),topology)

if __name__=="__main__": raise SystemExit(main())
