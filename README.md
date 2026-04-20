# StrategyBrief

StrategyBrief is a strategic decision-support app for teams that need fast, structured guidance on business challenges.

It combines:

- Semantic matching of your scenario against strategic heuristics
- Interference analysis across heuristics (how ideas reinforce or conflict)
- Narrative synthesis (GPT when key is provided, offline fallback otherwise)
- Quality scoring (coverage, coherence, novelty)

## Current Product State

- Product name: StrategyBrief
- Primary interface: Streamlit web app in [streamlit_app.py](streamlit_app.py)
- CLI interface: [app.py](app.py)
- Core pipeline: [main.py](main.py)
- Offline mode: Supported (no API key required)
- Optional enhanced synthesis: OpenAI API key
- Agentic UX elements:
  - Follow-up clarification prompts
  - Optional context file upload (`.txt`, `.md`, `.csv`, `.json`)
  - Analysis readiness score

## Quick Start

1. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

2. Run the web app:

```bash
python -m streamlit run streamlit_app.py
```

Windows shortcut:

- Double-click [run_app.bat](run_app.bat)

3. Open the local URL shown in terminal (usually `http://localhost:8501`).

## Using the App

In the web UI:

1. Enter company/team and industry
2. Describe challenge and desired outcome
3. Answer follow-up context fields (constraints, timeline, stakeholders, risks, success metric)
4. Optionally upload supporting context file
5. Choose framing: Dominant, Contrarian, or Minimalist
6. Optionally add OpenAI API key
7. Generate brief

Outputs include:

- Executive brief
- Recommendation
- Top activated signals
- Coverage/Coherence/Novelty metrics
- Download buttons for `.md` and `.json`

## API Key Behavior

- No API key: deterministic offline synthesis fallback is used
- API key provided: OpenAI model-based synthesis is used for richer narrative differentiation

Accuracy note:

- API key improves synthesis quality and framing distinctness
- It does not guarantee real-world correctness
- Results depend heavily on input quality and strategic context completeness

## CLI Usage

Run with a template:

```bash
python app.py --template competitive_threat --framing Dominant
```

Run with custom scenario:

```bash
python app.py --company "Acme Corp" --issue "Pricing pressure" --goal "Protect margin" --framing Contrarian
```

Optional output overrides:

```bash
python app.py --output-md executive_brief.md --output-json executive_brief.json
```

## Project Structure

- [streamlit_app.py](streamlit_app.py): End-user web UI
- [app.py](app.py): CLI entrypoint and scenario builders
- [main.py](main.py): Pipeline orchestration
- [synthesis.py](synthesis.py): LLM synthesis + offline fallback
- [embedding.py](embedding.py): Scenario/axiom embedding and activation
- [interference.py](interference.py): Heuristic interference matrix
- [evaluation.py](evaluation.py): Coverage/coherence/novelty metrics
- [output_formatter.py](output_formatter.py): Executive brief formatters
- [config.py](config.py): Axiom libraries, market positioning, scenario templates
- [requirements.txt](requirements.txt): Dependencies

## Deployment Notes

Current repo is deployable as a Streamlit app.

Minimum deployment requirements:

- Python runtime
- Dependencies from [requirements.txt](requirements.txt)
- Environment variable `OPENAI_API_KEY` only if enhanced synthesis is desired

## License

This project is for research/product prototyping and internal decision-support use.
