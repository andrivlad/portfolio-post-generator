# portfolio-post-generator

Turns a `trades.csv` (same format as [dca-tracker](../dca-tracker)) into a
ready-to-post portfolio update for a Telegram channel.

## Usage

```bash
python -m portfolio_post examples/trades.csv \
  --price bitcoin=97000 --price ethereum=3500 --price solana=170
```

Example output:

```
📊 Portfolio update (2026-12-03)

🟢 bitcoin: avg $91,366.12 → now $97,000.00 (+6.17%)
⚪ ethereum: closed, realized +$4.69
🟢 solana: avg $150.00 → now $170.00 (+13.33%)

Invested: $260.00 | Value: $280.33
Unrealized: +$20.33 (+7.82%)
Realized: +$4.69
```

| Option | Meaning |
|---|---|
| `trades` | Path to the trades CSV (columns `date,coin,[side,]usd,price`) |
| `--price COIN=PRICE` | Current price, repeat for each coin. Without a price a coin shows only its average entry |
| `--format` | Output format (currently `telegram`) |
| `--title` | Post title |

Prices are passed by hand on purpose, so the tool works offline.

## Adding a new output format

1. Write `format_<name>(summary, prices=None, title=..., today=None)` in `portfolio_post/formats.py`.
2. Register it in the `FORMATTERS` dict.
3. Add tests in `tests/test_formats.py`.

## Tests

```bash
pip install pytest
pytest
```

## Contributing

Work in a branch, open a pull request, and describe what you changed.
