"""Reading trades and computing positions (average-cost method)."""
import csv
from collections import defaultdict
from pathlib import Path

EPS = 1e-12


def load_trades(path):
    """Read trades from a CSV with columns date,coin,[side,]usd,price.

    Rows without a side column count as buys. Raises FileNotFoundError if the
    file does not exist.
    """
    with Path(path).open(newline="") as f:
        return [
            {
                "date": row["date"],
                "coin": row["coin"].lower(),
                "side": row.get("side") or "buy",
                "usd": float(row["usd"]),
                "price": float(row["price"]),
            }
            for row in csv.DictReader(f)
        ]


def summarize(trades):
    """Replay trades in order. Returns, per coin: invested (cost basis of the
    open position), qty, avg_price (None when closed) and realized PnL."""
    book = defaultdict(lambda: {"invested": 0.0, "qty": 0.0, "realized": 0.0})
    for t in trades:
        pos = book[t["coin"]]
        qty = t["usd"] / t["price"]
        if t["side"] == "buy":
            pos["invested"] += t["usd"]
            pos["qty"] += qty
        else:
            if qty > pos["qty"] + EPS:
                raise ValueError(f"sold more {t['coin']} than held")
            cost = qty * pos["invested"] / pos["qty"]
            pos["realized"] += t["usd"] - cost
            pos["invested"] -= cost
            pos["qty"] -= qty
    result = {}
    for coin, pos in book.items():
        open_qty = pos["qty"] if pos["qty"] > EPS else 0.0
        result[coin] = {
            "invested": pos["invested"] if open_qty else 0.0,
            "qty": open_qty,
            "avg_price": pos["invested"] / open_qty if open_qty else None,
            "realized": pos["realized"],
        }
    return result
