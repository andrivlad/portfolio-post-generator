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


X_LIMIT = 280


def _x_length(text):
    """Approximate length of a post on X: emoji and symbols count as 2 characters."""
    return sum(2 if ord(ch) >= 0x2600 else 1 for ch in text)


def format_x(summary, prices=None, title="Portfolio update", today=None):
    """Short post for X (Twitter), never longer than X_LIMIT characters.

    If the portfolio does not fit, coins are dropped from the end and replaced
    by a "+N more" line.
    """
    prices = prices or {}
    today = today or date.today().isoformat()
    header = f"📊 {title} ({today})"
    if not summary:
        return f"{header}\n\nNo positions yet."

    coin_lines = []
    invested = value = realized = 0.0
    for coin, pos in sorted(summary.items()):
        realized += pos["realized"]
        if pos["qty"] == 0:
            coin_lines.append(f"⚪ {coin} closed {_usd(pos['realized'], True)}")
            continue
        now = prices.get(coin)
        if now is None:
            coin_lines.append(f"⚪ {coin} avg {_usd(pos['avg_price'])}")
            continue
        current = pos["qty"] * now
        change = (current - pos["invested"]) / pos["invested"] * 100
        invested += pos["invested"]
        value += current
        coin_lines.append(f"{_emoji(change)} {coin} {_pct(change)}")

    footer = []
    if invested:
        pnl = value - invested
        footer.append(f"Unrealized: {_usd(pnl, True)} ({_pct(pnl / invested * 100)})")
    if realized:
        footer.append(f"Realized: {_usd(realized, True)}")

    def build(shown):
        lines = [header, ""] + shown
        hidden = len(coin_lines) - len(shown)
        if hidden:
            lines.append(f"+{hidden} more")
        if footer:
            lines += [""] + footer
        return "\n".join(lines)

    shown = list(coin_lines)
    while shown and _x_length(build(shown)) > X_LIMIT:
        shown.pop()
    text = build(shown)
    while _x_length(text) > X_LIMIT:  # last resort, e.g. a very long title
        text = text[:-1]
    return text


FORMATTERS = {
    "telegram": format_telegram,
    "x": format_x,
}
