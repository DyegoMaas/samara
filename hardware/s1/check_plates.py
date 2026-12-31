"""Open each multi-part job in PrusaSlicer and compare its mass to the sum of individually sliced pieces."""

from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import csv
import re
from subprocess import run

from weigh import SLICER, OUT, SETTINGS, CACHE, TABLE


def read(file):
    with file.open(encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def check(file):
    work=(CACHE/file.stem)
    work.mkdir(parents=True, exist_ok=True)
    parts=Counter(r['part'] for r in read(file.parent/'layout.csv') if r['plate']==file.stem)
    budget={r['code']:float(r['with_support_g']) for r in read(TABLE)}
    total=sum(n*budget.get(code,0) for code,n in parts.items())
    data=run([SLICER,'--info',str(file)],capture_output=True,text=True,check=True).stdout
    assert 'manifold = no' not in data, file
    assert sum(map(int,re.findall(r'number_of_parts\s*=\s*(\d+)',data)))==sum(parts.values()),file
    gcode=work/'verification.gcode'
    supports=['--support-material','--support-material-threshold','50'] if 'suportes' in file.name else ['--no-support-material']
    cmd=[SLICER,'--datadir',str(work/'profiles'),*SETTINGS,*supports,'--output',str(gcode),str(file)]
    run(cmd,check=True,cwd=work,capture_output=True)
    text=gcode.read_text()
    paths=re.findall(r'^G1 X([0-9.-]+) Y([0-9.-]+) .*E[0-9.-]+',text,re.M)
    assert paths and all(0<float(x)<220 and 0<float(y)<220 for x,y in paths)
    grams=float(re.search(r'^; filament used \[g\]\s*=\s*([0-9.]+)',text,re.M)[1])
    time=re.search(r'^; estimated printing time \(normal mode\)\s*=\s*(.+)',text,re.M)[1].strip()
    if total:
        assert abs(grams/total-1)<.025, (file.stem, grams, total)
    print(file.name,sum(parts.values()),grams,time,flush=True)
    return [file.stem,sum(parts.values()),grams,time,bool('suportes' in file.name)]


if __name__=='__main__':
    directory=OUT/'mesas'
    jobs=sorted({directory/(row['plate']+'.3mf') for row in read(directory/'layout.csv')})
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows=list(pool.map(check,jobs))
    with (directory/'fatiamento.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['plate','count','grams','duration','supports'])
        w.writerows(rows)
