"""
app.py

A tiny Streamlit dashboard to demo the router live.

Run with:
    streamlit run app.py
"""

import streamlit as st
from router import route_query

st.set_page_config(page_title="Smart LLM Router", page_icon="🔀")

st.title("🔀 Smart LLM Router")
st.caption("Routes simple queries to a cheap model, complex ones to a powerful model.")

query = st.text_area("Ask something:", placeholder="e.g. What's the capital of France?")

if st.button("Ask", type="primary") and query.strip():
    with st.spinner("Classifying and routing..."):
        result = route_query(query)

    badge = "🟢 Small model" if result.classification == "small" else "🔴 Large model"
    st.markdown(f"**Routed to:** {badge} (`{result.model_used}`)")

    col1, col2, col3 = st.columns(3)
    col1.metric("Latency", f"{result.latency_seconds}s")
    col2.metric("Est. cost", f"${result.estimated_cost_usd:.5f}")
    col3.metric("Tokens", f"{result.input_tokens + result.output_tokens}")

    st.markdown("---")
    st.markdown(result.answer)

st.sidebar.header("About")
st.sidebar.write(
    "This router uses a cheap model to classify each query as SIMPLE or "
    "COMPLEX, then sends it to the appropriate model. Run `evaluate.py` "
    "to see aggregate cost/latency savings vs. always using the large model."
)
