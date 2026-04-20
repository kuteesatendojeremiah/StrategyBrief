"""
Interference Matrix Computation (Section 6.2, 6.2.1)
Models semantic interaction between simultaneously-activated heuristics.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)

class InterferenceMatrix:
    """
    Computes and manages semantic interference between heuristics.
    
    Interference coefficient κ_ij represents degree of thematic overlap or opposition.
    κ > 0: constructive interference (themes reinforce)
    κ < 0: destructive interference (themes conflict)
    κ ≈ 0: minimal interaction
    
    Interference matrix I_ij = cosine_sim(H_i, H_j) * κ_ij
    (See Equation 1, 6, 9 in paper)
    """
    
    def __init__(self, embedder):
        """
        Initialize interference matrix builder.
        
        Args:
            embedder: SemanticEmbedder instance for computing similarities
        """
        self.embedder = embedder
        self.interference_matrix = None
        self.axiom_ids = []
        self.embeddings = {}
    
    def compute_coefficients_semantic_similarity(self, axiom_embeddings_dict):
        """
        Current implementation: compute κ_ij using semantic similarity.
        
        κ_ii = 1.0 (perfect self-consistency)
        κ_ij = cosine_sim(H_i_vec, H_j_vec) for i ≠ j
        
        This is a pragmatic approximation of the full computational derivation
        in Section 5.3 (Equations 3-5). The full approach using action-constraint
        decomposition is left for future work.
        
        Args:
            axiom_embeddings_dict: {axiom_id: embedding_vector}
        
        Returns:
            κ_matrix: NxN matrix of interference coefficients
        """
        n = len(axiom_embeddings_dict)
        axiom_ids = list(axiom_embeddings_dict.keys())
        embeddings = np.array([axiom_embeddings_dict[aid] for aid in axiom_ids])
        
        # Initialize coefficient matrix
        kappa = np.zeros((n, n))
        
        # Diagonal: perfect self-consistency
        np.fill_diagonal(kappa, 1.0)
        
        # Off-diagonal: semantic similarity
        for i in range(n):
            for j in range(i + 1, n):
                similarity = self.embedder.cosine_similarity(embeddings[i], embeddings[j])
                kappa[i, j] = similarity
                kappa[j, i] = similarity  # Symmetric
        
        return kappa, axiom_ids
    
    def compute_interference_matrix(self, axiom_embeddings_dict):
        """
        Compute full interference matrix I_ij.
        
        I_ij = cosine_sim(H_i, H_j) * κ_ij
        
        For i = j: I_ii = 1.0 * 1.0 = 1.0
        For i ≠ j: I_ij = [cosine_sim(H_i, H_j)]^2 (See Equation 9)
        
        Returns:
            interference_matrix: NxN matrix
            axiom_ids: list of axiom IDs (for indexing)
        """
        n = len(axiom_embeddings_dict)
        axiom_ids = list(axiom_embeddings_dict.keys())
        embeddings = np.array([axiom_embeddings_dict[aid] for aid in axiom_ids])
        
        # Compute coefficient matrix κ
        kappa, _ = self.compute_coefficients_semantic_similarity(axiom_embeddings_dict)
        
        # Compute interference matrix I
        interference = np.zeros((n, n))
        
        for i in range(n):
            for j in range(n):
                if i == j:
                    interference[i, j] = 1.0
                else:
                    # Cosine similarity between embeddings
                    similarity = self.embedder.cosine_similarity(embeddings[i], embeddings[j])
                    # Apply squaring per Equation 9
                    interference[i, j] = similarity ** 2
        
        self.interference_matrix = interference
        self.axiom_ids = axiom_ids
        self.embeddings = axiom_embeddings_dict
        
        logger.info(f"Computed {n}x{n} interference matrix")
        
        return interference, axiom_ids
    
    def get_interference_value(self, axiom_id_1, axiom_id_2):
        """
        Query interference value between two heuristics.
        
        Args:
            axiom_id_1: ID of first heuristic
            axiom_id_2: ID of second heuristic
        
        Returns:
            Interference strength in [0, 1] (positive only in current implementation)
        """
        if self.interference_matrix is None:
            raise ValueError("Interference matrix not yet computed")
        
        try:
            idx1 = self.axiom_ids.index(axiom_id_1)
            idx2 = self.axiom_ids.index(axiom_id_2)
            return float(self.interference_matrix[idx1, idx2])
        except ValueError:
            raise ValueError(f"Axiom ID not found: {axiom_id_1} or {axiom_id_2}")
    
    def to_dataframe(self):
        """
        Export interference matrix as pandas DataFrame for visualization.
        
        Returns:
            DataFrame with axiom IDs as both index and columns
        """
        if self.interference_matrix is None:
            raise ValueError("Interference matrix not yet computed")
        
        df = pd.DataFrame(
            self.interference_matrix,
            index=self.axiom_ids,
            columns=self.axiom_ids
        )
        return df
    
    def classify_interference(self, value):
        """
        Classify interference strength.
        
        Args:
            value: Interference coefficient
        
        Returns:
            Classification string
        """
        if value > 0.6:
            return "strong constructive"
        elif value > 0.4:
            return "moderate constructive"
        elif value > 0.2:
            return "weak constructive"
        else:
            return "minimal"
    
    def analyze_heuristic_clusters(self, threshold=0.5):
        """
        Identify clusters of mutually-reinforcing heuristics.
        
        Two heuristics cluster if their interference > threshold.
        
        Args:
            threshold: Minimum interference for clustering
        
        Returns:
            List of axiom ID clusters
        """
        if self.interference_matrix is None:
            raise ValueError("Interference matrix not yet computed")
        
        visited = set()
        clusters = []
        
        for i, axiom_id in enumerate(self.axiom_ids):
            if axiom_id in visited:
                continue
            
            cluster = [axiom_id]
            visited.add(axiom_id)
            
            # Find all heuristics with high interference to current axiom
            for j, other_id in enumerate(self.axiom_ids):
                if other_id not in visited:
                    if self.interference_matrix[i, j] > threshold:
                        cluster.append(other_id)
                        visited.add(other_id)
            
            if len(cluster) > 1:  # Only include actual clusters
                clusters.append(cluster)
        
        return clusters


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    from embedding import SemanticEmbedder
    from config import ROGER_MARTIN_AXIOMS
    
    # Initialize
    embedder = SemanticEmbedder()
    interference = InterferenceMatrix(embedder)
    
    # Embed axioms
    axiom_embeddings = {}
    for axiom in ROGER_MARTIN_AXIOMS:
        axiom_embeddings[axiom['id']] = embedder.embed_axiom(axiom)
    
    # Compute interference matrix
    matrix, axiom_ids = interference.compute_interference_matrix(axiom_embeddings)
    
    # Display matrix
    print("\n=== Interference Matrix (Roger Martin Axioms) ===")
    df = interference.to_dataframe()
    print(df.round(3))
    
    # Analyze clusters
    print("\n=== Heuristic Clusters (threshold=0.5) ===")
    clusters = interference.analyze_heuristic_clusters(threshold=0.5)
    for i, cluster in enumerate(clusters):
        print(f"Cluster {i+1}: {cluster}")
    
    # Analyze specific interference
    print("\n=== Sample Interference Analysis ===")
    if len(axiom_ids) >= 2:
        id1, id2 = axiom_ids[0], axiom_ids[1]
        value = interference.get_interference_value(id1, id2)
        classification = interference.classify_interference(value)
        print(f"{id1} ↔ {id2}: {value:.3f} ({classification})")
