"""The mapping of the eight aligned files (Phase 4) onto the teleology.

One entry per entity type. It is the same mapping we build by hand in Karma
(see `karma/click-sheet.md`): every column gets a semantic type, the identifier
column also gives the entity IRI, and every link column gives the IRI of the
entity at the other end of an object property.

    literal columns : (column, property, datatype, language)
    links           : (column, property, direction, entity type at the other end)
                      "->"  this row is the subject of the property
                      "<-"  the linked entity is the subject (the column holds the subject)
"""

ET = "http://knowdive.disi.unitn.it/etype#"
BASE = "http://knowdive.disi.unitn.it/entity/weather-climate-mongolia/"
ID = "has_identifier_GID-38423"

ADMIN = "AdministrativeUnit_GID-45009"
STATION = "WeatherStation_GID-45443"
VARIABLE = "WeatherVariable_GID-KGE24-07-0027"
OBSERVATION = "WeatherObservation_GID-KGE24-07-0028"
NORMAL = "ClimateNormal_GID-KGE24-07-0006"
LIVESTOCK = "LivestockStatistic_GID-KGE24-07-0007"
ZUD = "Zud_GID-KGE24-07-0008"
IMPACT = "ZudImpact_GID-KGE24-07-0009"

ETYPES = [
    {
        "etype": ADMIN,
        "literals": [
            (ID, ID, "string", None),
            ("has_name_GID-2@en", "has_name_GID-2", None, "en"),
            ("has_name_GID-2@mn", "has_name_GID-2", None, "mn"),
            ("has_administrative_unit_type_GID-KGE24-07-0004", "has_administrative_unit_type_GID-KGE24-07-0004", "string", None),
            ("has_administrative_level_GID-KGE24-07-0005", "has_administrative_level_GID-KGE24-07-0005", "int", None),
            ("has_latitude_GID-45423", "has_latitude_GID-45423", "float", None),
            ("has_longitude_GID-45429", "has_longitude_GID-45429", "float", None),
        ],
        "links": [
            ("has_belong_to_GID-106011", "has_belong_to_GID-106011", "->", ADMIN),
        ],
    },
    {
        "etype": STATION,
        "literals": [
            (ID, ID, "string", None),
            ("has_name_GID-2", "has_name_GID-2", "string", None),
            ("has_name_GID-2_alt", "has_name_GID-2", "string", None),
            ("has_latitude_GID-45423", "has_latitude_GID-45423", "float", None),
            ("has_longitude_GID-45429", "has_longitude_GID-45429", "float", None),
        ],
        "links": [
            ("has_include_GID-105576", "has_include_GID-105576", "<-", ADMIN),
        ],
    },
    {
        "etype": VARIABLE,
        "literals": [
            (ID, ID, "string", None),
            ("has_name_GID-2", "has_name_GID-2", "string", None),
            ("has_unit_of_measurement_GID-64359", "has_unit_of_measurement_GID-64359", "string", None),
            ("has_time_granularity_GID-KGE24-07-0010", "has_time_granularity_GID-KGE24-07-0010", "string", None),
        ],
        "links": [],
    },
    {
        "etype": OBSERVATION,
        "literals": [
            (ID, ID, "string", None),
            ("has_date_GID-73018", "has_date_GID-73018", "dateTime", None),
            ("has_value_GID-31440", "has_value_GID-31440", "float", None),
        ],
        "links": [
            ("has_record_GID-97397", "has_record_GID-97397", "<-", STATION),
            ("has_measure_GID-95789", "has_measure_GID-95789", "<-", VARIABLE),
        ],
    },
    {
        "etype": NORMAL,
        "literals": [
            (ID, ID, "string", None),
            ("has_reference_period_GID-KGE24-07-0011", "has_reference_period_GID-KGE24-07-0011", "string", None),
            ("has_month_of_the_normal_GID-KGE24-07-0012", "has_month_of_the_normal_GID-KGE24-07-0012", "int", None),
            ("has_value_GID-31440", "has_value_GID-31440", "float", None),
        ],
        "links": [
            ("has_normals_GID-KGE24-07-0018", "has_normals_GID-KGE24-07-0018", "<-", STATION),
            ("has_average_GID-95756", "has_average_GID-95756", "<-", VARIABLE),
        ],
    },
    {
        "etype": LIVESTOCK,
        "literals": [
            (ID, ID, "string", None),
            ("has_calendar_year_GID-73242", "has_calendar_year_GID-73242", "int", None),
            ("has_kind_of_livestock_GID-KGE24-07-0013", "has_kind_of_livestock_GID-KGE24-07-0013", "string", None),
            ("has_head_count_GID-KGE24-07-0014", "has_head_count_GID-KGE24-07-0014", "int", None),
            ("has_loss_of_adult_animals_GID-KGE24-07-0015", "has_loss_of_adult_animals_GID-KGE24-07-0015", "int", None),
        ],
        "links": [
            ("has_report_GID-97244", "has_report_GID-97244", "<-", ADMIN),
        ],
    },
    {
        "etype": ZUD,
        "literals": [
            (ID, ID, "string", None),
            ("has_name_GID-2", "has_name_GID-2", "string", None),
            ("has_start_date_GID-KGE24-07-0029", "has_start_date_GID-KGE24-07-0029", "dateTime", None),
            ("has_end_GID-73583", "has_end_GID-73583", "dateTime", None),
            ("has_GLIDE_number_GID-KGE24-07-0017", "has_GLIDE_number_GID-KGE24-07-0017", "string", None),
            ("has_evidence_GID-31284", "has_evidence_GID-31284", "string", None),
        ],
        "links": [],
    },
    {
        "etype": IMPACT,
        "literals": [
            (ID, ID, "string", None),
            ("has_loss_of_adult_animals_GID-KGE24-07-0015", "has_loss_of_adult_animals_GID-KGE24-07-0015", "int", None),
            ("has_loss_rate_GID-KGE24-07-0016", "has_loss_rate_GID-KGE24-07-0016", "float", None),
        ],
        "links": [
            ("has_cause_GID-100755", "has_cause_GID-100755", "<-", ZUD),
            ("has_suffer_GID-103071", "has_suffer_GID-103071", "<-", ADMIN),
        ],
    },
]


def short(etype):
    """AdministrativeUnit_GID-45009 -> AdministrativeUnit"""
    return etype.split("_GID-")[0]
