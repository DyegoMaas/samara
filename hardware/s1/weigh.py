"""Evaluate final and sacrificial filament separately without exporting machine instructions."""

from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import os
from pathlib import Path
import re
from subprocess import run

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get('S1_BOARD', HERE/'build'))
TABLE = HERE/'records'/'slices.csv'
DATA = OUT/'impressao'
CACHE = OUT/'checks'
SLICER=os.environ.get('SLICER','prusa-slicer')
SETTINGS = """--layer-height 0.20 --first-layer-height 0.20 --nozzle-diameter 0.4
--extrusion-width 0.45 --perimeters 3 --fill-density 100% --fill-pattern rectilinear
--top-solid-layers 3 --bottom-solid-layers 3 --skirts 0 --brim-width 0
--filament-type PETG --filament-density 1.27 --filament-diameter 1.75
--bed-shape 0x0,220x0,220x220,0x220 --center 110,110 --threads 2 --dont-arrange
--perimeter-generator arachne --export-gcode""".split()


def slice_one(row):
    code=row['code']
    src=DATA/(code+'.stl')
    assert hashlib.sha256(src.read_bytes()).hexdigest()==row['sha256']
    work=CACHE/code
    work.mkdir(parents=True,exist_ok=True)

    def calculate(with_support):
        tag='supported' if with_support else 'clean'
        gcode=work/(tag+'.gcode')
        flags=['--support-material','--support-material-threshold','50'] if with_support else ['--no-support-material']
        job=run([SLICER,'--datadir',str(work/'user'),*SETTINGS,*flags,'--output',str(gcode),str(src)],
                text=True,capture_output=True,cwd=work)
        (work/(tag+'.log')).write_text(job.stdout+job.stderr)
        job.check_returncode()
        source=gcode.read_text()
        def meta(label):
            return re.search(r'^; '+re.escape(label)+r'\s*=\s*(.+)$',source,re.M)[1].strip()
        assert source.count(';LAYER_CHANGE')>=2 and 'G1 ' in source
        assert meta('support_material')==str(int(with_support))
        moves=re.findall(r'^G1 X([0-9.-]+) Y([0-9.-]+) .*E[0-9.-]+',source,re.M)
        assert moves and all(0<float(x)<220 and 0<float(y)<220 for x,y in moves)
        return (float(meta('filament used [g]')), float(meta('filament used [mm]')),
                meta('estimated printing time (normal mode)'),source.count(';LAYER_CHANGE'))

    clean=calculate(False)
    complete=calculate(True) if int(row['support']) else clean
    print(code,clean[0],complete[0],flush=True)
    return dict(code=code,quantity=row['quantity'],grams=clean[0],with_support_g=complete[0],
                filament_mm=complete[1],duration=complete[2],layers=complete[3],support=row['support'],
                volume_mm3=row['volume_mm3'])


if __name__=='__main__':
    with (DATA/'mesa.csv').open() as stream:
        rows=list(csv.DictReader(stream))
    with ThreadPoolExecutor(max_workers=3) as jobs:
        table=list(jobs.map(slice_one,rows))
    with TABLE.open('w',newline='')as stream:
        writer=csv.DictWriter(stream,fieldnames=list(table[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(table)
    print('PETG',*(round(sum(int(row['quantity'])*row[key] for row in table),2)
                   for key in ['grams','with_support_g']))
