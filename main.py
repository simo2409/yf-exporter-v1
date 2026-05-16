import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
import pandas as pd
import yfinance as yf

matplotlib.use("Agg")  # non-interactive backend

import mplfinance as mpf  # noqa: E402


def load_config(path: Path = Path("config.json")) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def parse_ticker_config(raw, defaults: dict) -> dict:
    """Normalize a ticker entry into a dict with symbol, period and interval."""
    if isinstance(raw, str):
        symbol = raw
        days = defaults.get("days", 7)
        interval = defaults.get("interval", "1d")
    elif isinstance(raw, dict):
        symbol = raw["symbol"]
        days = raw.get("days", defaults.get("days", 7))
        interval = raw.get("interval", defaults.get("interval", "1d"))
    else:
        raise ValueError(f"Invalid ticker config: {raw}")

    return {
        "symbol": symbol.upper(),
        "period": f"{days}d",
        "interval": interval,
    }


def fetch_ticker_data(ticker: str, period: str, interval: str) -> list[dict]:
    """Fetch OHLCV data for the given ticker, period and interval from Yahoo Finance."""
    t = yf.Ticker(ticker)
    hist = t.history(period=period, interval=interval)

    if hist.empty:
        raise ValueError(
            f"No data found for ticker '{ticker}' (period={period}, interval={interval})"
        )

    records = []
    for date, row in hist.iterrows():
        records.append(
            {
                "date": date.isoformat()
                if hasattr(date, "isoformat")
                else str(date),
                "open": round(float(row["Open"]), 4),
                "high": round(float(row["High"]), 4),
                "low": round(float(row["Low"]), 4),
                "close": round(float(row["Close"]), 4),
                "volume": int(row["Volume"]),
            }
        )
    return records


def export_to_json(data: dict, output_path: Path) -> None:
    """Write the data dictionary to a JSON file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def export_candlestick_png(
    symbol: str,
    data: list[dict],
    output_path: Path,
    width_px: int = 800,
    height_px: int = 600,
) -> None:
    """Generate a candlestick PNG using mplfinance."""
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"])
    df.set_index("date", inplace=True)
    df.rename(
        columns={
            "open": "Open",
            "high": "High",
            "low": "Low",
            "close": "Close",
            "volume": "Volume",
        },
        inplace=True,
    )

    mc = mpf.make_marketcolors(
        up="#98C379",
        down="#E06C75",
        wick={"up": "#98C379", "down": "#E06C75"},
        edge={"up": "#98C379", "down": "#E06C75"},
        volume={"up": "#98C379", "down": "#E06C75"},
    )
    s = mpf.make_mpf_style(
        marketcolors=mc,
        figcolor="#282C34",
        facecolor="#282C34",
        edgecolor="#ABB2BF",
        rc={
            "text.color": "#ABB2BF",
            "axes.labelcolor": "#ABB2BF",
            "xtick.color": "#ABB2BF",
            "ytick.color": "#ABB2BF",
            "axes.edgecolor": "#3E4451",
            "grid.color": "#3E4451",
        },
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    dpi = 100
    figsize = (width_px / dpi, height_px / dpi)

    mpf.plot(
        df,
        type="candle",
        style=s,
        title=symbol,
        ylabel="Price",
        volume=True,
        figsize=figsize,
        savefig=dict(
            fname=str(output_path),
            dpi=dpi,
            facecolor="#282C34",
        ),
    )


def main():
    parser = argparse.ArgumentParser(
        description="Fetch Yahoo Finance data and export JSON/PNG charts."
    )
    parser.add_argument(
        "ticker",
        nargs="*",
        help="One or more ticker symbols to process. If omitted, uses config.json.",
    )
    args = parser.parse_args()

    config = load_config()

    if args.ticker:
        raw_tickers = [{"symbol": t} for t in args.ticker]
    else:
        raw_tickers = config.get("tickers", [])

    if not raw_tickers:
        print("No tickers found in config.json")
        return

    defaults = config.get("defaults", {})
    output_folder = Path(config.get("output_folder", "./data"))
    outputs = config.get("outputs", {})
    json_enabled = outputs.get("json", True)
    png_enabled = outputs.get("png", True)

    for raw in raw_tickers:
        try:
            cfg = parse_ticker_config(raw, defaults)
            data = fetch_ticker_data(cfg["symbol"], cfg["period"], cfg["interval"])

            saved = []

            if json_enabled:
                payload = {
                    "exported_at": datetime.now(timezone.utc).isoformat(),
                    "symbol": cfg["symbol"],
                    "period": cfg["period"],
                    "interval": cfg["interval"],
                    "count": len(data),
                    "data": data,
                }
                json_path = output_folder / f"{cfg['symbol']}.json"
                export_to_json(payload, json_path)
                saved.append(f"json={json_path.name}")

            if png_enabled:
                png_path = output_folder / f"{cfg['symbol']}.png"
                export_candlestick_png(
                    cfg["symbol"], data, png_path, width_px=800, height_px=600
                )
                saved.append(f"png={png_path.name}")

            print(
                f"✓ {cfg['symbol']}: {len(data)} samples saved "
                f"({', '.join(saved)})"
            )
        except Exception as exc:
            symbol = (
                raw.get("symbol", str(raw))
                if isinstance(raw, dict)
                else str(raw)
            )
            print(f"✗ {symbol.upper()}: {exc}")


if __name__ == "__main__":
    main()
