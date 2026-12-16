"""The evaluation of the final KG with the metrics of iTelos (L20).

    py evaluate_kg.py KG_DIR TELEOLOGY_OWL SPARQL_DIR OUT_DIR [STORE_DIR]

Writes to OUT_DIR:
  kg_statistics.csv         entities, data values and links of each entity type
  connectivity_matrix.csv   cell (X,X): data property values of X; cell (X,Y): values of the
                            object properties with domain X and range Y (L20, p. 440)
  connectivity.csv          EC(X) and PC(X) as defined in L20 (pp. 441-443), plus the same
                            numbers per entity, which can be compared between entity types
  construction.csv          the connectivity of the partial KG after each aligned file
  coverage.csv              coverage of the CQs and of the reference ontologies (pp. 429-436)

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

ET = "http://knowdive.disi.unitn.it/etype#"
ORDER = ["AdministrativeUnit_GID-45009", "WeatherStation_GID-45443", "WeatherVariable_GID-KGE24-07-0027",
         "WeatherObservation_GID-KGE24-07-0028", "ClimateNormal_GID-KGE24-07-0006",
         "LivestockStatistic_GID-KGE24-07-0007", "Zud_GID-KGE24-07-0008", "ZudImpact_GID-KGE24-07-0009"]


def short(iri):
    return iri.split("#")[-1].split("_GID-")[0]


def schema(owl_path):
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


def count(store, q):
    return int(next(iter(store.query(q)))[0].value)


def main(kg_dir, owl_path, sparql_dir, out_dir, store_dir=None):
    os.makedirs(out_dir, exist_ok=True)
    store = ox.Store(store_dir) if store_dir else ox.Store()
    if len(store) == 0:
        for p in turtle_files(kg_dir):
            load_turtle(store, p)
    ops, dps = schema(owl_path)
    types = [ET + t for t in ORDER]

    # ---- counts ------------------------------------------------------------------------
    entities = {t: count(store, f"SELECT (COUNT(?e) AS ?n) WHERE {{ ?e a <{t}> }}") for t in types}
    values = {}                       # (etype, data property) -> values
    for p, (dom, _) in dps.items():
        for t in dom:
            values[(t, p)] = count(store, f"SELECT (COUNT(*) AS ?n) WHERE {{ ?e a <{t}> ; <{p}> ?v }}")
    links = {p: count(store, f"SELECT (COUNT(*) AS ?n) WHERE {{ ?s <{p}> ?o }}") for p in ops}
    subjects_with = {p: count(store, f"SELECT (COUNT(DISTINCT ?s) AS ?n) WHERE {{ ?s <{p}> ?o }}") for p in ops}
    objects_with = {p: count(store, f"SELECT (COUNT(DISTINCT ?o) AS ?n) WHERE {{ ?s <{p}> ?o }}") for p in ops}

    # ---- statistics ----------------------------------------------------------------------
    with open(os.path.join(out_dir, "kg_statistics.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["entity_type", "entities", "data_properties", "data_values", "object_properties_out",
                    "links_out", "object_properties_in", "links_in"])
        for t in types:
            dp = [p for p, (dom, _) in dps.items() if t in dom]
            op_out = [p for p, (dom, _) in ops.items() if t in dom]
            op_in = [p for p, (_, rng) in ops.items() if t in rng]
            w.writerow([short(t), entities[t], len(dp), sum(values[(t, p)] for p in dp), len(op_out),
                        sum(links[p] for p in op_out), len(op_in), sum(links[p] for p in op_in)])
        w.writerow(["total", sum(entities.values()), len(dps), sum(values.values()), len(ops),
                    sum(links.values()), len(ops), sum(links.values())])

    # ---- connectivity matrix (L20 p. 440) ------------------------------------------------
    cell = {(x, y): 0 for x in types for y in types}
    self_links = {x: 0 for x in types}
    for x in types:
        cell[(x, x)] = sum(v for (t, p), v in values.items() if t == x)
    for p, (dom, rng) in ops.items():
        x, y = dom[0], rng[0]
        if x == y:
            self_links[x] += links[p]         # has_belong_to: unit -> unit
        else:
            cell[(x, y)] += links[p]
    with open(os.path.join(out_dir, "connectivity_matrix.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["X \\ Y"] + [short(y) for y in types])
        for x in types:
            row = []
            for y in types:
                v = cell[(x, y)]
                row.append(f"#{v} *{self_links[x]}" if x == y and self_links[x] else (f"#{v}" if x == y else v))
            w.writerow([short(x)] + row)

    # ---- EC and PC (L20 pp. 441-443) -------------------------------------------------------
    rows = []
    for x in types:
        op_x = [p for p, (dom, _) in ops.items() if x in dom]
        dp_x = [p for p, (dom, _) in dps.items() if x in dom]
        star = sum(cell[(x, y)] for y in types if y != x) + self_links[x]
        ec = star / len(op_x) if op_x else None
        pc = cell[(x, x)] / len(dp_x)
        n = entities[x]
        ec_entity = star / (n * len(op_x)) if op_x else None
        pc_entity = cell[(x, x)] / (n * len(dp_x))
        op_in = [p for p, (_, rng) in ops.items() if x in rng]
        links_in = sum(links[p] for p in op_in)
        rows.append([short(x), n, len(op_x), star, ec, ec_entity, len(dp_x), cell[(x, x)], pc, pc_entity,
                     len(op_in), links_in, links_in / (n * len(op_in)) if op_in else None])
    ec_kg = sum(r[4] for r in rows if r[4] is not None)
    pc_kg = sum(r[8] for r in rows)
    with open(os.path.join(out_dir, "connectivity.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["entity_type", "entities", "OP(X)", "object_values", "EC(X)", "EC per entity",
                    "DP(X)", "data_values", "PC(X)", "PC per entity", "OP into X", "links into X",
                    "links in per entity"])
        for r in rows:
            w.writerow([("" if v is None else (f"{v:.4f}" if isinstance(v, float) else v)) for v in r])
        w.writerow(["KG", sum(entities.values()), "", "", f"{ec_kg:.4f}", "", "", "", f"{pc_kg:.4f}", "", "", "", ""])

    # ---- construction (L20 pp. 444-448): add the aligned files one by one -------------------
    added, cons = [], []
    for x in types:
        new_links = [p for p, (dom, rng) in ops.items() if (x in dom or x in rng)
                     and all(t in added + [x] for t in dom + rng)]
        to_kg = [p for p in new_links if not (ops[p][0][0] == x and ops[p][1][0] == x)]
        case = "first file" if not added else ("2.1 linked" if to_kg else "2.2 not linked")
        n_links = sum(links[p] for p in to_kg)
        # entities of x with a link to an entity already in the KG
        linked = 0
        for p in to_kg:
            linked = max(linked, subjects_with[p] if ops[p][0][0] == x else objects_with[p])
        added.append(x)
        # entities of the partial KG that have at least one link (in or out) to another type
        connected = 0
        for t in added:
            ps = [p for p, (dom, rng) in ops.items() if (t in dom or t in rng) and dom[0] != rng[0]
                  and all(u in added for u in dom + rng)]
            if not ps:
                continue
            parts = []
            for p in ps:
                parts.append(f"{{ ?e <{p}> ?o }}" if t in ops[p][0] else f"{{ ?o <{p}> ?e }}")
            connected += count(store, f"SELECT (COUNT(DISTINCT ?e) AS ?n) WHERE {{ ?e a <{t}> . {' UNION '.join(parts)} }}")
        total = sum(entities[t] for t in added)
        cons.append([len(added), short(x), case, entities[x], ", ".join(short(p) for p in to_kg) or "-",
                     n_links, linked, total, connected, f"{connected / total:.4f}"])
    with open(os.path.join(out_dir, "construction.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["step", "entity_type", "case", "new_entities", "links_to_the_KG", "new_links",
                    "new_entities_linked", "entities_in_KG", "entities_linked_to_another_type", "share_linked"])
        w.writerows(cons)

    # ---- coverage (L20 pp. 429-436) -----------------------------------------------------------
    t_e = {short(t) for t in types}
    t_p = {p.split("#")[1] for p in list(ops) + list(dps)}
    cq_e = {"AdministrativeUnit", "WeatherStation", "WeatherObservation", "WeatherVariable",
            "LivestockStatistic", "Zud", "ZudImpact", "ClimateNormal"}     # Table 5, column Entities
    cq_p = set()
    for path in glob.glob(os.path.join(sparql_dir, "CQ*.rq")):
        cq_p |= set(re.findall(r"et:(has_[A-Za-z0-9_-]+)", open(path, encoding="utf-8").read()))
    sosa_classes = ["ActuatableProperty", "Actuation", "Actuator", "FeatureOfInterest", "ObservableProperty",
                    "Observation", "Platform", "Procedure", "Result", "Sample", "Sampler", "Sampling", "Sensor"]
    sosa_props = ["actsOnProperty", "madeByActuator", "hasFeatureOfInterest", "hasResult", "hasSample", "hosts",
                  "isActedOnBy", "isFeatureOfInterestOf", "isHostedBy", "isObservedBy", "isResultOf",
                  "isSampleOf", "madeActuation", "madeBySampler", "madeBySensor", "madeObservation",
                  "madeSampling", "observedProperty", "observes", "phenomenonTime", "usedProcedure",
                  "hasSimpleResult", "resultTime"]
    sosa_class_match = {"Platform": "WeatherStation (rdfs:seeAlso)",
                        "ObservableProperty": "WeatherVariable (rdfs:seeAlso)",
                        "Observation": "WeatherObservation, ClimateNormal (rdfs:seeAlso)"}
    sosa_prop_match = {"phenomenonTime": "has_date (rdfs:seeAlso)",
                       "hasSimpleResult": "has_value (same meaning)",
                       "observedProperty": "has_measure (same meaning, other direction)",
                       "madeObservation": "has_record (close: our station is the platform, not a sensor)"}
    schema_classes = {"AdministrativeArea": "AdministrativeUnit", "Place": "Location (general type)",
                      "Event": "Zud, Event (general type)", "Observation": "LivestockStatistic"}
    schema_props = {"containedInPlace": "has_belong_to", "containsPlace": "has_include",
                    "startDate": "has_start_date", "endDate": "has_end"}
    cov = [
        ["Teleontology vs CQs", "etype", len(cq_e), len(cq_e & t_e), len(cq_e & t_e) / len(cq_e),
         "the 8 entity types of Table 5"],
        ["Teleontology vs CQs", "property", len(cq_p), len(cq_p & t_p), len(cq_p & t_p) / len(cq_p),
         f"properties used by the 16 queries; not used by any CQ: {', '.join(sorted(t_p - cq_p))}"],
        ["Teleontology vs SOSA", "etype", len(sosa_classes), len(sosa_class_match),
         len(sosa_class_match) / len(sosa_classes), "; ".join(f"sosa:{k} = {v}" for k, v in sosa_class_match.items())],
        ["Teleontology vs SOSA", "property", len(sosa_props), len(sosa_prop_match),
         len(sosa_prop_match) / len(sosa_props), "; ".join(f"sosa:{k} = {v}" for k, v in sosa_prop_match.items())],
        ["Teleontology vs schema.org (fragment of Table 23)", "etype", len(schema_classes), len(schema_classes), 1.0,
         "; ".join(f"schema:{k} = {v}" for k, v in schema_classes.items())],
        ["Teleontology vs schema.org (fragment of Table 23)", "property", len(schema_props), len(schema_props), 1.0,
         "; ".join(f"schema:{k} = {v}" for k, v in schema_props.items())],
    ]
    with open(os.path.join(out_dir, "coverage.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["comparison", "level", "terms (alpha)", "covered (alpha and beta)", "coverage", "detail"])
        for r in cov:
            w.writerow(r[:4] + [f"{r[4]:.2f}", r[5]])
    for name in ("kg_statistics", "connectivity_matrix", "connectivity", "construction", "coverage"):
        print(f"== {name}")
        print(open(os.path.join(out_dir, name + ".csv"), encoding="utf-8").read())


if __name__ == "__main__":
    main(*sys.argv[1:6])
