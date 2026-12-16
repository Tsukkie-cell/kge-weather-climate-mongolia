# WeatherObservation_sample_Tsetserleg_2024-2025.csv

## Add Column

## Add Node/Literal

## PyTransforms
#### _has_identifier_value_
From column: _has_identifier_GID-38423_
``` python
return getValue("has_identifier_GID-38423")
```


## Selections

## Semantic Types
| Column | Property | Class |
|  ----- | -------- | ----- |
| _has_date_GID-73018_ | `http://knowdive.disi.unitn.it/etype#has_date_GID-73018` | `WeatherObservation_GID-KGE24-07-00281`|
| _has_identifier_GID-38423_ | `uri` | `WeatherObservation_GID-KGE24-07-00281`|
| _has_identifier_value_ | `http://knowdive.disi.unitn.it/etype#has_identifier_GID-38423` | `WeatherObservation_GID-KGE24-07-00281`|
| _has_measure_GID-95789_ | `uri` | `WeatherVariable_GID-KGE24-07-00271`|
| _has_record_GID-97397_ | `uri` | `WeatherStation_GID-454431`|
| _has_value_GID-31440_ | `http://knowdive.disi.unitn.it/etype#has_value_GID-31440` | `WeatherObservation_GID-KGE24-07-00281`|


## Links
| From | Property | To |
|  --- | -------- | ---|
| `WeatherStation_GID-454431` | `http://knowdive.disi.unitn.it/etype#has_record_GID-97397` | `WeatherObservation_GID-KGE24-07-00281`|
| `WeatherVariable_GID-KGE24-07-00271` | `http://knowdive.disi.unitn.it/etype#has_measure_GID-95789` | `WeatherObservation_GID-KGE24-07-00281`|
