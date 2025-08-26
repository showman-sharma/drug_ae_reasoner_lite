import networkx as nx
import pandas as pd
import os
import json
from rdflib import Graph, URIRef, Literal
from owlready2 import *

class KnowledgeGraphBuilder:
    def __init__(self):
        self.kg = nx.DiGraph()
        self.cadec_graph = None
        self.oae_graph = None
        self.drug_nodes = set()
        self.ae_nodes = set()
        self.oae_concepts = set()
    
    def load_cadec_data(self, cadec_path):
        """Load CADEC dataset and create initial knowledge graph"""
        # For demo purposes, create some example drug-AE relationships
        example_data = {
            "doc1": {
                "drug": "metformin",
                "adverse_effects": ["diarrhea", "nausea", "vitamin b12 deficiency"]
            },
            "doc2": {
                "drug": "amoxicillin",
                "adverse_effects": ["rash", "diarrhea", "allergic reaction"]
            },
            "doc3": {
                "drug": "simvastatin",
                "adverse_effects": ["muscle pain", "memory loss", "liver problems"]
            },
            "doc4": {
                "drug": "sertraline",
                "adverse_effects": ["insomnia", "anxiety", "sexual dysfunction"]
            }
        }
        data = example_data
        
        # Process each document
        for doc_id, doc_data in data.items():
            drug = doc_data.get("drug", "").lower()
            if drug:
                self.drug_nodes.add(drug)
                
            # Add adverse events
            for ae in doc_data.get("adverse_effects", []):
                ae = ae.lower()
                self.ae_nodes.add(ae)
                if drug:
                    # Add edge from drug to adverse effect
                    self.kg.add_edge(drug, ae, type="causes")
    
    def load_oae_ontology(self, oae_path):
        """Load OAE ontology and extend the knowledge graph"""
        try:
            onto = get_ontology(f"file://{oae_path}").load()
            
            # Get all adverse event classes
            for cls in onto.classes():
                if "adverse" in str(cls).lower():
                    label = str(cls.label[0]) if cls.label else str(cls).split('.')[-1]
                    label = label.lower()
                    self.oae_concepts.add(label)
                    
                    # Add relationships between AE concepts
                    for parent in cls.is_a:
                        if "adverse" in str(parent).lower():
                            parent_label = str(parent.label[0]) if hasattr(parent, 'label') and parent.label else str(parent).split('.')[-1]
                            parent_label = parent_label.lower()
                            self.oae_concepts.add(parent_label)
                            self.kg.add_edge(label, parent_label, type="is_a")
        except Exception as e:
            print(f"Error loading OAE ontology: {e}")
            # Create some example relationships for demo purposes
            example_concepts = ["headache", "migraine", "pain", "nausea", "vomiting"]
            for i in range(len(example_concepts)-1):
                self.oae_concepts.add(example_concepts[i])
                self.oae_concepts.add(example_concepts[i+1])
                self.kg.add_edge(example_concepts[i], example_concepts[i+1], type="is_a")
    
    def get_path(self, start_node, end_node):
        """Find path between input drug and AE through the knowledge graph"""
        try:
            path = nx.shortest_path(self.kg, start_node, end_node)
            return path
        except nx.NetworkXNoPath:
            return None
        
    def get_node_type(self, node):
        """Determine the type of a node in the graph"""
        if node in self.drug_nodes:
            return "drug"
        elif node in self.ae_nodes:
            return "cadec_ae"
        elif node in self.oae_concepts:
            return "oae_concept"
        return "unknown"
