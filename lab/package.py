"""Package the offline simulator and bench kit from explicit file lists."""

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
PAGES = ('index.html', 'anterior.html', 'manual.html', 'projeto.html')
SCHEMATICS = ['Samara.kicad_sym', 'sym-lib-table'] + [
    f'samara-{name}.{extension}' for name in ['rotor', 'modulo']
    for extension in ['kicad_sch', 'kicad_pro', 'pdf', 'rpt']]
LAB_FILES = """
model.h maths.h plant.h gear.h pilot.h trim.h tests.h curves.h props.json fields.h fields.json
audit.cpp audit.log reference.cpp reference.log batch.cpp web.cpp presets.json ground.csv ground.py
curves.py fields.py study.py robust.py protocol.py longtest.py dashboard.py site.py
requirements.txt controls.cjs controls.json clearance.json delay.cjs delay.json check.cjs parity.log wasm.sh
engine.wasm report.json app.css docs.css touch.css sticks.js page.html method.html results.html main.js
extras.js engine.js flight.js input.js plots.js render.js results.js settings.js original.html package.py
h1.h assets.py balance.h bench.py weigh.js cad.js surface.js dimensions.h paint.cpp paint.wasm parts.bin parts.json powertrain.h
s1-mt.json s1-preset.h s1-results.html s1-results.js s1-tuning.json s1.css s1.json s1_trials.py s1-baseline.json qualification.py
fonts/LICENSE fonts/barlow-latin-500-normal.woff2 fonts/barlow-latin-600-normal.woff2
fonts/barlow-latin-700-normal.woff2
""".split()
HARDWARE_FILES = """
README.md requirements.txt manual.html manual.css manual.js handbook.py inspector.html inspector.css
bom.py cards.js cards.css cards.py adapters.py board.py lands.py fill.py
inspector.js pattern.js viewer.py airframe.py assembly.py balance.py bemt.py blade.py check_plates.py checks.py design_prop.py drawings.py foil.py h1.py
electrical_test.py fabricate.py harness.py hub.py jigs.py kit.py legs.py loads.py meshes.py model.py plate_map.py
payload.py plates.py profile.py properties.py propulsion.py schematics.py sweeps.py travel.py weigh.py wing.py
wiring.py bancada-s1.csv gabaritos-s1.pdf
""".split()
RECORDS = """
h1.json h1-design.json polars.npz gear.csv campaign.json bench.csv time_steps.csv bom.csv catalog.json clearance-mt.csv clearance-rs.csv dimensions-mt.json dimensions.json
cards.csv cards.json mounts.csv contacts.csv solder.csv electrical.csv loads.csv layouts.json locations.csv looms.csv mass-mt.csv mass.csv materials.csv plates.csv power.csv
slices.csv spread.csv supply.json trials.csv wires.csv travel-rs.csv travel-mt.csv qualification.json qualification.csv
""".split()
DOCUMENTS = """
README.md AGENTS.md LICENSE TERCEIROS.md docs/pilotagem.md docs/samara-02.md docs/propulsao.md docs/voos.md docs/imagens/manobra.png docs/imagens/celular.png
docs/imagens/s1.png docs/imagens/s1-celular.png docs/imagens/s1-cad.png
docs/imagens/decolagem.png docs/imagens/missao.gif docs/imagens/queda.png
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


def circuit_files():
    for name in SCHEMATICS:
        yield name
    for row in records(DATA/'power.csv'):
        yield 'spice/'+row['test']+'.cir'
    cards=json.loads((DATA/'cards.json').read_text())
    for key in cards:
        yield f'placas/{key}/fp-lib-table'
        for ext in ('kicad_pcb','kicad_pro','rpt','csv'):
            yield f'placas/{key}/{key}.{ext}'
    for pattern in sorted({c['land'] for board in cards.values() for c in board['parts'].values()}):
        yield f'placas/Samara.pretty/{pattern}.kicad_mod'


def sync_sources():
    """Copy the edited drawing outputs and the validated circuit set into the checkout."""
    for file in circuit_files():
        dst = S1/'eletrica'/file
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(BUILD/'eletrica'/file, dst)
    shutil.copyfile(BUILD/'output/pdf/gabaritos-s1.pdf', S1/'gabaritos-s1.pdf')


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


def electrical():
    return {f:S1/'eletrica'/f for f in circuit_files()}


def printed():
    parts = BUILD/'impressao'
    tools = BUILD/'mesas'
    files = {'STL/mesa.csv':parts/'mesa.csv', 'mesas/layout.csv':tools/'layout.csv',
             'mesas/fatiamento.csv':tools/'fatiamento.csv', 'gabaritos-s1.pdf':S1/'gabaritos-s1.pdf',
             'bancada-s1.csv':S1/'bancada-s1.csv', 'LEIA-ME.md':S1/'IMPRESSAO.md'}
    for row in records(parts/'mesa.csv'):
        name = row['code']+'.stl'
        assert hashlib.sha256((parts/name).read_bytes()).hexdigest() == row['sha256']
        files['STL/'+name] = parts/name
    assert 'STL/H1.stl' not in files
    for name in ('S1-H1.step','S1-H1.stl'):
        files['helice-PA12/'+name] = BUILD/'helice-PA12'/name
    for ix in range(1,6):
        files[f'gabaritos/Q{ix}.stl'] = tools/f'Q{ix}.stl'
    assert records(tools/'fatiamento.csv') == records(DATA/'plates.csv')
    for row in records(DATA/'plates.csv'):
        name = row['plate']+'.3mf'
        files['mesas/'+name] = tools/name
    for key in ('materials','mass','mass-mt','slices'):
        files[key+'.csv'] = DATA/(key+'.csv')
    return files


def build(dest):
    needed = [BUILD/'cad/samara-s1-rs.step', BUILD/'cad/samara-s1-mt.step',
              BUILD/'impressao/mesa.csv', BUILD/'mesas/fatiamento.csv']
    missing = [str(p) for p in needed if not p.is_file()]
    if missing:
        raise SystemExit('Rebuild the CAD and the plates first, see hardware/s1/README.md. Missing: '+', '.join(missing))
    dest.mkdir(parents=True,exist_ok=True)
    pages = {f:ROOT/f for f in PAGES}
    exports = {f:S1/f for f in ('gabaritos-s1.pdf','bancada-s1.csv')}
    circuits = electrical()
    for variant in ('rs','mt'):
        name = f'samara-s1-{variant}.step'
        exports[name] = BUILD/'cad'/name
    exports.update({key:src for key,src in circuits.items() if key.endswith('.pdf')})
    for name,src in (pages|exports).items():
        if (dest/name).resolve() != src.resolve():
            shutil.copyfile(src,dest/name)
    wiring = ['bom','wires','power','electrical','locations','looms','cards','mounts','contacts','solder']
    archive(dest/'samara-eletrica.zip','eletrica',
            circuits | {f+'.csv':DATA/(f+'.csv') for f in wiring} | {'LEIA-ME.md':S1/'ELETRICA.md'})
    archive(dest/'impressao-s1.zip','impressao',printed())
    files = laboratory() | pages | exports
    for name in ('impressao-s1.zip','samara-eletrica.zip'):
        files[name] = dest/name
    files.update({'hardware/s1/eletrica/'+k:v for k,v in circuits.items()})
    files.update({'hardware/s1/'+k:S1/k for k in ('ELETRICA.md','IMPRESSAO.md')})
    archive(dest/'samara-s1.zip','samara',files)
    shutil.copyfile(dest/'samara-s1.zip',dest/'samara-laboratorio.zip')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=BUILD/'site')
    parser.add_argument('--sync-drawings',action='store_true')
    args = parser.parse_args()
    if args.sync_drawings:
        sync_sources()
    build(args.output)
