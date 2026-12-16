"""Phase 4, Dataset Alignment: reshape the Phase 3 filtered files to match the teleology.

One output file per teleology entity type. Column names are the teleology's property
names (with their concept IDs); values are written in the property's datatype:
  string, int, float as they are; dates as dateTime (1991-01-01 -> 1991-01-01T00:00:00).
Four types had no identifier in Phase 3; each gets one built from the columns that are
unique together. The three observation files become one WeatherObservation file.
A link (object property) is a column holding the identifier of the linked entity.

Run from the folder that holds filtered/ (the Phase 3 output):
    py phase4_kit/align_datasets.py filtered aligned
Writes aligned/<EntityType>.csv (8 files), aligned/README.md, aligned/align_log.csv.
The Phase 3 files are only read.
"""
import sys
from pathlib import Path

import pandas as pd

# ------------------------------------------------------------------ property names (teleology)
ID, NAME = "has_identifier_GID-38423", "has_name_GID-2"
LAT, LON = "has_latitude_GID-45423", "has_longitude_GID-45429"
UTYPE, LEVEL = "has_administrative_unit_type_GID-KGE24-07-0004", "has_administrative_level_GID-KGE24-07-0005"
UOM, GRAN = "has_unit_of_measurement_GID-64359", "has_time_granularity_GID-KGE24-07-0010"
DATE, VALUE = "has_date_GID-73018", "has_value_GID-31440"
PERIOD, MONTH = "has_reference_period_GID-KGE24-07-0011", "has_month_of_the_normal_GID-KGE24-07-0012"
YEAR, KIND = "has_calendar_year_GID-73242", "has_kind_of_livestock_GID-KGE24-07-0013"
HEAD, LOSS = "has_head_count_GID-KGE24-07-0014", "has_loss_of_adult_animals_GID-KGE24-07-0015"
RATE = "has_loss_rate_GID-KGE24-07-0016"
START, END = "has_start_date_GID-KGE24-07-0029", "has_end_GID-73583"
GLIDE, EVID = "has_GLIDE_number_GID-KGE24-07-0017", "has_evidence_GID-31284"
BELONG, INCLUDE = "has_belong_to_GID-106011", "has_include_GID-105576"
RECORD, NORMALS = "has_record_GID-97397", "has_normals_GID-KGE24-07-0018"
MEASURE, AVERAGE = "has_measure_GID-95789", "has_average_GID-95756"
REPORT, SUFFER, CAUSE = "has_report_GID-97244", "has_suffer_GID-103071", "has_cause_GID-100755"

AU, WS, WV = "AdministrativeUnit_GID-45009", "WeatherStation_GID-45443", "WeatherVariable_GID-KGE24-07-0027"
WO, CN = "WeatherObservation_GID-KGE24-07-0028", "ClimateNormal_GID-KGE24-07-0006"
LS, ZD, ZI = "LivestockStatistic_GID-KGE24-07-0007", "Zud_GID-KGE24-07-0008", "ZudImpact_GID-KGE24-07-0009"

# ------------------------------------------------------------------ the alignment
# per entity type: Phase 3 source file(s), and per output column:
#   (output column, source column or None, datatype, note)
# A link column's note names the property's direction: "->X" = this row points to X;
# "<-X" = X is the subject of the property and this row its object (ER v2 direction).
SPEC = {
    AU: (["administrative_unit.csv"], [
        (ID, "unit_code", "string", "P-code from COD-AB"),
        (NAME + "@en", "name_en", "string", "English name"),
        (NAME + "@mn", "name_mn", "string", "Mongolian name"),
        (UTYPE, "unit_type", "string", "aimag, sum, district or capital city"),
        (LEVEL, "level", "int", "1 or 2"),
        (LAT, "latitude", "float", ""),
        (LON, "longitude", "float", ""),
        (BELONG, "part_of", "link", "->" + AU + " (the unit this one is part of)"),
    ]),
    WS: (["weather_station.csv"], [
        (ID, "station_id", "string", "GHCN station ID"),
        (NAME, "name", "string", "GHCN spelling"),
        (NAME + "_alt", "name_nso", "string", "NSO spelling (needed by CQ11, CQ15)"),
        (LAT, "latitude", "float", ""),
        (LON, "longitude", "float", ""),
        (INCLUDE, "unit_code", "link", "<-" + AU + " (the unit that hosts this station)"),
    ]),
    WV: (["weather_variable.csv"], [
        (ID, "variable_id", "string", ""),
        (NAME, "name", "string", ""),
        (UOM, "unit", "string", "degC, mm or days"),
        (GRAN, "granularity", "string", "day, month or year"),
    ]),
    WO: (["weather_observation_daily.csv", "weather_observation_monthly.csv", "weather_observation_yearly.csv"], [
        (ID, None, "string", "new: station_variable_date"),
        (DATE, "date", "dateTime", "first day of the day, month or year the value is for"),
        (VALUE, "value", "float", "in the unit of the variable"),
        (RECORD, "station_id", "link", "<-" + WS + " (the station that records it)"),
        (MEASURE, "variable_id", "link", "<-" + WV + " (the variable measured)"),
    ]),
    CN: (["climate_normal.csv"], [
        (ID, None, "string", "new: station_variable_period_month"),
        (PERIOD, "period", "string", "1991-2020"),
        (MONTH, "month", "int", "1-12; 0 = the whole year"),
        (VALUE, "value", "float", ""),
        (NORMALS, "station_id", "link", "<-" + WS + " (the station that has these normals)"),
        (AVERAGE, "variable_id", "link", "<-" + WV + " (the variable averaged)"),
    ]),
    LS: (["livestock_statistic.csv"], [
        (ID, None, "string", "new: unit_year_kind"),
        (YEAR, "year", "int", ""),
        (KIND, "livestock_type", "string", "camel, cattle, goat, horse or sheep"),
        (HEAD, "head_count", "int", "head at the end of the year"),
        (LOSS, "losses", "int", "adult animals lost in the year"),
        (REPORT, "unit_code", "link", "<-" + AU + " (the unit that reports it)"),
    ]),
    ZD: (["zud.csv"], [
        (ID, "zud_id", "string", ""),
        (NAME, "name", "string", ""),
        (START, "start_date", "dateTime", ""),
        (END, "end_date", "dateTime", ""),
        (GLIDE, "glide", "string", "empty where the zud has no GLIDE number"),
        (EVID, "evidence", "string", "why the winter counts as a zud (Phase 2 D1)"),
    ]),
    ZI: (["zud_impact.csv"], [
        (ID, None, "string", "new: zud_unit"),
        (LOSS, "livestock_lost", "int", ""),
        (RATE, "loss_rate", "float", "share of the herd lost"),
        (CAUSE, "zud_id", "link", "<-" + ZD + " (the zud that caused it)"),
        (SUFFER, "unit_code", "link", "<-" + AU + " (the unit that suffered it)"),
    ]),
}
# K10: the values of the fixed lists stay words; their concepts in the language resource v2
VALUE_CONCEPTS = [
    (UTYPE, "aimag", "KGE24-07-0001"), (UTYPE, "sum", "KGE24-07-0002"), (UTYPE, "district", "KGE24-07-0003"),
    (UTYPE, "capital city", "45123 (capital)"),
    (KIND, "camel", "12621"), (KIND, "cattle", "12403"), (KIND, "goat", "12495"), (KIND, "horse", "12236"),
    (KIND, "sheep", "12461"),
    (UOM, "degC", "65167 (degree Celsius)"), (UOM, "mm", "64737 (millimeter)"), (UOM, "days", "72993 (day)"),
    (GRAN, "day", "72993 (day)"), (GRAN, "month", "73281 (calendar month)"), (GRAN, "year", "73242 (calendar year)"),
]
NEW_ID = {
    WO: lambda d: d["station_id"] + "_" + d["variable_id"] + "_" + d["date"],
    CN: lambda d: d["station_id"] + "_" + d["variable_id"] + "_" + d["period"] + "_" + d["month"].str.zfill(2),
    LS: lambda d: d["unit_code"] + "_" + d["year"] + "_" + d["livestock_type"],
    ZI: lambda d: d["zud_id"] + "_" + d["unit_code"],
}


def to_datetime_text(s: pd.Series) -> pd.Series:
    return s.where(s == "", s + "T00:00:00")


def align(src: Path, out: Path) -> list:
    log = []
    for etype, (files, cols) in SPEC.items():
        df = pd.concat([pd.read_csv(src / f, dtype=str, keep_default_na=False) for f in files], ignore_index=True)
        rows_in = len(df)
        new = pd.DataFrame(index=df.index)
        for col, source, dtype, _ in cols:
            if source is None:
                new[col] = NEW_ID[etype](df)
            elif dtype == "dateTime":
                new[col] = to_datetime_text(df[source])
            else:
                new[col] = df[source]
        if new[ID].duplicated().any():
            raise SystemExit(f"{etype}: identifiers are not unique")
        new.to_csv(out / f"{etype}.csv", index=False, encoding="utf-8")
        log.append({"entity_type": etype, "from": "; ".join(files), "rows_in": rows_in,
                    "rows_out": len(new), "columns": len(new.columns)})
    return log


def readme(log: list) -> str:
    lines = ["# Aligned datasets (Phase 4)", "",
             "One file per entity type of the teleology `WeatherClimateMongolia_teleology.owl`.",
             "Column names are the teleology's property names; values are in the property's datatype.",
             "Built from the Phase 3 filtered files by `align_datasets.py`; checked by `check_aligned.py`.", "",
             "Link columns (object properties) hold the identifier of the linked entity, in the file that",
             "holds the foreign key. The note of each link column gives its direction:",
             "`->X`: this row is the subject of the property and X its object",
             "(in AdministrativeUnit, `has_belong_to_GID-106011` = the unit that this unit is part of);",
             "`<-X`: X is the subject of the property (the direction of ER model v2) and this row its object",
             "(in WeatherObservation, `has_record_GID-97397` = the station that records this observation).",
             "Empty cells are empty values: 22 level-1 units have no parent and no centre point,",
             "5 stations have no unit, 28 stations have no NSO name, 7 zuds have no GLIDE number.", "",
             "Check: `py check_aligned.py filtered aligned` (rows, identifiers, datatypes, links,",
             "rebuild of the Phase 3 files, the 16 CQs); results in `evaluation/`.", "",
             "| Entity type | From (Phase 3) | Rows in | Rows out |", "|---|---|---|---|"]
    lines += [f"| {r['entity_type']} | {r['from']} | {r['rows_in']} | {r['rows_out']} |" for r in log]
    lines += [f"| **Total** | | {sum(r['rows_in'] for r in log)} | {sum(r['rows_out'] for r in log)} |", ""]
    lines += ["## Values of the fixed lists (K10)", "",
              "These columns keep the words of the language resource; each word has a concept:", "",
              "| Column | Value | Concept ID |", "|---|---|---|"]
    lines += [f"| `{c}` | {v} | {i} |" for c, v, i in VALUE_CONCEPTS]
    lines.append("")
    for etype, (files, cols) in SPEC.items():
        lines += [f"## {etype}.csv", "", "| Column | Datatype | From | Note |", "|---|---|---|---|"]
        for col, source, dtype, note in cols:
            lines.append(f"| `{col}` | {'link' if dtype == 'link' else dtype} | {source or '(built)'} | {note} |")
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    log = align(src, out)
    pd.DataFrame(log).to_csv(out / "align_log.csv", index=False)
    (out / "README.md").write_text(readme(log), encoding="utf-8")
    for r in log:
        print(f"{r['entity_type']:40} {r['rows_in']:>9} -> {r['rows_out']:>9} rows, {r['columns']} columns")
    print(f"total rows: {sum(r['rows_in'] for r in log)} -> {sum(r['rows_out'] for r in log)}")


if __name__ == "__main__":
    main()
