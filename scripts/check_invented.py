"""Check that streets and towns marked "invented" do not exist, using the public
OpenStreetMap Nominatim search (1 request per second, per its usage policy).

Run: python3 -I scripts/check_invented.py
A hit is printed as FOUND and must be resolved before release: rename the
invented value in scripts/handbuilt.py or relabel the case.
"""
import json, pathlib, re, time, unicodedata, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = "address-fidelity-benchmark-check/0.1"


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9]+", " ", s).strip()


def search(params):
    params = {**params, "format": "jsonv2", "limit": "10", "addressdetails": "1"}
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    time.sleep(1.1)
    return out


def town_hits(town):
    hits = []
    for r in search({"q": town}):
        a = r.get("address", {})
        names = {r.get("name", "")} | {a.get(k, "") for k in ("city", "town", "village", "hamlet", "suburb", "municipality")}
        if norm(town) in {norm(n) for n in names if n}:
            hits.append(f'{r.get("display_name")} [{a.get("country_code", "?").upper()}]')
    return hits


def street_hits(street, town):
    hits = []
    for r in search({"street": street, "city": town}):
        a = r.get("address", {})
        road = a.get("road") or r.get("name", "")
        if norm(road) == norm(street) or norm(street) in norm(road):
            hits.append(r.get("display_name"))
    return hits


cases = [json.loads(l) for l in (ROOT / "data/cases/handbuilt.jsonl").read_text().splitlines() if l.strip()]
towns, streets = {}, {}
for c in cases:
    note = c.get("note", "")
    if "invented" not in note:
        continue
    g = c["gold"]
    if note.startswith("street invented"):
        streets.setdefault((g["StrtNm"]["v"], g["TwnNm"]["v"]), []).append(c["id"])
    if note.startswith("town invented") or "invented town" in note:
        towns.setdefault(g["TwnNm"]["v"], []).append(c["id"])

found = 0
for town, ids in sorted(towns.items()):
    hits = town_hits(town)
    found += bool(hits)
    print(("FOUND " if hits else "ok    ") + f"town   {town} ({', '.join(ids)})" + "".join(f"\n         {h}" for h in hits[:3]))
for (street, town), ids in sorted(streets.items()):
    hits = street_hits(street, town)
    found += bool(hits)
    print(("FOUND " if hits else "ok    ") + f"street {street}, {town} ({', '.join(ids)})" + "".join(f"\n         {h}" for h in hits[:3]))
print(f"\n{found} of {len(towns) + len(streets)} invented names found in OpenStreetMap")
