"""Tests for stock and document tools."""

from unittest.mock import MagicMock, patch

import pytest

from teilur.tools.stock_tools import (
    retrieve_historical_stock_price,
    retrieve_realtime_stock_price,
)


class TestRealtimeStockPrice:
    @patch("teilur.tools.stock_tools.yf.Ticker")
    def test_returns_price_data(self, mock_ticker_cls):
        mock_ticker = MagicMock()
        mock_ticker.info = {
            "currentPrice": 185.50,
            "previousClose": 184.00,
            "dayHigh": 186.00,
            "dayLow": 183.50,
            "fiftyTwoWeekHigh": 200.00,
            "fiftyTwoWeekLow": 100.00,
            "marketCap": 1_900_000_000_000,
            "volume": 50_000_000,
        }
        mock_ticker_cls.return_value = mock_ticker

        result = retrieve_realtime_stock_price.invoke({"ticker": "AMZN"})

        assert "AMZN" in result
        assert "$185.50" in result
        assert "1,900,000,000,000" in result

    @patch("teilur.tools.stock_tools.yf.Ticker")
    def test_missing_price_returns_error(self, mock_ticker_cls):
        mock_ticker = MagicMock()
        mock_ticker.info = {}
        mock_ticker_cls.return_value = mock_ticker

        result = retrieve_realtime_stock_price.invoke({"ticker": "INVALID"})
        assert "Could not retrieve" in result


class TestHistoricalStockPrice:
    @patch("teilur.tools.stock_tools.yf.Ticker")
    def test_returns_historical_data(self, mock_ticker_cls):
        import pandas as pd

        mock_ticker = MagicMock()
        dates = pd.date_range("2024-01-01", periods=3, freq="D")
        mock_ticker.history.return_value = pd.DataFrame(
            {
                "Open": [150.0, 151.0, 152.0],
                "High": [155.0, 156.0, 157.0],
                "Low": [149.0, 150.0, 151.0],
                "Close": [154.0, 155.0, 156.0],
                "Volume": [1000000, 1100000, 1200000],
            },
            index=dates,
        )
        mock_ticker_cls.return_value = mock_ticker

        result = retrieve_historical_stock_price.invoke(
            {"ticker": "AMZN", "period": "5d", "interval": "1d"}
        )

        assert "AMZN" in result
        assert "2024-01-01" in result
        assert "154.00" in result

    @patch("teilur.tools.stock_tools.yf.Ticker")
    def test_empty_history(self, mock_ticker_cls):
        import pandas as pd

        mock_ticker = MagicMock()
        mock_ticker.history.return_value = pd.DataFrame()
        mock_ticker_cls.return_value = mock_ticker

        result = retrieve_historical_stock_price.invoke(
            {"ticker": "INVALID", "period": "1mo", "interval": "1d"}
        )
        assert "No historical data" in result
