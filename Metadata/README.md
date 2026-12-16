# Metadata

Report: Section 11. The metadata follows the iTelos metadata schema of L20 (after NISO) in its three
layers: the people, the project and the datasets. Every column of the sheets is an attribute of the
schema (`ds:...`).

| File | Content |
|---|---|
| `metadata.xlsx` | the three layers as sheets: People, Project, Datasets |
| `people.csv`, `project.csv`, `datasets.csv` | the same sheets as CSV |
| `kg-metadata.ttl` | the same, readable by machines: a DCAT catalog of the 12 datasets of the Datasets sheet, and the final KG in detail with DCAT and VoID |
| `property_counts.json` | the triples of each property of the KG, read by `make_metadata.py` for VoID |
| `make_metadata.py` | writes all of the above: `pip install openpyxl`, then `py make_metadata.py` |

## The three layers

- **People** (2 rows): the members, their affiliation, their web page and their role in the project.
- **Project** (1 row): title, address, keywords, type, description, start and end date, funding,
  the resources it took as input and the ones it produced, coordinator.
- **Datasets** (12 rows): every resource the project published, from the PFSheet of Phase 1 to the
  final KG, the Karma mapping models and the 16 queries. For each: name, description, licence, address,
  keywords, publisher, creator, owner, domain, language, level, size, date, version, format and its path
  in this repository.

## kg-metadata.ttl

- `<#catalog>`, a `dcat:Catalog`: the 12 datasets, each with title, description, creators, publisher,
  licence, date, version, languages, keywords, its page in this repository and, for a single file, a
  direct download link with media type and size.
- `<#kg>`, a `dcat:Dataset` and `void:Dataset`: the final KG with its sources (NSO Mongolia, NOAA
  GHCN-Daily, COD-AB Mongolia, ReliefWeb, IFRC GO), place (Mongolia, GeoNames 2029969) and period
  (1991–2025), the teleontology it conforms to, its IRI space and an example entity, 9,152,310 triples,
  the entities of each of its 8 classes and the triples of each of its 31 properties, and its 13 files
  as distributions and data dumps.

The identifiers `<#catalog>`, `<#kg>`, `<#d01>` … resolve to this file on GitHub. Every other address in
the sheets and in `kg-metadata.ttl` points to a file or folder of this repository.

## Licences

- Data (Phase 2 dataset, filtered and aligned datasets, the KG): CC BY-NC 4.0. The station data of
  NOAA GHCN-Daily may not be passed on for commercial use (WMO Resolution 40).
- Language and knowledge resources, mappings and queries: CC BY 4.0.
- Code (all `scripts` folders and `make_metadata.py`): Apache License 2.0.

## How to cite

`CITATION.cff` in the root of the repository; GitHub shows it as *Cite this repository*.
