"""
Semantic Embedding Infrastructure (Section 6.1)
Uses Sentence-Transformers to encode axioms and scenarios into shared latent space.
"""

import numpy as np
from sentence_transformers import SentenceTransformer
import logging

logger = logging.getLogger(__name__)

class SemanticEmbedder:
    """Encodes heuristics and scenarios into 384-dimensional semantic vectors."""
    
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        """Initialize embedding model."""
        self.model_name = model_name
        logger.info(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.embedding_cache = {}
    
    def embed_axiom(self, axiom_dict):
        """
        Embed a strategic axiom into latent space.
        Returns 384-dimensional vector.
        """
        axiom_id = axiom_dict.get('id')
        if axiom_id in self.embedding_cache:
            return self.embedding_cache[axiom_id]
        
        # Combine ID, text, and tags for richer semantic representation
        axiom_text = axiom_dict['text']
        tags = ' '.join(axiom_dict.get('tags', []))
        source = axiom_dict.get('source', '')
        
        combined_text = f"{axiom_text} [{tags}] from {source}"
        embedding = self.model.encode(combined_text, convert_to_numpy=True)
        
        self.embedding_cache[axiom_id] = embedding
        return embedding
    
    def embed_scenario(self, scenario_dict):
        """
        Embed scenario parameters (6C dimensions) into latent space.
        Constructs natural language description from dimensions.
        """
        scenario_name = scenario_dict.get('name', 'Strategic scenario')
        description = scenario_dict.get('description', '')
        
        # Build textual representation of scenario
        scenario_text = f"{scenario_name}: {description}"
        
        # Append 6C dimension descriptions
        dimensions = scenario_dict.get('dimensions', {})
        for dim_name, dim_value in dimensions.items():
            dim_desc = f"{dim_name} is {dim_value:.2f}/5.0"
            scenario_text += f" {dim_desc}."
        
        embedding = self.model.encode(scenario_text, convert_to_numpy=True)
        return embedding
    
    def cosine_similarity(self, vec1, vec2):
        """
        Compute cosine similarity between two embedding vectors.
        Returns value in [0, 1].
        """
        dot_product = np.dot(vec1, vec2)
        norm_product = np.linalg.norm(vec1) * np.linalg.norm(vec2)
        
        if norm_product == 0:
            return 0.0
        
        return float(dot_product / norm_product)
    
    def embed_batch(self, texts):
        """Efficiently embed multiple texts."""
        return self.model.encode(texts, convert_to_numpy=True)
    
    def compute_activation_scores(self, scenario_embedding, axioms):
        """
        Compute activation amplitudes (α) for each axiom given scenario.
        α_i = cosine_similarity(scenario_embedding, axiom_i_embedding)
        Returns dict: {axiom_id: activation_amplitude}
        """
        activations = {}
        
        for axiom in axioms:
            axiom_embedding = self.embed_axiom(axiom)
            similarity = self.cosine_similarity(scenario_embedding, axiom_embedding)
            activations[axiom['id']] = {
                'amplitude': similarity,
                'axiom': axiom,
                'embedding': axiom_embedding
            }
        
        return activations
    
    def clear_cache(self):
        """Clear embedding cache to free memory."""
        self.embedding_cache.clear()


if __name__ == '__main__':
    # Test embedding functionality
    logging.basicConfig(level=logging.INFO)
    
    from config import ROGER_MARTIN_AXIOMS, META_FTC_SCENARIO
    
    embedder = SemanticEmbedder()
    
    # Test axiom embedding
    print("\n=== Testing Axiom Embeddings ===")
    axiom = ROGER_MARTIN_AXIOMS[0]
    embedding = embedder.embed_axiom(axiom)
    print(f"Axiom: {axiom['text']}")
    print(f"Embedding shape: {embedding.shape}")
    print(f"First 10 dims: {embedding[:10]}")
    
    # Test scenario embedding
    print("\n=== Testing Scenario Embedding ===")
    scenario_embedding = embedder.embed_scenario(META_FTC_SCENARIO)
    print(f"Scenario: {META_FTC_SCENARIO['name']}")
    print(f"Embedding shape: {scenario_embedding.shape}")
    
    # Test activation scoring
    print("\n=== Testing Activation Scoring ===")
    activations = embedder.compute_activation_scores(scenario_embedding, ROGER_MARTIN_AXIOMS)
    
    sorted_activations = sorted(
        activations.items(),
        key=lambda x: x[1]['amplitude'],
        reverse=True
    )
    
    print(f"\nTop 5 activated heuristics for Meta vs. FTC:")
    for axiom_id, data in sorted_activations[:5]:
        print(f"  {axiom_id}: α={data['amplitude']:.3f}")
        print(f"    {data['axiom']['text']}")
