# Technical Guide: StrategyBrief

This guide documents the implementation that is currently in this repository.

## System Overview

StrategyBrief runs a 5-stage pipeline:

1. Scenario embedding
2. Heuristic activation scoring
3. Interference matrix computation
4. Synthesis generation
5. Synthesis evaluation

Primary orchestrator: [main.py](main.py)

## Modules

### [config.py](config.py)

- Strategic axiom libraries (Roger Martin + classical strategists)
- Product positioning constants
- Business scenario templates

### [embedding.py](embedding.py)

- Encodes scenarios and axioms into shared semantic space
- Computes activation amplitudes using cosine similarity

### [interference.py](interference.py)

- Computes pairwise semantic interference between heuristics
- Supports analysis of reinforcing signal clusters

### [synthesis.py](synthesis.py)

- Builds synthesis prompts for framed strategic narrative generation
- Calls OpenAI when API key is available
- Falls back to deterministic offline synthesis when unavailable/failing

### [evaluation.py](evaluation.py)

- Computes coverage, coherence, and novelty metrics

### [app.py](app.py)

- CLI argument parsing
- Custom scenario creation
- Agentic scenario builder with context-derived dimension inference

### [streamlit_app.py](streamlit_app.py)

- End-user interface
- Agentic follow-up intake fields
- Optional context file upload
- Readiness scoring
- Output rendering and downloads

### [output_formatter.py](output_formatter.py)

- Converts pipeline results to executive markdown/plain-text formats

## Data Flow

1. User input arrives from web UI or CLI.
2. Scenario object is built, optionally enriched with follow-up context.
3. Pipeline computes top activated heuristics and their interference patterns.
4. Synthesis is generated under selected framing.
5. Evaluation metrics are computed and returned.
6. Results are displayed and can be downloaded as markdown/json.

## Agentic Enhancements in Current Build

- Clarification prompts based on missing context keywords
- Follow-up fields (constraints, timeline, stakeholders, risks, success metric)
- Optional uploaded context parsing (text excerpt extraction)
- Analysis readiness score to indicate input completeness

## API Key and Model Behavior

- API key provided:
  - OpenAI-backed synthesis path is used
  - Better framing distinction and narrative quality

- No API key:
  - Offline synthesis fallback is used
  - Deterministic output from top activated heuristics

## Running and Verification

Web app:

```bash
python -m streamlit run streamlit_app.py
```

CLI:

```bash
python app.py --company "Acme" --issue "Competitive pressure" --goal "Protect revenue"
```

Basic diagnostics:

```bash
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```
