# app/bedrock_kb.py
import os
import boto3
from typing import Optional, Dict, Any

def _session() -> boto3.Session:
    profile = os.getenv("AWS_PROFILE")
    return boto3.Session(profile_name=profile) if profile else boto3.Session()

def _client() -> boto3.client:
    region = os.getenv("AWS_REGION", "us-east-1")
    return _session().client("bedrock-agent-runtime", region_name=region)

def retrieve_and_generate(
    question: str,
    kb_id: str,
    model_arn: str,
    top_k: int = 8,
    temperature: float = 0.1,
    max_tokens: int = 600,
    session_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Call Bedrock KB RAG. If the model is Nova Lite, we must pass prompt templates with
    the required placeholders. For AI21 Jamba Mini we can keep it minimal.
    """
    client = _client()

    is_ai21 = "/ai21." in model_arn
    is_nova = "/amazon.nova-lite-v1" in model_arn

    base_cfg: Dict[str, Any] = {
        "type": "KNOWLEDGE_BASE",
        "knowledgeBaseConfiguration": {
            "knowledgeBaseId": kb_id,
            "modelArn": model_arn,
            "retrievalConfiguration": {
                "vectorSearchConfiguration": {"numberOfResults": int(top_k)}
            },
        },
    }

    if is_nova:
        # Required placeholders for Nova Lite KB:
        # Orchestration: $query$, $conversation_history$, $output_format_instructions$
        # Generation:    $query$, $search_results$
        orchestration_prompt = (
            "You orchestrate a RAG pipeline.\n\n"
            "Conversation so far:\n$conversation_history$\n\n"
            "User question:\n$query$\n\n"
            "$output_format_instructions$\n\n"
            "Produce a brief plan (1–2 sentences) describing what information from the "
            "retrieved passages should be passed to the generator to answer the user."
        )
        generation_prompt = (
            "You are a careful assistant. Use ONLY the provided context to answer. "
            "If the answer is not present in the context, say you don't know.\n\n"
            "Question:\n$query$\n\n"
            "Context (retrieved passages):\n$search_results$\n\n"
            "Return a concise answer first, then bullet citations with S3 path and page numbers."
        )

        base_cfg["knowledgeBaseConfiguration"]["orchestrationConfiguration"] = {
            "promptTemplate": {"textPromptTemplate": orchestration_prompt}
        }
        base_cfg["knowledgeBaseConfiguration"]["generationConfiguration"] = {
            "promptTemplate": {"textPromptTemplate": generation_prompt},
            "inferenceConfig": {
                "textInferenceConfig": {
                    "temperature": float(temperature),
                    "maxTokens": int(max_tokens),
                }
            },
        }
    else:
        # Most other models (e.g., AI21 Jamba 1.5 Mini) don't require custom prompts.
        base_cfg["knowledgeBaseConfiguration"]["generationConfiguration"] = {
            "inferenceConfig": {
                "textInferenceConfig": {
                    "temperature": float(temperature),
                    "maxTokens": int(max_tokens),
                }
            }
        }

    kwargs: Dict[str, Any] = {
        "input": {"text": question},
        "retrieveAndGenerateConfiguration": base_cfg,
    }
    if session_id:
        kwargs["sessionId"] = session_id

    return client.retrieve_and_generate(**kwargs)
