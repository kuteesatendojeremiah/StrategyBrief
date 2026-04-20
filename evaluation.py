"""
Evaluation Framework (Section 6.6, Section 9)
Evaluates strategic synthesis quality across three dimensions:
- Coverage: Semantic reflection of input heuristics
- Coherence: Internal consistency via sentence similarity
- Novelty: Semantic divergence from inputs (generativity)
"""

import numpy as np
from sentence_transformers import util
import nltk
from nltk.tokenize import sent_tokenize
import logging

logger = logging.getLogger(__name__)

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

class SynthesisEvaluator:
    """
    Multi-metric evaluation framework for strategic synthesis.
    
    Note: Low coverage scores reflect deliberate design philosophy.
    Creative synthesis that transcends literal recombination achieves
    high novelty and coherence while showing low coverage — this indicates
    successful emergent transformation rather than measurement failure.
    (See Section 6.6 and Section 9 discussion.)
    """
    
    def __init__(self, embedder):
        """
        Initialize evaluator.
        
        Args:
            embedder: SemanticEmbedder instance for computing similarities
        """
        self.embedder = embedder
    
    def compute_coverage(self, synthesis_text, axiom_list, threshold=0.4):
        """
        Coverage: Proportion of input heuristics semantically reflected in synthesis.
        
        Measures: how many axioms have cosine similarity > threshold with synthesis text.
        
        Args:
            synthesis_text: Generated strategic narrative
            axiom_list: List of axiom dicts
            threshold: Similarity threshold for "reflection" (default 0.4)
        
        Returns:
            coverage_score: float in [0, 1]
            reflected_axioms: list of axiom IDs with similarity > threshold
        
        IMPORTANT: Zero or low coverage does NOT indicate failure.
        It indicates successful creative synthesis that transcends literal 
        recombination. See Section 6.6 and 9 for rationale.
        """
        
        synthesis_embedding = self.embedder.model.encode(synthesis_text, convert_to_numpy=True)
        
        reflected = []
        
        for axiom in axiom_list:
            axiom_embedding = self.embedder.embed_axiom(axiom)
            similarity = self.embedder.cosine_similarity(synthesis_embedding, axiom_embedding)
            
            if similarity > threshold:
                reflected.append({
                    'axiom_id': axiom['id'],
                    'similarity': similarity
                })
        
        # Coverage = proportion of axioms reflected
        coverage = len(reflected) / len(axiom_list) if axiom_list else 0
        
        return coverage, reflected
    
    def compute_coherence(self, synthesis_text):
        """
        Coherence: Internal consistency via mean sentence similarity.
        
        Splits synthesis into sentences and computes pairwise cosine similarities.
        High coherence = sentences are thematically consistent.
        
        Args:
            synthesis_text: Generated strategic narrative
        
        Returns:
            coherence_score: float in [0, 1] (mean sentence similarity)
            sentence_count: int (number of sentences)
        """
        
        # Tokenize into sentences
        try:
            sentences = sent_tokenize(synthesis_text)
        except Exception as e:
            logger.warning(f"Sentence tokenization failed: {e}")
            # Fallback: split on periods
            sentences = [s.strip() for s in synthesis_text.split('.') if s.strip()]
        
        if len(sentences) < 2:
            return 1.0, len(sentences)  # Single sentence is trivially coherent
        
        # Embed sentences
        sentence_embeddings = self.embedder.model.encode(sentences, convert_to_numpy=True)
        
        # Compute pairwise similarities
        similarities = []
        for i in range(len(sentences)):
            for j in range(i + 1, len(sentences)):
                sim = self.embedder.cosine_similarity(
                    sentence_embeddings[i], 
                    sentence_embeddings[j]
                )
                similarities.append(sim)
        
        # Mean similarity
        coherence = np.mean(similarities) if similarities else 0.0
        
        return coherence, len(sentences)
    
    def compute_novelty(self, synthesis_text, axiom_list):
        """
        Novelty: Semantic divergence between synthesis and inputs.
        
        Measures: how different the synthesis is from the input axioms.
        High novelty indicates generative transformation.
        
        Args:
            synthesis_text: Generated strategic narrative
            axiom_list: List of axiom dicts
        
        Returns:
            novelty_score: float in [0, 1] (1 = completely novel)
        """
        
        synthesis_embedding = self.embedder.model.encode(synthesis_text, convert_to_numpy=True)
        
        # Embed all axioms
        axiom_embeddings = np.array([
            self.embedder.embed_axiom(axiom) for axiom in axiom_list
        ])
        
        # Compute similarities to each axiom
        similarities = []
        for axiom_emb in axiom_embeddings:
            sim = self.embedder.cosine_similarity(synthesis_embedding, axiom_emb)
            similarities.append(sim)
        
        # Novelty = 1 - mean similarity (high novelty = low similarity to inputs)
        mean_similarity = np.mean(similarities)
        novelty = 1.0 - mean_similarity
        
        return novelty
    
    def evaluate_synthesis(self, synthesis_text, axiom_list, axioms_for_coverage=None):
        """
        Comprehensive evaluation of synthesis quality.
        
        Computes all three metrics (coverage, coherence, novelty).
        
        Args:
            synthesis_text: Generated strategic narrative
            axiom_list: Full list of axioms (for novelty computation)
            axioms_for_coverage: Subset of axioms to use for coverage 
                                (defaults to axiom_list)
        
        Returns:
            evaluation_dict: {
                'coverage': float,
                'coherence': float,
                'novelty': float,
                'sentence_count': int,
                'reflected_axioms': list
            }
        """
        
        if axioms_for_coverage is None:
            axioms_for_coverage = axiom_list
        
        logger.info("Computing synthesis evaluation metrics...")
        
        coverage, reflected = self.compute_coverage(synthesis_text, axioms_for_coverage)
        coherence, sentence_count = self.compute_coherence(synthesis_text)
        novelty = self.compute_novelty(synthesis_text, axiom_list)
        
        evaluation = {
            'coverage': coverage,
            'coherence': coherence,
            'novelty': novelty,
            'sentence_count': sentence_count,
            'reflected_axioms': reflected,
            'text_length': len(synthesis_text),
            'word_count': len(synthesis_text.split())
        }
        
        return evaluation
    
    def format_evaluation_report(self, evaluation_dict, framing=''):
        """
        Format evaluation results as human-readable report.
        
        Args:
            evaluation_dict: Output from evaluate_synthesis()
            framing: Rhetorical framing (optional)
        
        Returns:
            Formatted report string
        """
        
        report = f"\n{'='*60}\n"
        if framing:
            report += f"Synthesis Evaluation Report ({framing} Framing)\n"
        else:
            report += "Synthesis Evaluation Report\n"
        report += f"{'='*60}\n\n"
        
        report += "METRICS:\n"
        report += f"  Coverage:      {evaluation_dict['coverage']:.3f}\n"
        report += f"  Coherence:     {evaluation_dict['coherence']:.3f}\n"
        report += f"  Novelty:       {evaluation_dict['novelty']:.3f}\n\n"
        
        report += "TEXT STATISTICS:\n"
        report += f"  Word count:    {evaluation_dict['word_count']}\n"
        report += f"  Sentence count: {evaluation_dict['sentence_count']}\n"
        report += f"  Avg words/sent: {evaluation_dict['word_count'] / evaluation_dict['sentence_count']:.1f}\n\n"
        
        report += "INTERPRETATION:\n"
        
        # Coverage interpretation
        coverage = evaluation_dict['coverage']
        if coverage == 0.0:
            report += "  Coverage:     Zero (creative synthesis transcends literal recombination)\n"
        elif coverage < 0.3:
            report += "  Coverage:     Low (emergent transformation of input heuristics)\n"
        elif coverage < 0.6:
            report += "  Coverage:     Moderate (clear heuristic grounding with synthesis)\n"
        else:
            report += "  Coverage:     High (strong heuristic traceability)\n"
        
        # Coherence interpretation
        coherence = evaluation_dict['coherence']
        if coherence > 0.6:
            report += "  Coherence:    High (internally consistent narrative)\n"
        elif coherence > 0.4:
            report += "  Coherence:    Moderate (coherent with some tension)\n"
        else:
            report += "  Coherence:    Low (internal inconsistency detected)\n"
        
        # Novelty interpretation
        novelty = evaluation_dict['novelty']
        if novelty > 0.6:
            report += "  Novelty:      High (significant generative transformation)\n"
        elif novelty > 0.4:
            report += "  Novelty:      Moderate (meaningful synthesis beyond inputs)\n"
        else:
            report += "  Novelty:      Low (closely mirrors input axioms)\n"
        
        report += f"\n{'='*60}\n"
        
        return report
    
    def compare_evaluations(self, evals_dict):
        """
        Compare evaluations across multiple framings or variants.
        
        Args:
            evals_dict: {variant_name: evaluation_dict}
        
        Returns:
            Comparison report string
        """
        
        report = "\n" + "="*60 + "\n"
        report += "COMPARATIVE EVALUATION\n"
        report += "="*60 + "\n\n"
        
        report += f"{'Variant':<20} {'Coverage':<12} {'Coherence':<12} {'Novelty':<12}\n"
        report += "-" * 56 + "\n"
        
        for variant_name, evaluation in evals_dict.items():
            coverage = evaluation['coverage']
            coherence = evaluation['coherence']
            novelty = evaluation['novelty']
            
            report += f"{variant_name:<20} {coverage:.3f}       {coherence:.3f}       {novelty:.3f}\n"
        
        report += "\n" + "="*60 + "\n"
        
        return report


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    from embedding import SemanticEmbedder
    from config import ROGER_MARTIN_AXIOMS
    
    embedder = SemanticEmbedder()
    evaluator = SynthesisEvaluator(embedder)
    
    # Test with a sample synthesis
    sample_synthesis = """
    Meta should pursue calibrated narrative reframing: maintain ambiguity 
    around irreversible commitments while presenting structural limitations 
    as industry-stabilizing features. Rather than confronting antitrust 
    narratives directly, shift framing toward governance, responsibility, 
    and platform-wide stability. Operationally, deploy reversible design 
    moves, initiate trust-building alliances, and emphasize temporal pacing.
    """
    
    print("\n=== Evaluating Sample Synthesis ===")
    evaluation = evaluator.evaluate_synthesis(
        sample_synthesis,
        ROGER_MARTIN_AXIOMS
    )
    
    report = evaluator.format_evaluation_report(evaluation, framing='Dominant')
    print(report)
    
    print("\nReflected axioms:")
    for axiom in evaluation['reflected_axioms']:
        print(f"  {axiom['axiom_id']}: similarity={axiom['similarity']:.3f}")
