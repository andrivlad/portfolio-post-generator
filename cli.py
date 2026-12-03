import argparse

from .formats import FORMATTERS
from .trades import load_trades, summarize


def parse_prices(items):
    prices = {}
    for item in items or []:
        coin, sep, value = item.partition("=")
        try:
            if not sep or not coin:
                raise ValueError
            prices[coin.lower()] = float(value)
        except ValueError:
            raise argparse.ArgumentTypeError(f"bad --price '{item}', expected coin=price")
    return prices


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="portfolio_post",
        description="Generate a portfolio update post from a trades.csv file",
    )
    parser.add_argument("trades", help="path to trades.csv (dca-tracker format)")
    parser.add_argument("--format", choices=sorted(FORMATTERS), default="telegram")
    parser.add_argument("--price", action="append", metavar="COIN=PRICE",
                        help="current price, repeatable (e.g. --price bitcoin=97000)")
    parser.add_argument("--title", default="Portfolio update")
    args = parser.parse_args(argv)

    try:
        prices = parse_prices(args.price)
        summary = summarize(load_trades(args.trades))
    except (argparse.ArgumentTypeError, FileNotFoundError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    print(FORMATTERS[args.format](summary, prices=prices, title=args.title))
