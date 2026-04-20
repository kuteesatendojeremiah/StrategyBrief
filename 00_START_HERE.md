# Start Here: StrategyBrief

This folder contains a working StrategyBrief product build with a web UI and CLI.

## Fastest Path (Web App)

1. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

2. Start app:

```bash
python -m streamlit run streamlit_app.py
```

3. Open browser at the local URL shown in terminal.

Windows option:

- Run [run_app.bat](run_app.bat)

## What You Get

- Company-first input flow
- Agentic follow-up questions for missing context
- Optional context file upload
- Strategic brief generation under selected framing
- Quality metrics and exportable artifacts

## Key Files

- [streamlit_app.py](streamlit_app.py): Main user interface
- [app.py](app.py): CLI entrypoint and scenario construction
- [main.py](main.py): Orchestrates the 5-stage reasoning pipeline
- [synthesis.py](synthesis.py): OpenAI + offline synthesis logic
- [config.py](config.py): Product positioning and strategy libraries

## If You Need Better Narrative Quality

- Add OpenAI API key in the UI field (or environment variable)
- App still works without key via offline fallback
