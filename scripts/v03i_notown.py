"""v0.3i realistic unplaceable control (docs/PLAN-v03.md): real addresses with the town line dropped.

From the undisputed real addresses without postcode (data/cases/v03/real-pminus.jsonl, minus audit.json)
take the two-line ones (street line, town line), draw up to two per gold country with a fixed seed,
and keep only the street line. The gold country is kept, so answers score as right, wrong or blank.
Run: python3 -I scripts/v03i_notown.py
"""
import collections, json, random

SEED, PER_COUNTRY = 20261204, 2
audit = set(json.load(open("data/cases/v03/audit.json")))
src = [json.loads(l) for l in open("data/cases/v03/real-pminus.jsonl")]
by = collections.defaultdict(list)
for c in src:
    if len(c["lines"]) == 2 and c["id"] not in audit:
        by[c["gold"]["Ctry"]["v"]].append(c)
rng = random.Random(SEED)
out = []
for cc in sorted(by):
    for c in rng.sample(by[cc], min(PER_COUNTRY, len(by[cc]))):
        out.append(dict(c, slice="real-notown", lines=[c["lines"][0]],
                        note=c["note"] + f"; v0.3i: town line removed (was {c['lines'][1]})"))
with open("data/cases/v03/real-notown.jsonl", "w") as f:
    for c in out:
        f.write(json.dumps(c) + "\n")
print(f"wrote data/cases/v03/real-notown.jsonl: {len(out)} addresses, {len(by)} countries")
