# test_kb.py
import os
import sys
import json
import boto3
from dotenv import load_dotenv
from typing import Dict, Any

# Load .env
load_dotenv()

AWS_PROFILE = os.getenv("AWS_PROFILE")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
KB_ID = os.getenv("BEDROCK_KB_ID", "")
MODEL_ARN = os.getenv(
    "BEDROCK_MODEL_ARN",
    "arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-lite-v1",
)

TOP_K = int(os.getenv("TOP_K", "8"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.1"))
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "600"))

def _session():
    return boto3.Session(profile_name=AWS_PROFILE) if AWS_PROFILE else boto3.Session()

def _client():
    return _session().client("bedrock-agent-runtime", region_name=AWS_REGION)

def call_kb(question: str) -> Dict[str, Any]:
    # Orchestration prompt MUST include:
    #   $query$, $conversation_history$, $output_format_instructions$
    orchestration_prompt = (
        "You orchestrate a RAG pipeline.\n\n"
        "Conversation so far:\n$conversation_history$\n\n"
        "User question:\n$query$\n\n"
        "$output_format_instructions$\n\n"
        "Produce a brief plan (1–2 sentences) describing what information from the retrieved passages "
        "should be passed to the generator to answer the user."
    )

    # Generation prompt MUST include:
    #   $search_results$ (retrieved chunks) and usually $query$
    generation_prompt = (
        "You are a careful assistant. Use ONLY the provided context to answer. "
        "If the answer is not present in the context, say you don't know.\n\n"
        "Question:\n$query$\n\n"
        "Context (retrieved passages):\n$search_results$\n\n"
        "Return a concise answer first, then bullet citations with S3 path and page numbers."
    )

    req = {
        "input": {"text": question},
        "retrieveAndGenerateConfiguration": {
            "type": "KNOWLEDGE_BASE",
            "knowledgeBaseConfiguration": {
                "knowledgeBaseId": KB_ID,
                "modelArn": MODEL_ARN,
                "retrievalConfiguration": {
                    "vectorSearchConfiguration": {"numberOfResults": TOP_K}
                },
                "orchestrationConfiguration": {
                    "promptTemplate": {"textPromptTemplate": orchestration_prompt}
                },
                "generationConfiguration": {
                    "promptTemplate": {"textPromptTemplate": generation_prompt},
                    "inferenceConfig": {
                        "textInferenceConfig": {
                            "temperature": TEMPERATURE,
                            "maxTokens": MAX_TOKENS,
                        }
                    },
                },
            },
        },
    }

    return _client().retrieve_and_generate(**req)

def pretty_print(resp: Dict[str, Any]) -> None:
    print("\n=== ANSWER ===\n")
    print(((resp.get("output") or {}).get("text") or "").strip() or "(no answer)")

    print("\n=== CITATIONS ===")
    cits = resp.get("citations") or []
    if not cits:
        print("(none)")
        return
    for cit in cits:
        for ref in cit.get("retrievedReferences", []) or []:
            loc = ref.get("location", {}) or {}
            s3 = loc.get("s3Location", {}) or {}
            uri = s3.get("uri") or str(loc)
            page = (loc.get("metadata") or {}).get("page", "N/A")
            snippet = ((ref.get("content") or {}).get("text") or "").replace("\n", " ")
            print(f"- {uri} | page {page}")
            if snippet:
                print(f"  snippet: {snippet[:300]}...")

if __name__ == "__main__":
    q = " ".join(sys.argv[1:]).strip() or "Summarize the artificial intelligence strategy"
    if not KB_ID:
        print("ERROR: set BEDROCK_KB_ID in your .env (e.g., LVYSVRELSY).")
        sys.exit(1)
    try:
        resp = call_kb(q)
        pretty_print(resp)
    except Exception as e:
        print(f"\n[ERROR] {e}\n")
