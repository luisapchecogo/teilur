"""LangGraph ReAct agent with Bedrock Claude and finance tools."""

import os

from langchain_aws import ChatBedrockConverse
from langgraph.prebuilt import create_react_agent

from teilur.tools.document_tool import retrieve_amazon_financial_docs
from teilur.tools.stock_tools import (
    retrieve_historical_stock_price,
    retrieve_realtime_stock_price,
)

SYSTEM_PROMPT = (
    "You are a helpful financial analyst assistant. You have access to tools for:\n"
    "1. Getting real-time stock prices and metrics\n"
    "2. Getting historical stock price data (OHLCV)\n"
    "3. Searching Amazon's financial documents (annual reports, earnings releases)\n\n"
    "Use the appropriate tools to answer user questions accurately. "
    "When presenting financial data, be precise with numbers and cite your sources. "
    "If a question requires multiple tools, use them in sequence to build a complete answer."
)

_region = os.environ.get("AWS_REGION", "us-east-1")
_model_id = os.environ.get("BEDROCK_MODEL_ID", "us.anthropic.claude-sonnet-4-20250514")

llm = ChatBedrockConverse(
    region_name=_region,
    model=_model_id,
    temperature=0,
    max_tokens=4096,
)

tools = [
    retrieve_realtime_stock_price,
    retrieve_historical_stock_price,
    retrieve_amazon_financial_docs,
]

agent = create_react_agent(
    llm,
    tools,
    prompt=SYSTEM_PROMPT,
)
