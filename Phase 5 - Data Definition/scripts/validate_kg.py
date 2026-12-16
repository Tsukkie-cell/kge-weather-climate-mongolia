"""Check the final KG against the aligned files and the teleology.

    py validate_kg.py ALIGNED_DIR KG_DIR TELEOLOGY_OWL OUT_CSV

Checks (each must give 0 problems):
  1. triples      the triples of each entity type are exactly the triples that the
                  mapping gives for the aligned file, rebuilt here independently of the
                  RML files and Morph-KGC (same IRIs, same values, same datatypes)
  2. entities     one entity per row, one entity type per entity
  3. identifiers  has_identifier equals the end of the entity IRI
  4. links        both ends of every object property exist and have the domain and
                  range types of the property
  5. domains      the subject of every data property has a type of its domain
  6. datatypes    every value has the datatype of the property's range (names: @en/@mn
                  or a plain string) and is a valid value of it (read from the files:
                  a triple store would normalise xsd:int to xsd:integer)
  7. identifying sets   no two entities of a type share the values of its identifying set

Needs: pip install pyoxigraph rdflib
"""
import csv
import glob
import gzip
import os
import re
import sys

import pyoxigraph as ox
from rdflib import Graph, OWL, RDF, RDFS, URIRef
from rdflib.collection import Collection

from mapping_spec import BASE, ET, ETYPES, ID, short


def turtle_files(kg_dir, pattern="*.ttl"):
    """The Turtle files of the KG that match pattern. A file kept compressed (.ttl.gz, as the
    observations are in the repository) is read as it is, unless its unpacked copy is there too."""
    files = set(glob.glob(os.path.join(kg_dir, pattern)))
    for gz in glob.glob(os.path.join(kg_dir, pattern + ".gz")):
        if gz[:-3] not in files:
            files.add(gz)
    return sorted(files)


def read_turtle(path):
    """The triples of one Turtle file, compressed (.gz) or not."""
    if path.endswith(".gz"):
        with gzip.open(path, "rb") as f:
            yield from ox.parse(input=f, format=ox.RdfFormat.TURTLE)
    else:
        yield from ox.parse(path=path, format=ox.RdfFormat.TURTLE)


def load_turtle(store, path):
    """Load one Turtle file, compressed (.gz) or not, into the store."""
    if path.endswith(".gz"):
        with gzip.open(path, "rb") as f:
            store.bulk_load(input=f, format=ox.RdfFormat.TURTLE)
    else:
        store.bulk_load(path=path, format=ox.RdfFormat.TURTLE)

PREFIX = f"PREFIX et: <{ET}>\nPREFIX xsd: <http://www.w3.org/2001/XMLSchema#>\n" \
         "PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>\n"

# the identifying set of every entity type (Section 9.2 of the report)
IDENTIFYING_SETS = {
    "AdministrativeUnit_GID-45009": ["has_identifier_GID-38423"],
    "WeatherStation_GID-45443": ["has_identifier_GID-38423"],
    "WeatherVariable_GID-KGE24-07-0027": ["has_identifier_GID-38423"],
    "Zud_GID-KGE24-07-0008": ["has_identifier_GID-38423"],
    "WeatherObservation_GID-KGE24-07-0028": ["^has_record_GID-97397", "^has_measure_GID-95789", "has_date_GID-73018"],
    "ClimateNormal_GID-KGE24-07-0006": ["^has_normals_GID-KGE24-07-0018", "^has_average_GID-95756",
                                        "has_reference_period_GID-KGE24-07-0011", "has_month_of_the_normal_GID-KGE24-07-0012"],
    "LivestockStatistic_GID-KGE24-07-0007": ["^has_report_GID-97244", "has_calendar_year_GID-73242",
                                             "has_kind_of_livestock_GID-KGE24-07-0013"],
    "ZudImpact_GID-KGE24-07-0009": ["^has_cause_GID-100755", "^has_suffer_GID-103071"],
}


def schema(owl_path):
    """Domains and ranges of the properties of the teleology."""
    g = Graph()
    g.parse(owl_path)

    def names(p, what):
        out = []
        for o in g.objects(p, what):
            if isinstance(o, URIRef):
                out.append(str(o))
            else:
                for u in g.objects(o, OWL.unionOf):
                    out += [str(x) for x in Collection(g, u)]
        return out
    ops = {str(p): (names(p, RDFS.domain), names(p, RDFS.range)) for p in g.subjects(RDF.type, OWL.ObjectProperty)}
    dps = {str(p): (names(p, RDFS.domain), names(p, RDFS.range)) for p in g.subjects(RDF.type, OWL.DatatypeProperty)}
    return ops, dps


def expected_triples(aligned_dir):
    """rdf:type per row + one triple per non-empty mapped cell, per entity type.
    Two cells that give the same triple count once (a station whose GHCN and NSO
    names are spelled the same has one has_name value)."""
    exp = {}
    for spec in ETYPES:
        rows = n = 0
        with open(os.path.join(aligned_dir, spec["etype"] + ".csv"), newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                rows += 1
                triples = {("rdf:type",)}
                triples |= {(prop, dt, lang, row[c]) for c, prop, dt, lang in spec["literals"] if row[c] != ""}
                triples |= {(prop, d, row[c]) for c, prop, d, _ in spec["links"] if row[c] != ""}
                n += len(triples)
        exp[spec["etype"]] = (rows, n)
    return exp


XSD = "http://www.w3.org/2001/XMLSchema#"
RDF_TYPE = ox.NamedNode("http://www.w3.org/1999/02/22-rdf-syntax-ns#type")


def row_triples(spec, row):
    """The triples of one row, built directly from mapping_spec (not from the RML files)."""
    s = ox.NamedNode(BASE + row[ID])
    out = {str(ox.Triple(s, RDF_TYPE, ox.NamedNode(ET + spec["etype"])))}
    for col, prop, dt, lang in spec["literals"]:
        if row[col] != "":
            lit = ox.Literal(row[col], language=lang) if lang else ox.Literal(row[col], datatype=ox.NamedNode(XSD + dt))
            out.add(str(ox.Triple(s, ox.NamedNode(ET + prop), lit)))
    for col, prop, direction, _ in spec["links"]:
        if row[col] != "":
            o = ox.NamedNode(BASE + row[col])
            out.add(str(ox.Triple(s, ox.NamedNode(ET + prop), o) if direction == "->" else ox.Triple(o, ox.NamedNode(ET + prop), s)))
    return out


def kg_files(kg_dir, name):
    return sorted(turtle_files(kg_dir, name + ".ttl") + turtle_files(kg_dir, name + "_part*.ttl"))


def compare_with_files(aligned_dir, kg_dir):
    """Per entity type: triples expected from the aligned file vs triples in the KG files.
    The observations are compared file by file (each part holds whole stations)."""
    result = {}
    for spec in ETYPES:
        name = short(spec["etype"])
        files = kg_files(kg_dir, name)
        missing = extra = got_n = exp_n = 0
        if spec["etype"].startswith("WeatherObservation"):
            for path in files:
                got = {str(t) for t in read_turtle(path)}
                stations = {t.split("> <")[0].split("/")[-1].split("_")[0] for t in got if "#has_record_" in t}
                exp = set()
                with open(os.path.join(aligned_dir, spec["etype"] + ".csv"), newline="", encoding="utf-8") as f:
                    for row in csv.DictReader(f):
                        if row["has_record_GID-97397"] in stations:
                            exp |= row_triples(spec, row)
                missing += len(exp - got)
                extra += len(got - exp)
                got_n += len(got)
                exp_n += len(exp)
        else:
            got = set()
            for path in files:
                got |= {str(t) for t in read_turtle(path)}
            exp = set()
            with open(os.path.join(aligned_dir, spec["etype"] + ".csv"), newline="", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    exp |= row_triples(spec, row)
            missing, extra, got_n, exp_n = len(exp - got), len(got - exp), len(got), len(exp)
        result[spec["etype"]] = (exp_n, got_n, missing, extra)
    return result


INT32 = (-2147483648, 2147483647)
FLOAT = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$")
INT = re.compile(r"^[+-]?\d+$")
DATETIME = re.compile(r"^-?\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})?$")


def literal_problems(kg_dir, dps):
    """Datatype and lexical form of every value of every data property, read from the files."""
    problems = {p: 0 for p in dps}
    for path in turtle_files(kg_dir):
        for t in read_turtle(path):
            p = t.predicate.value
            if p not in dps:
                continue
            o = t.object
            rng = dps[p][1][0]
            if not isinstance(o, ox.Literal):
                problems[p] += 1
                continue
            dt = o.datatype.value
            if p.endswith("has_name_GID-2"):
                ok = (dt == XSD + "string") or (o.language in ("en", "mn"))
            elif rng == XSD + "int":
                ok = dt == rng and INT.match(o.value) is not None and INT32[0] <= int(o.value) <= INT32[1]
            elif rng == XSD + "float":
                ok = dt == rng and FLOAT.match(o.value) is not None
            elif rng == XSD + "dateTime":
                ok = dt == rng and DATETIME.match(o.value) is not None
            else:
                ok = dt == rng
            problems[p] += 0 if ok else 1
    return problems


def count_file_triples(kg_dir):
    got = {}
    for spec in ETYPES:
        name = short(spec["etype"])
        files = kg_files(kg_dir, name)
        got[spec["etype"]] = sum(sum(1 for _ in read_turtle(p)) for p in files)
    return got


def one(store, query):
    return int(next(iter(store.query(PREFIX + query)))[0].value)


def main(aligned_dir, kg_dir, owl_path, out_csv, store_dir=None):
    results = []

    def record(check, detail, problems):
        results.append((check, detail, problems))
        print(f"{'ok ' if problems == 0 else 'BAD'} {check}: {detail} -> {problems}", flush=True)

    exp = expected_triples(aligned_dir)
    same = compare_with_files(aligned_dir, kg_dir)
    for etype, (n_exp, n_got, missing, extra) in same.items():
        record("triples", f"{short(etype)}: expected {n_exp}, in the KG files {n_got}; missing {missing}, extra {extra}",
               missing + extra + abs(n_exp - n_got))

    store = ox.Store(store_dir) if store_dir else ox.Store()
    if len(store) == 0:                       # an on-disk store from an earlier run is reused
        for p in turtle_files(kg_dir):
            load_turtle(store, p)
    print("loaded", len(store), "triples", flush=True)
    ops, dps = schema(owl_path)

    etypes = " ".join(f"et:{s['etype']}" for s in ETYPES)
    for etype, (rows, n) in exp.items():
        k = one(store, f"SELECT (COUNT(?e) AS ?n) WHERE {{ ?e a et:{etype} }}")
        record("entities", f"{short(etype)}: rows {rows}, entities {k}", abs(rows - k))
    k = one(store, f"""SELECT (COUNT(*) AS ?n) WHERE {{ ?e a ?t1, ?t2 . FILTER(?t1 != ?t2)
                     VALUES ?t1 {{ {etypes} }} VALUES ?t2 {{ {etypes} }} }}""")
    record("entities", "entities with two entity types", k)
    k = one(store, f"SELECT (COUNT(*) AS ?n) WHERE {{ ?e et:{ID} ?id . FILTER(STR(?e) != CONCAT(\"{BASE}\", ?id)) }}")
    record("identifiers", "has_identifier differs from the IRI", k)
    k = one(store, f"""SELECT (COUNT(*) AS ?n) WHERE {{ ?e a ?t . VALUES ?t {{ {etypes} }}
                     FILTER NOT EXISTS {{ ?e et:{ID} ?id }} }}""")
    record("identifiers", "entities without has_identifier", k)

    for p, (dom, rng) in sorted(ops.items()):
        name = p.split("#")[1]
        total = one(store, f"SELECT (COUNT(*) AS ?n) WHERE {{ ?s <{p}> ?o }}")
        bad = one(store, f"""SELECT (COUNT(*) AS ?n) WHERE {{ ?s <{p}> ?o .
                  FILTER (NOT EXISTS {{ ?s a ?d . VALUES ?d {{ {' '.join('<'+d+'>' for d in dom)} }} }}
                       || NOT EXISTS {{ ?o a ?r . VALUES ?r {{ {' '.join('<'+r+'>' for r in rng)} }} }}) }}""")
        record("links", f"{name}: {total} links, domain or range missing", bad)

    lit = literal_problems(kg_dir, dps)
    for p, (dom, rng) in sorted(dps.items()):
        name = p.split("#")[1]
        total = one(store, f"SELECT (COUNT(*) AS ?n) WHERE {{ ?s <{p}> ?o }}")
        bad = one(store, f"""SELECT (COUNT(*) AS ?n) WHERE {{ ?s <{p}> ?o .
                  FILTER NOT EXISTS {{ ?s a ?d . VALUES ?d {{ {' '.join('<'+d+'>' for d in dom)} }} }} }}""")
        record("domains", f"{name}: {total} values, subject outside the domain", bad)
        shown = "xsd:string or @en/@mn" if name == "has_name_GID-2" else rng[0].replace(XSD, "xsd:")
        record("datatypes", f"{name}: values that are not a valid {shown} (read from the files)", lit[p])

    for etype, props in IDENTIFYING_SETS.items():
        pattern, keys = [], []
        for i, p in enumerate(props):
            v = f"?k{i}"
            keys.append(v)
            pattern.append(f"{v} et:{p[1:]} ?e ." if p.startswith("^") else f"?e et:{p} {v} .")
        q = f"""SELECT (COUNT(*) AS ?n) WHERE {{ SELECT {' '.join(keys)} WHERE {{ ?e a et:{etype} . {' '.join(pattern)} }}
                GROUP BY {' '.join(keys)} HAVING (COUNT(?e) > 1) }}"""
        dup = one(store, q)
        record("identifying sets", f"{short(etype)} {{{', '.join(props)}}}: duplicate value sets", dup)

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["check", "detail", "problems"])
        w.writerows(results)
    bad = sum(1 for r in results if r[2])
    print(f"{len(results)} checks, {bad} with problems")
    return store


if __name__ == "__main__":
    main(*sys.argv[1:5])
