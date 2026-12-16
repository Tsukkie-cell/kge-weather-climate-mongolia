"""Check all eight Karma worksheets at once.

    py check_all_karma.py

Run it in this folder after saving, for each worksheet, Karma's RDF in ../karma/rdf and its
model in ../karma/models. A file belongs to an entity type when its name starts with the
type's name: AdministrativeUnit.ttl, WeatherStation-model.ttl, ZudImpact.nt, ...

For each entity type the script takes the CSV file that was loaded in Karma (the aligned file
from "../../Phase 4 - Knowledge Definition/AlignedDatasets.zip", or the observation sample in
../karma/samples), runs check_karma_rdf.py on it and Karma's RDF, and at the end prints one
line per type and writes the same table to ../karma/check_results.csv.

Needs: pip install morph-kgc pyoxigraph
"""
import csv
import glob
import os
import tempfile
import zipfile

import check_karma_rdf
from mapping_spec import ETYPES, short

HERE = os.path.dirname(os.path.abspath(__file__))
PHASE5 = os.path.dirname(HERE)
KARMA = os.path.join(PHASE5, "karma")
KG = os.path.join(PHASE5, "kg")
ALIGNED_ZIP = os.path.join(PHASE5, "..", "Phase 4 - Knowledge Definition", "AlignedDatasets.zip")
SAMPLE = os.path.join(KARMA, "samples", "WeatherObservation_sample_Tsetserleg_2024-2025.csv")
NAMES = [short(s["etype"]) for s in ETYPES]


def files_of(folder, name):
    """Files in folder whose name starts with name, but not with a longer type name (Zud, ZudImpact)."""
    longer = [n for n in NAMES if n != name and n.startswith(name)]
    found = []
    for path in sorted(glob.glob(os.path.join(folder, "*"))):
        base = os.path.basename(path)
        if os.path.isfile(path) and base.startswith(name) and not any(base.startswith(n) for n in longer):
            if not base.lower().endswith(".md"):
                found.append(path)
    return found


def main():
    table = []
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(ALIGNED_ZIP) as z:          # the aligned files, as loaded in Karma
            for spec in ETYPES:
                if short(spec["etype"]) != "WeatherObservation":
                    z.extract(spec["etype"] + ".csv", tmp)
        for spec in ETYPES:
            name = short(spec["etype"])
            csv_file = SAMPLE if name == "WeatherObservation" else os.path.join(tmp, spec["etype"] + ".csv")
            rdf = files_of(os.path.join(KARMA, "rdf"), name)
            model = files_of(os.path.join(KARMA, "models"), name)
            row = {"entity type": name, "csv loaded in Karma": os.path.basename(csv_file),
                   "karma model": os.path.basename(model[0]) if model else "missing",
                   "karma rdf": os.path.basename(rdf[0]) if rdf else "missing"}
            if not rdf:
                print(f"{name}: no RDF from Karma in karma/rdf yet")
                row["result"] = "not checked"
            else:
                r = check_karma_rdf.main(name, csv_file, rdf[0], KG)
                row.update({"our triples": r["ours"], "karma triples": r["karma"], "missing": r["missing"],
                            "extra, in the KG": r["extra_in_kg"], "extra, not in the KG": r["extra_not_in_kg"],
                            "result": "same graph" if r["ok"] else "DIFFERENT"})
            print()
            table.append(row)

    columns = ["entity type", "csv loaded in Karma", "karma model", "karma rdf", "our triples", "karma triples",
               "missing", "extra, in the KG", "extra, not in the KG", "result"]
    out = os.path.join(KARMA, "check_results.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        w.writerows(table)
    print("Summary (also in karma/check_results.csv):")
    for row in table:
        print(f"  {row['entity type']:<19} model: {row['karma model']:<34} rdf: {row['karma rdf']:<28} {row['result']}")
    same = sum(row["result"] == "same graph" for row in table)
    print(f"{same} of {len(table)} worksheets give the same graph as our mapping")


if __name__ == "__main__":
    main()
