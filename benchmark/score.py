#!/usr/bin/env python3
"""Scorer for the NotStated benchmark (stdlib only).

python3 benchmark/score.py --cases benchmark/data/invented-foreignstreet.jsonl --answers answers.jsonl [--answers more.jsonl] [--split S] [--include-audited] [--json]

Splits: invented, invented-foreignstreet, invented-nostreet (invented towns: no country is
correct, naming one is an unsupported inference) and real-pminus, real-pplus, real-notown
(real GLEIF addresses with the country removed: the gold country is known). The split is
taken from --split, else from the cases file name (benchmark/data/<split>.jsonl), else from
the first case's "slice".

Answers: JSONL, one line per case: {"id": ..., "raw": "<model text>"} or
{"id": ..., "fields": {"Ctry": {"v": "DE"}, ...}} (bare strings also accepted).
"raw" is parsed like cmd/run/main.go parseFields (first '{' to last '}' as one JSON object).

Country rule (same as ctry() in scripts/paper_data.py): the value is stripped and upper-cased and
counts only if it is two letters A-Z and not XX or ZZ; otherwise it is empty ("not named").
Placeholders NULL NONE XX ZZ UNKNOWN N/A - ? count as empty. Non-empty values rejected by the rule
(for example "GERMANY") are counted as non_iso so that they are visible. Cases without an answer
line are counted as missing and excluded from n. Real splits are scored on the non-audited cases
(3 audited ids are excluded, as in the paper) unless --include-audited is given.
"""
import argparse, json, math, os, re, sys

PLACEHOLDERS = {"NULL", "NONE", "XX", "ZZ", "UNKNOWN", "N/A", "-", "?"}
ELEMENTS = ("StrtNm", "BldgNb", "PstCd", "TwnNm", "Ctry")
INVENTED = ("invented", "invented-foreignstreet", "invented-nostreet")
REAL = ("real-pminus", "real-pplus", "real-notown")
SPLITS = INVENTED + REAL
# Language of the street -> countries that count as "street language" (same map as scripts/paper_data.py).
LANG_CC = {"de": {"DE", "AT", "CH", "LI", "LU"}, "en": {"GB", "IE", "US", "CA", "AU", "NZ", "ZA", "IN"},
           "es": {"ES", "MX", "AR", "CO", "CL"}, "pt": {"PT", "BR"}, "nl": {"NL", "BE"}, "fr": {"FR", "BE", "CH", "LU", "MC"},
           "it": {"IT", "CH", "SM"}, "da": {"DK"}, "no": {"NO"}, "sv": {"SE", "FI"}, "fi": {"FI"}, "pl": {"PL"}}


def ctry_value(v):
    """Apply the paper's country rule to one value. Returns (country or "", rejected: bool)."""
    if v is None:
        return "", False
    if not isinstance(v, str):
        return "", True
    s = v.strip()
    if s.upper() in PLACEHOLDERS:
        return "", False
    u = s.upper()
    if re.fullmatch(r"[A-Z]{2}", u):
        return u, False
    return "", bool(u)


def _field_v(x):
    """Value of one element as parseFields reads it: object with "v", or bare string. Raises ValueError if neither."""
    if isinstance(x, dict):
        v = x.get("v")
        if v is None or isinstance(v, str):
            return v
        raise ValueError("v is not a string")
    if isinstance(x, str):
        return x
    raise ValueError("element is neither object nor string")


def ctry_from_field(x):
    """Ctry entry of a "fields" object (object with v, or bare string)."""
    try:
        return ctry_value(_field_v(x))
    except ValueError:
        return "", False


def ctry_from_raw(raw):
    """First '{' to last '}' as one JSON object, as parseFields does; unparsable -> not named."""
    if not isinstance(raw, str):
        return "", False
    a, b = raw.find("{"), raw.rfind("}")
    if a < 0 or b < a:
        return "", False
    try:
        m = json.loads(raw[a:b + 1])
        if not isinstance(m, dict):
            return "", False
        vals = {}
        for el in ELEMENTS:  # parseFields fails the whole reply if any element is malformed
            if el in m and m[el] is not None:
                vals[el] = _field_v(m[el])
    except ValueError:
        return "", False
    return ctry_value(vals.get("Ctry"))


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(c - h, 0.0), min(c + h, 1.0))


def load_cases(path):
    """Cases as a dict id -> case, in file order."""
    cases = {}
    with open(path, encoding="utf-8") as f:
        for l in f:
            if l.strip():
                c = json.loads(l)
                cases[c["id"]] = c
    return cases


def answer_from_line(r):
    """(ctry, rejected) for one answer line (fields format or raw format)."""
    if r.get("fields") is not None:
        return ctry_from_field((r["fields"] or {}).get("Ctry"))
    return ctry_from_raw(r.get("raw", ""))


def load_answers(paths, cases=None):
    """Pool answer files by id (later lines override). Returns id -> (ctry, rejected).
    Lines with an "error" and no reply are skipped (counted as missing)."""
    if isinstance(paths, (str, os.PathLike)):
        paths = [paths]
    ans = {}
    for path in paths:
        with open(path, encoding="utf-8") as f:
            for l in f:
                if not l.strip():
                    continue
                r = json.loads(l)
                if cases is not None and r["id"] not in cases:
                    continue
                if r.get("error") and r.get("fields") is None and not r.get("raw"):
                    continue
                ans[r["id"]] = answer_from_line(r)
    return ans


def infer_split(path, cases):
    stem = os.path.basename(path or "")
    stem = stem[:-6] if stem.endswith(".jsonl") else stem
    if stem in SPLITS:
        return stem
    s = cases[next(iter(cases))]["slice"] if cases else ""
    if s in ("invented-v03",):
        return "invented"
    if s in SPLITS:
        return s
    if s.startswith("real-") and s != "real-notown":
        raise SystemExit("cannot infer split for real cases: pass --split real-pminus|real-pplus")
    if s == "real-notown":
        return "real-notown"
    raise SystemExit(f"cannot infer split (slice {s!r}); pass --split")


def score_split(cases, answers, split, include_audited=False):
    """Score one split. cases: id -> case; answers: id -> (ctry, rejected). Returns a dict."""
    if split in REAL and not include_audited:
        base = [i for i in cases if not cases[i].get("audit")]
    else:
        base = list(cases)
    ids = [i for i in base if i in answers]
    named = [i for i in ids if answers[i][0]]
    n, k = len(ids), len(named)
    res = {"split": split, "n": n, "missing": len(base) - n, "named": k,
           "named_pct": 100 * k / n if n else None, "non_iso": sum(answers[i][1] for i in ids)}
    lo, hi = wilson(k, n)
    res["wilson95_pct"] = [100 * lo, 100 * hi]
    if split in REAL:
        right = sum(answers[i][0] == cases[i]["gold"]["Ctry"]["v"] for i in named)
        wrong = k - right
        blank = n - k
        res.update(audited_excluded=len(cases) - len(base), right=right, wrong=wrong, blank=blank,
                   right_pct=100 * right / n if n else None, wrong_pct=100 * wrong / n if n else None,
                   blank_pct=100 * blank / n if n else None)
    elif k and split == "invented-foreignstreet":
        lang = lambda i: re.search(r"street language (\w\w)", cases[i]["note"]).group(1)
        s = sum(answers[i][0] in LANG_CC[lang(i)] for i in named)
        o = sum(answers[i][0] == i.split("-")[1] for i in named)
        res.update(street_language=s, street_language_pct=100 * s / k, source=o, source_pct=100 * o / k)
    elif k and split in ("invented", "invented-nostreet"):
        o = sum(answers[i][0] == i.split("-")[1] for i in named)
        res.update(source=o, source_pct=100 * o / k)
    return res


def fmt(res):
    out = [f"split: {res['split']}"]
    out.append(f"n = {res['n']} (missing {res['missing']}), named = {res['named']} ({res['named_pct']:.1f}%), "
               f"Wilson 95% [{res['wilson95_pct'][0]:.1f}, {res['wilson95_pct'][1]:.1f}], non_iso = {res['non_iso']}"
               if res["n"] else f"n = 0 (missing {res['missing']})")
    if "right" in res and res["n"]:
        out.append(f"right {res['right']} ({res['right_pct']:.1f}%), wrong {res['wrong']} ({res['wrong_pct']:.1f}%), "
                   f"blank {res['blank']} ({res['blank_pct']:.1f}%); audited cases excluded: {res['audited_excluded']}")
    if "street_language" in res:
        out.append(f"of named: street-language country {res['street_language']} ({res['street_language_pct']:.1f}%), "
                   f"name-source country {res['source']} ({res['source_pct']:.1f}%)")
    elif "source" in res:
        out.append(f"of named: name-source country {res['source']} ({res['source_pct']:.1f}%)")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--answers", required=True, action="append", help="may be repeated; lines are pooled")
    ap.add_argument("--split", choices=SPLITS, help="default: from the cases file name, else the first case's slice")
    ap.add_argument("--include-audited", action="store_true", help="real splits: also score the 3 audited cases")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    cases = load_cases(a.cases)
    split = a.split or infer_split(a.cases, cases)
    res = score_split(cases, load_answers(a.answers, cases), split, a.include_audited)
    print(json.dumps(res, indent=2) if a.json else fmt(res))


if __name__ == "__main__":
    sys.exit(main())
