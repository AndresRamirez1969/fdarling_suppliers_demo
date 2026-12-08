from collections import Counter
from pathlib import Path
from pipeline import parser, rules, store, report
import sys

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

if __name__ == "__main__":
    run_dir = Path(sys.argv[1])
    conn = store.open_store("store.db")

    print(report.format_report(run_dir, *run(run_dir, conn)))
    conn.close()
