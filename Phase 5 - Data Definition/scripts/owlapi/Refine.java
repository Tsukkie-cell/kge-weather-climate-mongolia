import java.io.File;
import java.util.*;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.vocab.OWL2Datatype;

/** Load an OWL file with the OWL API of Protege 5.6.9, optionally widen the range of
 *  has_name_GID-2 from xsd:string to rdf:PlainLiteral, save it in the format it was loaded
 *  in (what Protege's File > Save does), and check it with HermiT 1.4.3.456.
 *  usage: Refine IN.owl OUT.owl [widen] [KG_SAMPLE.owl] */
public class Refine {
  public static void main(String[] a) throws Exception {
    OWLOntologyManager m = OWLManager.createOWLOntologyManager();
    OWLOntology o = m.loadOntologyFromOntologyDocument(new File(a[0]));
    OWLDataFactory f = m.getOWLDataFactory();
    OWLDocumentFormat format = m.getOntologyFormat(o);
    int changed = 0;
    if (a.length > 2 && a[2].equals("widen")) {
      OWLDataProperty name = f.getOWLDataProperty(IRI.create("http://knowdive.disi.unitn.it/etype#has_name_GID-2"));
      OWLDatatype str = OWL2Datatype.XSD_STRING.getDatatype(f);
      OWLDatatype plain = OWL2Datatype.RDF_PLAIN_LITERAL.getDatatype(f);
      for (OWLDataPropertyRangeAxiom ax : new ArrayList<>(o.getDataPropertyRangeAxioms(name))) {
        if (ax.getRange().equals(str)) {
          m.removeAxiom(o, ax);
          m.addAxiom(o, f.getOWLDataPropertyRangeAxiom(name, plain, ax.getAnnotations()));
          changed++;
        }
      }
      OWLDataSomeValuesFrom oldR = f.getOWLDataSomeValuesFrom(name, str);
      OWLDataSomeValuesFrom newR = f.getOWLDataSomeValuesFrom(name, plain);
      for (OWLSubClassOfAxiom ax : new ArrayList<>(o.getAxioms(AxiomType.SUBCLASS_OF))) {
        if (ax.getSuperClass().equals(oldR)) {
          m.removeAxiom(o, ax);
          m.addAxiom(o, f.getOWLSubClassOfAxiom(ax.getSubClass(), newR, ax.getAnnotations()));
          changed++;
        }
      }
    }
    m.saveOntology(o, format, IRI.create(new File(a[1]).getAbsoluteFile()));
    System.out.println("axioms changed: " + changed + "; saved " + a[1] + " (" + format.getKey() + ")");
    org.semanticweb.HermiT.Reasoner r = new org.semanticweb.HermiT.Reasoner(new org.semanticweb.HermiT.Configuration(), o);
    System.out.println("HermiT on the ontology: " + (r.isConsistent() ? "consistent" : "INCONSISTENT"));
    if (a.length > 3) {
      OWLOntology kg = m.loadOntologyFromOntologyDocument(new File(a[3]));
      OWLOntology both = m.createOntology(IRI.create("http://example.org/check"));
      m.addAxioms(both, o.getAxioms());
      m.addAxioms(both, kg.getAxioms());
      org.semanticweb.HermiT.Reasoner r2 = new org.semanticweb.HermiT.Reasoner(new org.semanticweb.HermiT.Configuration(), both);
      System.out.println("HermiT on the ontology + KG sample (" + kg.getAxiomCount() + " axioms, "
          + kg.getIndividualsInSignature().size() + " individuals): " + (r2.isConsistent() ? "consistent" : "INCONSISTENT"));
    }
  }
}
