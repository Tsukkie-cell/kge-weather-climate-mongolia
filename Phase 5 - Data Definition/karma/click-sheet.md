# Karma click-sheet: the mapping of the eight aligned files

The same mapping as `../mapping/*.rml.ttl`, written as the clicks you make in Karma.
Ontology to import in Karma: `Phase 4 - Knowledge Definition/WeatherClimateMongolia_teleology.owl`.

## Settings of every worksheet

| Setting | Value |
|---|---|
| Model Name | the file name, e.g. `WeatherStation_GID-45443.csv` |
| Prefix | `wcm` |
| Base URI | `http://knowdive.disi.unitn.it/entity/weather-climate-mongolia/` |

Karma builds the IRI of an entity as Base URI + the value of the column whose semantic
type is *uri of Class*. Our identifiers are unique across all eight files, so one Base URI
is enough.

## How to read the tables

- **uri of X(n)**: semantic type *uri of Class*, class X, class node n (Karma shows `X1`, `X2`).
- **p of X(n)**: semantic type *Property of Class*, property p, class node n.
- **Literal type**: what to write in the *Literal Type* box of the dialog; empty for plain text.
- **Language**: what to write in the *Language* box; only for the two name columns of the units.
- Karma accepts only one semantic type on a column that is *uri of* a class. So first copy the
  identifier column: its menu → *PyTransform*, new column name `has_identifier_value`, code
  `return getValue("has_identifier_GID-38423")`. The original column is *uri of X(1)*, the copy is
  *has_identifier of X(1)*.
- **Link**: in the model graph, click the first class node, *Add Outgoing Link*, choose the
  property, then the second class node. The direction matters.
- Empty cells give no triple.

Class and property names are shortened here; in Karma they carry their `_GID-...` ending
(for example `AdministrativeUnit` is `AdministrativeUnit_GID-45009`).

## 1. AdministrativeUnit_GID-45009.csv (361 rows)

| Column | Semantic type | Literal type | Language |
|---|---|---|---|
| has_identifier_GID-38423 | uri of AdministrativeUnit(1) | | |
| has_identifier_value (PyTransform copy) | has_identifier of AdministrativeUnit(1) | | |
| has_name_GID-2@en | has_name of AdministrativeUnit(1) | | en |
| has_name_GID-2@mn | has_name of AdministrativeUnit(1) | | mn |
| has_administrative_unit_type_GID-KGE24-07-0004 | has_administrative_unit_type of AdministrativeUnit(1) | | |
| has_administrative_level_GID-KGE24-07-0005 | has_administrative_level of AdministrativeUnit(1) | xsd:int | |
| has_latitude_GID-45423 | has_latitude of AdministrativeUnit(1) | xsd:float | |
| has_longitude_GID-45429 | has_longitude of AdministrativeUnit(1) | xsd:float | |
| has_belong_to_GID-106011 | uri of AdministrativeUnit(2) (choose *AdministrativeUnit (add)*) | | |

Link: AdministrativeUnit1 → has_belong_to_GID-106011 → AdministrativeUnit2

## 2. WeatherStation_GID-45443.csv (49 rows)

| Column | Semantic type | Literal type |
|---|---|---|
| has_identifier_GID-38423 | uri of WeatherStation(1) | |
| has_identifier_value (PyTransform copy) | has_identifier of WeatherStation(1) | |
| has_name_GID-2 | has_name of WeatherStation(1) | |
| has_name_GID-2_alt | has_name of WeatherStation(1) | |
| has_latitude_GID-45423 | has_latitude of WeatherStation(1) | xsd:float |
| has_longitude_GID-45429 | has_longitude of WeatherStation(1) | xsd:float |
| has_include_GID-105576 | uri of AdministrativeUnit(1) | |

Link: AdministrativeUnit1 → has_include_GID-105576 → WeatherStation1

## 3. WeatherVariable_GID-KGE24-07-0027.csv (11 rows)

| Column | Semantic type | Literal type |
|---|---|---|
| has_identifier_GID-38423 | uri of WeatherVariable(1) | |
| has_identifier_value (PyTransform copy) | has_identifier of WeatherVariable(1) | |
| has_name_GID-2 | has_name of WeatherVariable(1) | |
| has_unit_of_measurement_GID-64359 | has_unit_of_measurement of WeatherVariable(1) | |
| has_time_granularity_GID-KGE24-07-0010 | has_time_granularity of WeatherVariable(1) | |

No link.

## 4. WeatherObservation: `samples/WeatherObservation_sample_Tsetserleg_2024-2025.csv` (2,152 rows)

The full file has 1,518,757 rows, too many for Karma's interface; the sample has every
observation of Tsetserleg station from 1 January 2024 (all 11 variables).

| Column | Semantic type | Literal type |
|---|---|---|
| has_identifier_GID-38423 | uri of WeatherObservation(1) | |
| has_identifier_value (PyTransform copy) | has_identifier of WeatherObservation(1) | |
| has_date_GID-73018 | has_date of WeatherObservation(1) | xsd:dateTime |
| has_value_GID-31440 | has_value of WeatherObservation(1) | xsd:float |
| has_record_GID-97397 | uri of WeatherStation(1) | |
| has_measure_GID-95789 | uri of WeatherVariable(1) | |

Links: WeatherStation1 → has_record_GID-97397 → WeatherObservation1;
WeatherVariable1 → has_measure_GID-95789 → WeatherObservation1

## 5. ClimateNormal_GID-KGE24-07-0006.csv (1,267 rows)

| Column | Semantic type | Literal type |
|---|---|---|
| has_identifier_GID-38423 | uri of ClimateNormal(1) | |
| has_identifier_value (PyTransform copy) | has_identifier of ClimateNormal(1) | |
| has_reference_period_GID-KGE24-07-0011 | has_reference_period of ClimateNormal(1) | |
| has_month_of_the_normal_GID-KGE24-07-0012 | has_month_of_the_normal of ClimateNormal(1) | xsd:int |
| has_value_GID-31440 | has_value of ClimateNormal(1) | xsd:float |
| has_normals_GID-KGE24-07-0018 | uri of WeatherStation(1) | |
| has_average_GID-95756 | uri of WeatherVariable(1) | |

Links: WeatherStation1 → has_normals_GID-KGE24-07-0018 → ClimateNormal1;
WeatherVariable1 → has_average_GID-95756 → ClimateNormal1

## 6. LivestockStatistic_GID-KGE24-07-0007.csv (3,850 rows)

| Column | Semantic type | Literal type |
|---|---|---|
| has_identifier_GID-38423 | uri of LivestockStatistic(1) | |
| has_identifier_value (PyTransform copy) | has_identifier of LivestockStatistic(1) | |
| has_calendar_year_GID-73242 | has_calendar_year of LivestockStatistic(1) | xsd:int |
| has_kind_of_livestock_GID-KGE24-07-0013 | has_kind_of_livestock of LivestockStatistic(1) | |
| has_head_count_GID-KGE24-07-0014 | has_head_count of LivestockStatistic(1) | xsd:int |
| has_loss_of_adult_animals_GID-KGE24-07-0015 | has_loss_of_adult_animals of LivestockStatistic(1) | xsd:int |
| has_report_GID-97244 | uri of AdministrativeUnit(1) | |

Link: AdministrativeUnit1 → has_report_GID-97244 → LivestockStatistic1

## 7. Zud_GID-KGE24-07-0008.csv (11 rows)

| Column | Semantic type | Literal type |
|---|---|---|
| has_identifier_GID-38423 | uri of Zud(1) | |
| has_identifier_value (PyTransform copy) | has_identifier of Zud(1) | |
| has_name_GID-2 | has_name of Zud(1) | |
| has_start_date_GID-KGE24-07-0029 | has_start_date of Zud(1) | xsd:dateTime |
| has_end_GID-73583 | has_end of Zud(1) | xsd:dateTime |
| has_GLIDE_number_GID-KGE24-07-0017 | has_GLIDE_number of Zud(1) | |
| has_evidence_GID-31284 | has_evidence of Zud(1) | |

No link.

## 8. ZudImpact_GID-KGE24-07-0009.csv (152 rows)

| Column | Semantic type | Literal type |
|---|---|---|
| has_identifier_GID-38423 | uri of ZudImpact(1) | |
| has_identifier_value (PyTransform copy) | has_identifier of ZudImpact(1) | |
| has_loss_of_adult_animals_GID-KGE24-07-0015 | has_loss_of_adult_animals of ZudImpact(1) | xsd:int |
| has_loss_rate_GID-KGE24-07-0016 | has_loss_rate of ZudImpact(1) | xsd:float |
| has_cause_GID-100755 | uri of Zud(1) | |
| has_suffer_GID-103071 | uri of AdministrativeUnit(1) | |

Links: Zud1 → has_cause_GID-100755 → ZudImpact1;
AdministrativeUnit1 → has_suffer_GID-103071 → ZudImpact1

## After each worksheet

1. Worksheet menu → *Publish* → *Model*, then download the model from the *R2RML Model* link
   in the worksheet menu and save it as `models/<EntityType>-model.ttl`
   (for example `models/WeatherStation-model.ttl`). This is the mapping model of L18.
2. Worksheet menu → *Publish* → *RDF*, with *Add Inverse Properties* off → *Publish*. Open the
   *RDF* link next to the worksheet title and save it as `rdf/<EntityType>.ttl`
   (`.nt` if Karma gives N-Triples; the check reads both).

## Check all eight worksheets

From the `scripts` folder (once: `pip install morph-kgc pyoxigraph`):

```
py check_all_karma.py
```

For every entity type it runs our RML mapping on the same CSV file that was loaded in Karma
and compares the triples with Karma's RDF. Each line of the summary should end with
`same graph`; the table is also written to `check_results.csv`. Karma also types the linked
entities (for example the unit of each station); those triples are already in the KG and are
counted as *extra, in the KG*. One worksheet alone:

```
py check_karma_rdf.py WeatherStation "<path>\WeatherStation_GID-45443.csv" "..\karma\rdf\WeatherStation.ttl" ..\kg
```
