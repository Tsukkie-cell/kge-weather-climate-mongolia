# Evaluation

Report: Section 10.

| Path | Content |
|---|---|
| `sparql/CQ01.rq` ... `CQ16.rq` | the 16 CQs as SPARQL 1.1 queries; the first two lines give the question and the answer of Phases 2–4 |
| `results/cq/CQxx.csv` | the result of each query on the final KG |
| `results/cq/cq_answers.csv` | the answer of the KG next to the answer of Phases 2–4: 16 of 16 the same |
| `results/kg_checks.csv` | the 78 checks of `validate_kg.py` (0 problems) |
| `results/hermit.txt` | HermiT on the teleology and the teleontology with a KG sample, before and after R14 |
| `results/kg_statistics.csv` | entities, data values and links of each entity type |
| `results/connectivity_matrix.csv`, `connectivity.csv` | connectivity matrix, entity connectivity EC and property connectivity PC (L20) |
| `results/construction.csv` | the connectivity of the KG after each aligned file is added |
| `results/coverage.csv` | coverage of the CQs and of the reference ontologies (SOSA, schema.org), etype and property level |
| `results/graphdb_check.csv` | the 16 queries in GraphDB 12.0: rows, milliseconds and whether the answer equals Oxigraph's |

## Run

    pip install pyoxigraph rdflib
    cd scripts
    py run_cqs.py "../../Phase 5 - Data Definition/kg" ../sparql ../results/cq
    py evaluate_kg.py "../../Phase 5 - Data Definition/kg" "../../Phase 4 - Knowledge Definition/WeatherClimateMongolia_teleology.owl" ../sparql ../results

The scripts read the six compressed `WeatherObservation_part*.ttl.gz` files as they are. The queries are plain SPARQL 1.1:
the same files run in GraphDB (*SPARQL* view). In GraphDB 12.0 all 16 give the same answers
(`results/graphdb_check.csv`; `results/graphdb-cq12.png` shows CQ12 in its SPARQL editor). CQ11 and CQ14 use `=`, `||`
and ranges instead of `IN`: GraphDB 12 returned no rows for `?year IN (2010, 2024)` on the `xsd:int` years.
