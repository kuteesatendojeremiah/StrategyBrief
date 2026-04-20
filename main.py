"""
Main Pipeline: Orchestrates the complete agent-augmented reasoning system.

Flow:
1. Load scenario and heuristics
2. Embed scenario and heuristics into shared semantic space
3. Compute activation amplitudes (α)
4. Compute semantic interference matrix (κ)
5. Generate strategic synthesis via LLM
6. Evaluate synthesis quality across three metrics
"""

import logging
import json
from datetime import datetime
import sys
from pathlib import Path

from config import (
    ROGER_MARTIN_AXIOMS, CLASSICAL_AXIOMS, META_FTC_SCENARIO,
    RHETORICAL_FRAMINGS
)
from embedding import SemanticEmbedder
from interference import InterferenceMatrix
from synthesis import SynthesisGenerator
from evaluation import SynthesisEvaluator

logger = logging.getLogger(__name__)

class AgentAugmentedReasoningPipeline:
    """
    Complete strategic reasoning pipeline combining:
    - Heuristic extraction and embedding
    - Semantic interference modeling
    - LLM-based narrative synthesis
    - Multi-metric evaluation
    """
    
    def __init__(self, api_key=None):
        """Initialize all pipeline components."""
        logger.info("Initializing Agent-Augmented Reasoning Pipeline...")
        
        self.embedder = SemanticEmbedder()
        self.interference = InterferenceMatrix(self.embedder)
        self.generator = SynthesisGenerator(api_key=api_key)
        self.evaluator = SynthesisEvaluator(self.embedder)
    
    def run_pipeline(self, scenario, axioms, framings=['Dominant'], 
                     verbose=True):
        """
        Execute complete pipeline.
        
        Args:
            scenario: Scenario dict with name, description, dimensions
            axioms: List of axiom dicts to activate
            framings: List of rhetorical framings to use
            verbose: Print progress updates
        
        Returns:
            results_dict with all pipeline outputs
        """
        
        if verbose:
            print(f"\n{'='*70}")
            print(f"AGENT-AUGMENTED STRATEGIC REASONING PIPELINE")
            print(f"{'='*70}")
            print(f"\nScenario: {scenario['name']}")
            print(f"Heuristics: {len(axioms)} axioms")
            print(f"Framings: {', '.join(framings)}")
            print(f"Timestamp: {datetime.now().isoformat()}")
        
        results = {
            'scenario': scenario,
            'timestamp': datetime.now().isoformat(),
            'axiom_count': len(axioms),
            'stages': {}
        }
        
        # Stage 1: Semantic Embedding
        logger.info("Stage 1: Semantic Embedding")
        if verbose:
            print(f"\n{'─'*70}")
            print("STAGE 1: SEMANTIC EMBEDDING")
            print(f"{'─'*70}")
        
        scenario_embedding = self.embedder.embed_scenario(scenario)
        
        axiom_embeddings = {}
        for axiom in axioms:
            axiom_embeddings[axiom['id']] = self.embedder.embed_axiom(axiom)
        
        if verbose:
            print(f"✓ Scenario embedded: {scenario_embedding.shape} dimensions")
            print(f"✓ {len(axiom_embeddings)} axioms embedded")
        
        results['stages']['embedding'] = {
            'scenario_embedding_dims': len(scenario_embedding),
            'axiom_embeddings_count': len(axiom_embeddings)
        }
        
        # Stage 2: Activation Scoring
        logger.info("Stage 2: Activation Scoring")
        if verbose:
            print(f"\n{'─'*70}")
            print("STAGE 2: ACTIVATION SCORING (Amplitude Computation)")
            print(f"{'─'*70}")
        
        activations = self.embedder.compute_activation_scores(
            scenario_embedding, axioms
        )
        
        # Sort by activation strength
        sorted_activations = sorted(
            activations.items(),
            key=lambda x: x[1]['amplitude'],
            reverse=True
        )
        
        if verbose:
            print("\nTop 8 activated heuristics:")
            for axiom_id, data in sorted_activations[:8]:
                print(f"  α={data['amplitude']:.3f} | {axiom_id}")
                print(f"           {data['axiom']['text'][:60]}...")
        
        results['stages']['activations'] = {
            'top_heuristics': [
                {
                    'axiom_id': aid,
                    'amplitude': data['amplitude'],
                    'text': data['axiom']['text'][:60]
                }
                for aid, data in sorted_activations[:8]
            ]
        }
        
        # Stage 3: Interference Matrix Computation
        logger.info("Stage 3: Interference Matrix Computation")
        if verbose:
            print(f"\n{'─'*70}")
            print("STAGE 3: SEMANTIC INTERFERENCE MATRIX COMPUTATION")
            print(f"{'─'*70}")
        
        interference_matrix, axiom_ids = self.interference.compute_interference_matrix(
            axiom_embeddings
        )
        
        if verbose:
            print(f"✓ Computed {len(axiom_ids)}×{len(axiom_ids)} interference matrix")
            
            # Show high-interference pairs
            print("\nStrong constructive interference (κ > 0.6):")
            count = 0
            for i, id1 in enumerate(axiom_ids):
                for j, id2 in enumerate(axiom_ids[i+1:], i+1):
                    if interference_matrix[i, j] > 0.6:
                        print(f"  {id1} ↔ {id2}: {interference_matrix[i, j]:.3f}")
                        count += 1
                        if count >= 5:
                            break
                if count >= 5:
                    break
        
        results['stages']['interference'] = {
            'matrix_size': len(axiom_ids),
            'strong_pairs_count': sum(
                1 for i in range(len(axiom_ids)) 
                for j in range(i+1, len(axiom_ids))
                if interference_matrix[i, j] > 0.6
            )
        }
        
        # Stage 4: Synthesis Generation
        logger.info("Stage 4: Synthesis Generation")
        if verbose:
            print(f"\n{'─'*70}")
            print("STAGE 4: LLM-BASED NARRATIVE SYNTHESIS")
            print(f"{'─'*70}")
        
        synthesis_results = {}
        
        for framing in framings:
            if verbose:
                print(f"\n  Generating {framing} framing...")
            
            synthesis = self.generator.generate_synthesis(
                scenario, activations, interference_matrix,
                axiom_ids, framing=framing
            )
            
            synthesis_results[framing] = synthesis
            
            if verbose:
                print(f"  ✓ Narrative: {len(synthesis['narrative'])} chars")
                print(f"  ✓ Recommendation: {len(synthesis['recommendation'])} chars")
        
        results['stages']['synthesis'] = {
            'framings_generated': list(synthesis_results.keys())
        }
        
        # Stage 5: Evaluation
        logger.info("Stage 5: Evaluation")
        if verbose:
            print(f"\n{'─'*70}")
            print("STAGE 5: SYNTHESIS EVALUATION (Coverage, Coherence, Novelty)")
            print(f"{'─'*70}")
        
        evaluation_results = {}
        
        for framing, synthesis in synthesis_results.items():
            evaluation = self.evaluator.evaluate_synthesis(
                synthesis['narrative'],
                axioms
            )
            
            evaluation_results[framing] = evaluation
            
            if verbose:
                print(f"\n  {framing} Framing:")
                print(f"    Coverage:  {evaluation['coverage']:.3f}")
                print(f"    Coherence: {evaluation['coherence']:.3f}")
                print(f"    Novelty:   {evaluation['novelty']:.3f}")
        
        results['stages']['evaluation'] = evaluation_results
        
        # Composite results
        results['synthesis_results'] = synthesis_results
        results['evaluation_results'] = evaluation_results
        
        if verbose:
            print(f"\n{'='*70}")
            print("PIPELINE COMPLETE")
            print(f"{'='*70}\n")
        
        return results
    
    def export_results(self, results, output_file):
        """
        Export pipeline results to JSON file.
        
        Args:
            results: Output from run_pipeline()
            output_file: Path to output file
        """
        
        # Make results JSON-serializable
        export_data = {
            'scenario': results['scenario'],
            'timestamp': results['timestamp'],
            'axiom_count': results['axiom_count'],
            'synthesis': {},
            'evaluation': {}
        }
        
        for framing, synthesis in results['synthesis_results'].items():
            export_data['synthesis'][framing] = {
                'narrative': synthesis['narrative'],
                'recommendation': synthesis['recommendation'],
                'framing': synthesis['framing']
            }
        
        for framing, evaluation in results['evaluation_results'].items():
            export_data['evaluation'][framing] = {
                'coverage': float(evaluation['coverage']),
                'coherence': float(evaluation['coherence']),
                'novelty': float(evaluation['novelty']),
                'word_count': evaluation['word_count'],
                'sentence_count': evaluation['sentence_count']
            }
        
        with open(output_file, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        logger.info(f"Results exported to {output_file}")
    
    def print_synthesis_report(self, results, framing='Dominant'):
        """
        Print human-readable synthesis report.
        
        Args:
            results: Output from run_pipeline()
            framing: Rhetorical framing to display
        """
        
        if framing not in results['synthesis_results']:
            print(f"Framing '{framing}' not found in results")
            return
        
        synthesis = results['synthesis_results'][framing]
        evaluation = results['evaluation_results'][framing]
        scenario = results['scenario']
        
        print(f"\n{'='*70}")
        print(f"STRATEGIC SYNTHESIS REPORT")
        print(f"{'='*70}")
        print(f"\nScenario: {scenario['name']}")
        print(f"Framing:  {framing}")
        print(f"\n{'-'*70}")
        print("NARRATIVE")
        print(f"{'-'*70}")
        print(synthesis['narrative'])
        
        print(f"\n{'-'*70}")
        print("ACTIONABLE RECOMMENDATION")
        print(f"{'-'*70}")
        print(synthesis['recommendation'])
        
        print(f"\n{'-'*70}")
        print("EVALUATION METRICS")
        print(f"{'-'*70}")
        print(f"Coverage:  {evaluation['coverage']:.3f} (heuristic reflection)")
        print(f"Coherence: {evaluation['coherence']:.3f} (narrative consistency)")
        print(f"Novelty:   {evaluation['novelty']:.3f} (generative transformation)")
        print(f"\n{'='*70}\n")


def main():
    """Run complete pipeline on Meta vs. FTC scenario."""
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Initialize pipeline
    pipeline = AgentAugmentedReasoningPipeline()
    
    # Run on Meta vs. FTC scenario
    axioms = ROGER_MARTIN_AXIOMS + CLASSICAL_AXIOMS
    
    results = pipeline.run_pipeline(
        scenario=META_FTC_SCENARIO,
        axioms=axioms,
        framings=['Dominant', 'Contrarian', 'Minimalist'],
        verbose=True
    )
    
    # Export results
    output_path = Path.cwd() / 'synthesis_results.json'
    pipeline.export_results(results, str(output_path))
    
    # Print detailed report
    pipeline.print_synthesis_report(results, framing='Dominant')


if __name__ == '__main__':
    main()
