# StrategyBrief Project Summary

## Product Positioning

StrategyBrief is an AI-assisted strategy briefing tool for founders, strategy teams, consultants, and product leaders.

Core promise:

- Turn complex business situations into clear executive briefs with actionable recommendations.

## What Was Built

1. End-user web application in [streamlit_app.py](streamlit_app.py)
2. CLI interface in [app.py](app.py)
3. Heuristic activation and interference reasoning pipeline in [main.py](main.py)
4. LLM synthesis plus deterministic offline fallback in [synthesis.py](synthesis.py)
5. Executive output formatting and downloadable artifacts in [output_formatter.py](output_formatter.py)

## Current User Experience

- Company-centric scenario intake (not just static templates)
- Agentic clarification section for richer context
- Optional upload of supporting context files
- Analysis readiness indicator
- Framing controls (Dominant, Contrarian, Minimalist)
- Optional OpenAI API key input
- Generated brief + recommendation + top signals + quality metrics
- Markdown and JSON downloads

## Technical Stack

- Python 3.x
- Streamlit
- sentence-transformers (all-MiniLM-L6-v2)
- numpy, pandas, scikit-learn, nltk
- OpenAI API (optional)

## Reliability and Behavior

- App is functional with or without API key
- Without API key: offline synthesis fallback
- With API key: enhanced synthesis quality and framing differentiation

## Outputs

- Executive narrative
- Action recommendation
- Top activated heuristic signals
- Evaluation metrics:
  - Coverage
  - Coherence
  - Novelty

## Run Commands

Web:

```bash
python -m streamlit run streamlit_app.py
```

CLI template example:

```bash
python app.py --template competitive_threat --framing Dominant
```

CLI custom example:

```bash
python app.py --company "Acme" --issue "Rising churn" --goal "Stabilize renewals"
```
