# ClimateNormal_GID-KGE24-07-0006.csv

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
| _has_average_GID-95756_ | `uri` | `WeatherVariable_GID-KGE24-07-00271`|
| _has_identifier_GID-38423_ | `uri` | `ClimateNormal_GID-KGE24-07-00061`|
| _has_identifier_value_ | `http://knowdive.disi.unitn.it/etype#has_identifier_GID-38423` | `ClimateNormal_GID-KGE24-07-00061`|
| _has_month_of_the_normal_GID-KGE24-07-0012_ | `http://knowdive.disi.unitn.it/etype#has_month_of_the_normal_GID-KGE24-07-0012` | `ClimateNormal_GID-KGE24-07-00061`|
| _has_normals_GID-KGE24-07-0018_ | `uri` | `WeatherStation_GID-454431`|
| _has_reference_period_GID-KGE24-07-0011_ | `http://knowdive.disi.unitn.it/etype#has_reference_period_GID-KGE24-07-0011` | `ClimateNormal_GID-KGE24-07-00061`|
| _has_value_GID-31440_ | `http://knowdive.disi.unitn.it/etype#has_value_GID-31440` | `ClimateNormal_GID-KGE24-07-00061`|


## Links
| From | Property | To |
|  --- | -------- | ---|
| `WeatherStation_GID-454431` | `http://knowdive.disi.unitn.it/etype#has_normals_GID-KGE24-07-0018` | `ClimateNormal_GID-KGE24-07-00061`|
| `WeatherVariable_GID-KGE24-07-00271` | `http://knowdive.disi.unitn.it/etype#has_average_GID-95756` | `ClimateNormal_GID-KGE24-07-00061`|
