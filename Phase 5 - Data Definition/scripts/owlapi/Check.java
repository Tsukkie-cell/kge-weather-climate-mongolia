import java.io.File;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
/** HermiT 1.4.3.456 (Protege 5.6.9) consistency check of one document. */
public class Check {
  public static void main(String[] a) throws Exception {
    OWLOntologyManager m = OWLManager.createOWLOntologyManager();
    OWLOntology o = m.loadOntologyFromOntologyDocument(new File(a[0]));
    org.semanticweb.HermiT.Reasoner r = new org.semanticweb.HermiT.Reasoner(new org.semanticweb.HermiT.Configuration(), o);
    System.out.println(a[0] + ": " + o.getAxiomCount() + " axioms, " + o.getIndividualsInSignature().size()
        + " individuals, " + o.getAxiomCount(AxiomType.DATA_PROPERTY_ASSERTION) + " data property assertions, "
        + o.getAxiomCount(AxiomType.OBJECT_PROPERTY_ASSERTION) + " object property assertions -> HermiT: "
        + (r.isConsistent() ? "consistent" : "INCONSISTENT"));
  }
}
