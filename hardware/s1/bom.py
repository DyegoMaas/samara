"""Build one purchase line per distinct SMD part or external component group."""

import csv
from collections import defaultdict
from pathlib import Path
import json
import re

DATA = Path(__file__).parent/'records'


def read(name):
    with (DATA/f'{name}.csv').open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def specification(item):
    """Remove placement labels. A common 100 nF X7R covers local bypasses on the boards."""
    value = item['value']
    if value.startswith('100 nF'):
        return '100 nF'
    if item['land'] == 'R_0603' or item['ref'] == 'C7':
        return value.split(' · ')[0]
    return value


def mounted_parts(items):
    catalog = json.loads((DATA/'catalog.json').read_text())
    groups = defaultdict(list)
    for item in items:
        groups[item['land'], specification(item)].append(item)
    for part in catalog:
        land, value = part['land'], part['value']
        group = groups.pop((land, value))
        if land == 'R_0603':
            value += ' · 1% · 0,1 W'
        if value in ('100 nF', '1 µF'):
            value += ' · 25 V · X7R'
        yield dict(boards=' / '.join(sorted({x['board'] for x in group})),
                   quantity=len(group), refs=' '.join(x['ref'] for x in group),
                   specification=value, package=land, candidate=part['part'], source=part['source'])
    assert not groups, groups


def external_parts(items):
    catalog = json.loads((DATA/'supply.json').read_text())
    groups = defaultdict(list)
    for item in items:
        matches = [x for x in catalog if item['ref'] in x['ref'].split()]
        name = ' ou '.join(x['item'] for x in matches)
        sources = ' '.join(link for x in matches for link in (x['link'],x.get('alternative')) if link)
        spec = item['value']
        if item['ref'] in ('U1', 'U5', 'S1', 'S2', 'S3'):
            spec = spec.split(' · ')[0]
        groups[spec,name,sources].append(item)
    for (value, name, links), group in groups.items():
        domains = sorted({'Rotor' if x['domain'] == 'rotor' else 'Módulo' for x in group})
        yield dict(boards=' / '.join(domains), quantity=len(group),
                   refs=' '.join(x['ref'] for x in group), specification=value, package='Externo',
                   candidate=name or value, source=links)


def build():
    circuit = {c['ref']: c for c in read('electrical')}
    mounted = sorted(read('mounts'), key=lambda r: re.sub(r'\d+',lambda m: m[0].zfill(3),r['ref']))
    for item in mounted:
        assert circuit.pop(item['ref'])['value'] == item['value']
    rows = list(mounted_parts(mounted)) + list(external_parts(circuit.values()))
    refs = [r for row in rows for r in row['refs'].split()]
    assert len(refs) == len(set(refs)) == len(read('electrical'))
    assert sum(row['quantity'] for row in rows) == len(refs)
    with (DATA/'bom.csv').open('w', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), 'purchase lines for', len(refs), 'components')


if __name__ == '__main__':
    build()
