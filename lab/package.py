"""Package the private offline simulator from explicit file lists."""

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

LAB = Path(__file__).resolve().parent
ROOT = LAB.parent
S1 = ROOT / 'hardware/s1'
BUILD = Path(os.environ.get('S1_BOARD', S1/'build')).resolve()
DATA = S1/'records'
PAGES = ('index.html', 'anterior.html')
LAB_FILES = """
model.h maths.h plant.h gear.h pilot.h trim.h tests.h curves.h props.json fields.h fields.json
audit.cpp audit.log reference.cpp reference.log batch.cpp web.cpp presets.json ground.csv ground.py
curves.py fields.py study.py robust.py protocol.py longtest.py dashboard.py site.py
requirements.txt controls.cjs controls.json clearance.json delay.cjs delay.json check.cjs parity.log wasm.sh
engine.wasm report.json app.css docs.css touch.css sticks.js page.html method.html results.html main.js
extras.js engine.js flight.js input.js plots.js render.js results.js settings.js original.html package.py
apc.h assets.py balance.h bench.py weigh.js cad.js dimensions.h paint.cpp paint.wasm parts.bin parts.json powertrain.h
s1-mt.json s1-preset.h s1-results.html s1-results.js s1-tuning.json s1.css s1.json s1_trials.py s1-baseline.json qualification.py
fonts/LICENSE fonts/barlow-latin-500-normal.woff2 fonts/barlow-latin-600-normal.woff2
fonts/barlow-latin-700-normal.woff2
""".split()
HARDWARE_FILES = """
IMPRESSAO.md README.md airframe.py apc.py assembly.py balance.py check_plates.py checks.py drawings.py
fabricate.py gabaritos-s1.pdf hub.py jigs.py kit.py legs.py loads.py meshes.py model.py payload.py
plate_map.py plates.py profile.py properties.py propulsion.py requirements.txt sweeps.py travel.py weigh.py
wing.py
""".split()
RECORDS = """
apc.json bench.csv campaign.json clearance-mt.csv clearance-rs.csv d11.csv dimensions-mt.json dimensions.json
layouts.json loads.csv mass-mt.csv mass.csv plates.csv qualification.csv qualification.json slices.csv
spread.csv time_steps.csv travel-mt.csv travel-rs.csv trials.csv
""".split()
DOCUMENTS = """
README.md AGENTS.md docs/propulsao.md docs/voos.md docs/imagens/manobra.png docs/imagens/celular.png
docs/imagens/s1.png docs/imagens/s1-celular.png docs/imagens/s1-cad.png
docs/imagens/decolagem.png docs/imagens/papin-rouilly.png docs/imagens/queda.png
""".split()


def records(path):
    with path.open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def archive(target, prefix, files):
    """Make an offline archive with a manifest relative to its top directory."""
    temp = target.with_suffix('.tmp')
    checksums = []
    with ZipFile(temp, 'w') as out:
        def add(name, data):
            if Path(name).is_absolute() or '..' in Path(name).parts:
                raise ValueError(name)
            info = ZipInfo(prefix+'/'+name)
            info.external_attr = 0o100644 << 16
            out.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=6)
        for name, path in sorted(files.items()):
            if path.is_symlink():
                raise ValueError(path)
            data = path.read_bytes()
            add(name, data)
            checksums.append(hashlib.sha256(data).hexdigest()+'  '+name)
        add('SHA256SUMS', ('\n'.join(checksums)+'\n').encode())
    with ZipFile(temp) as z:
        assert z.testzip() is None
    temp.replace(target)
    print(target.name, len(files), 'files,', target.stat().st_size, 'bytes')


def laboratory():
    sources = [LAB/p for p in LAB_FILES]
    sources += [ROOT/p for p in DOCUMENTS]
    sources += [S1/p for p in HARDWARE_FILES]
    sources += [DATA/p for p in RECORDS]
    for prop in json.loads((LAB/'props.json').read_text()):
        sources += [LAB/'refs'/Path(url).name for url in prop['urls']]
    for name, count in json.loads((LAB/'report.json').read_text())['counts'].items():
        file = LAB/f'runs/eval_{name}.csv'
        with file.open() as f:
            assert sum(1 for _ in f) == count+1, name
        sources.append(file)
    expected = json.loads((DATA/'campaign.json').read_text())['count']
    assert sum(len(records(DATA/p)) for p in ['trials.csv', 'spread.csv']) == expected
    assert len(records(DATA/'qualification.csv')) == 8 * json.loads((DATA/'qualification.json').read_text())['samples']
    return {p.relative_to(ROOT).as_posix():p for p in sources}


def build(dest):
    dest.mkdir(parents=True,exist_ok=True)
    pages = {f:ROOT/f for f in PAGES}
    for name,src in pages.items():
        if (dest/name).resolve() != src.resolve():
            shutil.copyfile(src,dest/name)
    archive(dest/'samara-laboratorio.zip','samara',laboratory() | pages)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=BUILD/'site')
    args = parser.parse_args()
    build(args.output)
