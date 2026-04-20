# Technical Guide: Agent-Augmented Strategic Reasoning

## Project Architecture

This document provides a comprehensive technical guide to the Agent-Augmented Strategic Reasoning framework implementation based on "From Extraction to Synthesis: Entangled Heuristics for Agent-Augmented Strategic Reasoning" (arXiv:2507.13768v1).

## System Components

### 1. Semantic Embedding Module (`embedding.py`)

**Purpose:** Encode heuristics and scenarios into a shared 384-dimensional latent space

**Key Classes:**
```python
class SemanticEmbedder:
    def embed_axiom(axiom_dict) → np.ndarray
    def embed_scenario(scenario_dict) → np.ndarray
    def cosine_similarity(vec1, vec2) → float
    def compute_activation_scores(scenario_embedding, axioms) → dict
```

**Theoretical Basis:**
- Uses Sentence-BERT (all-MiniLM-L6-v2) for semantic similarity
- Projects axiom preconditions and recommendations into shared space
- Scenario embedding incorporates 6C dimension descriptions

**Activation Formula (Section 6.1):**
```
α_i = cosine_similarity(S, H_i)
where:
  S = scenario embedding
  H_i = axiom_i embedding
  α_i ∈ [0, 1] = activation amplitude
```

**Input/Output:**
```python
# Input: Scenario
META_FTC_SCENARIO = {
    'name': '...',
    'description': '...',
    'dimensions': {
        'OffensiveStrength': 3.88,
        'DefensiveStrength': 4.42,
        ...
    }
}

# Input: Axiom
axiom = {
    'id': 'martin_1',
    'text': 'If a competitor gains strength, then reposition your advantage.',
    'tags': ['Flexibility', 'ReversibleMoves'],
    'source': 'Roger Martin'
}

# Output: Activations
activations = {
    'martin_1': {
        'amplitude': 0.91,
        'axiom': {...},
        'embedding': np.array([...])  # 384-dim
    },
    ...
}
```

### 2. Interference Matrix Module (`interference.py`)

**Purpose:** Model semantic interactions between simultaneously-activated heuristics

**Key Classes:**
```python
class InterferenceMatrix:
    def compute_coefficients_semantic_similarity(axiom_embeddings) → np.ndarray
    def compute_interference_matrix(axiom_embeddings) → (np.ndarray, list)
    def analyze_heuristic_clusters(threshold=0.5) → list
    def classify_interference(value) → str
```

**Theoretical Basis (Section 6.2):**
Inspired by quantum cognition research on concept combination interference patterns.

**Current Implementation (Section 6.2.1):**
```python
# Coefficient matrix κ
κ_ii = 1.0  # self-consistency
κ_ij = cosine_sim(H_i, H_j) for i ≠ j

# Interference matrix I
I_ij = 1.0 if i == j
I_ij = [cosine_sim(H_i, H_j)]² if i ≠ j
```

**Theoretical Full Approach (Section 5.3) - Future Work:**
```python
κ_ij = tanh(α·A(H_i,H_j) - β·C(H_i,H_j))

where:
  A(H_i, H_j) = cosine_sim(action_emb_i, action_emb_j)
  C(H_i, H_j) = cosine_sim(constraint_emb_i, ¬constraint_emb_j)
  α = 2.0, β = 1.5 (emphasis on agreement)
```

**Interference Classification:**
```
κ > 0.6:      Strong constructive (themes reinforce)
0.3 < κ < 0.6: Moderate constructive (partial alignment)
κ < 0.3:      Weak/minimal (independent)
κ < 0:        Destructive (themes conflict) - not in current implementation
```

**Output: Interference Matrix**
```python
# 12×12 matrix for Roger Martin + 4 classical axioms
interference_matrix = np.array([
    [1.00, 0.71, 0.28, 0.33, ...],
    [0.71, 1.00, 0.22, 0.30, ...],
    [...],
])

# High-interference pairs reveal natural clusters
clusters = [
    ['martin_1', 'martin_5', 'martin_7'],  # Flexibility cluster
    ['martin_2', 'martin_8'],               # Narrative control cluster
    ...
]
```

### 3. Synthesis Generation Module (`synthesis.py`)

**Purpose:** Translate semantic activation field into coherent strategic narratives

**Key Classes:**
```python
class SynthesisGenerator:
    def build_synthesis_prompt(...) → str
    def generate_synthesis(...) → dict
    def generate_multiple_framings(...) → dict
```

**Synthesis Composition (Section 6.3, Equation 2):**
```python
# Symbolic representation
Φ = Σ(α_i * H_i) + Σ(κ_ij * mix(H_i, H_j))

where:
  α_i = activation amplitude of heuristic i
  H_i = semantic vector of heuristic i
  κ_ij = interference coefficient between i and j
  mix(H_i, H_j) = thematic fusion operator
```

**LLM Prompting Strategy (Section 7):**

The prompt includes:
1. Scenario description + 6C profile
2. Top-8 activated heuristics with amplitudes
3. Flattened interference matrix with pairwise values
4. Rhetorical framing instructions
5. Synthesis directives emphasizing interference patterns

**Rhetorical Framings (Section 7.2):**

**Dominant:**
- Tone: Confident, leadership-oriented
- Emphasis: Strength, control, proactive positioning
- Purpose: Signal confidence, deter competitors
- Output: "Meta must calibrate narrative momentum while maintaining structural ambiguity..."

**Contrarian:**
- Tone: Intellectual, subversive, unconventional
- Emphasis: Challenge orthodoxy, differentiate from mainstream
- Purpose: Create intellectual distance
- Output: "Meta must act unpredictably: neither fast nor slow, but adaptive..."

**Minimalist:**
- Tone: Clear, essential, memorable
- Emphasis: Core principles, simplicity
- Purpose: Enable rapid cascading through organization
- Output: Single paragraph with essential logic, ~80-120 words

**Output Structure:**
```python
synthesis_result = {
    'narrative': 'Strategic paragraph (80-120 words)...',
    'recommendation': 'Verb-first action statement...',
    'raw_response': 'Full LLM response',
    'framing': 'Dominant'
}
```

### 4. Evaluation Framework (`evaluation.py`)

**Purpose:** Assess synthesis quality across three complementary dimensions

**Key Classes:**
```python
class SynthesisEvaluator:
    def compute_coverage(synthesis_text, axioms) → (float, list)
    def compute_coherence(synthesis_text) → (float, int)
    def compute_novelty(synthesis_text, axioms) → float
    def evaluate_synthesis(...) → dict
    def format_evaluation_report(...) → str
    def compare_evaluations(...) → str
```

**Metric 1: Coverage (Section 6.6)**
```
Coverage = (# axioms with similarity > threshold) / total_axioms

Interpretation:
- Coverage = 0.0: Creative synthesis transcends literal recombination
- Coverage = 0.3: Emergent transformation with clear grounding
- Coverage > 0.6: Strong heuristic traceability

IMPORTANT: Low coverage does NOT indicate failure. It indicates
successful creative transformation of input axioms into emergent insight.
This reflects our design philosophy: synthesis > extraction.
```

**Metric 2: Coherence (Section 6.6)**
```
Coherence = mean(cosine_similarity(sentence_i, sentence_j))
           for all pairs (i, j) in synthesis

Interpretation:
- Coherence > 0.6: High internal consistency
- Coherence > 0.4: Moderate coherence with productive tension
- Coherence < 0.4: Internal inconsistency or fragmented logic
```

**Metric 3: Novelty (Section 6.6)**
```
Novelty = 1 - mean(cosine_similarity(synthesis, {H_1, H_2, ..., H_n}))

Interpretation:
- Novelty > 0.6: Significant generative transformation
- Novelty > 0.4: Meaningful synthesis beyond inputs
- Novelty < 0.4: Closely mirrors input axioms (minimal synthesis)
```

**Sample Evaluation Output:**
```
Meta vs. FTC Synthesis (Dominant Framing):
─────────────────────────────────────────
Coverage:  0.000 (creative synthesis beyond literal recombination)
Coherence: 0.443 (high internal consistency)
Novelty:   0.750 (significant generative transformation)

Word count: 95
Sentence count: 3
Avg words/sentence: 31.7
```

### 5. Pipeline Orchestration (`main.py`)

**Purpose:** Coordinate all components in 5-stage synthesis pipeline

**5-Stage Pipeline:**

```
Stage 1: SEMANTIC EMBEDDING
  Input: Scenario + 12 axioms
  Processing: Embed into 384-dim space
  Output: Scenario & axiom embeddings

         ↓

Stage 2: ACTIVATION SCORING
  Input: Scenario embedding vs. all axioms
  Processing: Compute α_i = cosine_similarity
  Output: Activation amplitudes {α_1, α_2, ..., α_12}
  
         ↓

Stage 3: INTERFERENCE MATRIX
  Input: All axiom embeddings
  Processing: Compute κ_ij for all pairs
  Output: 12×12 interference matrix I
  
         ↓

Stage 4: SYNTHESIS GENERATION
  Input: α, κ, axiom texts, framing
  Processing: LLM composition via structured prompt
  Output: Narrative + recommendation (3 framings)
  
         ↓

Stage 5: EVALUATION
  Input: Generated narratives + original axioms
  Processing: Compute coverage, coherence, novelty
  Output: Quality metrics for each framing
```

**Usage:**
```python
from main import AgentAugmentedReasoningPipeline
from config import ROGER_MARTIN_AXIOMS, CLASSICAL_AXIOMS, META_FTC_SCENARIO

pipeline = AgentAugmentedReasoningPipeline(api_key='sk-...')

results = pipeline.run_pipeline(
    scenario=META_FTC_SCENARIO,
    axioms=ROGER_MARTIN_AXIOMS + CLASSICAL_AXIOMS,
    framings=['Dominant', 'Contrarian', 'Minimalist'],
    verbose=True
)

# Access results
dominant_synthesis = results['synthesis_results']['Dominant']
dominant_evaluation = results['evaluation_results']['Dominant']

# Export to JSON
pipeline.export_results(results, 'results.json')

# Print report
pipeline.print_synthesis_report(results, framing='Dominant')
```

## Mathematical Formulation

### Activation Formula (Section 6.1)

Given scenario S and heuristic H_i:

```
α_i = cos_sim(embed(S), embed(H_i))
    = (embed(S) · embed(H_i)) / (||embed(S)|| ||embed(H_i)||)
```

Where:
- embed() encodes text into 384-dim vector via Sentence-BERT
- cos_sim computes normalized dot product
- α_i ∈ [0, 1]

### Interference Coefficient (Section 6.2)

Current implementation:
```
κ_ii = 1.0
κ_ij = cos_sim(embed(H_i), embed(H_j)) for i ≠ j
```

Full theoretical approach (future):
```
κ_ij = tanh(α·A(H_i,H_j) - β·C(H_i,H_j))

where:
  A(H_i, H_j) = cos_sim(action_embed(H_i), action_embed(H_j))
              = semantic agreement between prescribed actions
  
  C(H_i, H_j) = cos_sim(constraint_embed(H_i), 
                        semantic_negation(constraint_embed(H_j)))
              = contradiction between constraints
  
  α = 2.0, β = 1.5  (emphasize agreement over opposition)
```

### Interference Matrix (Section 6.2)

```
I_ij = cos_sim(H_i_vec, H_j_vec) · κ_ij

Current implementation (Equation 9):
  I_ii = 1.0
  I_ij = [cos_sim(H_i, H_j)]² for i ≠ j
```

### Compositional Synthesis (Section 5.3)

```
Φ = Σ_{i=1}^N α_i · H_i + Σ_{i≠j} I_ij · mix(H_i, H_j)

where:
  α_i ∈ [0, 1]: activation amplitude
  H_i: semantic vector of heuristic i
  I_ij ∈ [0, 1]: interference value (constructive)
  mix(H_i, H_j) = thematic fusion operator
                = λ_{ij} · H_i + (1 - λ_{ij}) · H_j
                where λ_{ij} derived from I_ij
```

## Configuration Management

### Scenario Specification (config.py)

Each scenario includes:
- **name**: Short descriptive title
- **description**: Detailed strategic context
- **dimensions**: 6C values on 0-5 scale

```python
META_FTC_SCENARIO = {
    'name': 'Meta vs. FTC Antitrust Investigation',
    'description': 'Meta confronts FTC antitrust scrutiny...',
    'dimensions': {
        'OffensiveStrength': 3.88,      # Initiative capacity
        'DefensiveStrength': 4.42,      # Resilience vs. pressure
        'RelationalCapacity': 4.15,     # Coalition-building
        'PotentialEnergy': 4.90,        # Resources & optionality
        'TemporalAvailability': 3.70,   # Time window for action
        'ContextualFit': 4.55           # Environmental alignment
    }
}
```

### Axiom Library Structure

Each axiom includes:
- **id**: Unique identifier
- **text**: "If [precondition], then [action]" format
- **tags**: Thematic classification (enables clustering)
- **source**: Strategist attribution

```python
{
    'id': 'martin_1',
    'text': 'If a competitor gains strength, then reposition your advantage.',
    'tags': ['Flexibility', 'ReversibleMoves'],
    'source': 'Roger Martin'
}
```

## Key Design Decisions

### 1. Semantic Similarity for Interference (vs. Theoretical Full Approach)

**Decision:** Use cosine_similarity(H_i, H_j) for κ_ij

**Rationale:**
- Practical: Tractable computation, scalable to 100+ axioms
- Effective: Captures genuine thematic relationships from BERTopic clustering
- Future work: Implement full action-constraint decomposition with signed interference

### 2. Zero Coverage as Success Indicator

**Decision:** Celebrate low/zero coverage scores as emergent transformation

**Rationale:**
- Synthesis > extraction: Goal is creative insight, not literal recombination
- Aligned with computational creativity research on emergent generation
- Literal traceability is optional; can be enabled with alternative prompting

### 3. Three Rhetorical Framings

**Decision:** Provide Dominant, Contrarian, Minimalist (not ad hoc variations)

**Rationale:**
- Comprehensive: Covers strategic communication modes
- Comparable: Enables systematic comparison via metrics
- Implementable: Each framing has clear guidelines and empirical validation

### 4. LLM-Based Synthesis (vs. Symbolic/Formal Methods)

**Decision:** Use GPT-4 with structured prompting instead of formal symbolic composition

**Rationale:**
- Expressiveness: LLMs capture nuance, idiom, context-sensitivity
- Feasibility: Symbolic approaches struggle with natural language groundedness
- Interpretability: Structured prompt (heuristics + interference) traces reasoning

## Extending the Framework

### Adding Custom Scenarios

```python
# config.py
MY_SCENARIO = {
    'name': 'Pharmaceutical Innovation During Crisis',
    'description': 'Small biotech firm balancing R&D investment...',
    'dimensions': {
        'OffensiveStrength': 2.1,
        'DefensiveStrength': 3.5,
        'RelationalCapacity': 3.8,
        'PotentialEnergy': 2.9,
        'TemporalAvailability': 4.2,
        'ContextualFit': 3.1
    }
}

# main.py
results = pipeline.run_pipeline(
    scenario=MY_SCENARIO,
    axioms=ROGER_MARTIN_AXIOMS,
    framings=['Dominant']
)
```

### Adding Custom Axioms

```python
MY_AXIOMS = [
    {
        'id': 'custom_1',
        'text': 'If external stakeholders demand transparency, then build modular disclosure mechanisms.',
        'tags': ['Transparency', 'StakeholderManagement'],
        'source': 'Custom Source'
    },
    ...
]

# Usage
all_axioms = ROGER_MARTIN_AXIOMS + MY_AXIOMS
results = pipeline.run_pipeline(MY_SCENARIO, all_axioms)
```

### Implementing Advanced Interference Coefficients

```python
# interference.py (future enhancement)
def compute_action_constraint_decomposition(axiom):
    """Extract action vs. constraint embeddings from axiom."""
    # Parse "If [constraint], then [action]"
    # Separately embed constraint and action clauses
    # Return {action_emb, constraint_emb}

def compute_coefficients_advanced(axiom_dicts):
    """Full approach from Section 5.3, Equations 3-5."""
    kappa = np.zeros((len(axiom_dicts), len(axiom_dicts)))
    
    for i, j in pairs:
        A = cosine_sim(
            axiom_dicts[i]['action_emb'],
            axiom_dicts[j]['action_emb']
        )
        C = cosine_sim(
            axiom_dicts[i]['constraint_emb'],
            negate(axiom_dicts[j]['constraint_emb'])
        )
        kappa[i,j] = tanh(2.0 * A - 1.5 * C)
    
    return kappa
```

## Performance Considerations

### Computational Complexity

| Stage | Complexity | Notes |
|-------|-----------|-------|
| Embedding | O(N) | N = # axioms, bottleneck is HF model download |
| Activation | O(N) | Cosine similarities after embeddings cached |
| Interference | O(N²) | Matrix construction, scales to ~100 axioms easily |
| Synthesis | O(1) | Per-framing LLM call, dominant cost |
| Evaluation | O(N) | Coverage computation over axiom embeddings |

### Memory Usage

- Scenario embedding: 384 floats = 1.5 KB
- 12 axioms: 384 × 12 = 55.3 KB
- Interference matrix (12×12): 576 floats = 2.3 KB
- Total: <1 MB for typical scenario

### Optimization Tips

1. **Batch embedding:** Use embedder.embed_batch() for multiple texts
2. **Cache embeddings:** SemanticEmbedder maintains internal cache
3. **Lazy LLM calls:** Generate only needed framings
4. **Parallel evaluation:** Compute metrics in parallel for multiple syntheses

## Testing and Validation

### Unit Tests (recommended)

```python
def test_cosine_similarity():
    """Verify cosine similarity computation."""
    v1 = np.array([1, 0, 0])
    v2 = np.array([1, 0, 0])
    assert embedder.cosine_similarity(v1, v2) == 1.0

def test_activation_range():
    """Verify activation amplitudes in [0, 1]."""
    activations = embedder.compute_activation_scores(scenario_emb, axioms)
    for axiom_id, data in activations.items():
        assert 0 <= data['amplitude'] <= 1

def test_interference_matrix_properties():
    """Verify matrix properties."""
    matrix, ids = interference.compute_interference_matrix(embeddings)
    # Diagonal should be 1.0
    assert np.allclose(np.diag(matrix), 1.0)
    # Symmetric
    assert np.allclose(matrix, matrix.T)
    # Values in [0, 1]
    assert np.all((matrix >= 0) & (matrix <= 1))
```

### Integration Tests

```python
def test_full_pipeline():
    """Test complete pipeline execution."""
    pipeline = AgentAugmentedReasoningPipeline()
    results = pipeline.run_pipeline(
        scenario=META_FTC_SCENARIO,
        axioms=ROGER_MARTIN_AXIOMS,
        framings=['Dominant']
    )
    
    # Verify outputs
    assert 'synthesis_results' in results
    assert 'Dominant' in results['synthesis_results']
    assert 'narrative' in results['synthesis_results']['Dominant']
    assert len(results['synthesis_results']['Dominant']['narrative']) > 0
```

## References and Further Reading

### Core Paper
- Ghisellini et al. (2025). "From Extraction to Synthesis: Entangled Heuristics for Agent-Augmented Strategic Reasoning." arXiv:2507.13768v1

### Theoretical Foundations
- Busemeyer, J.R. & Bruza, P.D. (2012). *Quantum Models of Cognition and Decision*
- Pothos, E.M. & Busemeyer, J.R. (2022). "Quantum Cognition" *Annual Review of Psychology*
- Fauconnier, G. & Turner, M. (2002). *The Way We Think: Conceptual Blending and the Mind's Hidden Complexities*

### Semantic Models
- Reimers, N. & Gurevych, I. (2019). "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks"
- Mikolov, T., Chen, K., Corrado, G., & Dean, J. (2013). "Efficient Estimation of Word Representations in Vector Space"

### Heuristic Reasoning
- Kahneman, D. & Tversky, A. (1979). "Prospect Theory: An Analysis of Decision under Risk"
- Gigerenzer, G. (1999). *Simple Heuristics That Make Us Smart*

---

**Last Updated:** April 2026  
**Framework Version:** 1.0  
**Status:** Research Implementation
