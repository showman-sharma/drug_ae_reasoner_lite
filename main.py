from kg_builder import KnowledgeGraphBuilder
from mel_matcher import MELMatcher
from verbalizer import PathVerbalizer
import os

def main():
    print("Initializing Drug-AE Path Verbalizer...")
    
    # Initialize components
    kg_builder = KnowledgeGraphBuilder()
    
    # Load CADEC dataset
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(current_dir, "data")
    
    print("\nLoading CADEC dataset...")
    kg_builder.load_cadec_data(data_dir)
    
    # Print CADEC KG Stats
    print("\nCADEC Knowledge Graph Statistics:")
    print(f"- Number of drugs: {len(kg_builder.drug_nodes)}")
    print(f"- Drugs: {sorted(list(kg_builder.drug_nodes))}")
    print(f"- Number of adverse events: {len(kg_builder.ae_nodes)}")
    print(f"- Adverse events: {sorted(list(kg_builder.ae_nodes))}")
    
    # Load OAE ontology
    print("\nLoading OAE ontology...")
    oae_path = os.path.join(data_dir, "oae_merged.owl")
    kg_builder.load_oae_ontology(oae_path)
    
    # Print Graph Statistics
    print("\nFull Knowledge Graph Statistics:")
    print(f"- Total nodes: {kg_builder.kg.number_of_nodes()}")
    print(f"- Total edges: {kg_builder.kg.number_of_edges()}")
    print(f"- Number of OAE concepts: {len(kg_builder.oae_concepts)}")
    
    # Print edge information
    print("\nEdge Types:")
    edge_types = {}
    for _, _, data in kg_builder.kg.edges(data=True):
        edge_type = data.get('type', 'unknown')
        edge_types[edge_type] = edge_types.get(edge_type, 0) + 1
    for edge_type, count in edge_types.items():
        print(f"- {edge_type}: {count} edges")
    
    # Initialize MEL matcher with SapBERT
    print("\nInitializing MEL matcher (SapBERT)...")
    mel_matcher = MELMatcher()
    
    # Initialize path verbalizer
    verbalizer = PathVerbalizer(kg_builder, mel_matcher)
    
    # Example usage
    while True:
        print("\n" + "="*50)
        input_drug = input("Enter a drug name (or 'quit' to exit): ").strip().lower()
        if input_drug == 'quit':
            break
            
        input_ae = input("Enter an adverse event: ").strip().lower()
        
        print("\nFinding and verbalizing path...")
        path_description = verbalizer.find_and_verbalize_path(input_drug, input_ae)
        
        print("\nPath from drug to adverse event:")
        for step in path_description:
            print(f"- {step}")

if __name__ == "__main__":
    main()
