"""Build S1 hardware from the same solids used for mass accounting and printing."""

import csv
from kit import Kit, RECORDS
from hub import upper_assembly, spindle
from payload import payload
from wing import wing
from propulsion import motor
from balance import fit_balance
from legs import landing


def assembly(sliced=True,economy=False):
    weights={}
    if sliced and (RECORDS/'slices.csv').is_file():
        with (RECORDS/'slices.csv').open() as f:
            weights={row['code']:float(row['grams'])for row in csv.DictReader(f)}
    kit=Kit(weights)
    wing(kit)
    motor(kit,economy)
    kit.economy=economy
    upper_assembly(kit)
    spindle(kit)
    landing(kit)
    fit_balance(kit)
    payload(kit)
    return kit
