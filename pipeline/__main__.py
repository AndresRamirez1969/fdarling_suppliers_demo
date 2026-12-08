from collections import Counter
from pathlib import Path
from pipeline import parser, rules, store, report
import sys
import argparse

def run(run_dir: Path, conn):
    read_counts = Counter()
    rejections = Counter()
    offers = []

    for path in sorted(run_dir.iterdir()):
        supplier = parser.detect_supplier(path)
        parse = parser.PARSERS[supplier]

        for raw in parse(path):
            read_counts[supplier] += 1
            offer, reason = rules.validate(raw, supplier)
            if reason:
                rejections[reason] += 1
            else:
                offers.append(offer)
    
    winners = rules.best_offer(offers)
    prices = {sku: rules.sale_price(o.cost, o.carat) for sku, o in winners.items()}
    results = store.publish(conn, winners, prices)
    return read_counts, rejections, len(winners), results

def main():
    args_parser = argparse.ArgumentParser(
        description="Ingest supplier feeds and publish changes to the store.")
    args_parser.add_argument("run_dir", type=Path,
                             help="folder with the supplier files, e.g. data/run1")
    args_parser.add_argument("--db", type=Path, default=Path("store.db"),
                             help="SQLite store file (default: store.db)")
    args = args_parser.parse_args()

    conn = store.open_store(args.db)
    try:
        print(report.format_report(args.run_dir, *run(args.run_dir, conn)))
    finally:
        conn.close()


if __name__ == "__main__":
    main()