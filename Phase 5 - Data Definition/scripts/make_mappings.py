"""Write one RML mapping file per entity type from mapping_spec.py.

RML is R2RML (W3C) extended to CSV files, which is what Karma's published models
describe too. These files are what build_kg.py runs with Morph-KGC.

    py make_mappings.py OUT_DIR
"""
import os
import sys

from mapping_spec import BASE, ET, ETYPES, ID, short

XSD = {"string": "xsd:string", "int": "xsd:int", "float": "xsd:float", "dateTime": "xsd:dateTime"}

HEADER = f"""@prefix rr:  <http://www.w3.org/ns/r2rml#> .
@prefix rml: <http://semweb.mmlab.be/ns/rml#> .
@prefix ql:  <http://semweb.mmlab.be/ns/ql#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix et:  <{ET}> .
@prefix map: <{BASE}mapping/> .
"""


def source(etype):
    return (f'    rml:logicalSource [ rml:source "{etype}.csv" ;\n'
            f'                        rml:referenceFormulation ql:CSV ] ;\n')


def iri(column):
    return f'"{BASE}{{{column}}}"'


def mapping_for(spec):
    etype, name = spec["etype"], short(spec["etype"])
    out = [HEADER]
    out.append(f"# {name}: the rows of {etype}.csv\n")
    out.append(f"map:{name} a rr:TriplesMap ;\n")
    out.append(source(etype))
    out.append(f"    rr:subjectMap [ rr:template {iri(ID)} ;\n"
               f"                    rr:class et:{etype} ] ;\n")
    poms = []
    for column, prop, datatype, lang in spec["literals"]:
        om = f'rml:reference "{column}" ; '
        om += f'rr:language "{lang}"' if lang else f"rr:datatype {XSD[datatype]}"
        poms.append(f"    rr:predicateObjectMap [ rr:predicate et:{prop} ;\n"
                    f"                            rr:objectMap [ {om} ] ]")
    for column, prop, direction, other in spec["links"]:
        if direction == "->":
            poms.append(f"    rr:predicateObjectMap [ rr:predicate et:{prop} ;\n"
                        f"                            rr:objectMap [ rr:template {iri(column)} ;"
                        f" rr:termType rr:IRI ] ]")
    out.append(" ;\n".join(poms) + " .\n")
    # links stored on the object side: the column holds the subject of the property
    for column, prop, direction, other in spec["links"]:
        if direction == "<-":
            out.append(f"\n# {short(other)} --{prop}--> {name} (the column {column} holds the {short(other)})\n")
            out.append(f"map:{name}_{prop} a rr:TriplesMap ;\n")
            out.append(source(etype))
            out.append(f"    rr:subjectMap [ rr:template {iri(column)} ] ;\n")
            out.append(f"    rr:predicateObjectMap [ rr:predicate et:{prop} ;\n"
                       f"                            rr:objectMap [ rr:template {iri(ID)} ;"
                       f" rr:termType rr:IRI ] ] .\n")
    return "".join(out)


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for spec in ETYPES:
        path = os.path.join(out_dir, short(spec["etype"]) + ".rml.ttl")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(mapping_for(spec))
        print("wrote", path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "../mapping")
