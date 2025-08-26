import networkx as nx
from typing import Dict, List, Set
import matplotlib.pyplot as plt
import pandas as pd

class KGStats:
    def __init__(self, kg_builder):
        self.kg_builder = kg_builder
        
    def print_basic_stats(self):
        """Print basic statistics about the knowledge graph"""
        print("\nCADEC Knowledge Graph Statistics:")
        print(f"- Number of drugs: {len(self.kg_builder.drug_nodes)}")
        print(f"- Drugs: {sorted(list(self.kg_builder.drug_nodes))}")
        print(f"- Number of adverse events: {len(self.kg_builder.ae_nodes)}")
        print(f"- Adverse events: {sorted(list(self.kg_builder.ae_nodes))}")
        
        print("\nFull Knowledge Graph Statistics:")
        print(f"- Total nodes: {self.kg_builder.kg.number_of_nodes()}")
        print(f"- Total edges: {self.kg_builder.kg.number_of_edges()}")
        print(f"- Number of OAE concepts: {len(self.kg_builder.oae_concepts)}")
        
        # Print edge information
        print("\nEdge Types:")
        edge_types = self._get_edge_type_counts()
        for edge_type, count in edge_types.items():
            print(f"- {edge_type}: {count} edges")
            
    def get_node_degree_stats(self):
        """Get statistics about node degrees"""
        degrees = dict(self.kg_builder.kg.degree())
        in_degrees = dict(self.kg_builder.kg.in_degree())
        out_degrees = dict(self.kg_builder.kg.out_degree())
        
        print("\nNode Degree Statistics:")
        print("Top 5 nodes by total degree:")
        for node, degree in sorted(degrees.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"- {node}: {degree} connections")
            
        print("\nTop 5 nodes by incoming connections:")
        for node, degree in sorted(in_degrees.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"- {node}: {degree} incoming")
            
        print("\nTop 5 nodes by outgoing connections:")
        for node, degree in sorted(out_degrees.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"- {node}: {degree} outgoing")
            
    def get_path_statistics(self):
        """Get statistics about paths in the graph"""
        print("\nPath Statistics:")
        
        # Calculate average path length between connected nodes
        try:
            avg_path_length = nx.average_shortest_path_length(self.kg_builder.kg)
            print(f"- Average path length: {avg_path_length:.2f}")
        except nx.NetworkXError:
            print("- Graph is not strongly connected")
            
        # Count number of connected components
        weak_components = list(nx.weakly_connected_components(self.kg_builder.kg))
        print(f"- Number of weakly connected components: {len(weak_components)}")
        print(f"- Largest component size: {len(max(weak_components, key=len))}")
        
    def _get_edge_type_counts(self) -> Dict[str, int]:
        """Get counts of each edge type in the graph"""
        edge_types = {}
        for _, _, data in self.kg_builder.kg.edges(data=True):
            edge_type = data.get('type', 'unknown')
            edge_types[edge_type] = edge_types.get(edge_type, 0) + 1
        return edge_types
    
    def get_node_type_distribution(self):
        """Get distribution of node types"""
        print("\nNode Type Distribution:")
        all_nodes = set(self.kg_builder.kg.nodes())
        
        drug_nodes = self.kg_builder.drug_nodes
        ae_nodes = self.kg_builder.ae_nodes
        oae_nodes = self.kg_builder.oae_concepts
        
        print(f"- Drug nodes: {len(drug_nodes)} ({(len(drug_nodes)/len(all_nodes)*100):.1f}%)")
        print(f"- CADEC AE nodes: {len(ae_nodes)} ({(len(ae_nodes)/len(all_nodes)*100):.1f}%)")
        print(f"- OAE concept nodes: {len(oae_nodes)} ({(len(oae_nodes)/len(all_nodes)*100):.1f}%)")
        
    def print_all_stats(self):
        """Print all available statistics"""
        self.print_basic_stats()
        self.get_node_degree_stats()
        self.get_path_statistics()
        self.get_node_type_distribution()
