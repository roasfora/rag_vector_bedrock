# 📚 Bedrock KB Q&A (Streamlit)

A simple Streamlit app that queries an **Amazon Bedrock Knowledge Base** (RAG — Retrieval Augmented Generation) using the `retrieve_and_generate` API.  
This project demonstrates how to connect an AWS Bedrock Knowledge Base, ask natural language questions, and get **cited answers** directly from your enterprise documents.

---

## 🚀 Features
- Query **Amazon Bedrock Knowledge Bases** directly from a Streamlit UI.
- Supports **retrieval + generation** with multiple foundation models (Nova Lite, AI21 Jamba, etc.).
- Interactive **sidebar controls** for:
  - Knowledge Base ID  
  - Model ARN  
  - Top-K retrieved chunks  
  - Generation parameters (temperature, max tokens)  
- Returns **answers + citations** from your S3 documents.
- Modular Python design (`app/bedrock_kb.py` handles KB calls, `app/kb_app.py` handles UI).

---

## 📂 Project Structure
```
bedrock-kb-app/
│
├── app/
│   ├── kb_app.py         # Streamlit UI
│   ├── bedrock_kb.py     # Bedrock KB client logic
│   └── __init__.py
│
├── .env.example          # Example env vars
├── requirements.txt      # Python deps
├── README.md             # This file
└── test_kb.py            # CLI test script (query KB from terminal)
```

---

## 🔑 Prerequisites
1. **AWS Account** with access to Amazon Bedrock and a Knowledge Base created + synced.  
   - Upload documents (e.g. PDF) into an S3 bucket and connect to a KB.
   - Note your **Knowledge Base ID** (e.g., `LVYSVRELSY`).  

2. **AWS CLI** configured:
   ```bash
   aws configure sso --profile bedrock-dev
   ```
   or set your default AWS credentials.

3. **Model access enabled** (e.g. Amazon Nova Lite or AI21 Jamba 1.5 Mini).  
   > Jamba Mini is cheaper and works without custom prompt templates.

4. **Python 3.9+** installed.

---

## ⚙️ Setup

```bash
# Clone your repo
git clone git@github.com:yourname/bedrock-kb-app.git
cd bedrock-kb-app

# Create virtual environment
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\activate
# mac/linux
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy env file
cp .env.example .env
```

Fill in `.env`:
```ini
AWS_PROFILE=bedrock-dev
AWS_REGION=us-east-1
BEDROCK_KB_ID=LVYSVRELSY
# Try with Jamba Mini first (cheaper, less strict)
BEDROCK_MODEL_ARN=arn:aws:bedrock:us-east-1::foundation-model/ai21.jamba-1-5-mini-v1:0
```

---

## ▶️ Run

### Local (Streamlit UI)
```bash
streamlit run app/kb_app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser.

### CLI Test
Quick test without UI:
```bash
python test_kb.py "Summarize the artificial intelligence strategy"
```

---

## 💡 Example Query
Ask:
```
Summarize Volkswagen’s financial results for Q4 2024.
```

App returns:
- Concise answer
- Citations with **S3 paths + page numbers**

---

## 📊 Data Source
This demo uses the **Volkswagen Group Annual Report 2024** as a test dataset, available at:  
🔗 [https://www.volkswagen-group.com/en/annual-report-and-full-year-results-2024-19005](https://www.volkswagen-group.com/en/annual-report-and-full-year-results-2024-19005)

---

## 🏗️ Next Steps
- Deploy to AWS (e.g., ECS, App Runner, Lambda + API Gateway).
- Add **AuthN/AuthZ** (Cognito, IAM roles).
- Extend with multiple KBs and reranking models (Cohere Rerank v3.5).
- Add CI/CD pipeline (GitHub Actions → AWS).

---

## 📜 License
For educational/demo purposes. Data © Volkswagen Group (see official source above).
