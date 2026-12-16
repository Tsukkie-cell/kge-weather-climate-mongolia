# OWL API programs (refinement R14 and the HermiT check)

They use the jars of Protégé 5.6.9 (Linux, Windows or macOS distribution): the `bundles` folder,
the libraries inside `bundles/owlapi-osgidistribution.jar` (`lib/*.jar`) and the HermiT plugin
`plugins/org.semanticweb.hermit-1.4.3.456.jar` with the libraries inside it.

    javac -proc:none -cp "<classpath>" Refine.java Check.java
    java -cp "<classpath>;." Refine teleology_v1.owl teleology_v2.owl widen
    java -cp "<classpath>;." Check teleology_plus_kg_sample.nt

`Refine` loads an OWL file, replaces `has_name_GID-2` range `xsd:string` by `rdf:PlainLiteral`
(and the four restrictions `has_name_GID-2 some xsd:string`), saves it in the format it was read
in (what *File → Save* of Protégé does) and runs HermiT. Without `widen` it only re-saves: for
both Phase 4 files the re-saved file is byte for byte the same as the original.
`Check` runs HermiT on one document (ontology and KG sample together).
Results: `Evaluation/results/hermit.txt`.
