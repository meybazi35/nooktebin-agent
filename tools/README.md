# Executable tools

- `agents/`: six separate deterministic editorial agent modules.
- `pipeline.py`: runs the six agents in the agreed order and collects handoffs.
- `run_pipeline.py`: command-line entry point; accepts a JSON brief and optional output path.

Run from repository root:

```bash
python tools/run_pipeline.py examples/brief.example.json output.json
python -m unittest discover -s tests -v
```

Python 3.11+, standard library only. This is a draft-generation workflow engine, not yet an LLM-backed or live-research agent system. Nothing is published automatically.
