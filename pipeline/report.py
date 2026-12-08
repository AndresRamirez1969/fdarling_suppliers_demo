from collections import Counter

def format_report(run_dir, read_counts, rejections, sellable, published):
    lines = [f"Run: {run_dir}", "", "Records read:"]
    for supplier in sorted(read_counts):
        lines.append(f"  supplier {supplier.upper()}: {read_counts[supplier]}")

    lines += ["", f"Rejected: {sum(rejections.values())}"]
    for reason, count in rejections.most_common():
        lines.append(f"  {reason}: {count}")

    lines += ["", f"Sellable SKUs: {sellable}", "", "Store changes:"]
    for action in ("created", "updated", "archived", "unchanged"):
        lines.append(f"  {action}: {published[action]}")

    return "\n".join(lines)
