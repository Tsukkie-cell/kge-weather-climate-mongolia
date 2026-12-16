"""Write the metadata of the project (iTelos metadata schema, L20 pp. 476-481).

    py make_metadata.py

Writes, next to this script:
  metadata.xlsx      three sheets: People, Project, Datasets (one column per ds: attribute)
  people.csv, project.csv, datasets.csv   the same sheets as CSV
  kg-metadata.ttl    machine-readable: a DCAT catalog of all the datasets of the Datasets sheet,
                     and the final KG described in detail with DCAT and VoID

Set REPO_URL to the address of the public GitHub repository before running it.
Needs: pip install openpyxl
"""
import csv
import json
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

REPO_URL = "https://github.com/Tsukkie-cell/kge-weather-climate-mongolia"
HERE = os.path.dirname(os.path.abspath(__file__))
TODAY = "2026-12-17"

PEOPLE = [
    {"ds:comIdentifier": "", "ds:firstName": "Amarzolboo", "ds:lastName": "Enkhbat",
     "ds:email": "", "ds:nationality": "", "ds:gender": "",
     "ds:affiliation": "National University of Mongolia, School of Information Technology and Electronics, "
                       "Department of Computer Science",
     "ds:personalWebpage": "https://github.com/Tsukkie-cell", "role in the project": "Project Manager, Knowledge Engineer"},
    {"ds:comIdentifier": "", "ds:firstName": "Baasandulam", "ds:lastName": "",
     "ds:email": "", "ds:nationality": "", "ds:gender": "",
     "ds:affiliation": "National University of Mongolia",
     "ds:personalWebpage": "", "role in the project": "Domain Expert, Data Scientist"},
]

PROJECT = [{
    "ds:prjTitle": "Weather and Climate Change in Mongolia",
    "ds:prjURL": REPO_URL,
    "ds:prjKeywords": "weather; climate change; Mongolia; zud; livestock; weather station; knowledge graph",
    "ds:prjType": "Knowledge Graph generation (iTelos)",
    "ds:prjDescription": (
        "A knowledge graph of the weather and climate of Mongolia and its effect on herding: 49 weather "
        "stations and 1.5 million daily, monthly and yearly observations (1991-2025), 1991-2020 climate "
        "normals, the 361 administrative units (aimags, the capital, sums and districts), livestock "
        "statistics by aimag and year, and the 11 zud winters since 1999 with their impact on each aimag. "
        "Built with the iTelos methodology for the 16 competency questions of a herder, an emergency "
        "officer, a student of environmental science and a journalist."),
    "ds:prjStartDate": "2026-11-01",
    "ds:prjEndDate": TODAY,
    "ds:prjFundingAgency": "none (course project, National University of Mongolia)",
    "ds:prjInput": ("NSO Mongolia statistical database (1212.mn); NOAA GHCN-Daily; COD-AB Mongolia (OCHA, HDX); "
                    "ReliefWeb and IFRC reports; Universal Knowledge Core (UKC); W3C SOSA; schema.org"),
    "ds:prjOutput": ("PFSheet and ER model; Phase 2 dataset; language resource v1 and v2; filtered resources; "
                     "knowledge teleontology and teleology (OWL); aligned datasets; RML mapping models; "
                     "Karma mapping models (R2RML); final KG (Turtle), also loaded in GraphDB 12; "
                     "16 SPARQL queries and their results; metadata (this sheet, DCAT and VoID); project report"),
    "ds:prjCoordinator": "Amarzolboo (Project Manager)",
    "ds:prjObservations": "Course project of Knowledge Graph Engineering, National University of Mongolia, "
                          "November-December 2026. Two members: Amarzolboo and Baasandulam.",
}]

BY_NC = "CC-BY-NC-4.0"   # data: GHCN-Daily non-U.S. data may not be passed on for commercial use (WMO Res. 40)
BY = "CC-BY-4.0"         # our own language and knowledge resources
COMMON = {"ds:DatPublisher": "Amarzolboo, Baasandulam (National University of Mongolia)",
          "ds:DatCreator": "Amarzolboo, Baasandulam", "ds:DatOwner": "Amarzolboo, Baasandulam",
          "ds:DatDomain": "weather and climate; agriculture (livestock); natural hazards (zud)"}


def size(rel):
    p = os.path.join(HERE, "..", rel)
    if os.path.isdir(p):
        return sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(p) for f in fs)
    return os.path.getsize(p)


DATASETS = [
    ("Phase 1 - Purpose Formalization/PFSheet.xlsx", "PFSheet (version 2)",
     "Personas, scenarios, the 16 competency questions and their entities, properties and Focus.",
     BY, "competency questions; personas; purpose", "English", "purpose (Phase 1)", "2.0", "Excel (XLSX)", "2026-11-19"),
    ("Phase 2 - Information Gathering/Phase2_Dataset.zip", "Phase 2 dataset",
     "The collected and cleaned data of the purpose: one CSV file per entity, with the collection log, the "
     "cleaning log and the decisions.", BY_NC, "weather stations; observations; livestock; zud; administrative units",
     "English; Mongolian", "standardised data", "1.0", "CSV (zip)", "2026-11-19"),
    ("Phase 3 - Language Definition/LanguageResource_WeatherClimateMongolia.xlsx", "Language resource v1",
     "64 concepts of the purpose with their words and glosses in English and Mongolian and their UKC concept IDs.",
     BY, "language resource; UKC; English; Mongolian", "English; Mongolian", "language", "1.0", "Excel (XLSX)", "2026-11-26"),
    ("Phase 3 - Language Definition/FilteredResources.zip", "Filtered resources",
     "The Phase 2 dataset filtered to the concepts of the language resource, with the filtering script.",
     BY_NC, "filtered dataset", "English; Mongolian", "standardised data", "1.0", "CSV (zip)", "2026-11-26"),
    ("Phase 4 - Knowledge Definition/LanguageResource_WeatherClimateMongolia_v2.xlsx", "Language resource v2",
     "Language resource v1 with a concept ID for every element of the teleology (71 concepts).",
     BY, "language resource; UKC", "English; Mongolian", "language", "2.0", "Excel (XLSX)", "2026-12-10"),
    ("Phase 4 - Knowledge Definition/WeatherClimateMongolia_teleontology.owl", "Knowledge teleontology",
     "21 classes (frame, 7 UKC general types, 8 entity types), 9 object and 21 data properties; range of "
     "has_name widened to rdf:PlainLiteral in Phase 5 (R14).", BY, "ontology; teleontology; OWL",
     "English; Mongolian", "knowledge", "2.0", "OWL (RDF/XML)", TODAY),
    ("Phase 4 - Knowledge Definition/WeatherClimateMongolia_teleology.owl", "Teleology",
     "The 8 entity types directly under their kind, with the same 30 properties as the teleontology (R14 applied).",
     BY, "ontology; teleology; OWL", "English; Mongolian", "knowledge", "2.0", "OWL (RDF/XML)", TODAY),
    ("Phase 4 - Knowledge Definition/AlignedDatasets.zip", "Aligned datasets",
     "One CSV file per entity type; the column names are the properties of the teleology (1,524,458 rows).",
     BY_NC, "aligned data", "English; Mongolian", "standardised data", "1.0", "CSV (zip)", "2026-12-10"),
    ("Phase 5 - Data Definition/mapping", "RML mapping models",
     "The mapping of each aligned file onto the teleology (entity IRIs, semantic types, links), in RML; "
     "run with Morph-KGC on the full files, it generates the KG.",
     BY, "mapping; RML; R2RML; Morph-KGC", "English", "knowledge", "1.0", "RML (Turtle)", TODAY),
    ("Phase 5 - Data Definition/karma", "Karma mapping models",
     "The 8 mapping models made in Karma (R2RML in Turtle), with Karma's RDF and report of each worksheet; "
     "for all 8 the RDF of Karma is the same graph as the RML mapping on the same rows (check_results.csv).",
     BY, "mapping; Karma; R2RML", "English", "knowledge", "1.0", "R2RML (Turtle), N-Triples, Markdown", TODAY),
    ("Phase 5 - Data Definition/kg", "Weather and Climate Change in Mongolia KG",
     "The final knowledge graph: 1,524,458 entities of 8 types, 9,152,310 triples, typed by the teleontology. "
     "Loaded in GraphDB 12 with the teleontology: 9,152,803 explicit statements.",
     BY_NC, "knowledge graph; weather; climate; zud; livestock; Mongolia", "English; Mongolian",
     "graph data", "1.0", "RDF Turtle (observations gzip-compressed)", TODAY),
    ("Evaluation/sparql", "Competency queries",
     "The 16 competency questions as SPARQL 1.1 queries, with their results on the final KG; "
     "Oxigraph and GraphDB 12 give the same 16 answers.",
     BY, "SPARQL; competency questions", "English", "knowledge", "1.0", "SPARQL (.rq), CSV", TODAY),
]

# Media types of the files that a dataset of the catalog points to directly.
MEDIA = {".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
         ".zip": "application/zip", ".owl": "application/rdf+xml", ".ttl": "text/turtle",
         ".gz": "application/gzip"}
LICENCE_URL = {BY_NC: "https://creativecommons.org/licenses/by-nc/4.0/",
               BY: "https://creativecommons.org/licenses/by/4.0/"}
# Where the data of the KG comes from (as recorded in the Phase 2 collection log).
SOURCES = ["https://data.1212.mn", "https://www.ncei.noaa.gov/pub/data/ghcn/daily",
           "https://data.humdata.org/dataset/cod-ab-mng", "https://reliefweb.int", "https://go.ifrc.org"]


def url(rel, kind=None):
    """Address of a file or folder of the repository: its page (blob for a file, tree for a folder),
    or with kind='raw' a direct download of the file."""
    if kind is None:
        kind = "tree" if os.path.isdir(os.path.join(HERE, "..", rel)) else "blob"
    return f"{REPO_URL}/{kind}/main/{rel}".replace(" ", "%20")


def dataset_rows():
    rows = []
    for rel, name, desc, lic, kw, lang, level, ver, fmt, date in DATASETS:
        r = {"ds:DatName": name, "ds:DatDescription": desc, "ds:DatLicense": lic,
             "ds:DatURL": url(rel),
             "ds:DatKeyword": kw, **COMMON, "ds:DatLanguage": lang, "ds:DatLevel": level,
             "ds:DatSize": size(rel), "ds:DatPublicationTimestamp": date, "ds:DatVersion": ver,
             "ds:DatFileFormat": fmt, "path in the repository": rel}
        rows.append(r)
    return rows


def write_sheets():
    sheets = {"People": PEOPLE, "Project": PROJECT, "Datasets": dataset_rows()}
    wb = Workbook()
    wb.remove(wb.active)
    for title, rows in sheets.items():
        ws = wb.create_sheet(title)
        cols = list(rows[0])
        ws.append(cols)
        for r in rows:
            ws.append([r[c] for c in cols])
        for cell in ws[1]:
            cell.font = Font(name="Arial", bold=True)
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.font = Font(name="Arial")
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        for i, c in enumerate(cols, 1):
            ws.column_dimensions[ws.cell(1, i).column_letter].width = 18 if len(c) < 18 else min(40, len(c) + 4)
        with open(os.path.join(HERE, title.lower() + ".csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
    wb.save(os.path.join(HERE, "metadata.xlsx"))


def lit(s):
    """A Turtle string literal."""
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def media(name):
    ext = ".gz" if name.endswith(".gz") else os.path.splitext(name)[1]
    return f"<https://www.iana.org/assignments/media-types/{MEDIA[ext]}>"


def write_dcat_void():
    counts = json.load(open(os.path.join(HERE, "property_counts.json")))
    entities = {"AdministrativeUnit_GID-45009": 361, "WeatherStation_GID-45443": 49,
                "WeatherVariable_GID-KGE24-07-0027": 11, "WeatherObservation_GID-KGE24-07-0028": 1518757,
                "ClimateNormal_GID-KGE24-07-0006": 1267, "LivestockStatistic_GID-KGE24-07-0007": 3850,
                "Zud_GID-KGE24-07-0008": 11, "ZudImpact_GID-KGE24-07-0009": 152}
    kg_rel = "Phase 5 - Data Definition/kg"
    kg_dir = os.path.join(HERE, "..", kg_rel)
    files = sorted(f for f in os.listdir(kg_dir) if f.endswith((".ttl", ".ttl.gz")))
    langs = {"English": "<http://id.loc.gov/vocabulary/iso639-1/en>", "Mongolian": "<http://id.loc.gov/vocabulary/iso639-1/mn>"}
    ids = [f"<#d{k:02d}>" if DATASETS[k - 1][1] != "Weather and Climate Change in Mongolia KG" else "<#kg>"
           for k in range(1, len(DATASETS) + 1)]
    out = ["# Metadata of the project Weather and Climate Change in Mongolia, readable by machines.",
           "# <#catalog>: a DCAT catalog of every dataset of the Datasets sheet (metadata.xlsx);",
           "# <#kg>: the final KG in detail, with DCAT and VoID. Written by make_metadata.py.",
           "@prefix dcat: <http://www.w3.org/ns/dcat#> .",
           "@prefix dct: <http://purl.org/dc/terms/> .",
           "@prefix void: <http://rdfs.org/ns/void#> .",
           "@prefix foaf: <http://xmlns.com/foaf/0.1/> .",
           "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
           "@prefix et: <http://knowdive.disi.unitn.it/etype#> .",
           f"@base <{REPO_URL}/blob/main/Metadata/kg-metadata.ttl> .", "",
           "<#catalog> a dcat:Catalog ;",
           '    dct:title "Weather and Climate Change in Mongolia: the resources of the project"@en ;',
           '    dct:description "The data, language and knowledge resources, mappings, queries and the final knowledge '
           'graph made with the iTelos methodology in the project Weather and Climate Change in Mongolia '
           '(Knowledge Graph Engineering, National University of Mongolia, 2026)."@en ;',
           "    dct:creator <#amarzolboo> , <#baasandulam> ;",
           "    dct:publisher <#num> ;",
           f'    dct:issued "{min(d[9] for d in DATASETS)}"^^xsd:date ;',
           f'    dct:modified "{TODAY}"^^xsd:date ;',
           "    dct:language " + " , ".join(langs.values()) + " ;",
           f"    foaf:homepage <{REPO_URL}> ;",
           "    dcat:dataset " + " , ".join(ids) + " .", "",
           "<#amarzolboo> a foaf:Person ;",
           '    foaf:name "Amarzolboo Enkhbat" ; foaf:givenName "Amarzolboo" ; foaf:familyName "Enkhbat" ;',
           "    foaf:homepage <https://github.com/Tsukkie-cell> .",
           '<#baasandulam> a foaf:Person ; foaf:name "Baasandulam" ; foaf:givenName "Baasandulam" .',
           '<#num> a foaf:Organization ; foaf:name "National University of Mongolia" .', ""]
    for k, (rel, name, desc, lic, kw, lang, level, ver, fmt, date) in enumerate(DATASETS, 1):
        if ids[k - 1] == "<#kg>":
            continue
        out += [f"{ids[k - 1]} a dcat:Dataset ;",
                f"    dct:title {lit(name)}@en ;",
                f"    dct:description {lit(desc)}@en ;",
                "    dct:creator <#amarzolboo> , <#baasandulam> ; dct:publisher <#num> ;",
                f"    dct:license <{LICENCE_URL[lic]}> ;",
                f'    dct:issued "{date}"^^xsd:date ; dcat:version {lit(ver)} ;',
                "    dct:language " + " , ".join(langs[x.strip()] for x in lang.split(";")) + " ;",
                "    dcat:keyword " + " , ".join(lit(x.strip()) + "@en" for x in kw.split(";")) + " ;",
                f"    dcat:landingPage <{url(rel)}>"]
        if os.path.isfile(os.path.join(HERE, "..", rel)):
            fname = os.path.basename(rel)
            out[-1] += " ;"
            out += [f"    dcat:distribution [ a dcat:Distribution ; dct:title {lit(fname)} ; dcat:mediaType {media(fname)} ;",
                    f"        dcat:byteSize {size(rel)} ; dcat:downloadURL <{url(rel, 'raw')}> ] ."]
        else:
            out[-1] += " ."
        out.append("")
    kg = DATASETS[[d[1] for d in DATASETS].index("Weather and Climate Change in Mongolia KG")]
    out += ["<#kg> a dcat:Dataset, void:Dataset ;",
            '    dct:title "Weather and Climate Change in Mongolia KG"@en ;',
            f'    dct:description {lit(PROJECT[0]["ds:prjDescription"])}@en ;',
            "    dct:creator <#amarzolboo> , <#baasandulam> ;",
            "    dct:publisher <#num> ;",
            f"    dct:license <{LICENCE_URL[kg[3]]}> ;",
            f'    dct:issued "{TODAY}"^^xsd:date ; dct:modified "{TODAY}"^^xsd:date ; dcat:version "1.0" ;',
            "    dct:language " + " , ".join(langs.values()) + " ;",
            '    dcat:keyword "weather"@en , "climate change"@en , "Mongolia"@en , "zud"@en , "livestock"@en , '
            '"weather station"@en , "knowledge graph"@en ;',
            "    dct:spatial <https://www.geonames.org/2029969/> ;",
            '    dct:temporal [ a dct:PeriodOfTime ; dcat:startDate "1991-01-01"^^xsd:date ; dcat:endDate "2025-12-31"^^xsd:date ] ;',
            "    dct:source " + " , ".join(f"<{s}>" for s in SOURCES) + " ;",
            f"    dct:conformsTo <{url('Phase 4 - Knowledge Definition/WeatherClimateMongolia_teleontology.owl', 'raw')}> ;",
            f"    dcat:landingPage <{url(kg_rel)}> ;",
            "    void:feature <http://www.w3.org/ns/formats/Turtle> ;",
            "    void:vocabulary <http://knowdive.disi.unitn.it/etype#> ;",
            '    void:uriSpace "http://knowdive.disi.unitn.it/entity/weather-climate-mongolia/" ;',
            "    void:exampleResource <http://knowdive.disi.unitn.it/entity/weather-climate-mongolia/MGM00044282> ;",
            f"    void:triples {sum(counts.values())} ;",
            f"    void:entities {sum(entities.values())} ;",
            f"    void:classes {len(entities)} ;",
            f"    void:properties {len(counts)} ;"]
    for c, n in entities.items():
        out.append(f"    void:classPartition [ void:class et:{c} ; void:entities {n} ] ;")
    for p, n in sorted(counts.items()):
        local = p.split("#")[-1]
        pref = "et:" + local if p.startswith("http://knowdive.disi.unitn.it/etype#") else f"<{p}>"
        out.append(f"    void:propertyPartition [ void:property {pref} ; void:triples {n} ] ;")
    for f in files:
        rel = f"{kg_rel}/{f}"
        out.append(f"    void:dataDump <{url(rel, 'raw')}> ;")
    for f in files:
        rel = f"{kg_rel}/{f}"
        out.append(f"    dcat:distribution [ a dcat:Distribution ; dct:title {lit(f)} ; dcat:mediaType {media(f)} ;")
        out.append(f"        dcat:byteSize {size(rel)} ; dcat:downloadURL <{url(rel, 'raw')}> ] ;")
    out[-1] = out[-1].rstrip(" ;") + " ."
    with open(os.path.join(HERE, "kg-metadata.ttl"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    write_sheets()
    write_dcat_void()
    print("wrote metadata.xlsx, people.csv, project.csv, datasets.csv, kg-metadata.ttl")
