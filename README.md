# LLM as a judge — minimal example

A small Python script that uses an LLM to grade a candidate answer against a reference answer, on a 1–5 scale. It talks to any server exposing an **OpenAI-compatible API** (OpenAI, vLLM, Ollama, LM Studio, LiteLLM, TGI...).

## Files

- `llm_judge.py` — the judge script, with a two-example demo dataset
- `requirements.txt` — Python dependencies

## Requirements

- Python 3.9+
- Access to an OpenAI-compatible endpoint (local or remote)

## Installation

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration

The script reads three environment variables:

| Variable       | Description                                   | Default                     |
|----------------|-----------------------------------------------|-----------------------------|
| `LLM_BASE_URL` | Base URL of the OpenAI-compatible API          | `http://localhost:8000/v1`  |
| `LLM_API_KEY`  | API key (`EMPTY` works for most local servers) | `EMPTY`                     |
| `LLM_MODEL`    | Name of the judge model                        | `Qwen/Qwen2.5-7B-Instruct`  |

Examples:

```bash
# vLLM
export LLM_BASE_URL=http://localhost:8000/v1
export LLM_API_KEY=EMPTY
export LLM_MODEL=Qwen/Qwen2.5-7B-Instruct

# Ollama
export LLM_BASE_URL=http://localhost:11434/v1
export LLM_API_KEY=EMPTY
export LLM_MODEL=qwen2.5:7b

# OpenAI
export LLM_BASE_URL=https://api.openai.com/v1
export LLM_API_KEY=sk-...
export LLM_MODEL=gpt-4o-mini
```

To start a local judge with vLLM, for example:

```bash
pip install vllm
vllm serve Qwen/Qwen2.5-7B-Instruct --port 8000
```

## Usage

```bash
python llm_judge.py
```

Expected output (wording will vary):

```
[1] score=5  — ...
[2] score=1  — ...

Average: 3.00 / 5
```

To use it from your own code:

```python
from llm_judge import judge

result = judge(question="...", reference="...", candidate="...")
print(result["note"], result["raisonnement"])
```

## How it works

- **Rubric in the system prompt**: explicit criteria (correctness, completeness, clarity) and a bounded 1–5 scale with anchors at 1, 3 and 5.
- **Reasoning before score**: the judge writes a short justification before giving its score, which usually makes scores more consistent.
- **`temperature=0`** for reproducible evaluations.
- **Robust JSON parsing**: many local servers handle `response_format` poorly, so the script extracts the first JSON object from the output and checks that the score is within bounds.

## Going further

- **Pairwise mode**: ask the judge to pick the better of two answers (A vs B), and run it twice with the order swapped to cancel position bias.
- Use a judge model different from (and ideally stronger than) the model being evaluated, to limit self-preference bias.
