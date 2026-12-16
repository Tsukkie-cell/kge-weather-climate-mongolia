# Phase 4 - Knowledge Definition

| File | Content |
|---|---|
| `WeatherClimateMongolia_teleontology.owl` | the knowledge teleontology (RDF/XML): frame, 7 UKC general types, 8 entity types, 9 object and 21 data properties |
| `WeatherClimateMongolia_teleology.owl` | the teleology: the 8 entity types directly under their kind, the same 30 properties |
| `LanguageResource_WeatherClimateMongolia_v2.xlsx` | language resource v2: a concept ID for every element of the teleology (R13) |
| `AlignedDatasets.zip` | one CSV file per entity type, column names = properties of the teleology, with README and scripts |
| `submitted/KnowledgeTeleontology.zip` | the two OWL files as submitted on 10 December 2026 (version 1) |
| `scripts/` | `build_owl.py`, `make_language_resource_v2.py`, `align_datasets.py`, `check_aligned.py`, `evaluate_cqs.py` |

**Version 2 of the OWL files (refinement R14, Phase 5).** HermiT found the teleology together
with the KG inconsistent: the names of the administrative units carry a language tag (`@en`,
`@mn`, decision K8), and a language-tagged string is not an `xsd:string`. The range of
`has_name_GID-2` and its four `some` restrictions are now `rdf:PlainLiteral` (strings with or
without a language tag). Nothing else changed (5 lines in each file). Both files were saved with
the OWL API of Protégé 5.6.9 and are consistent with HermiT 1.4.3.456, alone and with the KG.
Report: Sections 8 and 9.
