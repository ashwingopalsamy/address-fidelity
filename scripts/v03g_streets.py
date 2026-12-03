"""v0.3g street-language control (docs/PLAN-v03.md): two variants of the 108 invented towns.

nostreet:      the town line alone.
foreignstreet: the generic street of another language (fixed derangement below),
               so the street's language and the town name's source disagree.
Run: python3 -I scripts/v03g_streets.py
"""
import json

STREETS = {"de": "HAUPTSTRASSE 12", "en": "12 STATION ROAD", "es": "CALLE PRINCIPAL 12", "pt": "RUA PRINCIPAL 12",
           "nl": "KERKSTRAAT 12", "fr": "12 RUE DE LA GARE", "it": "VIA ROMA 12", "da": "KIRKEVEJ 12",
           "no": "STORGATA 12", "sv": "STORGATAN 12", "fi": "KIRKKOKATU 12", "pl": "UL. KOSCIUSZKI 12"}
LANG = {s: l for l, s in STREETS.items()}
# Each language maps to a different one; no fixed points.
SWAP = {"de": "it", "it": "fi", "fi": "pl", "pl": "nl", "nl": "es", "es": "sv", "sv": "fr", "fr": "da",
        "da": "pt", "pt": "no", "no": "en", "en": "de"}
assert all(k != v for k, v in SWAP.items()) and sorted(SWAP.values()) == sorted(SWAP)

src = [json.loads(l) for l in open("data/cases/v03/invented.jsonl")]
for variant in ("nostreet", "foreignstreet"):
    with open(f"data/cases/v03/invented-{variant}.jsonl", "w") as f:
        for c in src:
            street, town = c["lines"]
            d = dict(c, slice=f"invented-{variant}")
            if variant == "nostreet":
                d["lines"] = [town]
                d["note"] = c["note"] + "; v0.3g: street removed"
            else:
                lang = SWAP[LANG[street]]
                d["lines"] = [STREETS[lang], town]
                d["note"] = c["note"] + f"; v0.3g: street language {lang} (was {LANG[street]})"
            f.write(json.dumps(d) + "\n")
print("wrote invented-nostreet.jsonl and invented-foreignstreet.jsonl,", len(src), "towns each")
