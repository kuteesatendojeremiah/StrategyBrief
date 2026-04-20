"""
Synthesis Generation Pipeline (Section 6.3)
Translates semantic activations into coherent strategic narratives via LLM.
"""

import json
import numpy as np
from typing import Dict, List, Tuple
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)

class SynthesisGenerator:
    """
    Generates strategic narratives from entangled heuristic field.
    
    Two-stage process:
    1. Compositional Mapping: Construct weighted graph from activations + interference
    2. Text Generation: Use LLM with structured prompt to synthesize narrative
    """
    
    def __init__(self, api_key=None):
        """Initialize LLM client for narrative generation."""
        self.api_key = api_key
        self.client = OpenAI(api_key=api_key) if api_key else None
        self.model = "gpt-4"
        self.temperature = 0.7
        self.max_tokens = 512

    def _build_offline_synthesis(self, scenario, activated_heuristics, framing):
        """Create a deterministic fallback brief when the LLM is unavailable."""
        sorted_heuristics = sorted(
            activated_heuristics.items(),
            key=lambda item: item[1]['amplitude'],
            reverse=True,
        )
        top_heuristics = sorted_heuristics[:3]

        if top_heuristics:
            lead = top_heuristics[0][1]['axiom']['text'].rstrip('.')
            supporting = '; '.join(
                heuristic['axiom']['text'].rstrip('.')
                for _, heuristic in top_heuristics[1:]
            )
        else:
            lead = 'Reframe the situation around the strongest strategic lever'
            supporting = 'Preserve flexibility, reduce exposure, and move decisively'

        narrative = (
            f"{scenario['name']} calls for a {framing.lower()} response anchored in the strongest strategic signal. "
            f"{lead}. {supporting}. The strategic priority is to translate uncertainty into controlled optionality while preserving credibility with stakeholders."
        )
        recommendation = f"Use the strongest signal to guide the response: {lead.split(' then ')[-1].rstrip('.') if ' then ' in lead.lower() else lead}."

        return {
            'narrative': narrative,
            'recommendation': recommendation,
            'raw_response': 'Offline fallback generated because no OpenAI API key was provided or the API call failed.',
            'framing': framing,
        }
    
    def build_synthesis_prompt(self, scenario, activated_heuristics, interference_matrix, 
                               axiom_ids, framing='Dominant'):
        """
        Construct structured prompt for LLM synthesis.
        
        Prompt includes:
        - Scenario description
        - Top-N activated heuristics with amplitudes
        - Flattened interference matrix
        - Desired rhetorical framing
        
        Args:
            scenario: Scenario dict with name and description
            activated_heuristics: {axiom_id: {'amplitude': float, 'axiom': dict}}
            interference_matrix: NxN matrix of interference coefficients
            axiom_ids: List of axiom IDs (for matrix indexing)
            framing: One of ['Dominant', 'Contrarian', 'Minimalist']
        
        Returns:
            Formatted prompt string for LLM
        """
        
        scenario_desc = f"""
STRATEGIC SCENARIO
==================
{scenario['name']}

{scenario['description']}

6C Profile:
"""
        
        for dim, value in scenario['dimensions'].items():
            scenario_desc += f"\n  • {dim}: {value:.2f}/5.0"
        
        # Format activated heuristics
        heuristics_desc = "\nACTIVATED HEURISTICS (Top-N, sorted by activation amplitude α)"
        heuristics_desc += "\n==========================================\n"
        
        sorted_heuristics = sorted(
            activated_heuristics.items(),
            key=lambda x: x[1]['amplitude'],
            reverse=True
        )
        
        for axiom_id, data in sorted_heuristics[:8]:  # Top 8
            axiom_text = data['axiom']['text']
            amplitude = data['amplitude']
            tags = ', '.join(data['axiom'].get('tags', []))
            heuristics_desc += f"\n• [{axiom_id}] α={amplitude:.3f}\n"
            heuristics_desc += f"  {axiom_text}\n"
            heuristics_desc += f"  Tags: {tags}\n"
        
        # Format interference matrix
        interference_desc = "\nSEMANTIC INTERFERENCE MATRIX (κ_ij)"
        interference_desc += "\n===================================\n"
        interference_desc += "Matrix represents degree of thematic overlap/opposition.\n"
        interference_desc += "Values > 0.6: strong constructive interference (themes reinforce)\n"
        interference_desc += "Values 0.3-0.6: moderate constructive interference\n"
        interference_desc += "Values < 0.3: weak/minimal interference\n\n"
        
        # Show key pairwise interference values
        interference_desc += "Key pairwise values:\n"
        for i, id1 in enumerate(axiom_ids[:8]):
            for j, id2 in enumerate(axiom_ids[i+1:8], i+1):
                value = interference_matrix[i, j]
                if value > 0.3:  # Only show significant interactions
                    interference_desc += f"  {id1} ↔ {id2}: {value:.3f}\n"
        
        # Framing instructions
        framing_instructions = f"""
RHETORICAL FRAMING: {framing}
==========================="""
        
        if framing == 'Dominant':
            framing_instructions += """
• Tone: Confident, strategic, leadership-oriented
• Emphasis: Strength, control, proactive positioning
• Structure: Lead with strength; frame constraints as opportunities
• Purpose: Signal confidence to stakeholders, maintain strategic initiative"""
        
        elif framing == 'Contrarian':
            framing_instructions += """
• Tone: Intellectual, subversive, unconventional
• Emphasis: Challenging orthodoxy, differentiation, bold insights
• Structure: Invert conventional wisdom; highlight counterintuitive approaches
• Purpose: Distinguish from competitor strategies, create intellectual distance"""
        
        elif framing == 'Minimalist':
            framing_instructions += """
• Tone: Clear, essential, memorable
• Emphasis: Core principles, simplicity, rapid decision-making
• Structure: Distill to essential logic; cut through complexity
• Purpose: Create memorable principles for rapid organizational cascading"""
        
        # Full prompt
        prompt = f"""{scenario_desc}

{heuristics_desc}

{interference_desc}

{framing_instructions}

SYNTHESIS TASK
==============
Your task is to synthesize a coherent, context-sensitive strategic narrative 
that integrates the simultaneously-activated heuristics above. 

Key principles:
1. Blend heuristics with strong constructive interference (κ > 0.5) into single insights
2. Resolve or highlight tension where destructive/weak interference exists
3. Create narrative coherence that transcends simple aggregation
4. Respect the conditional "If... then..." logic implicit in axioms
5. Maintain the rhetorical framing specified above

Generate EXACTLY ONE PARAGRAPH (80-120 words) that:
- Synthesizes the heuristic field into a unified strategic direction
- Respects interference patterns (which heuristics reinforce vs. conflict)
- Concludes with a SINGLE actionable recommendation
- Uses verb-first phrasing for the recommendation (e.g., "Deploy...", "Signal...", "Reposition...")

Output format:
NARRATIVE: [Your synthesized paragraph here]

ACTIONABLE RECOMMENDATION: [Verb-first action statement]
"""
        
        return prompt
    
    def generate_synthesis(self, scenario, activated_heuristics, interference_matrix,
                          axiom_ids, framing='Dominant'):
        """
        Generate strategic synthesis using LLM.
        
        Args:
            scenario: Scenario dict
            activated_heuristics: Activation data
            interference_matrix: Interference matrix
            axiom_ids: Axiom ID list
            framing: Rhetorical framing
        
        Returns:
            Dict with 'narrative', 'recommendation', and 'raw_response'
        """
        
        prompt = self.build_synthesis_prompt(
            scenario, activated_heuristics, interference_matrix, 
            axiom_ids, framing
        )
        
        logger.info(f"Generating synthesis with {framing} framing...")

        if self.client is None:
            return self._build_offline_synthesis(scenario, activated_heuristics, framing)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a strategic analyst that synthesizes coherent strategic narratives from entangled heuristic fields. Your role is to blend multiple, potentially conflicting strategic axioms into actionable wisdom."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                top_p=0.95
            )
            
            raw_response = response.choices[0].message.content
            
            # Parse response
            narrative = ""
            recommendation = ""
            
            lines = raw_response.split('\n')
            in_narrative = False
            in_recommendation = False
            
            for line in lines:
                if 'NARRATIVE:' in line:
                    in_narrative = True
                    in_recommendation = False
                    narrative = line.replace('NARRATIVE:', '').strip()
                elif 'ACTIONABLE RECOMMENDATION:' in line or 'RECOMMENDATION:' in line:
                    in_narrative = False
                    in_recommendation = True
                    recommendation = line.replace('ACTIONABLE RECOMMENDATION:', '').replace('RECOMMENDATION:', '').strip()
                elif in_narrative and line.strip():
                    narrative += ' ' + line.strip()
                elif in_recommendation and line.strip():
                    recommendation += ' ' + line.strip()
            
            return {
                'narrative': narrative.strip(),
                'recommendation': recommendation.strip(),
                'raw_response': raw_response,
                'framing': framing
            }
        
        except Exception as e:
            logger.error(f"LLM synthesis failed: {e}")
            offline = self._build_offline_synthesis(scenario, activated_heuristics, framing)
            offline['raw_response'] = str(e)
            return offline
    
    def generate_multiple_framings(self, scenario, activated_heuristics, 
                                  interference_matrix, axiom_ids):
        """
        Generate synthesis under all three rhetorical framings.
        
        Returns:
            Dict: {framing_name: synthesis_result}
        """
        framings = ['Dominant', 'Contrarian', 'Minimalist']
        results = {}
        
        for framing in framings:
            result = self.generate_synthesis(
                scenario, activated_heuristics, interference_matrix,
                axiom_ids, framing
            )
            results[framing] = result
        
        return results


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    from embedding import SemanticEmbedder
    from interference import InterferenceMatrix
    from config import ROGER_MARTIN_AXIOMS, META_FTC_SCENARIO
    
    # Setup
    embedder = SemanticEmbedder()
    interference = InterferenceMatrix(embedder)
    generator = SynthesisGenerator()
    
    # Embed axioms
    axiom_embeddings = {}
    for axiom in ROGER_MARTIN_AXIOMS:
        axiom_embeddings[axiom['id']] = embedder.embed_axiom(axiom)
    
    # Compute interference
    matrix, axiom_ids = interference.compute_interference_matrix(axiom_embeddings)
    
    # Compute activations
    scenario_embedding = embedder.embed_scenario(META_FTC_SCENARIO)
    activations = embedder.compute_activation_scores(scenario_embedding, ROGER_MARTIN_AXIOMS)
    
    # Generate synthesis
    print("\n=== Generating Strategic Synthesis ===")
    synthesis = generator.generate_synthesis(
        META_FTC_SCENARIO, activations, matrix, axiom_ids, 
        framing='Dominant'
    )
    
    print(f"\nFraming: {synthesis['framing']}")
    print(f"\nNarrative:\n{synthesis['narrative']}")
    print(f"\nRecommendation:\n{synthesis['recommendation']}")
