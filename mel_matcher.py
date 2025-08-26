from transformers import AutoTokenizer, AutoModel
import torch
import numpy as np

class MELMatcher:
    def __init__(self, model_name="cambridgeltl/SapBERT-from-PubMedBERT-fulltext"):
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
    
    def get_embeddings(self, text):
        """Get embeddings for a piece of text using SapBERT"""
        inputs = self.tokenizer(text, return_tensors="pt", padding=True, truncation=True)
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = self.model(**inputs)
            embeddings = outputs.last_hidden_state[:, 0, :]  # CLS token embeddings
        
        return embeddings.cpu().numpy()
    
    def find_best_match(self, query, candidates):
        """Find the best matching term from a list of candidates"""
        query_emb = self.get_embeddings(query)
        candidate_embs = np.vstack([self.get_embeddings(c) for c in candidates])
        
        # Compute cosine similarities
        similarities = np.dot(query_emb, candidate_embs.T) / (
            np.linalg.norm(query_emb) * np.linalg.norm(candidate_embs, axis=1)
        )
        
        best_idx = np.argmax(similarities)
        return candidates[best_idx], similarities[0][best_idx]
