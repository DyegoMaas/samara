"""Run the ground circuit separately from the archived flight campaign."""
import csv
from itertools import product
from pathlib import Path
from subprocess import run

root = Path(__file__).resolve().parent
jobs = [
    f"scenario=20 load={load} skid={radius} ramp={ramp}"
    for load, radius, ramp in product((.109, .05, 0), (.06, .085, .11), (.8, 1.8, 3))
]
jobs.extend(
    f"scenario=20 load={load} {change}"
    for load, change in product((.109, .05), ("dt=.0005", "dt=.002", "imbalance=-.003", "imbalance=.003"))
)
result = run([root / "batch"], input="\n".join(jobs), text=True, capture_output=True, check=True)
rows = list(csv.DictReader(result.stdout.splitlines()))
assert len(rows) == len(jobs)
columns = ("weight skid ramp dt imbalance seed end time landings liftOff maxImpact maxCompression "
           "peakLoad minClearance worstLean dr camRms camMax").split()
with (root / "ground.csv").open("w", newline="") as stream:
    writer = csv.DictWriter(stream, columns, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
print(len(rows), "circuits,", sum(row["landings"] == "2" for row in rows), "completed both landings")
