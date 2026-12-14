"""
Minimal "LLM as a judge" example using an OpenAI-compatible API
(OpenAI, vLLM, Ollama, LM Studio, LiteLLM, TGI...).

Environment variables:
  LLM_BASE_URL  e.g. http://localhost:8000/v1 (vLLM) or http://localhost:11434/v1 (Ollama)
  LLM_API_KEY   API key ("EMPTY" is enough for most local servers)
  LLM_MODEL     name of the judge model
"""

import json
import os
import re

from openai import OpenAI
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY"),
)
MODEL = os.getenv("LLM_MODEL")

JUDGE_SYSTEM = """Tu es un évaluateur strict et impartial.
On te donne une question, une réponse de référence et une réponse candidate.
Évalue la réponse candidate selon ces critères :
- exactitude : les faits sont-ils corrects par rapport à la référence ?
- complétude : les points essentiels sont-ils couverts ?
- clarté : la réponse est-elle compréhensible et bien formulée ?

Donne une note entière de 1 à 5 :
1 = fausse ou hors sujet, 3 = partiellement correcte, 5 = correcte et complète.

Réponds UNIQUEMENT avec un objet JSON de la forme :
{"raisonnement": "<2-3 phrases>", "note": <entier 1-5>}"""

JUDGE_USER = """### Question
{question}

### Réponse de référence
{reference}

### Réponse candidate
{candidate}"""


def parse_json(text: str) -> dict:
    """Extract the first JSON object from the text (models sometimes add extra chatter or ``` fences)."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError(f"No JSON found in the judge output: {text!r}")
    return json.loads(match.group(0))


def judge(question: str, reference: str, candidate: str) -> dict:
    resp = client.chat.completions.create(
        model=MODEL,
        temperature=0,  # keep the evaluation as deterministic as possible
        messages=[
            {"role": "system", "content": JUDGE_SYSTEM},
            {"role": "user", "content": JUDGE_USER.format(
                question=question, reference=reference, candidate=candidate)},
        ],
    )
    result = parse_json(resp.choices[0].message.content)
    result["note"] = int(result["note"])
    if not 1 <= result["note"] <= 5:
        raise ValueError(f"Score out of range: {result['note']}")
    return result


if __name__ == "__main__":
    dataset = [
        {
            "question": "Quel algorithme SMESH génère un maillage tétraédrique 3D ?",
            "reference": "NETGEN 3D (ou MG-Tetra / GMSH) génère des tétraèdres à partir d'un maillage surfacique.",
            "candidate": "On peut utiliser NETGEN 3D, qui remplit le volume de tétraèdres en s'appuyant sur le maillage 2D.",
        },
        {
            "question": "Quel algorithme SMESH génère un maillage tétraédrique 3D ?",
            "reference": "NETGEN 3D (ou MG-Tetra / GMSH) génère des tétraèdres à partir d'un maillage surfacique.",
            "candidate": "Il faut utiliser l'algorithme Quadrangle (Mapping).",
        },
    ]

    notes = []
    for i, ex in enumerate(dataset, 1):
        r = judge(ex["question"], ex["reference"], ex["candidate"])
        notes.append(r["note"])
        print(f"[{i}] score={r['note']}  — {r['raisonnement']}")

    print(f"\nAverage: {sum(notes) / len(notes):.2f} / 5")
