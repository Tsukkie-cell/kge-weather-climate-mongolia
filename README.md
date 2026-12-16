# Weather and Climate Change in Mongolia: a knowledge graph

Knowledge Graph Engineering project, National University of Mongolia, November–December 2026.
Built with the iTelos methodology.

| Member | Roles |
|---|---|
| Amarzolboo | Project Manager, Knowledge Engineer |
| Baasandulam | Domain Expert, Data Scientist |

The KG links the weather of Mongolia with its effect on herding: 49 weather stations and
their 1,518,757 daily, monthly and yearly observations (1991–2025), the 1991–2020 climate
normals, the 361 administrative units (aimags, the capital, sums and districts), the livestock
statistics of each aimag and year, and the 11 zud winters since 1999 with their impact on each
aimag. It answers the 16 competency questions (CQs) of four personas: a herder, an
emergency officer, a student of environmental science and a journalist (`Phase 1 - Purpose Formalization`).

## The final KG in numbers

| | |
|---|---|
| Entity types | 8 (teleology: 14 classes; teleontology: 21 classes) |
| Properties | 9 object properties, 21 data properties |
| Entities | 1,524,458 |
| Triples (data) | 9,152,310 |
| Checks of the KG | 78 of 78 pass (`Evaluation/results/kg_checks.csv`) |
| CQs as SPARQL 1.1 | 16 of 16; all give the answers of Phases 2–4 (`Evaluation/results/cq/cq_answers.csv`) |

## Repository

| Folder | Content |
|---|---|
| `Documentation` | the project report (all phases) |
| `Phase 1 - Purpose Formalization` | PFSheet and ER model (version 2) |
| `Phase 2 - Information Gathering` | the collected and cleaned dataset |
| `Phase 3 - Language Definition` | language resource v1, filtered resources |
| `Phase 4 - Knowledge Definition` | teleontology and teleology (OWL), language resource v2, aligned datasets |
| `Phase 5 - Data Definition` | mapping models (RML and Karma), the final KG (Turtle), scripts |
| `Evaluation` | the 16 CQs in SPARQL, their results, the checks and the iTelos metrics |
| `Metadata` | people, project and dataset metadata (iTelos schema); a DCAT catalog of the 12 datasets and a DCAT/VoID description of the KG |

## Metadata and citation

- `Metadata/metadata.xlsx` (and the same sheets as CSV): the iTelos metadata in its three layers,
  people (2), project (1) and datasets (12), one column per attribute of the schema (L20).
- `Metadata/kg-metadata.ttl`: the same, readable by machines: a DCAT catalog of the 12 datasets with
  licences, versions and download links, and the final KG in detail with DCAT and VoID.
- `CITATION.cff`: how to cite the KG (GitHub: *Cite this repository*).

## Load the KG into GraphDB

1. Install GraphDB and create a repository (ours: `weather-climate-mongolia`, default ruleset RDFS-Plus
   (Optimized)). GraphDB Free is enough; since version 11 it needs a free license file, which comes by email
   from the download page.
2. *Import → Upload RDF files*: `Phase 4 - Knowledge Definition/WeatherClimateMongolia_teleontology.owl`
   and the 13 Turtle files of `Phase 5 - Data Definition/kg`, then *Import* with the default settings.
   We loaded the unpacked `.ttl` files of the FinalKG zip; the upload dialog of GraphDB 12 also accepts
   the `.ttl.gz` files. Every file is below the upload limit (1 GB in GraphDB 12).
3. The repository then holds 9,152,803 explicit statements: the 9,152,310 triples of the KG and the 493 of
   the teleontology. GraphDB 12 Free imported them in about three minutes.
4. Run the queries of `Evaluation/sparql` in the *SPARQL* view; compare with `Evaluation/results/cq`.
   On 17 December 2026 all 16 gave the same answers in GraphDB 12.0 as in Oxigraph
   (`Evaluation/results/graphdb_check.csv`).

## IRIs

- Schema: `http://knowdive.disi.unitn.it/etype#` + the class or property name (Protégé guideline).
- Entities: `http://knowdive.disi.unitn.it/entity/weather-climate-mongolia/` + the identifier,
  for example `.../MGM00044282` (Tsetserleg station) or `.../MN65` (Arkhangai aimag).

## Licences

- Data resources (Phase 2 dataset, filtered and aligned datasets, the KG): CC BY-NC 4.0.
  The station data of NOAA GHCN-Daily may not be passed on for commercial use (WMO Resolution 40).
  Sources: NSO Mongolia (1212.mn), NOAA GHCN-Daily, COD-AB Mongolia (OCHA, CC BY-IGO), ReliefWeb and IFRC reports.
- Language and knowledge resources (language resource, teleontology, teleology, mappings, queries): CC BY 4.0.
- Code (all `scripts` folders and `Metadata/make_metadata.py`): Apache License 2.0 (`LICENSE`).
