# LLM as a judge — minimal example


## Files

- `llm_judge.py` — the judge script, with a two-example demo dataset
- `requirements.txt` — Python dependencies

## Requirements

- Python 3.10+
- Access to an OpenAI-compatible endpoint (local or remote)

## Installation

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration

The script reads three environment variables:

| Variable       | Description                                   |
|----------------|-----------------------------------------------|
| `LLM_BASE_URL` | Base URL of the OpenAI-compatible API          |
| `LLM_API_KEY`  | API key (`EMPTY` works for most local servers) |
| `LLM_MODEL`    | Name of the judge model                        |


## Usage

```bash
python llm_judge.py
```
