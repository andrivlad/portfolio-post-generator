import pytest

from portfolio_post.trades import load_trades, summarize


def t(side, usd, price, coin="bitcoin"):
    return {"date": "2026-01-01", "coin": coin, "side": side, "usd": usd, "price": price}


def test_average_price_weighted_by_quantity():
    pos = summarize([t("buy", 100, 100), t("buy", 100, 50)])["bitcoin"]
    assert pos["qty"] == 3.0
    assert pos["avg_price"] == pytest.approx(66.6667, rel=1e-4)


def test_sell_realizes_pnl_and_keeps_average():
    pos = summarize([t("buy", 100, 100), t("buy", 100, 50), t("sell", 100, 100)])["bitcoin"]
    assert pos["realized"] == pytest.approx(33.3333, rel=1e-4)
    assert pos["qty"] == pytest.approx(2.0)


def test_closed_position():
    pos = summarize([t("buy", 100, 100), t("sell", 150, 150)])["bitcoin"]
    assert pos["qty"] == 0.0 and pos["avg_price"] is None
    assert pos["realized"] == pytest.approx(50.0)


def test_overselling_raises():
    with pytest.raises(ValueError):
        summarize([t("buy", 100, 100), t("sell", 200, 100)])


def test_load_trades_defaults_to_buy(tmp_path):
    f = tmp_path / "trades.csv"
    f.write_text("date,coin,usd,price\n2026-01-01,Bitcoin,100,100\n")
    assert load_trades(f) == [
        {"date": "2026-01-01", "coin": "bitcoin", "side": "buy", "usd": 100.0, "price": 100.0}
    ]
