class PathVerbalizer:
    def __init__(self, kg_builder, mel_matcher):
        self.kg_builder = kg_builder
        self.mel_matcher = mel_matcher
    
    def find_and_verbalize_path(self, input_drug, input_ae):
        """Find and verbalize the path from input drug to adverse event"""
        verbalization = []
        
        # 1. Use MEL to match input drug to CADEC drug
        cadec_drugs = list(self.kg_builder.drug_nodes)
        if cadec_drugs:
            matched_drug, drug_score = self.mel_matcher.find_best_match(input_drug, cadec_drugs)
            verbalization.append(f"Input drug '{input_drug}' matched to CADEC drug '{matched_drug}' (similarity: {drug_score:.2f})")
        else:
            matched_drug = input_drug
            verbalization.append(f"Using input drug '{input_drug}' directly (no CADEC drugs available)")
        
        # 2. Find initial path to CADEC AE
        cadec_aes = list(self.kg_builder.ae_nodes)
        oae_concepts = list(self.kg_builder.oae_concepts)
        
        if cadec_aes:
            # Try to find a path to a CADEC AE first
            for ae in cadec_aes:
                path = self.kg_builder.get_path(matched_drug, ae)
                if path:
                    verbalization.append(f"Found path from drug to CADEC adverse event: {' -> '.join(path)}")
                    
                    # 3. Try to match CADEC AE to OAE concept
                    if oae_concepts:
                        matched_oae, oae_score = self.mel_matcher.find_best_match(ae, oae_concepts)
                        verbalization.append(f"Matched CADEC AE '{ae}' to OAE concept '{matched_oae}' (similarity: {oae_score:.2f})")
                        
                        # 4. Try to find path in OAE to target AE
                        matched_target_oae, target_score = self.mel_matcher.find_best_match(input_ae, oae_concepts)
                        verbalization.append(f"Input AE '{input_ae}' matched to OAE concept '{matched_target_oae}' (similarity: {target_score:.2f})")
                        
                        oae_path = self.kg_builder.get_path(matched_oae, matched_target_oae)
                        if oae_path:
                            verbalization.append(f"Found path in OAE ontology: {' -> '.join(oae_path)}")
                        break
        
        if len(verbalization) == 1:  # Only drug matching was done
            verbalization.append("No complete path found in the knowledge graph")
        
        return verbalization
