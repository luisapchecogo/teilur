# Teilur - Setup Guide

Step-by-step instructions to set up, run locally, deploy to AWS, and test the Teilur financial AI agent.

## Prerequisites

- **AWS Account** with an IAM user that has admin or sufficient permissions
- **AWS CLI** installed and configured (`aws configure`)
- **Python 3.12+**
- **Docker Desktop** (for building ARM64 container images)
- **Terraform >= 1.5**
- **Langfuse account** (free tier at https://cloud.langfuse.com)

### AWS Bedrock Model Access

Before starting, enable the following models in the AWS Console:

1. Go to **AWS Console > Amazon Bedrock > Model access**
2. Request access to:
   - **Anthropic Claude Sonnet** (`us.anthropic.claude-sonnet-4-20250514-v1:0`)
   - **Amazon Titan Text Embeddings V2** (`amazon.titan-embed-text-v2:0`)
3. Wait for access to be granted (usually instant)

---

## 1. Install Dependencies

```bash
cd teilur
pip install -e ".[dev]"
```

This installs all runtime and development dependencies including FastAPI, LangGraph, yfinance, FAISS, and testing tools.

---

## 2. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your actual values:

```env
# AWS (from `aws configure` or IAM console)
AWS_REGION=us-east-1

# Cognito (filled after Terraform deploy, or manually if creating via console)
COGNITO_USER_POOL_ID=us-east-1_XXXXXXXXX
COGNITO_APP_CLIENT_ID=xxxxxxxxxxxxxxxxxxxxxxxxxx

# Langfuse (from your Langfuse dashboard > Settings > API Keys)
LANGFUSE_PUBLIC_KEY=pk-lf-xxxxxxxx
LANGFUSE_SECRET_KEY=sk-lf-xxxxxxxx
LANGFUSE_HOST=https://us.cloud.langfuse.com

# Bedrock
BEDROCK_MODEL_ID=us.anthropic.claude-sonnet-4-20250514-v1:0
BEDROCK_EMBEDDING_MODEL_ID=amazon.titan-embed-text-v2:0
```

> **Note**: AWS credentials (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`) should be set via `aws configure`, not in the `.env` file. Never commit credentials to version control.

---

## 3. Build the RAG Knowledge Base

### 3.1 Download Amazon Financial PDFs

```bash
python scripts/download_pdfs.py
```

This downloads 3 PDFs to `data/pdfs/`:
- Amazon 2023 Annual Report
- Amazon Q2 2024 Earnings Release
- Amazon Q3 2024 Earnings Release

### 3.2 Build the FAISS Vector Index

```bash
PYTHONPATH=src python scripts/build_index.py
```

This uses Bedrock Titan Embed V2 to create embeddings and saves the FAISS index to `data/faiss_index/`. Requires valid AWS credentials with Bedrock access.

---

## 4. Run Locally

```bash
PYTHONPATH=src uvicorn teilur.main:app --port 8080
```

### Test the health endpoint

```bash
curl http://localhost:8080/ping
```

Expected response:
```json
{"status": "Healthy", "time_of_last_update": 1709900000}
```

### Test the agent endpoint

```bash
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is Amazon current stock price?", "session_id": "test"}'
```

This will return an SSE stream with the agent's response.

---

## 5. Run Tests

```bash
PYTHONPATH=src pytest tests/ -v
```

All tests use mocks and don't require AWS credentials.

---

## 6. Deploy to AWS

### 6.1 Deploy Infrastructure with Terraform

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars` with your Langfuse keys:

```hcl
aws_region          = "us-east-1"
project_name        = "teilur"
image_tag           = "latest"
langfuse_public_key = "pk-lf-your-key"
langfuse_secret_key = "sk-lf-your-key"
langfuse_host       = "https://us.cloud.langfuse.com"
```

Then deploy:

```bash
terraform init
terraform apply
```

Save the outputs — you'll need them:

```bash
terraform output
```

This creates:
- **ECR repository** for the Docker image
- **IAM role** with Bedrock, ECR, CloudWatch, and AgentCore permissions
- **Cognito User Pool** with email sign-up and a public app client (no secret)
- **AgentCore Gateway** (MCP protocol)
- **AgentCore Runtime** pointing to the ECR image

### 6.2 Build and Push Docker Image

Make sure Docker Desktop is running, then:

```bash
cd ..

# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin $(aws sts get-caller-identity --query Account --output text).dkr.ecr.us-east-1.amazonaws.com

# Build for ARM64 (AgentCore uses Graviton)
docker build --platform linux/arm64 -t teilur:latest .

# Tag and push
ECR_URL=$(cd terraform && terraform output -raw ecr_repository_url)
docker tag teilur:latest $ECR_URL:latest
docker push $ECR_URL:latest
```

### 6.3 Update the Runtime (if needed)

After pushing a new image, the AgentCore runtime may need to be refreshed:

```bash
cd terraform
terraform apply
```

---

## 7. Create a Test User in Cognito

The Terraform-created Cognito pool needs a user:

```bash
# Get values from terraform output
POOL_ID=$(cd terraform && terraform output -raw cognito_user_pool_id)

# Create user
aws cognito-idp admin-create-user \
  --user-pool-id "$POOL_ID" \
  --username test@test.com \
  --temporary-password "Test.test1" \
  --message-action SUPPRESS

# Set permanent password
aws cognito-idp admin-set-user-password \
  --user-pool-id "$POOL_ID" \
  --username test@test.com \
  --password "Test.test1" \
  --permanent
```

---

## 8. Test the Deployed Agent

### 8.1 Add InvokeAgentRuntime Permission

Your IAM user needs permission to invoke the runtime:

```bash
aws iam put-user-policy \
  --user-name <YOUR_IAM_USERNAME> \
  --policy-name invoke-agentcore \
  --policy-document '{
    "Version": "2012-10-17",
    "Statement": [{
      "Effect": "Allow",
      "Action": "bedrock-agentcore:InvokeAgentRuntime",
      "Resource": "arn:aws:bedrock-agentcore:us-east-1:'$(aws sts get-caller-identity --query Account --output text)':runtime/*"
    }]
  }'
```

### 8.2 Run the Demo Notebook

1. Open `notebooks/demo.ipynb`
2. Update the `AGENT_RUNTIME_ARN` in the first cell with your runtime ARN:
   ```
   arn:aws:bedrock-agentcore:us-east-1:<ACCOUNT_ID>:runtime/<RUNTIME_ID>
   ```
   Get the runtime ID from `terraform output agentcore_runtime_id`.
3. Run all cells — 5 queries will invoke the deployed agent

### 8.3 Quick Test via Python Script

```python
import boto3
import json

client = boto3.client("bedrock-agentcore", region_name="us-east-1")

response = client.invoke_agent_runtime(
    agentRuntimeArn="arn:aws:bedrock-agentcore:us-east-1:<ACCOUNT_ID>:runtime/<RUNTIME_ID>",
    runtimeSessionId="test",
    payload=json.dumps({"prompt": "What is Amazon's current stock price?"}).encode(),
)

raw = response["response"].read().decode("utf-8")
print(raw)
```

---

## 9. Verify Langfuse Traces

1. Go to your Langfuse dashboard (https://us.cloud.langfuse.com)
2. Navigate to **Traces**
3. You should see traces for each query with:
   - Tool calls (stock price lookups, document retrieval)
   - Token usage per step
   - Latency breakdown
   - Session grouping by `session_id`

---

## Troubleshooting

### "The provided model identifier is invalid"
Your Bedrock model ID is wrong. Check the exact ID in AWS Console > Bedrock > Model access. Use the cross-region inference profile format: `us.anthropic.claude-sonnet-4-20250514-v1:0`.

### "COGNITO_USER_POOL_ID is empty" / double `//` in JWKS URL
The `.env` file isn't being loaded. Make sure `python-dotenv` is installed and the `.env` file exists in the project root.

### Docker build fails with "README.md not found"
The Dockerfile copies `README.md` — make sure it exists in the project root.

### Docker build fails on `COPY data/faiss_index/`
You need to build the FAISS index first (Step 3). If you want to skip it temporarily, run `touch data/faiss_index/.keep`.

### AgentCore runtime returns 502
Check CloudWatch logs:
```bash
aws logs tail "/aws/bedrock-agentcore/runtimes/<RUNTIME_ID>" --region us-east-1 --since 1h
```

Common causes:
- Container listening on wrong port (must be **8080**)
- FAISS index missing or corrupted
- Missing environment variables

### "Role validation failed" during Terraform apply
The IAM trust policy must include `bedrock-agentcore.amazonaws.com` as a service principal. If you just updated it, wait 10-15 seconds for IAM propagation and retry.

### Cognito "SECRET_HASH was not received"
Your app client was created with a client secret. The Terraform config creates clients without secrets (`generate_secret = false`). Either use the Terraform-created client or create a new one in the console as a **Public client**.

---

## Cleanup

To destroy all AWS resources:

```bash
cd terraform
terraform destroy
```

This removes the ECR repository, AgentCore runtime/gateway, Cognito pool, and IAM role. Your local files and FAISS index are unaffected.
