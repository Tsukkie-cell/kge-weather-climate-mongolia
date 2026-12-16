"""Phase 4, Evaluation of the dataset alignment.

Checks the aligned files against the teleology and against Phase 3:
  1. rows: the 8 aligned files hold as many rows as the 10 Phase 3 files
  2. identifiers: unique in every file
  3. datatypes: every non-empty value parses as its property's datatype
  4. links: every link points to an entity that exists
  5. lossless: rebuilding the Phase 3 layout from the aligned files gives the Phase 3 files back
  6. CQs: the 16 CQs give the same answers on the rebuilt files as on the Phase 3 files

Run from the folder that holds filtered/ and aligned/:
    py phase4_kit/check_aligned.py filtered aligned
Writes aligned/evaluation/check_report.csv and aligned/evaluation/cq_check.csv.
"""
import re
import sys
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from align_datasets import SPEC, ID, WV, GRAN  # noqa: E402
import evaluate_cqs  # noqa: E402  (the Phase 3 CQ script, unchanged)

INT = re.compile(r"^-?\d+$")
DT = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$")
OBS_FILE = {"day": "weather_observation_daily.csv", "month": "weather_observation_monthly.csv",
            "year": "weather_observation_yearly.csv"}


def bad_values(s: pd.Series, dtype: str) -> int:
    v = s[s != ""]
    if dtype == "int":
        return int((~v.str.match(INT)).sum())
    if dtype == "float":
        return int(pd.to_numeric(v, errors="coerce").isna().sum())
    if dtype == "dateTime":
        ok = v.str.match(DT) & pd.to_datetime(v, format="%Y-%m-%dT%H:%M:%S", errors="coerce").notna()
        return int((~ok).sum())
    return 0


def rebuild(aligned: dict, out: Path) -> None:
    """Write the Phase 3 layout back from the aligned files (inverse of align_datasets.SPEC)."""
    for etype, (files, cols) in SPEC.items():
        a = aligned[etype]
        back = pd.DataFrame(index=a.index)
        for col, source, dtype, _ in cols:
            if source is None:
                continue
            back[source] = a[col].str.replace("T00:00:00", "", regex=False) if dtype == "dateTime" else a[col]
        if len(files) == 1:
            back.to_csv(out / files[0], index=False)
        else:  # the merged observation file goes back to daily, monthly, yearly by the variable's time step
            step = back["variable_id"].map(aligned[WV].set_index(ID)[GRAN])
            for g, name in OBS_FILE.items():
                back[step == g].to_csv(out / name, index=False)


def main() -> None:
    phase3, aligned_dir = Path(sys.argv[1]), Path(sys.argv[2])
    aligned = {e: pd.read_csv(aligned_dir / f"{e}.csv", dtype=str, keep_default_na=False) for e in SPEC}
    report = []

    def check(name, ok, detail):
        report.append({"check": name, "result": "pass" if ok else "FAIL", "detail": detail})
        print(f"{'pass' if ok else 'FAIL':4}  {name}: {detail}")

    rows_p3 = sum(len(pd.read_csv(phase3 / f, dtype=str, keep_default_na=False)) for fs, _ in SPEC.values() for f in fs)
    rows_al = sum(len(a) for a in aligned.values())
    check("rows", rows_p3 == rows_al, f"Phase 3 {rows_p3}, aligned {rows_al}")

    dup = {e: int(a[ID].duplicated().sum()) for e, a in aligned.items()}
    check("identifiers unique", not any(dup.values()), f"duplicates per file: {sum(dup.values())}")

    bad = {f"{e}.{c}": bad_values(aligned[e][c], t) for e, (_, cols) in SPEC.items() for c, _, t, _ in cols
           if t in ("int", "float", "dateTime")}
    check("datatypes", not any(bad.values()), f"{len(bad)} typed columns, values that fail: {sum(bad.values())}")

    missing, empty = 0, 0
    for e, (_, cols) in SPEC.items():
        for c, _, t, note in cols:
            if t != "link":
                continue
            target = note[2:].split(" ")[0]
            v = aligned[e][c]
            empty += int((v == "").sum())
            missing += int((~v[v != ""].isin(set(aligned[target][ID]))).sum())
    check("links", missing == 0, f"links to a missing entity: {missing}; empty links: {empty}")

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        rebuild(aligned, tmp)
        same_files = []
        for fs, _ in SPEC.values():
            for f in fs:
                p3 = pd.read_csv(phase3 / f, dtype=str, keep_default_na=False)
                rb = pd.read_csv(tmp / f, dtype=str, keep_default_na=False)[list(p3.columns)]
                key = list(p3.columns)
                same_files.append(p3.sort_values(key).reset_index(drop=True)
                                  .equals(rb.sort_values(key).reset_index(drop=True)))
        check("lossless", all(same_files), f"{sum(same_files)} of {len(same_files)} Phase 3 files rebuilt exactly")

        a, b = evaluate_cqs.safe_answers(phase3), evaluate_cqs.safe_answers(tmp)
        rows = []
        for n in range(1, 17):
            same = a[n] == b[n] and not str(a[n]).startswith("ERROR")
            rows.append({"cq": f"CQ{n}", "same_answer": "yes" if same else "NO",
                         "answer_phase3": a[n], "answer_aligned": b[n]})
        n_same = sum(r["same_answer"] == "yes" for r in rows)
        check("16 CQs", n_same == 16, f"{n_same} of 16 give the Phase 3 answer")

    out = aligned_dir / "evaluation"
    out.mkdir(exist_ok=True)
    pd.DataFrame(report).to_csv(out / "check_report.csv", index=False)
    pd.DataFrame(rows).to_csv(out / "cq_check.csv", index=False)


if __name__ == "__main__":
    main()
