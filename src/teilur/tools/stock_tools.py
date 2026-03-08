import yfinance as yf
from langchain_core.tools import tool


@tool
def retrieve_realtime_stock_price(ticker: str) -> str:
    """Get the current real-time stock price and key metrics for a given ticker symbol.

    Args:
        ticker: Stock ticker symbol (e.g. 'AMZN', 'AAPL', 'GOOGL').

    Returns:
        Current price, market cap, day high/low, 52-week range, and volume.
    """
    stock = yf.Ticker(ticker)
    info = stock.info

    current_price = info.get("currentPrice") or info.get("regularMarketPrice")
    if current_price is None:
        return f"Could not retrieve real-time price for ticker '{ticker}'. Verify the symbol."

    fields = {
        "Ticker": ticker.upper(),
        "Current Price": f"${current_price:,.2f}",
        "Previous Close": info.get("previousClose"),
        "Day High": info.get("dayHigh"),
        "Day Low": info.get("dayLow"),
        "52-Week High": info.get("fiftyTwoWeekHigh"),
        "52-Week Low": info.get("fiftyTwoWeekLow"),
        "Market Cap": info.get("marketCap"),
        "Volume": info.get("volume"),
    }

    lines = []
    for key, val in fields.items():
        if val is not None:
            if isinstance(val, (int, float)) and key in ("Market Cap", "Volume"):
                val = f"{val:,.0f}"
            elif isinstance(val, float) and key != "Current Price":
                val = f"${val:,.2f}"
            lines.append(f"{key}: {val}")

    return "\n".join(lines)


@tool
def retrieve_historical_stock_price(
    ticker: str,
    period: str = "1mo",
    interval: str = "1d",
) -> str:
    """Get historical OHLCV stock price data for a given ticker.

    Args:
        ticker: Stock ticker symbol (e.g. 'AMZN', 'AAPL').
        period: Data period — 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max.
        interval: Data interval — 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo.

    Returns:
        Table of Date, Open, High, Low, Close, Volume data.
    """
    stock = yf.Ticker(ticker)
    hist = stock.history(period=period, interval=interval)

    if hist.empty:
        return f"No historical data found for '{ticker}' with period={period}, interval={interval}."

    lines = [f"Historical prices for {ticker.upper()} (period={period}, interval={interval}):"]
    lines.append(f"{'Date':<12} {'Open':>10} {'High':>10} {'Low':>10} {'Close':>10} {'Volume':>12}")
    lines.append("-" * 68)

    for date, row in hist.iterrows():
        date_str = date.strftime("%Y-%m-%d")
        lines.append(
            f"{date_str:<12} {row['Open']:>10.2f} {row['High']:>10.2f} "
            f"{row['Low']:>10.2f} {row['Close']:>10.2f} {row['Volume']:>12,.0f}"
        )

    return "\n".join(lines)
