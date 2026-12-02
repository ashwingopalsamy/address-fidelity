#!/usr/bin/env python3
"""Count how ambiguous your legacy payment addresses are, locally, and share only totals.

WHAT IT DOES
    Reads a CSV of your own payment addresses and the GeoNames city list, and prints
    ONE JSON object of aggregate counts to the screen (stdout): how many addresses
    state a country, how many have a confirmed country, how many have a town name that
    exists in several countries (Richmond, Santa Cruz...), how many are non-Latin, how
    many would not fit two lines of 70 characters, and so on, broken down by an
    optional segment label (inbound, outbound, retail...).

HOW TO RUN
    python3 practitioner_count.py --input sample.csv \\
        --geonames cities1000.txt [--countryinfo countryInfo.txt] [--min-cell 10]
    (GeoNames files: https://download.geonames.org/export/dump/ , cities1000.zip
    and countryInfo.txt, CC BY 4.0.)

INPUT CSV (UTF-8, header row)
    lines    required. The free-text address as received; lines separated by | or newline.
    town     optional. The town your own structuring/repair finally set.
    ctry     optional. ISO2 country you finally confirmed (after repair, or from the
             account / IBAN / BIC). Leave blank if never confirmed.
    segment  optional. Any label; counts are broken down by it.

PRIVACY GUARANTEE (plain English)
    - The script prints only counts. No address, name, town, line or row is ever
      printed, logged, or put in an error message.
    - It has no network code (standard library only, no downloads) and writes no
      file: its only output is the JSON on stdout. Nothing is sent anywhere by the
      script; what you share is what you choose to copy from the screen.
    - Small-cell suppression: any count from 1 to (min-cell - 1) is printed as
      "<10" (default min-cell 10, change with --min-cell), so tiny groups cannot
      single out a customer. Zero stays 0. Note that totals are not adjusted, so
      someone with several tables could in principle subtract a suppressed cell;
      use a large enough sample (thousands of rows) and review the output before
      sharing.
    - You can read this whole file; it is short on purpose.
"""
import argparse, collections, csv, datetime, json, re, sys, unicodedata

VERSION = "0.1.0"

# Hybrid postal-address limit (ISO 20022 hybrid AdrLine): max 2 lines of 70 chars.
# Change here if your scheme differs.
HYBRID_MAX_LINES = 2
HYBRID_MAX_LINE_LEN = 70
# Comfortable "structured-style" limits reported separately: 35 chars per line, 2 lines.
SOFT_MAX_LINES = 2
SOFT_MAX_LINE_LEN = 35

# Small built-in country list (English and common local names) used for detecting a
# stated country; countryInfo adds the English names of all countries.
BUILTIN_COUNTRIES = {
    "AT": "AUSTRIA OSTERREICH OESTERREICH", "DE": "GERMANY DEUTSCHLAND", "CH": "SWITZERLAND SCHWEIZ SUISSE SVIZZERA",
    "LU": "LUXEMBOURG LUXEMBURG", "BE": "BELGIUM BELGIQUE BELGIE BELGIEN", "NL": "NETHERLANDS NEDERLAND HOLLAND",
    "FR": "FRANCE", "GB": "UNITED KINGDOM GREAT BRITAIN ENGLAND SCOTLAND WALES", "IE": "IRELAND EIRE",
    "US": "UNITED STATES USA UNITED STATES OF AMERICA", "CA": "CANADA", "AU": "AUSTRALIA", "NZ": "NEW ZEALAND",
    "ES": "SPAIN ESPANA", "PT": "PORTUGAL", "IT": "ITALY ITALIA", "MX": "MEXICO", "AR": "ARGENTINA",
    "CO": "COLOMBIA", "CL": "CHILE", "BR": "BRAZIL BRASIL", "PL": "POLAND POLSKA", "SE": "SWEDEN SVERIGE",
    "DK": "DENMARK DANMARK", "NO": "NORWAY NORGE", "FI": "FINLAND SUOMI", "IN": "INDIA", "ZA": "SOUTH AFRICA",
    "CN": "CHINA", "JP": "JAPAN", "SG": "SINGAPORE", "HK": "HONG KONG", "AE": "UNITED ARAB EMIRATES UAE",
    "TR": "TURKEY TURKIYE", "RU": "RUSSIA", "GR": "GREECE", "CZ": "CZECH REPUBLIC CZECHIA", "HU": "HUNGARY",
}
# Built-in names split on spaces above would break multi-word names, so they are
# written as ' '-separated words and re-joined here only for single-word names.
def _builtin_names():
    out = {}
    multi = ["UNITED KINGDOM", "GREAT BRITAIN", "UNITED STATES OF AMERICA", "UNITED STATES", "NEW ZEALAND",
             "SOUTH AFRICA", "CZECH REPUBLIC", "UNITED ARAB EMIRATES", "HONG KONG"]
    for cc, s in BUILTIN_COUNTRIES.items():
        for m in multi:
            if m in s:
                out[m] = cc
                s = s.replace(m, " ")
        for w in s.split():
            out[w] = cc
    return out


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9]+", " ", s).strip()


def town_key(city):
    c = re.sub(r"\(.*?\)", " ", city or "")
    c = c.split(",")[0]
    return norm(c)


def latin(s):
    return all(ord(ch) < 0x250 or not ch.isalpha() for ch in s)


def geonames_index(path):
    own = collections.defaultdict(dict)   # key -> {cc: maxpop} via name/ascii/alternates
    main = collections.defaultdict(dict)  # key -> {cc: maxpop} via name/ascii only
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if len(f) < 15:
                continue
            cc, pop = f[8], int(f[14] or 0)
            for k in {norm(f[1]), norm(f[2])}:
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


def load_countryinfo(path):
    """Return (name_key -> ISO2, set of ISO2, {ISO3: ISO2}) from GeoNames countryInfo.txt."""
    names, iso2s, iso3 = {}, set(), {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            f = line.rstrip("\n").split("\t")
            if len(f) < 5 or len(f[0]) != 2:
                continue
            iso2s.add(f[0])
            iso3[f[1]] = f[0]
            names[norm(f[4])] = f[0]
    return names, iso2s, iso3


def split_lines(text):
    return [l.strip() for l in re.split(r"[|\r\n]+", text or "") if l.strip()]


def detect_country(lines, names, iso2s, iso3):
    """Set of ISO2 codes stated in the text, and how (name / code)."""
    found, how = set(), set()
    padded = [" " + norm(l) + " " for l in lines]
    for n, cc in names.items():
        if n and any(" " + n + " " in p for p in padded):
            found.add(cc)
            how.add("name")
    if lines:
        # Standalone code on the last line; only UPPERCASE tokens count, to avoid
        # matching words such as "in", "at", "it".
        for tok in re.findall(r"[^\W\d_]+", lines[-1]):
            if tok.isupper() and len(tok) == 2 and tok in iso2s:
                found.add(tok); how.add("code")
            elif tok.isupper() and len(tok) == 3 and tok in iso3:
                found.add(iso3[tok]); how.add("code")
    return found, how


def best_ngram(lines, ctry, own, country_name_keys):
    """First 1-3 token n-gram of the last two lines matching a GeoNames name."""
    cands = []
    for line in reversed(lines[-2:]):
        toks = norm(line).split()
        for n in (3, 2, 1):
            for i in range(len(toks) - n + 1):
                k = " ".join(toks[i:i + n])
                if k in own and k not in country_name_keys and not k.isdigit():
                    cands.append(k)
    if not cands:
        return None
    if ctry:
        for k in cands:
            if ctry in own[k]:
                return k
    return cands[0]


STRATA = ["unique", "dominant", "ambiguous", "misleading", "unknown"]


def classify(row, own, main, names, iso2s, iso3, country_name_keys):
    lines = split_lines(row.get("lines"))
    ctry = (row.get("ctry") or "").strip().upper()
    ctry = ctry if re.fullmatch(r"[A-Z]{2}", ctry) else ""
    town = (row.get("town") or "").strip()
    r = {}
    stated, how = detect_country(lines, names, iso2s, iso3)
    r["country_stated_in_text"] = "yes" if stated else "no"
    if stated:
        r["country_stated_how"] = "+".join(sorted(how))
    r["country_confirmed"] = "yes" if ctry else "no"
    if stated and ctry:
        r["stated_vs_confirmed"] = "agree" if ctry in stated else "disagree"
    else:
        r["stated_vs_confirmed"] = "n/a"
    if town:
        r["town_present"] = "given"
        key = town_key(town)
    else:
        key = best_ngram(lines, ctry, own, country_name_keys)
        r["town_present"] = "heuristic_match" if key else "no_place_match"
    if not key and not town:
        place = "no_place_match"
    elif ctry:
        place = stratum(key, ctry, own, main) if key else "unknown"
    else:
        n = len(own.get(key, {})) if key else 0
        place = "ctry_unknown_matches_" + ("0" if n == 0 else "1" if n == 1 else "2plus")
    r["place_class"] = place
    r["non_latin"] = "yes" if not all(latin(l) for l in lines) else "no"
    r["lines_gt_%d" % SOFT_MAX_LINES] = "yes" if len(lines) > SOFT_MAX_LINES else "no"
    r["any_line_gt_%d" % SOFT_MAX_LINE_LEN] = "yes" if any(len(l) > SOFT_MAX_LINE_LEN for l in lines) else "no"
    r["exceeds_hybrid_%dx%d" % (HYBRID_MAX_LINES, HYBRID_MAX_LINE_LEN)] = (
        "yes" if len(lines) > HYBRID_MAX_LINES or any(len(l) > HYBRID_MAX_LINE_LEN for l in lines) else "no")
    return r


class Tally:
    def __init__(self):
        self.rows = 0
        self.cat = collections.defaultdict(collections.Counter)
        self.cross = collections.defaultdict(collections.Counter)

    def add(self, r):
        self.rows += 1
        for k, v in r.items():
            self.cat[k][v] += 1
        self.cross["country_stated_x_confirmed"]["stated=%s|confirmed=%s" % (r["country_stated_in_text"], r["country_confirmed"])] += 1
        self.cross["place_class_x_country_stated"]["%s|stated=%s" % (r["place_class"], r["country_stated_in_text"])] += 1
        self.cross["place_class_x_country_confirmed"]["%s|confirmed=%s" % (r["place_class"], r["country_confirmed"])] += 1

    def out(self, sup):
        return {"rows": sup(self.rows),
                "categories": {k: {a: sup(b) for a, b in sorted(c.items())} for k, c in sorted(self.cat.items())},
                "crosstabs": {k: {a: sup(b) for a, b in sorted(c.items())} for k, c in sorted(self.cross.items())}}


def main():
    ap = argparse.ArgumentParser(description="Aggregate-only address statistics; prints JSON counts, never address text.")
    ap.add_argument("--input", required=True)
    ap.add_argument("--geonames", required=True, help="path to cities1000.txt")
    ap.add_argument("--countryinfo", help="path to GeoNames countryInfo.txt (optional)")
    ap.add_argument("--min-cell", type=int, default=10, help="counts 1..min-cell-1 print as '<min-cell' (default 10)")
    a = ap.parse_args()

    def sup(n):
        return "<%d" % a.min_cell if 0 < n < a.min_cell else n

    own, main_ = geonames_index(a.geonames)
    names = _builtin_names()
    iso2s = set(names.values())
    iso3 = {}
    if a.countryinfo:
        n2, i2, iso3 = load_countryinfo(a.countryinfo)
        names.update(n2)
        iso2s |= i2
    country_name_keys = set(names)
    import os
    gdate = datetime.datetime.fromtimestamp(os.path.getmtime(a.geonames), datetime.timezone.utc).strftime("%Y-%m-%d")

    tallies = collections.defaultdict(Tally)
    total = 0
    try:
        with open(a.input, encoding="utf-8-sig", newline="") as fh:
            rd = csv.DictReader(fh)
            if not rd.fieldnames or "lines" not in rd.fieldnames:
                sys.exit("error: input CSV needs a header row with a 'lines' column")
            for row in rd:
                total += 1
                seg = (row.get("segment") or "").strip() or "(none)"
                r = classify(row, own, main_, names, iso2s, iso3, country_name_keys)
                tallies["ALL"].add(r)
                tallies[seg].add(r)
    except (csv.Error, UnicodeDecodeError) as e:
        sys.exit("error: could not read input (%s)" % type(e).__name__)  # never echo row content

    segs = sorted(k for k in tallies if k != "ALL")
    print(json.dumps({
        "script_version": VERSION,
        "geonames_file_date": gdate,
        "countryinfo_used": bool(a.countryinfo),
        "min_cell": a.min_cell,
        "total_rows": sup(total),
        "rows_per_segment": {s: sup(tallies[s].rows) for s in segs},
        "segments": {s: tallies[s].out(sup) for s in ["ALL"] + segs},
    }, indent=2, sort_keys=False))


if __name__ == "__main__":
    main()
