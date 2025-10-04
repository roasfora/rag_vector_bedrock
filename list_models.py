# list_models.py
import os, boto3, json
from dotenv import load_dotenv
load_dotenv()

region = os.getenv("AWS_REGION", "us-east-1")
profile = os.getenv("AWS_PROFILE")
session = boto3.Session(profile_name=profile) if profile else boto3.Session()
bedrock = session.client("bedrock", region_name=region)

resp = bedrock.list_foundation_models(byInferenceType="ON_DEMAND")
rows = []
for m in resp.get("modelSummaries", []):
    rows.append({
        "provider": m.get("providerName"),
        "modelId": m.get("modelId"),
        "modelArn": m.get("modelArn"),
        "status": m.get("modelLifecycle",{}).get("status"),
        "modality": m.get("inputModalities"),
    })

print(json.dumps(rows, indent=2))
