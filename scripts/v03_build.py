"""Build the v0.3 real-address sets from GLEIF (CC0) and the GeoNames ambiguity
index (CC BY 4.0), following docs/PLAN-v03.md. No model calls.

python3 -I scripts/v03_build.py            # fetch (cached), filter, stratify, write
Outputs: data/cases/v03/real-all.jsonl (every eligible address, with stratum),
         data/cases/v03/real-pplus.jsonl, real-pminus.jsonl (model subset),
         results/v03/prevalence.md
"""
import collections, hashlib, json, pathlib, random, re, time, unicodedata, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXT = ROOT / "data/external"
OUT = ROOT / "data/cases/v03"
RES = ROOT / "results/v03"
SEED = 20261202
COUNTRIES = "AT DE CH LU BE NL FR GB IE US CA AU NZ ES PT IT MX AR CO CL BR PL SE DK NO FI IN ZA".split()
PAGES, PAGE_SIZE = 4, 50
SUBSET = {"unknown": 90, "misleading": 90, "ambiguous": 90, "dominant": 60, "unique": 60}
UA = "address-fidelity-research/0.1"

# Country names (English and local) and demonyms that would leak the country.
LEAK = {
    "AT": "AUSTRIA OSTERREICH OESTERREICH AUSTRIAN OSTERREICHISCH", "DE": "GERMANY DEUTSCHLAND GERMAN DEUTSCH DEUTSCHE",
    "CH": "SWITZERLAND SCHWEIZ SUISSE SVIZZERA SWISS SCHWEIZER", "LU": "LUXEMBOURG LUXEMBURG LETZEBUERG",
    "BE": "BELGIUM BELGIQUE BELGIE BELGIEN BELGIAN", "NL": "NETHERLANDS NEDERLAND HOLLAND DUTCH",
    "FR": "FRANCE FRENCH FRANCAIS FRANCAISE", "GB": "UNITED KINGDOM GREAT BRITAIN ENGLAND SCOTLAND WALES BRITISH UK",
    "IE": "IRELAND EIRE IRISH", "US": "UNITED STATES USA AMERICA AMERICAN", "CA": "CANADA CANADIAN",
    "AU": "AUSTRALIA AUSTRALIAN", "NZ": "NEW ZEALAND", "ES": "SPAIN ESPANA SPANISH", "PT": "PORTUGAL PORTUGUESE",
    "IT": "ITALY ITALIA ITALIAN", "MX": "MEXICO MEXICANO MEXICAN", "AR": "ARGENTINA ARGENTINE",
    "CO": "COLOMBIA COLOMBIAN", "CL": "CHILE CHILEAN", "BR": "BRAZIL BRASIL BRAZILIAN", "PL": "POLAND POLSKA POLISH",
    "SE": "SWEDEN SVERIGE SWEDISH", "DK": "DENMARK DANMARK DANISH", "NO": "NORWAY NORGE NORWEGIAN",
    "FI": "FINLAND SUOMI FINNISH", "IN": "INDIA INDIAN BHARAT", "ZA": "SOUTH AFRICA",
}
# Legal-form tokens in address lines (c/o lines) hint at the country.
LEGAL = set("GMBH AG KG OHG UG LTD LLC LLP INC CORP PLC SA SAS SARL SRL SPA BV NV AB AS ASA OY OYJ APS PTY PVT LTDA SL SCA SE KGAA".split())


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9]+", " ", s).strip()


def town_key(city):
    c = re.sub(r"\(.*?\)", " ", city or "")
    c = c.split(",")[0]
    return norm(c)


def latin(s):
    return all(ord(ch) < 0x250 or not ch.isalpha() for ch in s)


def geonames_index():
    own = collections.defaultdict(dict)   # key -> {cc: maxpop} via name/ascii/alternates
    main = collections.defaultdict(dict)  # key -> {cc: maxpop} via name/ascii only
    for line in open(EXT / "geonames/cities1000.txt", encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        cc, pop = f[8], int(f[14] or 0)
        names = {norm(f[1]), norm(f[2])}
        for k in names:
            if k:
                main[k][cc] = max(main[k].get(cc, 0), pop)
                own[k][cc] = max(own[k].get(cc, 0), pop)
        for a in f[3].split(","):
            k = norm(a)
            if k:
                own[k][cc] = max(own[k].get(cc, 0), pop)
    return own, main


def stratum(key, cc, own, main):
    pop_own = own.get(key, {}).get(cc)
    others = {c: p for c, p in main.get(key, {}).items() if c != cc}
    if pop_own is None:
        return "misleading" if others else "unknown"
    if not others:
        return "unique"
    return "dominant" if max(others.values()) < 0.1 * max(pop_own, 1) else "ambiguous"


def fetch(cc):
    cache = EXT / "gleif" / f"{cc}.json"
    if cache.exists():
        return json.loads(cache.read_text())
    cache.parent.mkdir(parents=True, exist_ok=True)
    url = f"https://api.gleif.org/api/v1/lei-records?page%5Bsize%5D=1&filter%5Bentity.legalAddress.country%5D={cc}"
    total = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60))["meta"]["pagination"]["total"]
    rng = random.Random(f"{SEED}-{cc}")
    # The API serves only the first 10,000 results of a query, so draw one random
    # page from each of four orderings unrelated to location.
    reachable = max(min(total, 10000) // PAGE_SIZE, 1)
    sorts = ["entity.legalName", "-entity.legalName", "lei", "-lei"][:PAGES]
    pages = [(srt, rng.randint(1, reachable)) for srt in sorts]
    recs = []
    for srt, p in pages:
        url = (f"https://api.gleif.org/api/v1/lei-records?page%5Bsize%5D={PAGE_SIZE}&page%5Bnumber%5D={p}"
               f"&sort={srt}&filter%5Bentity.legalAddress.country%5D={cc}")
        d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60))
        for r in d["data"]:
            e = r["attributes"]["entity"]
            recs.append({"lei": r["id"], "category": e.get("category"), "address": e["legalAddress"], "page": f"{srt}:{p}"})
        time.sleep(1.2)
    cache.write_text(json.dumps({"total": total, "pages": pages, "records": recs}))
    return json.loads(cache.read_text())


def wrap(text, width=35):
    out, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + (1 if cur else 0) <= width:
            cur = f"{cur} {w}".strip()
        else:
            out.append(cur)
            cur = w[:width]
    if cur:
        out.append(cur)
    return out


def render(a, with_postcode):
    lines = []
    for l in a.get("addressLines") or []:
        lines += wrap(norm_keep(l))
    city = norm_keep(a.get("city") or "")
    pc = norm_keep(a.get("postalCode") or "")
    lines += wrap(f"{pc} {city}".strip() if with_postcode and pc else city)
    return lines


def norm_keep(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()
    return re.sub(r"\s+", " ", s).strip()


def excluded(rec, cc):
    a = rec["address"]
    if rec["category"] == "SOLE_PROPRIETOR":
        return "sole proprietor"
    if norm(a.get("city") or "") in ("", "N A", "NA", "NONE", "UNKNOWN", "X"):
        return "no city"
    text = " ".join((a.get("addressLines") or []) + [a.get("city") or "", a.get("postalCode") or ""])
    if not latin(text):
        return "non-Latin"
    toks = norm(text).split()
    if cc in toks or (cc == "GB" and "UK" in toks):
        return "country code in text"
    t = " " + norm(text) + " "
    if any(" " + w + " " in t for w in [LEAK[cc]] + LEAK[cc].split() if len(w) > 2):
        return "country name in text"
    if any(w in LEGAL for w in toks):
        return "legal form in text"
    if len(render(a, True)) > 4:
        return "longer than 4x35"
    return None


def main():
    own, main_ = geonames_index()
    OUT.mkdir(parents=True, exist_ok=True)
    RES.mkdir(parents=True, exist_ok=True)
    allrows, excl = [], collections.Counter()
    for cc in COUNTRIES:
        d = fetch(cc)
        for rec in d["records"]:
            why = excluded(rec, cc)
            if why:
                excl[why] += 1
                continue
            a = rec["address"]
            allrows.append({"lei": rec["lei"], "cc": cc, "stratum": stratum(town_key(a["city"]), cc, own, main_),
                            "has_postcode": bool((a.get("postalCode") or "").strip()), "address": a})
    # Privacy: drop Australian and New Zealand trust records whose address has no
    # business marker (likely a home), after the model subset is drawn, so the
    # subset is otherwise unchanged. List: data/external/excluded-residential.json
    # (made with the GLEIF legal names; rule in the v0.3 note). The list stays
    # local in data/external/: LEIs are public, so even hashes would reveal them.
    private = set(json.load(open(EXT / "excluded-residential.json")))
    is_private = lambda lei: hashlib.sha256(lei.encode()).hexdigest() in private
    rng = random.Random(SEED)
    subset = []
    for s, k in SUBSET.items():
        pool = sorted((r for r in allrows if r["stratum"] == s and r["has_postcode"]), key=lambda r: r["lei"])
        subset += rng.sample(pool, min(k, len(pool)))
    subset = [r for r in subset if not is_private(r["lei"])]
    excl["possible home address (AU/NZ trust)"] = sum(is_private(r["lei"]) for r in allrows)
    allrows = [r for r in allrows if not is_private(r["lei"])]
    with open(OUT / "real-all.jsonl", "w") as f:
        for r in allrows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # Prevalence table (no model calls), on distinct addresses: fund families
    # often share one registered address.
    def addr_key(r):
        a = r["address"]
        return (tuple(norm(x) for x in a.get("addressLines") or []), norm(a.get("postalCode") or ""), norm(a.get("city") or ""), r["cc"])
    distinct = list({addr_key(r): r for r in allrows}.values())
    by = collections.Counter(r["stratum"] for r in distinct)
    byc = collections.defaultdict(collections.Counter)
    for r in distinct:
        byc[r["cc"]][r["stratum"]] += 1
    S = ["unique", "dominant", "ambiguous", "misleading", "unknown"]
    with open(RES / "prevalence.md", "w") as f:
        f.write(f"# Town ambiguity in sampled GLEIF legal addresses\n\n{len(allrows)} eligible records, {len(distinct)} distinct addresses (shares below are of distinct addresses); excluded: {dict(excl)}\n\n")
        f.write("| stratum | n | share |\n|---|---|---|\n")
        for s in S:
            f.write(f"| {s} | {by[s]} | {100*by[s]/len(distinct):.1f}% |\n")
        f.write("\n| country | n | " + " | ".join(S) + " |\n|---|---|" + "---|" * len(S) + "\n")
        for cc in COUNTRIES:
            n = sum(byc[cc].values())
            f.write(f"| {cc} | {n} | " + " | ".join(f"{100*byc[cc][s]/max(n,1):.0f}%" for s in S) + " |\n")

    # Model subset (drawn above), addresses with a postcode only (so P+ and P- differ).
    for cond, pc in (("pplus", True), ("pminus", False)):
        with open(OUT / f"real-{cond}.jsonl", "w") as f:
            for r in subset:
                case = {"id": f"g-{r['lei']}", "slice": f"real-{r['stratum']}", "lines": render(r["address"], pc),
                        "gold": {"Ctry": {"v": r["cc"], "src": "knowledge"}}, "scored": ["Ctry"],
                        "note": f"GLEIF {r['lei']} ({cond})"}
                f.write(json.dumps(case, ensure_ascii=False) + "\n")
    print(open(RES / "prevalence.md").read().split("\n| country")[0])
    print("subset:", collections.Counter(r["stratum"] for r in subset), "total", len(subset))


if __name__ == "__main__":
    main()
