# Executable tools

- `agents/`: six separate deterministic editorial agent modules.
- `pipeline.py`: runs the six agents in the agreed order and collects handoffs; optionally invokes the model adapter.
- `llm.py`: optional OpenAI-compatible chat-completions adapter; disabled unless configured with environment variables.
- `run_pipeline.py`: command-line entry point; accepts a JSON brief and optional output path.

Run from repository root:

```bash
python tools/run_pipeline.py examples/brief.example.json output.json
python -m unittest discover -s tests -v
```

Python 3.11+, standard library only. See `docs/LLM_SETUP.md` to enable optional model-backed drafting. No live web research, YouTube Analytics, or automatic publishing is provided. Nothing is published automatically.
