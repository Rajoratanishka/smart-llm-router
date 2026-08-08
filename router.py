"""
Core logic for the Smart LLM Router.

Flow:
1. classify_query() -> decides if a query is "simple" or "complex"
2. route_query() -> sends the query to the right model
3. Every call records cost + latency
"""

import os
import time
import json
from dataclasses import dataclass, asdict
from typing import Literal

from groq import Groq


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# Small/fast model
SMALL_MODEL = "openai/gpt-oss-20b"

# Large/powerful model
LARGE_MODEL = "openai/gpt-oss-120b"


# Groq list pricing per 1M tokens.
# These are used only to ESTIMATE cost.
# Your Free Plan usage is subject to Groq's rate limits.
PRICING = {
    SMALL_MODEL: {
        "input": 0.075,
        "output": 0.30,
    },
    LARGE_MODEL: {
        "input": 0.15,
        "output": 0.60,
    },
}


ModelChoice = Literal["small", "large"]


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class RoutedResponse:
    query: str
    classification: ModelChoice
    model_used: str
    answer: str
    input_tokens: int
    output_tokens: int
    estimated_cost_usd: float
    latency_seconds: float

    def to_dict(self):
        return asdict(self)


# ---------------------------------------------------------------------------
# Step 1: Classifier
# ---------------------------------------------------------------------------

CLASSIFIER_PROMPT = """You are a strict query complexity classifier.

Your ONLY job is to classify the user's query.

Return EXACTLY ONE WORD:
SIMPLE
or
COMPLEX

Choose SIMPLE only when the query can be answered easily with a short,
straightforward response and requires little or no reasoning.

Choose COMPLEX when the query requires ANY of the following:
- multiple reasoning steps
- detailed explanation or analysis
- code generation, debugging, or programming
- mathematical problem solving
- system or architecture design
- planning
- comparing multiple options
- trade-off analysis
- synthesis of multiple concepts
- a long or detailed answer
- expert-level reasoning

IMPORTANT:
When in doubt, choose COMPLEX.

Examples:

Query: "What is the capital of France?"
Answer: SIMPLE

Query: "What is a linked list?"
Answer: SIMPLE

Query: "Write Python code to reverse a linked list."
Answer: COMPLEX

Query: "Debug this Python code and explain why it gives TLE."
Answer: COMPLEX

Query: "Design a distributed database for 10 million transactions per second."
Answer: COMPLEX

Query: "Compare SQL and NoSQL for a banking application and explain the trade-offs."
Answer: COMPLEX

Now classify this query.

Query: {query}

Answer:
"""
def classify_query(query: str) -> ModelChoice:
    """
    Uses the small/cheap model to decide how hard a query is.
    """

    response = client.chat.completions.create(
        model=SMALL_MODEL,
        messages=[
            {
                "role": "user",
                "content": CLASSIFIER_PROMPT.format(query=query),
            }
        ],
         max_tokens=100,
    )

    verdict = response.choices[0].message.content.strip().upper()
    print(f"DEBUG - Classifier said: {verdict}")
    return "large" if "COMPLEX" in verdict else "small"
# ---------------------------------------------------------------------------
# Cost calculation
# ---------------------------------------------------------------------------

def _estimate_cost(
    model: str,
    input_tokens: int,
    output_tokens: int
) -> float:

    rates = PRICING[model]

    return (
        (input_tokens / 1_000_000) * rates["input"]
        + (output_tokens / 1_000_000) * rates["output"]
    )


# ---------------------------------------------------------------------------
# Step 2 & 3: Routing + cost/latency tracking
# ---------------------------------------------------------------------------

def route_query(
    query: str,
    force: ModelChoice | None = None
) -> RoutedResponse:

    """
    Main entry point.

    Classifies the query unless `force` is provided,
    calls the appropriate model,
    and returns performance information.
    """

    start = time.perf_counter()

    # Decide which model should answer
    classification = force if force else classify_query(query)

    model = (
        LARGE_MODEL
        if classification == "large"
        else SMALL_MODEL
    )

    # Call selected model
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": query,
            }
        ],
        max_tokens=1024,
    )

    latency = time.perf_counter() - start

    answer = response.choices[0].message.content

    # Groq/OpenAI-compatible usage information
    input_tokens = response.usage.prompt_tokens
    output_tokens = response.usage.completion_tokens

    cost = _estimate_cost(
        model,
        input_tokens,
        output_tokens
    )

    return RoutedResponse(
        query=query,
        classification=classification,
        model_used=model,
        answer=answer,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        estimated_cost_usd=round(cost, 6),
        latency_seconds=round(latency, 3),
    )


# ---------------------------------------------------------------------------
# Manual test
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    test_queries = [
        "What time zone is Tokyo in?",
        "Design a database schema for a multi-tenant SaaS app with row-level security.",
    ]

    for q in test_queries:

        result = route_query(q)

        print(json.dumps(
            result.to_dict(),
            indent=2
        ))

        print("-" * 60)
