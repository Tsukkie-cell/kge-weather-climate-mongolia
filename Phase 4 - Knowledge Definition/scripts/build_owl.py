"""Phase 4: write the knowledge teleontology and the teleology as OWL (RDF/XML).

One table below (CLASSES, OBJ, DATA) holds every class and property with its concept ID
from the language resource v2. The script writes two files:
  WeatherClimateMongolia_teleontology.owl  the frame + 7 general types + 8 leaves (IS-A tree)
  WeatherClimateMongolia_teleology.owl     the frame + 8 leaves only, properties copied down
Open each one in Protege, run HermiT, then File > Save as > RDF/XML.

Run:  py build_owl.py            (Python 3.9+, no extra packages)
"""
from xml.sax.saxutils import escape

BASE = "http://knowdive.disi.unitn.it/etype#"
XSD = "http://www.w3.org/2001/XMLSchema#"

# ---------------------------------------------------------------- classes
# name, parent, Word-en, Word-mn, gloss (en), seeAlso (reused class), leaf?
FRAME = [
    ("ComplexType", None),
    ("Entity_GID-1", "ComplexType"),
    ("Action_kind_GID-120018", "Entity_GID-1"),
    ("Context_GID-120016", "Entity_GID-1"),
    ("Function_kind_GID-120019", "Entity_GID-1"),
    ("Real_kind_GID-120017", "Entity_GID-1"),
]
CLASSES = [
    # general types (dropped in the teleology)
    ("Location_GID-50", "Context_GID-120016", "location", "байршил",
     "A point or extent in space", "https://schema.org/Place", False),
    ("Region_GID-45558", "Location_GID-50", "region", "бүс нутаг",
     "A large indefinite location on the surface of the Earth", None, False),
    ("Measure_GID-64", "Context_GID-120016", "measure", "хэмжигдэхүүн",
     "How much there is of something that you can quantify", None, False),
    ("Event_GID-56", "Action_kind_GID-120018", "event", "үйл явдал",
     "Something that happens at a given place and time", "https://schema.org/Event", False),
    ("Measurement_GID-5027", "Event_GID-56", "measurement", "хэмжилт",
     "The act or process of assigning numbers to phenomena according to a rule",
     "http://www.w3.org/ns/sosa/Observation", False),
    ("Calamity_GID-38655", "Event_GID-56", "calamity", "гамшиг",
     "An event resulting in great loss and misfortune", None, False),
    ("Consequence_GID-53880", "Action_kind_GID-120018", "consequence", "үр дагавар",
     "A phenomenon that follows and is caused by some previous phenomenon", None, False),
    # leaves = the 8 entity types of ER model v2 (kept in the teleology)
    ("AdministrativeUnit_GID-45009", "Region_GID-45558", "administrative district", "засаг захиргааны нэгж",
     "A district defined for administrative purposes", "https://schema.org/AdministrativeArea", True),
    ("WeatherStation_GID-45443", "Location_GID-50", "weather station", "цаг уурын станц",
     "One of a network of observation posts where meteorological data is recorded",
     "http://www.w3.org/ns/sosa/Platform", True),
    ("WeatherVariable_GID-KGE24-07-0027", "Measure_GID-64", "weather variable", "цаг уурын үзүүлэлт",
     "A measure of the state of the atmosphere that a station reports, with a fixed unit and a fixed "
     "time step of a day, a month or a year", "http://www.w3.org/ns/sosa/ObservableProperty", True),
    ("WeatherObservation_GID-KGE24-07-0028", "Measurement_GID-5027", "weather observation", "цаг уурын ажиглалт",
     "A measurement that gives the value of one atmospheric measure at one station for one day, month or "
     "year, read directly or computed from daily readings", "http://www.w3.org/ns/sosa/Observation", True),
    ("ClimateNormal_GID-KGE24-07-0006", "Measurement_GID-5027", "climate normal", "олон жилийн дундаж",
     "A long-term average of a weather variable at a weather station over a 30-year reference period, "
     "for one calendar month or for the whole year",
     "http://www.w3.org/ns/sosa/Observation", True),
    ("LivestockStatistic_GID-KGE24-07-0007", "Measurement_GID-5027", "livestock statistic", "малын статистик",
     "A yearly official figure about one kind of livestock in an administrative unit: its head count and "
     "its losses",
     "https://schema.org/Observation", True),
    ("Zud_GID-KGE24-07-0008", "Calamity_GID-38655", "zud", "зуд",
     "A harsh winter or spring in Mongolia in which snow, ice, cold or lack of water and pasture keep "
     "livestock from feeding, so that many animals die",
     "https://schema.org/Event", True),
    ("ZudImpact_GID-KGE24-07-0009", "Consequence_GID-53880", "zud impact", "зудын хохирол",
     "A loss of livestock that one zud caused in one administrative unit",
     None, True),
]
LEAVES = [c[0] for c in CLASSES if c[6]]
KIND = {}  # leaf -> kind under Entity_GID-1 (its first ancestor among the frame)
parents = {c[0]: c[1] for c in CLASSES}
for leaf in LEAVES:
    p = parents[leaf]
    while p in parents:
        p = parents[p]
    KIND[leaf] = p

# ---------------------------------------------------------------- object properties (ER v2 direction)
# name, ER wording (label), domain, range
OBJ = [
    ("has_belong_to_GID-106011", "is part of", "AdministrativeUnit_GID-45009", "AdministrativeUnit_GID-45009"),
    ("has_include_GID-105576", "hosts", "AdministrativeUnit_GID-45009", "WeatherStation_GID-45443"),
    ("has_record_GID-97397", "records", "WeatherStation_GID-45443", "WeatherObservation_GID-KGE24-07-0028"),
    ("has_normals_GID-KGE24-07-0018", "has normals", "WeatherStation_GID-45443", "ClimateNormal_GID-KGE24-07-0006"),
    ("has_measure_GID-95789", "is measured in", "WeatherVariable_GID-KGE24-07-0027", "WeatherObservation_GID-KGE24-07-0028"),
    ("has_average_GID-95756", "is averaged in", "WeatherVariable_GID-KGE24-07-0027", "ClimateNormal_GID-KGE24-07-0006"),
    ("has_report_GID-97244", "reports", "AdministrativeUnit_GID-45009", "LivestockStatistic_GID-KGE24-07-0007"),
    ("has_suffer_GID-103071", "suffers", "AdministrativeUnit_GID-45009", "ZudImpact_GID-KGE24-07-0009"),
    ("has_cause_GID-100755", "causes", "Zud_GID-KGE24-07-0008", "ZudImpact_GID-KGE24-07-0009"),
]

# ---------------------------------------------------------------- data properties
# name, label, datatype, classes that carry it in the TELEONTOLOGY, leaves that carry it in the TELEOLOGY
AU, WS, WV, WO = LEAVES[0], LEAVES[1], LEAVES[2], LEAVES[3]
CN, LS, ZD, ZI = LEAVES[4], LEAVES[5], LEAVES[6], LEAVES[7]
DATA = [
    ("has_identifier_GID-38423", "identifier", "string",
     ["Location_GID-50", "Measure_GID-64", "Event_GID-56", "Consequence_GID-53880"], LEAVES),
    ("has_name_GID-2", "name", "string", [AU, WS, WV, ZD], [AU, WS, WV, ZD]),
    ("has_latitude_GID-45423", "latitude", "float", ["Location_GID-50"], [AU, WS]),
    ("has_longitude_GID-45429", "longitude", "float", ["Location_GID-50"], [AU, WS]),
    ("has_administrative_unit_type_GID-KGE24-07-0004", "administrative unit type", "string", [AU], [AU]),
    ("has_administrative_level_GID-KGE24-07-0005", "administrative level", "int", [AU], [AU]),
    ("has_unit_of_measurement_GID-64359", "unit of measurement", "string", [WV], [WV]),
    ("has_time_granularity_GID-KGE24-07-0010", "time granularity", "string", [WV], [WV]),
    ("has_date_GID-73018", "date (observation time)", "dateTime", [WO], [WO]),
    ("has_value_GID-31440", "value", "float", [WO, CN], [WO, CN]),
    ("has_reference_period_GID-KGE24-07-0011", "reference period", "string", [CN], [CN]),
    ("has_month_of_the_normal_GID-KGE24-07-0012", "month of the normal", "int", [CN], [CN]),
    ("has_calendar_year_GID-73242", "calendar year", "int", [LS], [LS]),
    ("has_kind_of_livestock_GID-KGE24-07-0013", "kind of livestock", "string", [LS], [LS]),
    ("has_head_count_GID-KGE24-07-0014", "head count", "int", [LS], [LS]),
    ("has_loss_of_adult_animals_GID-KGE24-07-0015", "loss of adult animals", "int", [LS, ZI], [LS, ZI]),
    ("has_loss_rate_GID-KGE24-07-0016", "loss rate", "float", [ZI], [ZI]),
    ("has_start_date_GID-KGE24-07-0029", "start date", "dateTime", [ZD], [ZD]),
    ("has_end_GID-73583", "end (end date)", "dateTime", [ZD], [ZD]),
    ("has_GLIDE_number_GID-KGE24-07-0017", "GLIDE number", "string", [ZD], [ZD]),
    ("has_evidence_GID-31284", "evidence", "string", [ZD], [ZD]),
]


# property concept ID -> (Word-en, Gloss-en, Word-mn), copied from the language resource v2
LEX = {
    '106011': ('belong_to', 'Be a part or adjunct', 'бүрэлдэхүүнд орох'),
    '105576': ('include', 'Have as a part, be made up out of', 'агуулах'),
    '97397': ('record', 'Make a record of; set down in permanent form', 'бүртгэх'),
    'KGE24-07-0018': ('has_normals', 'A relation between a weather station and a climate normal computed from its observations', 'олон жилийн дундажтай байх'),
    '95789': ('measure', 'Determine the measurements of something or somebody, take measurements of', 'хэмжих'),
    '95756': ('average', 'Compute the average of', 'дундажлах'),
    '97244': ('report', 'Announce as the result of an investigation, or announce something to the proper authorities', 'мэдээлэх'),
    '103071': ('suffer', 'Undergo or be subjected to', 'өртөх'),
    '100755': ('cause', 'Give rise to; cause to happen or occur, not always intentionally', 'учруулах'),
    '38423': ('identifier', 'A symbol that establishes the identity of the one bearing it', 'танигч'),
    '2': ('name', 'A language unit by which a person or thing is known', 'нэр'),
    '45423': ('latitude', 'The angular distance between an imaginary line around a heavenly body parallel to its equator and the equator itself', 'өргөрөг'),
    '45429': ('longitude', 'The angular distance between a point on any meridian and the prime meridian at Greenwich', 'уртраг'),
    'KGE24-07-0004': ('administrative_unit_type', 'A category that tells which kind of administrative unit of Mongolia a unit is: aimag, sum, capital city or district', 'засаг захиргааны нэгжийн төрөл'),
    'KGE24-07-0005': ('administrative_level', 'A rank of an administrative unit in the territorial hierarchy of Mongolia: 1 for an aimag or the capital city, 2 for a sum or a district', 'засаг захиргааны шат'),
    '64359': ('unit_of_measurement', 'Any division of quantity accepted as a standard of measurement or exchange', 'хэмжих нэгж'),
    'KGE24-07-0010': ('time_granularity', 'A length of the time period that one value covers, such as a day, a month or a year', 'хугацааны нарийвчлал'),
    '73018': ('date', 'The particular day, month, or year (usually according to the Gregorian calendar) that an event occurred', 'огноо'),
    '31440': ('value', 'A numerical quantity measured or assigned or computed', 'утга'),
    'KGE24-07-0011': ('reference_period', 'A run of calendar years over which climate normals are averaged, such as 1991-2020', 'суурь үе'),
    'KGE24-07-0012': ('month_of_the_normal', 'A number from 1 to 12 that names the calendar month a climate normal is for, or 0 when the normal is for the whole year', 'олон жилийн дунджийн сар'),
    '73242': ('calendar_year', 'The year (reckoned from January 1 to December 31) according to Gregorian calendar', 'хуанлийн жил'),
    'KGE24-07-0013': ('kind_of_livestock', 'A category that tells which of the five kinds of Mongolian livestock a figure is about: camel, horse, cattle, sheep or goat', 'малын төрөл'),
    'KGE24-07-0014': ('head_count', 'A number of livestock animals counted in an administrative unit at the end of a year', 'тоо толгой'),
    'KGE24-07-0015': ('loss_of_adult_animals', 'A number of adult livestock animals that died during a year in an administrative unit', 'том малын зүй бус хорогдол'),
    'KGE24-07-0016': ('loss_rate', 'A share of a herd that died: the adult animals lost divided by the head count at the end of the year before', 'хорогдлын хувь'),
    'KGE24-07-0029': ('start_date', 'The first day of an event', 'эхлэх огноо'),
    '73583': ('end', 'The point in time at which something ends', 'төгсгөл'),
    'KGE24-07-0017': ('GLIDE_number', 'An identifier that the GLobal IDEntifier system gives to one disaster event', 'GLIDE дугаар'),
    '31284': ('evidence', 'Your basis for belief or disbelief; knowledge on which to base belief', 'нотолгоо'),
}


def iri(local):
    return BASE + local


# the SOSA and schema.org properties that the language resource of Phase 3 used before these got an ID
SEE_PROP = {
    "has_date_GID-73018": "http://www.w3.org/ns/sosa/phenomenonTime",
    "has_start_date_GID-KGE24-07-0029": "https://schema.org/startDate",
    "has_end_GID-73583": "https://schema.org/endDate",
    "has_belong_to_GID-106011": "https://schema.org/containedInPlace",
    "has_include_GID-105576": "https://schema.org/containsPlace",
}


def prop_notes(name):
    gid = name.split("_GID-")[1]
    word_en, gloss, word_mn = LEX[gid]
    stem = word_en if word_en.startswith("has_") else "has_" + word_en   # has_normals keeps one has_
    assert name == f"{stem}_GID-{gid}", name   # the naming rule: has_ + Word-en + _GID- + ID
    return (f'        <rdfs:label xml:lang="mn">{escape(word_mn)}</rdfs:label>\n'
            f'        <rdfs:comment xml:lang="en">{escape(gloss)}</rdfs:comment>\n'
            f'        <GID>{escape(gid)}</GID>\n'
            + (f'        <rdfs:seeAlso rdf:resource="{SEE_PROP[name]}"/>\n' if name in SEE_PROP else ''))


def domain_xml(classes):
    if len(classes) == 1:
        return f'        <rdfs:domain rdf:resource="{iri(classes[0])}"/>\n'
    items = "".join(f'                    <rdf:Description rdf:about="{iri(c)}"/>\n' for c in classes)
    return ('        <rdfs:domain>\n            <owl:Class>\n                <owl:unionOf rdf:parseType="Collection">\n'
            f'{items}                </owl:unionOf>\n            </owl:Class>\n        </rdfs:domain>\n')


def build(teleology: bool) -> str:
    name = "teleology" if teleology else "teleontology"
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rdf:RDF xmlns="http://knowdive.disi.unitn.it/etype#"',
           '     xml:base="http://knowdive.disi.unitn.it/etype"',
           '     xmlns:owl="http://www.w3.org/2002/07/owl#"',
           '     xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"',
           '     xmlns:xsd="http://www.w3.org/2001/XMLSchema#"',
           '     xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#">',
           '    <owl:Ontology rdf:about="http://knowdive.disi.unitn.it/etype">',
           f'        <rdfs:label xml:lang="en">Weather and Climate Change in Mongolia - {name}</rdfs:label>',
           '    </owl:Ontology>',
           f'    <owl:AnnotationProperty rdf:about="{iri("isEtype")}"/>',
           f'    <owl:AnnotationProperty rdf:about="{iri("GID")}"/>']
    # object properties
    for n, label, d, r in OBJ:
        out.append(f'    <owl:ObjectProperty rdf:about="{iri(n)}">\n{domain_xml([d])}'
                   f'        <rdfs:range rdf:resource="{iri(r)}"/>\n'
                   f'        <rdfs:label xml:lang="en">{escape(label)}</rdfs:label>\n{prop_notes(n)}    </owl:ObjectProperty>')
    # data properties
    for n, label, dt, onto_cls, tele_cls in DATA:
        cls = tele_cls if teleology else onto_cls
        out.append(f'    <owl:DatatypeProperty rdf:about="{iri(n)}">\n{domain_xml(cls)}'
                   f'        <rdfs:range rdf:resource="{XSD}{dt}"/>\n'
                   f'        <rdfs:label xml:lang="en">{escape(label)}</rdfs:label>\n{prop_notes(n)}    </owl:DatatypeProperty>')
    # restrictions per class: "has_x some xsd:type"
    restr = {}
    for n, label, dt, onto_cls, tele_cls in DATA:
        for c in (tele_cls if teleology else onto_cls):
            restr.setdefault(c, []).append((n, dt))
    # frame classes
    for n, parent in FRAME:
        sub = f'        <rdfs:subClassOf rdf:resource="{iri(parent)}"/>\n' if parent else ""
        out.append(f'    <owl:Class rdf:about="{iri(n)}">\n{sub}    </owl:Class>')
    # general types and leaves
    for n, parent, en, mn, gloss, see, leaf in CLASSES:
        if teleology and not leaf:
            continue
        p = KIND[n] if (teleology and leaf) else parent
        gid = n.split("_GID-")[1]
        body = [f'        <rdfs:subClassOf rdf:resource="{iri(p)}"/>']
        for prop, dt in restr.get(n, []):
            body.append('        <rdfs:subClassOf>\n            <owl:Restriction>\n'
                        f'                <owl:onProperty rdf:resource="{iri(prop)}"/>\n'
                        f'                <owl:someValuesFrom rdf:resource="{XSD}{dt}"/>\n'
                        '            </owl:Restriction>\n        </rdfs:subClassOf>')
        body += [f'        <rdfs:label xml:lang="en">{escape(en)}</rdfs:label>',
                 f'        <rdfs:label xml:lang="mn">{escape(mn)}</rdfs:label>',
                 f'        <rdfs:comment xml:lang="en">{escape(gloss)}</rdfs:comment>',
                 f'        <isEtype rdf:datatype="{XSD}boolean">true</isEtype>',
                 f'        <GID>{escape(gid)}</GID>']
        if see:
            body.append(f'        <rdfs:seeAlso rdf:resource="{see}"/>')
        out.append(f'    <owl:Class rdf:about="{iri(n)}">\n' + "\n".join(body) + "\n    </owl:Class>")
    out.append("</rdf:RDF>\n")
    return "\n".join(out)


if __name__ == "__main__":
    for tele, fname in ((False, "WeatherClimateMongolia_teleontology.owl"),
                        (True, "WeatherClimateMongolia_teleology.owl")):
        with open(fname, "w", encoding="utf-8") as f:
            f.write(build(tele))
        n_cls = len(FRAME) + (len(LEAVES) if tele else len(CLASSES))
        print(f"{fname}: {n_cls} classes, {len(OBJ)} object and {len(DATA)} data properties")
