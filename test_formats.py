from portfolio_post.formats import format_telegram

SUMMARY = {
    "bitcoin": {"invested": 200.0, "qty": 0.002, "avg_price": 100000.0, "realized": 0.0},
    "ethereum": {"invested": 0.0, "qty": 0.0, "avg_price": None, "realized": 12.5},
}


def test_telegram_with_prices():
    post = format_telegram(SUMMARY, prices={"bitcoin": 110000}, today="2026-12-03")
    assert "📊 Portfolio update (2026-12-03)" in post
    assert "🟢 bitcoin: avg $100,000.00 → now $110,000.00 (+10.00%)" in post
    assert "⚪ ethereum: closed, realized +$12.50" in post
    assert "Invested: $200.00 | Value: $220.00" in post
    assert "Unrealized: +$20.00 (+10.00%)" in post
    assert "Realized: +$12.50" in post


def test_telegram_loss_uses_red():
    post = format_telegram(SUMMARY, prices={"bitcoin": 90000}, today="2026-12-03")
    assert "🔴 bitcoin" in post
    assert "Unrealized: -$20.00 (-10.00%)" in post


def test_telegram_without_prices():
    post = format_telegram(SUMMARY, today="2026-12-03")
    assert "⚪ bitcoin: avg $100,000.00" in post
    assert "Invested: $200.00" in post
    assert "Value" not in post


def test_telegram_empty_portfolio():
    assert "No positions yet." in format_telegram({}, today="2026-12-03")
