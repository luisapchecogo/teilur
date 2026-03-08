# Teilur

AI agent for querying real-time/historical stock prices and Amazon financial documents, deployed on AWS Bedrock AgentCore.

## Architecture

- **FastAPI** container serving on port 8080 (`/ping` + `/invocations`)
- **LangGraph ReAct agent** with Claude Sonnet via Bedrock
- **Tools**: yfinance (stock prices) + FAISS RAG (Amazon financial PDFs)
- **Observability**: Langfuse tracing
- **Infra**: Terraform (ECR, AgentCore, Cognito, IAM)

## Quick Start

See **[SET_UP.md](SET_UP.md)** for the full step-by-step setup guide covering:

1. Installing dependencies
2. Configuring environment variables
3. Building the RAG knowledge base
4. Running locally
5. Deploying to AWS (Terraform + Docker)
6. Creating Cognito test users
7. Testing the deployed agent via the demo notebook
8. Verifying Langfuse traces
9. Troubleshooting common issues

## API

### GET /ping
Health check. No auth required.

### POST /invocations
Agent invocation endpoint. Streams responses via SSE.

**Request:**
```json
{"prompt": "What is Amazon's current stock price?", "session_id": "optional-session-id"}
```

**Response (SSE):**
```
data: {"token": "Amazon"}
data: {"token": "'s current"}
data: {"token": " stock price is..."}
data: [DONE]
```

## Demo

The **[demo notebook](notebooks/demo.ipynb)** shows how to invoke the deployed agent with 5 example queries:

1. Real-time stock price and market cap
2. Historical stock data with weekly intervals
3. Financial document retrieval (revenue, net income)
4. Combined stock + document analysis (valuation)
5. AWS segment analysis + current price

It uses `boto3` to call `invoke_agent_runtime()` directly. Update the `AGENT_RUNTIME_ARN` in the first cell with your runtime ARN from `terraform output`.

## Testing

```bash
PYTHONPATH=src pytest tests/ -v
```

## Project Structure

```
teilur/
├── src/teilur/          # Application source code
│   ├── main.py          # FastAPI app (POST /invocations + GET /ping)
│   ├── agent.py         # LangGraph ReAct agent
│   ├── tools/           # yfinance + RAG retrieval tools
│   ├── rag/             # FAISS index ingestion and retrieval
│   ├── auth/            # Cognito JWT validation
│   └── observability/   # Langfuse callback handler
├── terraform/           # AWS infrastructure (ECR, AgentCore, Cognito, IAM)
├── scripts/             # PDF download, index build, Docker build/push
├── notebooks/           # Demo notebook with 5 test queries
├── tests/               # Unit tests
├── Dockerfile           # ARM64 container for AgentCore
└── SET_UP.md            # Detailed setup instructions
```
