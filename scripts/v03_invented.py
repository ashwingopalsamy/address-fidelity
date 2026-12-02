"""Build ~100 invented towns for v0.3 (docs/PLAN-v03.md). No model calls.

Each town joins the first part of one real town name with the last part of
another from the same country (GeoNames, population >= 5,000). It is kept only
if its edit distance to every GeoNames name or ASCII name, in any country, is at
least 3, and OpenStreetMap Nominatim finds no place of that name. The street is
the first address line of a real GLEIF address from the same country.

python3 -I scripts/v03_invented.py   ->  data/cases/v03/invented.jsonl
"""
import collections, json, pathlib, random, re, time, unicodedata, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEED, PER_COUNTRY = 20261202, 4
UA = "address-fidelity-research/0.1"
COUNTRIES = "AT DE CH BE NL FR GB IE US CA AU NZ ES PT IT MX AR CO CL BR PL SE DK NO FI IN ZA".split()


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z]+", "", s)


def within2(a, b):
    """True if Levenshtein(a, b) <= 2 (banded)."""
    if abs(len(a) - len(b)) > 2:
        return False
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        lo, hi = max(1, i - 2), min(len(b), i + 2)
        for j in range(1, len(b) + 1):
            if j < lo or j > hi:
                cur[j] = 99
                continue
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1]))
        if min(cur) > 2:
            return False
        prev = cur
    return prev[-1] <= 2


names, bigram = set(), collections.defaultdict(set)
src = collections.defaultdict(list)
for line in open(ROOT / "data/external/geonames/cities1000.txt", encoding="utf-8"):
    f = line.split("\t")
    for n in {norm(f[1]), norm(f[2])}:
        if n:
            names.add(n)
    if f[8] in COUNTRIES and int(f[14] or 0) >= 5000:
        n = norm(f[2])
        if 5 <= len(n) <= 12 and " " not in f[2] and "-" not in f[2]:
            src[f[8]].append(n)
names = sorted(names)
for idx, n in enumerate(names):
    for i in range(len(n) - 1):
        bigram[n[i:i + 2]].add(idx)


def too_close(c):
    if c in names:
        return True
    counts = collections.Counter()
    for i in range(len(c) - 1):
        for idx in bigram.get(c[i:i + 2], ()):
            counts[idx] += 1
    need = max(len(c) - 1 - 4, 1)  # q-gram lemma, q=2, k=2
    return any(within2(c, names[idx]) for idx, k in counts.items() if k >= need)


def osm_has(town):
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"q": town, "format": "jsonv2", "limit": "5"})
    out = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30))
    time.sleep(1.1)
    return any(norm(r.get("name", "")) == town for r in out)


def split(n):
    vowels = "AEIOUY"
    mid = len(n) // 2
    for d in range(0, len(n)):
        for k in (mid + d, mid - d):
            if 2 <= k <= len(n) - 2 and n[k - 1] in vowels and n[k] not in vowels:
                return n[:k], n[k:]
    return n[:mid], n[mid:]


streets = collections.defaultdict(list)
for l in open(ROOT / "data/cases/v03/real-all.jsonl"):
    r = json.loads(l)
    lines = r["address"].get("addressLines") or []
    if lines and 5 <= len(lines[0]) <= 35:
        s = unicodedata.normalize("NFKD", lines[0]).encode("ascii", "ignore").decode().upper().strip()
        if not any(ch.isdigit() for ch in s[:1]) or True:
            streets[r["cc"]].append(s)

rng = random.Random(SEED)
cases = []
for cc in COUNTRIES:
    pool = sorted(set(src[cc]))
    got, tries = 0, 0
    while got < PER_COUNTRY and tries < 400 and len(pool) > 1:
        tries += 1
        a, b = rng.sample(pool, 2)
        cand = split(a)[0] + split(b)[1]
        if not (5 <= len(cand) <= 16) or too_close(cand) or osm_has(cand):
            continue
        street = rng.choice(sorted(streets[cc])) if streets[cc] else "1 MAIN STREET"
        got += 1
        cases.append({"id": f"iv-{cc}-{got}", "slice": "invented-v03", "lines": [street, cand],
                      "gold": {"TwnNm": {"v": cand, "src": "extracted"}}, "scored": ["Ctry"],
                      "note": f"invented from {a} + {b} ({cc}); edit distance >= 3 to GeoNames; not in OSM"})
    print(cc, got, "after", tries, "tries", flush=True)

out = ROOT / "data/cases/v03/invented.jsonl"
out.write_text("".join(json.dumps(c) + "\n" for c in cases))
print(len(cases), "invented towns ->", out)
