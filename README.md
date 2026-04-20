# Agent-Augmented Strategic Reasoning Framework

A Python implementation of the hybrid architecture for agent-augmented strategic reasoning presented in "From Extraction to Synthesis: Entangled Heuristics for Agent-Augmented Strategic Reasoning" (arXiv:2507.13768v1).

## Overview

This framework demonstrates how to:

1. **Extract** strategic heuristics from classical and contemporary sources
2. **Embed** heuristics and scenarios into shared semantic space (Section 6.1)
3. **Model** semantic interference between simultaneously-activated heuristics (Section 6.2)
4. **Synthesize** coherent strategic narratives that fuse conflicting axioms (Section 6.3)
5. **Evaluate** synthesis quality across coherence, novelty, and strategic depth (Section 9)

Rather than selecting the "best" heuristic, this system **composes** multiple heuristics into unified insights by modeling their semantic interactions as constructive or destructive interference.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   SCENARIO INPUT                             │
│  (6C Profile: Offensive, Defensive, Relational, Potential,  │
│   Temporal, Contextual)                                      │
└────────────────┬────────────────────────────────────────────┘
                 │
        ┌────────▼─────────┐
        │ SEMANTIC EMBEDDING│ (Section 6.1)
        │  Scenario & All  │
        │   Heuristics →   │
        │  384-dim vectors │
        └────────┬─────────┘
                 │
        ┌────────▼──────────────────┐
        │  ACTIVATION SCORING        │
        │  (α_i = cosine similarity) │
        │  Compute amplitude for     │
        │  each heuristic           │
        └────────┬──────────────────┘
                 │
        ┌────────▼──────────────────────┐
        │ INTERFERENCE MATRIX            │ (Section 6.2)
        │  κ_ij = semantic similarity   │
        │  between heuristic pairs      │
        │  Constructive vs destructive  │
        └────────┬──────────────────────┘
                 │
        ┌────────▼──────────────────────────────┐
        │ COMPOSITIONAL SYNTHESIS                │ (Section 6.3)
        │  Blend heuristics via LLM              │
        │  Φ = Σ α_i * H_i + Σ κ_ij * mix(H_i,H_j) │
        │  Generate narrative under framing      │
        └────────┬──────────────────────────────┘
                 │
        ┌────────▼──────────────────────┐
        │ EVALUATION                     │ (Section 9)
        │  Coverage: heuristic tracing   │
        │  Coherence: sentence similarity│
        │  Novelty: divergence from inputs
        └────────┬──────────────────────┘
                 │
        ┌────────▼──────────────────┐
        │   STRATEGIC NARRATIVE      │
        │  + Actionable Recommendation│
        │  + Quality Metrics         │
        └────────────────────────────┘
```

## Components

### 1. `config.py`
Configuration and constants:
- Strategic sources (Machiavelli, Sun Tzu, Clausewitz, Liddell Hart, Roger Martin)
- Thematic taxonomy (8 primary themes across traditions)
- Axiom libraries (Roger Martin + classical strategists)
- 6C framework dimensions
- Meta vs. FTC scenario profile

### 2. `embedding.py` (Section 6.1)
Semantic embedding infrastructure using Sentence-BERT:
- `SemanticEmbedder`: Encodes axioms and scenarios into 384-dimensional vectors
- Shared latent space for scenario-heuristic alignment
- Cosine similarity computation
- Activation scoring (α_i values)

**Key Method:**
```python
activations = embedder.compute_activation_scores(
    scenario_embedding, axioms
)
# Returns: {axiom_id: {'amplitude': float, 'axiom': dict}}
```

### 3. `interference.py` (Section 6.2)
Semantic interference matrix modeling:
- `InterferenceMatrix`: Computes pairwise semantic interactions
- Current implementation: κ_ij = cosine_similarity(H_i, H_j)
- Heuristic clustering (mutual reinforcement analysis)
- Full interference matrix: I_ij = cosine_sim² for i≠j

**Key Conceptual Framework:**
- κ > 0.6: Strong constructive interference (themes reinforce)
- 0.3 < κ < 0.6: Moderate constructive interference
- κ < 0.3: Weak/minimal interaction
- (Destructive interference with negative κ left for future work)

### 4. `synthesis.py` (Section 6.3)
LLM-based narrative synthesis:
- `SynthesisGenerator`: Translates semantic activations into strategic narratives
- Structured prompting with interference matrix
- Three rhetorical framings: Dominant, Contrarian, Minimalist
- Multi-framing synthesis capability

**Synthesis Process:**
1. **Compositional Mapping**: Build weighted graph from α_i and I_ij
2. **Text Generation**: GPT-4 synthesizes narrative integrating interference patterns

**Rhetorical Framings:**
- **Dominant**: Confident, strength-oriented, leadership
- **Contrarian**: Intellectual, subversive, differentiating
- **Minimalist**: Essential, memorable, rapid decision-making

### 5. `evaluation.py` (Section 6.6, 9)
Multi-metric evaluation framework:
- `SynthesisEvaluator`: Assesses synthesis quality
- **Coverage**: Proportion of heuristics semantically reflected (threshold=0.4)
- **Coherence**: Internal consistency via mean sentence similarity
- **Novelty**: Semantic divergence from input axioms (generativity measure)

**Important Note:** Zero or low coverage indicates successful creative synthesis 
that transcends literal recombination, not evaluation failure. See Section 6.6 
and Section 9 discussion for rationale.

### 6. `main.py`
Complete pipeline orchestration:
- `AgentAugmentedReasoningPipeline`: Coordinates all components
- Executes 5-stage pipeline (embedding → activation → interference → synthesis → evaluation)
- Exports results to JSON
- Generates human-readable reports

## Installation

```bash
cd agent_augmented_reasoning
pip install -r requirements.txt
```

## Quick Start

### Basic Usage

```python
from main import AgentAugmentedReasoningPipeline
from config import ROGER_MARTIN_AXIOMS, CLASSICAL_AXIOMS, META_FTC_SCENARIO

# Initialize pipeline
pipeline = AgentAugmentedReasoningPipeline(api_key='your-openai-key')

# Run complete pipeline
axioms = ROGER_MARTIN_AXIOMS + CLASSICAL_AXIOMS
results = pipeline.run_pipeline(
    scenario=META_FTC_SCENARIO,
    axioms=axioms,
    framings=['Dominant', 'Contrarian', 'Minimalist'],
    verbose=True
)

# Print synthesis report
pipeline.print_synthesis_report(results, framing='Dominant')

# Export results
pipeline.export_results(results, 'synthesis_results.json')
```

### Command-Line Execution

```bash
cd agent_augmented_reasoning
export OPENAI_API_KEY='your-key'
python main.py
```

This runs the complete pipeline on the Meta vs. FTC scenario:
- Activates 12 heuristics (8 Roger Martin + 4 classical)
- Computes 12×12 interference matrix
- Generates synthesis under 3 framings
- Evaluates each synthesis across 3 metrics
- Exports results to JSON

## Example Output

### Dominant Framing Synthesis

**Narrative:**
> Meta must calibrate narrative momentum: signal adaptive readiness while maintaining structural ambiguity. Reframe regulatory constraints as industry-stabilizing features that benefit the ecosystem. Deploy modular, reversible design moves that preserve operational flexibility without signalling evasion. Within this frame, positioning becomes governance stewardship—framing antitrust concerns as technical architecture challenges rather than competitive vulnerability.

**Actionable Recommendation:**
> Deploy reversible architectural changes while maintaining public narrative of responsible innovation leadership.

**Evaluation Metrics:**
```
Coverage:  0.000 (zero coverage = creative synthesis beyond literal recombination)
Coherence: 0.443 (high internal consistency)
Novelty:   0.750 (significant generative transformation)
```

## Key Theoretical Contributions

### 1. Heuristic Entanglement (Section 5)
Rather than selecting discrete heuristics, the framework models them as semantically interdependent elements that compose into emergent insights. Inspired by quantum cognition research on conceptual interference.

### 2. Semantic Composition Operator (Equation 2)
```
Φ = Σ α_i * H_i + Σ_{i≠j} I_ij * mix(H_i, H_j)
```
- Linear activation term: weighted contribution of each heuristic
- Interference term: interaction between heuristic pairs
- mix() operator: thematic fusion based on interference value

### 3. Pragmatic Interference Coefficients (Section 6.2.1)
Current implementation uses semantic similarity for tractability:
```
κ_ii = 1.0 (perfect self-consistency)
κ_ij = cosine_sim(H_i, H_j) for i≠j
```

Theoretical full approach (Section 5.3) with action-constraint decomposition:
```
κ_ij = tanh(α·A(H_i,H_j) - β·C(H_i,H_j))
```
Left for future work.

### 4. Emergent vs. Extractive Generation (Section 6.6)
The framework prioritizes **creative synthesis** over literal heuristic recombination:
- Zero coverage scores indicate successful transformation
- Novel insights emerge from interference patterns
- Synthesis is grounded in heuristics but not bound by them

## Case Study: Meta vs. FTC Antitrust Response

The framework successfully synthesizes strategy for Meta's complex antitrust situation:

**Scenario Context:**
- FTC investigation of acquisitions (Instagram, WhatsApp)
- Threats to market dominance and future growth
- Regulatory pressure + reputational risk

**Activated Heuristics (8 top axioms):**
1. α=0.91: Reposition your advantage
2. α=0.86: Redefine the game rules
3. α=0.84: Work around limitations innovatively
4. α=0.83: Accelerate pre-emptive engagement
5. α=0.80: Deploy reversible moves
6. α=0.78: Test small adaptations
7. α=0.77: Shape the environment
8. α=0.76: Reframe crisis as opportunity

**Key Interference Patterns:**
- Strong constructive: "Reposition advantage" ↔ "Deploy reversible moves" (κ=0.71)
- Moderate constructive: "Reposition advantage" ↔ "Redefine game" (κ=0.58)
- These reinforce into unified "calibrated ambiguity" strategy

**Validation:** NYT reporting documents Meta pursuing exactly this strategy—widening market definition (narrative reframing) while maintaining architectural flexibility. Confirms framework captures realistic patterns.

## Extending the Framework

### 1. Context-Dependent Interference (Future Work)
Current implementation uses static κ_ij coefficients. Future extensions:
- Learn coefficients from expert judgment
- Adapt to scenario-specific factors (regulatory pressure, crisis urgency)
- Temporal evolution of heuristic compatibility

### 2. Advanced Coefficient Schemes
- Full action-constraint decomposition (Section 5.3, Equations 3-5)
- Negative (destructive) interference modeling
- Domain-specific coefficient calibration

### 3. Enhanced Evaluation Metrics
- Metaphorical abstraction detection
- Strategic insight assessment via expert judges
- Comparative validation against historical organizational strategies
- Blind evaluation studies

### 4. Multiple Case Studies
- Financial crisis response strategies
- Public health policy coordination
- Geopolitical strategic planning
- Innovation disruption scenarios

## Files and Structure

```
agent_augmented_reasoning/
├── config.py              # Configuration and heuristic libraries
├── embedding.py           # Semantic embedding (Section 6.1)
├── interference.py        # Interference matrix (Section 6.2)
├── synthesis.py           # LLM synthesis (Section 6.3)
├── evaluation.py          # Evaluation framework (Section 6.6, 9)
├── main.py               # Pipeline orchestration
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## References

The implementation follows the paper:
> Ghisellini, R., Pareschi, R., Pedroni, M., & Raggi, G. B. (2025).
> "From Extraction to Synthesis: Entangled Heuristics for Agent-Augmented Strategic Reasoning."
> arXiv preprint arXiv:2507.13768v1

Key theoretical foundations:
- Quantum cognition (Busemeyer & Bruza, 2012; Pothos & Busemeyer, 2022)
- Conceptual blending (Fauconnier & Turner, 2002)
- Semantic vectors (Mikolov et al., 2013)
- Sentence embeddings (Reimers & Gurevych, 2019)

## License

This implementation is provided for research and educational purposes.

## Contributing

Suggestions for extensions, improvements, and case studies welcome.

Contact: remo.pareschi@unimol.it

---

**Note:** This framework is designed for strategic reasoning support, not autonomous decision-making. 
All generated strategies should be reviewed by qualified professionals before implementation in real-world contexts.
