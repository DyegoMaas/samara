"""Use the KiCad 9 system interpreter to fill copper and read the routed pad map back."""
import csv
from pathlib import Path
import sys
import pcbnew as pcb


def fill(file):
    board=pcb.LoadBoard(str(file))
    board.BuildConnectivity()
    filler=pcb.ZONE_FILLER(board)
    assert filler.Fill(board.Zones())
    pcb.SaveBoard(str(file),board)
    board=pcb.LoadBoard(str(file))
    with file.with_suffix('.csv').open('w',newline='') as out:
        writer=csv.writer(out,lineterminator='\n')
        writer.writerow(['ref','pin','net','x_mm','y_mm'])
        for item in sorted(board.GetFootprints(),key=lambda x:x.GetReference()):
            for pad in item.Pads():
                p=pad.GetPosition()
                writer.writerow([item.GetReference(),pad.GetNumber(),pad.GetNetname() or '-',
                                 round(pcb.ToMM(p.x)-80,5),round(pcb.ToMM(p.y)-60,5)])


if __name__=='__main__':
    fill(Path(sys.argv[1]))
