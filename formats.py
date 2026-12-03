"""Output formats. To add a new one, write a function with the same signature
as format_telegram and register it in FORMATTERS."""
from datetime import date


def _usd(n, signed=False):
    sign = "-" if n < 0 else ("+" if signed else "")
    return f"{sign}${abs(n):,.2f}"


def _pct(n):
    return f"{n:+.2f}%"


def _emoji(change):
    return "🟢" if change > 0 else "🔴" if change < 0 else "⚪"


def format_telegram(summary, prices=None, title="Portfolio update", today=None):
    """Plain-text post for a Telegram channel.

    summary: output of trades.summarize(); prices: {coin: current USD price}.
    """
    prices = prices or {}
    today = today or date.today().isoformat()
    lines = [f"📊 {title} ({today})", ""]
    if not summary:
        return "\n".join(lines + ["No positions yet."])

    open_invested = priced_invested = value = realized = 0.0
    for coin, pos in sorted(summary.items()):
        realized += pos["realized"]
        if pos["qty"] == 0:
            lines.append(f"⚪ {coin}: closed, realized {_usd(pos['realized'], True)}")
            continue
        open_invested += pos["invested"]
        now = prices.get(coin)
        if now is None:
            lines.append(f"⚪ {coin}: avg {_usd(pos['avg_price'])}")
            continue
        current = pos["qty"] * now
        change = (current - pos["invested"]) / pos["invested"] * 100
        value += current
        priced_invested += pos["invested"]
        lines.append(
            f"{_emoji(change)} {coin}: avg {_usd(pos['avg_price'])} → now {_usd(now)} ({_pct(change)})"
        )

    lines.append("")
    if priced_invested:
        pnl = value - priced_invested
        lines.append(f"Invested: {_usd(priced_invested)} | Value: {_usd(value)}")
        lines.append(f"Unrealized: {_usd(pnl, True)} ({_pct(pnl / priced_invested * 100)})")
    elif open_invested:
        lines.append(f"Invested: {_usd(open_invested)}")
    if realized:
        lines.append(f"Realized: {_usd(realized, True)}")
    return "\n".join(lines).rstrip()


FORMATTERS = {
    "telegram": format_telegram,
}
