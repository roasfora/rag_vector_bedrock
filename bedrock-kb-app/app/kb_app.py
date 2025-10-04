# app/kb_app.py
import os
import sys
from pathlib import Path

# make local modules importable (so we can `from bedrock_kb import ...`)
HERE = Path(__file__).resolve()
sys.path.append(str(HERE.parent))

import streamlit as st
from dotenv import load_dotenv
from bedrock_kb import retrieve_and_generate

load_dotenv()

DEFAULT_KB_ID = os.getenv("BEDROCK_KB_ID", "")
# Tip: start with AI21 Jamba Mini (works without custom prompts).
DEFAULT_MODEL_ARN = os.getenv(
    "BEDROCK_MODEL_ARN",
    "arn:aws:bedrock:us-east-1::foundation-model/ai21.jamba-1-5-mini-v1:0",
)

st.set_page_config(page_title="Bedrock KB Q&A", page_icon="📚", layout="centered")
st.title("📚 Bedrock Knowledge Base — Q&A")

with st.sidebar:
    st.header("Settings")
    kb_id = st.text_input("Knowledge Base ID", value=DEFAULT_KB_ID, help="e.g., LVYSVRELSY")
    model_arn = st.text_input(
        "Model ARN",
        value=DEFAULT_MODEL_ARN,
        help="Copy exact ARN from your account (include :0). Nova Lite requires specific prompt placeholders."
    )
    top_k = st.slider("Top-K chunks", 1, 20, 8)
    temperature = st.slider("Temperature", 0.0, 1.0, 0.1, 0.05)
    max_tokens = st.slider("Max output tokens", 64, 2048, 600, 32)
    st.caption("Tip: Jamba Mini is cheap and easy; Nova Lite is good but stricter with prompts.")

query = st.text_area(
    "Ask a question about your document(s):",
    placeholder="e.g., Summarize Volkswagen’s financial results for Q4 2024.",
    height=120,
)

if st.button("Ask") and query.strip():
    if not kb_id:
        st.error("Please set a Knowledge Base ID in the sidebar.")
    else:
        with st.spinner("Retrieving and generating…"):
            try:
                resp = retrieve_and_generate(
                    question=query.strip(),
                    kb_id=kb_id,
                    model_arn=model_arn,
                    top_k=top_k,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                answer = (resp.get("output") or {}).get("text", "").strip()
                st.subheader("Answer")
                st.write(answer or "(No answer returned)")

                st.subheader("Citations")
                cits = resp.get("citations", [])
                if not cits:
                    st.caption("(No citations)")
                else:
                    for cit in cits:
                        for ref in cit.get("retrievedReferences", []):
                            loc = ref.get("location", {}) or {}
                            s3 = loc.get("s3Location", {}) or {}
                            uri = s3.get("uri") or str(loc)
                            page = (loc.get("metadata") or {}).get("page", "N/A")
                            snippet = ((ref.get("content") or {}).get("text") or "").replace("\n", " ")
                            st.markdown(f"- **{uri}**, page **{page}**")
                            if snippet:
                                st.code(snippet[:500])
            except Exception as e:
                st.error(f"Error: {e}")
