"""
evaluate.py

Runs a set of test queries through:
  (a) the router (smart classification)
  (b) a baseline that always uses the large model

...then prints a cost/latency comparison. This is what generates your
headline resume metric: "X% cost reduction, Y% latency reduction."

Run with:
    python evaluate.py
"""

from router import route_query

TEST_QUERIES = [
    # Simple queries — should get routed to the small model
    "What's the capital of Japan?",
    "Say hello in French.",
    "What year did WW2 end?",
    "Convert 10 miles to kilometers.",
    "What's the plural of 'octopus'?",

    # Complex queries — should get routed to the large model
    "Explain the trade-offs between microservices and a monolith for a "
    "startup with 5 engineers, and recommend an approach.",
    "Debug this Python function: it's supposed to reverse a linked list "
    "but returns the original list unchanged.",
    "Design a rate-limiting strategy for a public API that needs to "
    "support both free and paid tiers.",
    "Write a SQL query to find the second-highest salary in each "
    "department, handling ties correctly.",
    "Compare the economic arguments for and against universal basic income.",
]


def run_baseline(queries):
    """Force everything through the large model, no classification."""
    results = []
    for q in queries:
        results.append(route_query(q, force="large"))
    return results


def run_router(queries):
    """Let the router decide for each query."""
    results = []
    for q in queries:
        results.append(route_query(q))
    return results


def summarize(label, results):
    total_cost = sum(r.estimated_cost_usd for r in results)
    total_latency = sum(r.latency_seconds for r in results)
    avg_latency = total_latency / len(results)
    print(f"\n{label}")
    print(f"  Total cost:      ${total_cost:.4f}")
    print(f"  Avg latency:     {avg_latency:.2f}s")
    print(f"  Total latency:   {total_latency:.2f}s")
    return total_cost, avg_latency


if __name__ == "__main__":
    print(f"Running {len(TEST_QUERIES)} queries through baseline and router...\n")

    baseline_results = run_baseline(TEST_QUERIES)
    router_results = run_router(TEST_QUERIES)

    baseline_cost, baseline_latency = summarize("BASELINE (always large model)", baseline_results)
    router_cost, router_latency = summarize("ROUTER (smart classification)", router_results)

    cost_savings = (1 - router_cost / baseline_cost) * 100 if baseline_cost else 0
    latency_savings = (1 - router_latency / baseline_latency) * 100 if baseline_latency else 0

    print("\n" + "=" * 50)
    print(f"COST SAVINGS:    {cost_savings:.1f}%")
    print(f"LATENCY SAVINGS: {latency_savings:.1f}%")
    print("=" * 50)

    print("\nPer-query routing decisions:")
    for r in router_results:
        print(f"  [{r.classification.upper():7s}] {r.query[:60]}")
