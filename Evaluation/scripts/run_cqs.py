"""Run the 16 CQ queries on the final KG and compare the answers with Phases 2-4.

    py run_cqs.py KG_DIR SPARQL_DIR OUT_DIR [STORE_DIR]

KG_DIR      the Turtle files of the final KG (Phase 5 - Data Definition/kg; .ttl or .ttl.gz)
SPARQL_DIR  CQ01.rq ... CQ16.rq
OUT_DIR     gets one CSV of results per query and cq_answers.csv: the answer of
            the KG next to the answer of Phases 2-4 (from the files), same or not
STORE_DIR   optional folder for an on-disk store, kept for the next run

The queries are plain SPARQL 1.1; the same files run in GraphDB (Lab B).
Needs: pip install pyoxigraph
"""
import csv
import glob
import gzip
import os
import re
import sys
import time
import unicodedata

import pyoxigraph as ox


def turtle_files(kg_dir, pattern="*.ttl"):
    """The Turtle files of the KG that match pattern. A file kept compressed (.ttl.gz, as the
    observations are in the repository) is read as it is, unless its unpacked copy is there too."""
    files = set(glob.glob(os.path.join(kg_dir, pattern)))
    for gz in glob.glob(os.path.join(kg_dir, pattern + ".gz")):
        if gz[:-3] not in files:
            files.add(gz)
    return sorted(files)


def load_turtle(store, path):
    """Load one Turtle file, compressed (.gz) or not, into the store."""
    if path.endswith(".gz"):
        with gzip.open(path, "rb") as f:
            store.bulk_load(input=f, format=ox.RdfFormat.TURTLE)
    else:
        store.bulk_load(path=path, format=ox.RdfFormat.TURTLE)


def load(kg_dir, store_dir=None):
    store = ox.Store(store_dir) if store_dir else ox.Store()
    if len(store) == 0:
        for path in turtle_files(kg_dir):
            load_turtle(store, path)
    return store


def value(term):
    if term is None:
        return ""
    return term.value


def run(store, path):
    text = open(path, encoding="utf-8").read()
    t0 = time.time()
    result = store.query(text)
    names = [v.value for v in result.variables]
    rows = [[value(sol[n]) for n in names] for sol in result]
    return names, rows, time.time() - t0


def plain(s):
    return "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))


def first_name(names):
    """The station names joined by ' / ': GHCN spelling first when there are two."""
    return names.split(" / ")


# ---- the answer of each CQ, written like the answers of Phases 2-4 ----------------

def a1(r):
    by = {}
    for station, name, sid, km in r:
        by.setdefault((sid, km), []).append(name)
    (sid, km), names = next(iter(by.items()))
    return [f"{n} ({sid}), {float(km):.0f} km from the sum centre" for n in names]


def a2(r):
    return [f"{len(r)}/10 years; " + ", ".join(f"{y}: {float(v):.1f}" for y, v in r)]


def a3(r):
    cold, n = r[0]
    return [f"{int(float(cold))} days below -30 C (data on {n} of 90 days, 2024-12 to 2025-02)"]


def a4(r):
    return [", ".join(f"{k}: {float(v):,.0f}" for k, v in r)]


def level1(rows):
    """'N aimags and the capital: names' from (unit, name, type) rows."""
    cap = [x for x in rows if x[2] == "capital city"]
    head = f"{len(rows) - len(cap)} aimags" + (" and the capital" if cap else "")
    return head, ", ".join(sorted((x[1] for x in rows), key=plain))


def a5(r):
    head, names = level1(r)
    return [f"{head}: {names}"]


def a6(r):
    lost, rate, _ = r[0]
    return [f"{float(lost):,.0f} adult animals ({100 * float(rate):.1f} % of the herd)"]


def a7(r):
    # one answer per choice of spelling: the Phase 2 answer used the GHCN names
    options = [[]]
    for station, names, days, months in r:
        options = [o + [f"{n}: {float(days):.0f} days ({months} months)"] for o in options for n in names.split(" / ")]
    return [", ".join(o) for o in options]


def a8(r):
    without = sum(1 for _, _, has in r if has == "false")
    return [f"{without} of {len(r)} sums have no station in the KG"]


def a9(r):
    n, first, last, trend = r[0]
    return [f"{n} valid years ({first}-{last}); linear trend {float(trend):+.2f} C per decade"]


def a10(r):
    return [f"{len(r)} winters: " + ", ".join(x[1].replace("Zud ", "") for x in r)]


def a11(r):
    total, normal, pct = r[0]
    return [f"JJA 2022: {float(total):.0f} mm; 1991-2020 normal: {float(normal):.0f} mm ({float(pct):.0f} %)"]


def a12(r):
    return ["; ".join(f"{z.replace('Zud ', '')}: {u}" for z, u, _ in r)]


def a13(r):
    out = []
    for v, date, station, names, n in r:
        for name in names.split(" / "):
            out.append(f"{float(v):.1f} C at {name} on {date[:10]} ({n} stations with data)")
    return out


def a14(r):
    d = {y: float(t) for y, t in r}
    return [f"2010: {d['2010']:,.0f}; 2024: {d['2024']:,.0f} adult animals"]


def a15(r):
    s, a = r[0]
    return [f"{s} sum, {a} aimag"]


def a16(r):
    rows = [(u, n, t) for u, n, t, *_ in r]
    head, _ = level1(rows)
    top = ", ".join(f"{n} {100 * float(s):.1f} %" for _, n, _, _, _, s in r[:3])
    return [f"{head}; highest: {top}"]


FORMAT = {1: a1, 2: a2, 3: a3, 4: a4, 5: a5, 6: a6, 7: a7, 8: a8, 9: a9, 10: a10,
          11: a11, 12: a12, 13: a13, 14: a14, 15: a15, 16: a16}


def main(kg_dir, sparql_dir, out_dir, store_dir=None):
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    store = load(kg_dir, store_dir)
    print(f"KG loaded: {len(store)} triples ({time.time() - t0:.0f} s)", flush=True)
    summary = []
    for path in sorted(glob.glob(os.path.join(sparql_dir, "CQ*.rq"))):
        n = int(re.search(r"CQ(\d+)", path).group(1))
        head = open(path, encoding="utf-8").read().splitlines()
        question = head[0].split(": ", 1)[1]
        expected = head[1].split("(from the files): ", 1)[1]
        names, rows, secs = run(store, path)
        with open(os.path.join(out_dir, f"CQ{n:02d}.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(names)
            w.writerows(rows)
        try:
            options = FORMAT[n](rows)
        except Exception as e:  # noqa: BLE001
            options = [f"ERROR: {e!r}"]
        answer = expected if expected in options else options[0]
        same = "yes" if expected in options else "NO"
        summary.append((f"CQ{n}", question, len(rows), f"{secs:.2f}", answer, expected, same))
        print(f"CQ{n:<2} {same:3} {secs:6.2f} s  {answer}", flush=True)
    with open(os.path.join(out_dir, "cq_answers.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cq", "question", "result_rows", "seconds", "answer_kg", "answer_phase2_4", "same"])
        w.writerows(summary)
    print(f"{sum(s[-1] == 'yes' for s in summary)} of {len(summary)} CQs: the KG gives the Phase 2-4 answer")


if __name__ == "__main__":
    main(*sys.argv[1:5])
