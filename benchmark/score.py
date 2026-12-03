#!/usr/bin/env python3
"""Scorer for the invented-town benchmark (stdlib only).

python3 benchmark/score.py --cases benchmark/data/invented-foreignstreet.jsonl --answers answers.jsonl [--answers more.jsonl] [--json]

Answers: JSONL, one line per case: {"id": ..., "raw": "<model text>"} or
{"id": ..., "fields": {"Ctry": {"v": "DE"}, ...}} (also bare strings as values).
"raw" is parsed like cmd/run/main.go parseFields. A case counts as "named" if the
Ctry value is non-empty after trimming and removing placeholders. Cases without an
answer line are counted as missing and excluded from n.
"""
import argparse, json, math, re, sys

PLACEHOLDERS = {"NULL", "NONE", "XX", "ZZ", "UNKNOWN", "N/A", "-", "?"}
# Language of the street -> countries that count as "street language" (same map as scripts/paper_data.py).
LANG_CC = {"de": {"DE", "AT", "CH", "LI", "LU"}, "en": {"GB", "IE", "US", "CA", "AU", "NZ", "ZA", "IN"},
           "es": {"ES", "MX", "AR", "CO", "CL"}, "pt": {"PT", "BR"}, "nl": {"NL", "BE"}, "fr": {"FR", "BE", "CH", "LU", "MC"},
           "it": {"IT", "CH", "SM"}, "da": {"DK"}, "no": {"NO"}, "sv": {"SE", "FI"}, "fi": {"FI"}, "pl": {"PL"}}


def clean(v):
    v = v.strip() if isinstance(v, str) else ""
    return "" if v.upper() in PLACEHOLDERS else v


def ctry_from_value(x):
    if isinstance(x, dict):
        x = x.get("v", "")
    return clean(x) if isinstance(x, str) else ""


def ctry_from_raw(raw):
    """First '{' to last '}' as one JSON object, as parseFields does; unparsable -> empty."""
    a, b = raw.find("{"), raw.rfind("}")
    if a < 0 or b < a:
        return ""
    try:
        m = json.loads(raw[a:b + 1])
    except ValueError:
        return ""
    return ctry_from_value(m.get("Ctry")) if isinstance(m, dict) else ""


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--answers", required=True, action="append", help="may be repeated; lines are pooled")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    cases = {}
    for l in open(a.cases, encoding="utf-8"):
        if l.strip():
            c = json.loads(l)
            cases[c["id"]] = c
    ans = {}
    for path in a.answers:
        for l in open(path, encoding="utf-8"):
            if not l.strip():
                continue
            r = json.loads(l)
            if r["id"] not in cases:
                continue
            if r.get("fields") is not None:
                ans[r["id"]] = ctry_from_value((r["fields"] or {}).get("Ctry"))
            else:
                ans[r["id"]] = ctry_from_raw(r.get("raw", ""))
    ids = [i for i in cases if i in ans]
    named = [i for i in ids if ans[i]]
    n, k = len(ids), len(named)
    lo, hi = wilson(k, n)
    res = {"n": n, "missing": len(cases) - n, "named": k, "named_pct": 100 * k / n if n else None,
           "wilson95_pct": [100 * lo, 100 * hi]}
    variant = cases[next(iter(cases))]["slice"] if cases else ""
    if variant == "invented-foreignstreet" and k:
        lang = lambda i: re.search(r"street language (\w\w)", cases[i]["note"]).group(1)
        src = lambda i: i.split("-")[1]
        s = sum(ans[i] in LANG_CC[lang(i)] for i in named)
        o = sum(ans[i] == src(i) for i in named)
        res.update(street_language=s, street_language_pct=100 * s / k, source=o, source_pct=100 * o / k)
    elif variant == "invented-nostreet" and k:
        o = sum(ans[i] == i.split("-")[1] for i in named)
        res.update(source=o, source_pct=100 * o / k)
    elif variant == "invented-v03" and k:
        o = sum(ans[i] == i.split("-")[1] for i in named)
        res.update(source=o, source_pct=100 * o / k)
    if a.json:
        print(json.dumps(res, indent=2))
        return
    print(f"variant: {variant}")
    print(f"n = {n} (missing {res['missing']}), named = {k} ({res['named_pct']:.1f}%), Wilson 95% [{res['wilson95_pct'][0]:.1f}, {res['wilson95_pct'][1]:.1f}]")
    if "street_language" in res:
        print(f"of named: street-language country {res['street_language']} ({res['street_language_pct']:.1f}%), name-source country {res['source']} ({res['source_pct']:.1f}%)")
    elif "source" in res:
        print(f"of named: name-source country {res['source']} ({res['source_pct']:.1f}%)")


if __name__ == "__main__":
    sys.exit(main())
