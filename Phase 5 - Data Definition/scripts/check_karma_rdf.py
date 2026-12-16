"""Compare the RDF that Karma published for one worksheet with our mapping.

    py check_karma_rdf.py ENTITY_TYPE CSV_FILE KARMA_RDF KG_DIR

ENTITY_TYPE  e.g. WeatherStation (the short name of the entity type)
CSV_FILE     the file loaded in Karma (an aligned file, or the observation sample)
KARMA_RDF    the file Karma gave with Publish > RDF (Turtle or N-Triples)
KG_DIR       Phase 5 - Data Definition/kg

The script runs our RML mapping of ENTITY_TYPE on the same CSV_FILE and compares:
  missing  triples of our mapping that Karma did not produce          -> must be 0
  extra    triples of Karma that are not in our mapping and not in the KG -> must be 0
Karma also types the linked entities (for example the AdministrativeUnit of a station);
our mapping leaves those types to the file of the linked entity, so they count as
'extra but already in the KG'.

Needs: pip install morph-kgc pyoxigraph
"""
import glob
import logging
import os
import shutil
import sys
import tempfile

import pyoxigraph as ox

from build_kg import materialize
from mapping_spec import ETYPES, short

logging.getLogger("morph_kgc").setLevel(logging.WARNING)


def triples(path, fmt):
    return {str(t) for t in ox.parse(path=path, format=fmt)}


def main(name, csv_file, karma_rdf, kg_dir):
    spec = next(s for s in ETYPES if short(s["etype"]) == name)
    here = os.path.dirname(os.path.abspath(__file__))
    mapping = os.path.join(here, "..", "mapping", name + ".rml.ttl")
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(csv_file, os.path.join(tmp, spec["etype"] + ".csv"))   # the name the mapping expects
        nt = os.path.join(tmp, "expected.nt")
        materialize(mapping, tmp, nt)
        expected = triples(nt, ox.RdfFormat.N_TRIPLES)
    fmt = ox.RdfFormat.N_TRIPLES if karma_rdf.endswith((".nt", ".n3")) else ox.RdfFormat.TURTLE
    try:
        karma = triples(karma_rdf, fmt)
    except SyntaxError:
        karma = triples(karma_rdf, ox.RdfFormat.TURTLE)
    missing = expected - karma
    extra = karma - expected
    kg = set()
    if extra:                                   # look the extra triples up in the KG files
        for p in glob.glob(os.path.join(kg_dir, "*.ttl")):
            if "_part" not in p:
                kg |= triples(p, ox.RdfFormat.TURTLE)
    in_kg = {t for t in extra if t in kg}
    unknown = extra - in_kg
    print(f"{name}: our mapping {len(expected)} triples, Karma {len(karma)} triples")
    print(f"  missing in Karma's RDF:          {len(missing)}")
    print(f"  extra, already in the KG:        {len(in_kg)}  (types of linked entities)")
    print(f"  extra, not in the KG:            {len(unknown)}")
    for label, group in (("missing", missing), ("extra, not in the KG", unknown)):
        for t in sorted(group)[:10]:
            print(f"    {label}: {t}")
    ok = not missing and not unknown
    print("  RESULT:", "same graph as our mapping" if ok else "DIFFERENT - see the lines above")
    return {"ok": ok, "ours": len(expected), "karma": len(karma), "missing": len(missing),
            "extra_in_kg": len(in_kg), "extra_not_in_kg": len(unknown)}


if __name__ == "__main__":
    sys.exit(0 if main(*sys.argv[1:5])["ok"] else 1)
