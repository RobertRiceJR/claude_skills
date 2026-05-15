"""
Streamlit prototype UI: two-panel view of the Lucene → Claude RAG pipeline.

The left panel shows what Whoosh (Lucene-equivalent) retrieved from your vault.
The right panel shows Claude's answer grounded in those notes.
Seeing both panels at once is the learning payoff — retrieval and generation are distinct.

Run:
    streamlit run vault_ui.py
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import anthropic
import streamlit as st
from dotenv import load_dotenv

from vault_agent import ask_claude
from vault_search import search

load_dotenv()

st.set_page_config(
    page_title="Vault Agent",
    page_icon="🗂️",
    layout="wide",
)

st.title("Vault Agent")
st.caption("Obsidian vault → Whoosh/Lucene index → Claude RAG pipeline")
st.divider()

query = st.text_input(
    "Ask your vault a question",
    placeholder="e.g. What do we know about the onboarding process?",
)
top_n = st.slider("Max notes to retrieve", min_value=1, max_value=10, value=5)

if st.button("Search & Ask Claude", type="primary") and query.strip():
    with st.spinner("Searching vault..."):
        try:
            hits = search(query.strip(), top_n=top_n)
        except FileNotFoundError as e:
            st.error(f"Index not ready: {e}")
            st.stop()

    col_hits, col_answer = st.columns([2, 3], gap="large")

    with col_hits:
        st.subheader(f"Vault Hits ({len(hits)} retrieved)")
        st.caption("What the Lucene/Whoosh index returned — ranked by BM25 relevance")
        if not hits:
            st.info("No matching notes found. Try a different query or rebuild the index.")
        for h in hits:
            with st.container(border=True):
                st.markdown(f"**{h['title']}**")
                st.caption(f"Score: `{h['score']}` | `{h['file_path']}`")
                st.text(h["content_snippet"][:300])

    with col_answer:
        st.subheader("Claude's Answer")
        st.caption("Grounded in the retrieved notes above — not general knowledge")
        key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
        if not key:
            st.error("ANTHROPIC_API_KEY not found. Add it to your .env file and restart.")
        else:
            with st.spinner("Asking Claude..."):
                try:
                    client = anthropic.Anthropic(api_key=key)
                    answer = ask_claude(query.strip(), hits, client)
                    st.markdown(answer)
                    if hits:
                        st.divider()
                        sources = ", ".join(f'"{h["title"]}"' for h in hits)
                        st.caption(f"Sources used: {sources}")
                except anthropic.AuthenticationError:
                    st.error("Invalid API key. Check your .env file.")
                except anthropic.APIConnectionError:
                    st.error("Cannot reach Anthropic API. Check your internet connection.")
                except Exception as e:
                    st.error(f"Error: {e}")
