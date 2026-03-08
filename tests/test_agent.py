"""Tests for the LangGraph agent setup."""

from unittest.mock import patch


def test_agent_has_tools():
    """Test that agent is configured with expected tools."""
    with patch("teilur.agent.ChatBedrockConverse"):
        from teilur.agent import tools

        tool_names = [t.name for t in tools]
        assert "retrieve_realtime_stock_price" in tool_names
        assert "retrieve_historical_stock_price" in tool_names
        assert "retrieve_amazon_financial_docs" in tool_names
