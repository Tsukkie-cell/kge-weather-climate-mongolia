# Phase 5 - Data Definition (Entity Definition)

Input: the eight aligned files and the teleology of Phase 4. Output: the mapping models and
the final KG. Report: Section 9.

| Folder | Content |
|---|---|
| `mapping/` | one RML mapping per entity type (`*.rml.ttl`): entity IRIs, semantic types, datatypes, language tags and the 9 links |
| `karma/` | `click-sheet.md` (the same mapping as Karma clicks), `samples/` (the observation sample for Karma), `models/`, `rdf/` and `reports/` (the models, the RDF and the reports published by Karma for the 8 worksheets), `check_results.csv` (written by `check_all_karma.py`: 8 of 8 give the same graph as the RML mapping) |
| `kg/` | the final KG in Turtle: one file per entity type; the observations in six parts, split by station and gzip-compressed (the scripts read them as they are; for GraphDB see the main README); `manifest.csv` with triples and SHA-256 of every uncompressed file |
| `scripts/` | the scripts below |

## Entity IRIs and identifying sets

IRI of an entity: `http://knowdive.disi.unitn.it/entity/weather-climate-mongolia/` + its
`has_identifier_GID-38423` value. The identifiers are unique across all eight files.

| Entity type | Identifier (example) | Identifying set |
|---|---|---|
| AdministrativeUnit | P-code (`MN65`) | {has_identifier} |
| WeatherStation | GHCN ID, or `NSO-` + name for the 8 NSO-only stations (`MGM00044282`) | {has_identifier} |
| WeatherVariable | `TMIN_D` | {has_identifier} |
| Zud | `ZUD-2023-2024` | {has_identifier} |
| WeatherObservation | station_variable_date (`MGM00044282_TMIN_D_2024-12-02`) | {station (has_record), variable (has_measure), has_date} |
| ClimateNormal | station_variable_period_month | {station (has_normals), variable (has_average), has_reference_period, has_month_of_the_normal} |
| LivestockStatistic | unit_year_kind (`MN65_2024_sheep`) | {unit (has_report), has_calendar_year, has_kind_of_livestock} |
| ZudImpact | zud_unit (`ZUD-2023-2024_MN65`) | {zud (has_cause), unit (has_suffer)} |

## Rebuild the KG

    pip install morph-kgc pyoxigraph rdflib
    cd scripts
    py make_mappings.py ../mapping
    py build_kg.py <unzipped AlignedDatasets folder> ../mapping ../kg
    py validate_kg.py <unzipped AlignedDatasets folder> ../kg "../../Phase 4 - Knowledge Definition/WeatherClimateMongolia_teleology.owl" ../../Evaluation/results/kg_checks.csv

| Script | What it does |
|---|---|
| `mapping_spec.py` | the mapping as a table: column, property, datatype, language, link direction |
| `make_mappings.py` | writes the RML files from `mapping_spec.py` |
| `build_kg.py` | runs every RML file with Morph-KGC and writes Turtle; the observation file is run in six parts of at most 300,000 rows |
| `validate_kg.py` | 78 checks: the triples of each entity type equal the triples rebuilt from its aligned file by a second, independent program; one entity per row; identifiers; domains and ranges of the 9 links; domains, datatypes and valid values of the 21 data properties (read from the files); identifying sets. On the full KG it runs for 1–1.5 hours, most of it in the SPARQL checks over the 1.5 million observations |
| `check_karma_rdf.py` | compares the RDF published by Karma for one worksheet with our mapping of the same file |
| `check_all_karma.py` | runs `check_karma_rdf.py` for all eight worksheets (Karma's files in `karma/models` and `karma/rdf`) and writes `karma/check_results.csv` |
| `owlapi/` | refinement R14 (range of has_name) and the HermiT check, with the OWL API of Protégé 5.6.9 |
