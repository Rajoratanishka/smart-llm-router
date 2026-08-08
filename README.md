# Smart LLM Router

Routes incoming queries to a cheap/fast model or a powerful/expensive model
based on how complex the query is — cutting cost and latency without hurting
answer quality on easy requests.

## How it works

1. **Classify** — a cheap model looks at the query and labels it SIMPLE or COMPLEX.
2. **Route** — SIMPLE goes to a small model (e.g. Claude Haiku), COMPLEX goes to a large model (e.g. Claude Sonnet).
3. **Track** — every request logs cost, tokens, and latency, so savings can be measured, not just assumed.

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

export ANTHROPIC_API_KEY=sk-ant-...   # Windows: set ANTHROPIC_API_KEY=sk-ant-...
```

## Usage

**Quick manual test:**
```bash
python router.py
```

**Run the API:**
```bash
uvicorn main:app --reload
# POST http://127.0.0.1:8000/ask   {"query": "..."}
```

**Run the cost/latency evaluation (your resume metric):**
```bash
python evaluate.py
```

**Run the live demo dashboard:**
```bash
streamlit run app.py
```

## Files

| File | Purpose |
|---|---|
| `router.py` | Core classifier + routing logic + cost/latency tracking |
| `main.py` | FastAPI endpoint wrapping the router |
| `evaluate.py` | Compares router vs. always-large-model baseline |
| `app.py` | Streamlit UI for live demos |

## Next steps / ways to extend

- Replace the LLM-based classifier with a lightweight trained model (e.g. logistic regression on embeddings) for near-zero classification cost.
- Add a third tier (medium model) for a 3-way router.
- Log results to a file/DB and build a persistent dashboard of savings over time.
- Add confidence thresholds — if the classifier is unsure, default to the large model to avoid quality regressions.
