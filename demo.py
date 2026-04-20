"""
Interactive Example Notebook
============================
Demonstrates Agent-Augmented Strategic Reasoning Framework
with step-by-step execution and visualization.
"""

import logging
from config import (
    ROGER_MARTIN_AXIOMS, CLASSICAL_AXIOMS, META_FTC_SCENARIO,
    RHETORICAL_FRAMINGS
)
from embedding import SemanticEmbedder
from interference import InterferenceMatrix
from synthesis import SynthesisGenerator
from evaluation import SynthesisEvaluator

logging.basicConfig(level=logging.INFO)

def print_section(title):
    """Print formatted section header."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def demonstrate_embedding():
    """Demonstrate semantic embedding component."""
    
    print_section("STAGE 1: SEMANTIC EMBEDDING")
    
    embedder = SemanticEmbedder()
    
    print("Embedding Roger Martin's axioms...")
    axiom_embeddings = {}
    for axiom in ROGER_MARTIN_AXIOMS:
        embedding = embedder.embed_axiom(axiom)
        axiom_embeddings[axiom['id']] = embedding
        print(f"  ✓ {axiom['id']}: {axiom['text'][:50]}...")
    
    print(f"\nEmbedding Meta vs. FTC scenario...")
    scenario_embedding = embedder.embed_scenario(META_FTC_SCENARIO)
    print(f"  ✓ Scenario: {META_FTC_SCENARIO['name']}")
    print(f"  ✓ Embedding dimension: {len(scenario_embedding)}")
    
    return embedder, scenario_embedding, axiom_embeddings


def demonstrate_activation(embedder, scenario_embedding):
    """Demonstrate activation scoring."""
    
    print_section("STAGE 2: ACTIVATION SCORING (α computation)")
    
    activations = embedder.compute_activation_scores(
        scenario_embedding, ROGER_MARTIN_AXIOMS
    )
    
    sorted_activations = sorted(
        activations.items(),
        key=lambda x: x[1]['amplitude'],
        reverse=True
    )
    
    print("Top 8 activated heuristics by amplitude (α_i):\n")
    print(f"{'Rank':<6} {'Axiom ID':<20} {'Amplitude':<12} {'Axiom Text':<50}")
    print("-" * 88)
    
    for rank, (axiom_id, data) in enumerate(sorted_activations[:8], 1):
        amplitude = data['amplitude']
        text = data['axiom']['text'][:40]
        print(f"{rank:<6} {axiom_id:<20} {amplitude:<12.3f} {text}...")
    
    return activations


def demonstrate_interference(embedder, axiom_embeddings):
    """Demonstrate semantic interference matrix."""
    
    print_section("STAGE 3: SEMANTIC INTERFERENCE MATRIX")
    
    interference = InterferenceMatrix(embedder)
    matrix, axiom_ids = interference.compute_interference_matrix(axiom_embeddings)
    
    print(f"Interference matrix shape: {matrix.shape}")
    print(f"Axiom IDs: {', '.join(axiom_ids[:4])}...\n")
    
    # Show high-interference pairs
    print("Pairs with strong constructive interference (κ_ij > 0.6):\n")
    pairs_found = []
    for i, id1 in enumerate(axiom_ids):
        for j, id2 in enumerate(axiom_ids[i+1:], i+1):
            if matrix[i, j] > 0.6:
                pairs_found.append((id1, id2, matrix[i, j]))
    
    if pairs_found:
        for id1, id2, value in sorted(pairs_found, key=lambda x: x[2], reverse=True)[:5]:
            classification = interference.classify_interference(value)
            print(f"  {id1} ↔ {id2}: {value:.3f} ({classification})")
    else:
        print("  [None found in this axiom set]")
    
    # Show heuristic clusters
    print("\nHeuristic clusters (threshold=0.5):")
    clusters = interference.analyze_heuristic_clusters(threshold=0.5)
    for i, cluster in enumerate(clusters, 1):
        print(f"  Cluster {i}: {', '.join(cluster)}")
    
    return interference, matrix, axiom_ids


def demonstrate_evaluation():
    """Demonstrate evaluation framework."""
    
    print_section("STAGE 4: EVALUATION FRAMEWORK")
    
    evaluator = SynthesisEvaluator(SemanticEmbedder())
    
    # Sample synthesis (from paper)
    sample_synthesis = """
    Meta must pursue calibrated narrative reframing: signal adaptive readiness 
    while maintaining structural ambiguity. Reframe regulatory constraints as 
    industry-stabilizing features. Deploy modular, reversible design moves that 
    preserve operational flexibility without signalling evasion. Position strategic 
    response as governance stewardship, framing antitrust concerns as technical 
    architecture challenges.
    """
    
    print("Evaluating sample synthesis...\n")
    
    evaluation = evaluator.evaluate_synthesis(sample_synthesis, ROGER_MARTIN_AXIOMS)
    
    print(f"METRICS:")
    print(f"  Coverage:      {evaluation['coverage']:.3f}")
    print(f"  Coherence:     {evaluation['coherence']:.3f}")
    print(f"  Novelty:       {evaluation['novelty']:.3f}")
    
    print(f"\nTEXT STATISTICS:")
    print(f"  Word count:    {evaluation['word_count']}")
    print(f"  Sentence count: {evaluation['sentence_count']}")
    print(f"  Avg words/sent: {evaluation['word_count'] / evaluation['sentence_count']:.1f}")
    
    print(f"\nINTERPRETATION:")
    if evaluation['coverage'] == 0.0:
        print(f"  Coverage:     Zero (creative synthesis transcends literal recombination)")
    else:
        print(f"  Coverage:     {evaluation['coverage']:.1%} of heuristics reflected")
    
    if evaluation['coherence'] > 0.6:
        print(f"  Coherence:    High (internally consistent narrative)")
    elif evaluation['coherence'] > 0.4:
        print(f"  Coherence:    Moderate (coherent with some tension)")
    else:
        print(f"  Coherence:    Low (internal inconsistency detected)")
    
    if evaluation['novelty'] > 0.6:
        print(f"  Novelty:      High (significant generative transformation)")
    elif evaluation['novelty'] > 0.4:
        print(f"  Novelty:      Moderate (meaningful synthesis beyond inputs)")
    else:
        print(f"  Novelty:      Low (closely mirrors input axioms)")
    
    return evaluator, evaluation


def demonstrate_synthesis_info():
    """Display synthesis examples and framing information."""
    
    print_section("SYNTHESIS GENERATION & RHETORICAL FRAMING")
    
    print("Three rhetorical framings available:\n")
    
    for framing_name, framing_info in RHETORICAL_FRAMINGS.items():
        print(f"{framing_name}:")
        print(f"  Tone: {framing_info['tone']}")
        print(f"  Emphasis: {framing_info['emphasis']}")
        print(f"  Use case: {framing_info['use_case']}")
        print()


def demonstrate_interference_interpretation():
    """Explain interference patterns and their interpretation."""
    
    print_section("UNDERSTANDING SEMANTIC INTERFERENCE (κ_ij)")
    
    print("""
Semantic Interference Models Heuristic Interaction
===================================================

The interference matrix κ_ij represents the degree to which two heuristics
interact semantically. Based on quantum cognition research, we model this as:

• κ_ij > 0.6:  Strong constructive interference
              → Heuristics reinforce each other's themes
              → Blend into unified strategic insight
              
• 0.3 < κ_ij < 0.6:  Moderate constructive interference
                    → Themes partially align
                    → Synthesis requires some tension resolution
                    
• κ_ij < 0.3:  Weak/minimal interference
              → Heuristics operate independently
              → Can be presented sequentially or in parallel

Example from Meta vs. FTC:
─────────────────────────

"Reposition your advantage" (martin_1, α=0.91)
    ↕ κ=0.71 (strong constructive) ↕
"Deploy reversible moves" (martin_5, α=0.80)

These heuristics blend into:
→ "Signal adaptive readiness while maintaining structural ambiguity"

This synthesis captures:
✓ martin_1: maintaining advantage through repositioning
✓ martin_5: preserving flexibility through reversible moves
✓ Interference: both achieve resilience through ambiguity

The synthesis is greater than the sum of its parts because the
interference pattern reveals the unified strategic logic beneath
both axioms.
""")


def run_interactive_demo():
    """Run complete interactive demonstration."""
    
    print("\n" + "="*70)
    print(" AGENT-AUGMENTED STRATEGIC REASONING FRAMEWORK")
    print(" Interactive Demonstration")
    print("="*70)
    
    # Stage 1: Embedding
    embedder, scenario_embedding, axiom_embeddings = demonstrate_embedding()
    
    # Stage 2: Activation
    activations = demonstrate_activation(embedder, scenario_embedding)
    
    # Stage 3: Interference
    interference, matrix, axiom_ids = demonstrate_interference(embedder, axiom_embeddings)
    
    # Stage 4: Evaluation
    evaluator, evaluation = demonstrate_evaluation()
    
    # Stage 5: Synthesis & Framing
    demonstrate_synthesis_info()
    
    # Stage 6: Understanding Interference
    demonstrate_interference_interpretation()
    
    print_section("DEMONSTRATION COMPLETE")
    print("""
Next Steps:
──────────

1. Run the full pipeline with LLM synthesis:
   $ export OPENAI_API_KEY='your-key'
   $ python main.py

2. Generate synthesis under different framings:
   results = pipeline.run_pipeline(
       scenario=META_FTC_SCENARIO,
       axioms=ROGER_MARTIN_AXIOMS + CLASSICAL_AXIOMS,
       framings=['Dominant', 'Contrarian', 'Minimalist']
   )

3. Analyze interference patterns:
   clusters = interference.analyze_heuristic_clusters(threshold=0.5)

4. Extend with your own scenarios and axioms:
   - Add new axioms to config.py
   - Create custom scenario profiles
   - Experiment with different 6C dimension values

References:
──────────
• Ghisellini et al. (2025): "From Extraction to Synthesis..."
  arXiv:2507.13768v1
• Quantum cognition: Busemeyer & Bruza (2012), Pothos & Busemeyer (2022)
• Conceptual blending: Fauconnier & Turner (2002)
• Semantic embeddings: Reimers & Gurevych (2019)

""")


if __name__ == '__main__':
    run_interactive_demo()
