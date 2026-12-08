import sqlite3
from collections import Counter

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    sku     TEXT PRIMARY KEY,
    shape   TEXT NOT NULL,
    carat   TEXT NOT NULL,
    color   TEXT NOT NULL,
    clarity TEXT NOT NULL,
    price   TEXT NOT NULL,
    supplier TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('active', 'archived')) 
)
"""

def open_store(db_path):
    conn = sqlite3.connect(db_path)
    conn.execute(SCHEMA)
    conn.commit()
    return conn

def publish(conn, winners, prices):
    rows = conn.execute("SELECT sku, shape, carat, color, clarity, price, supplier, status FROM products")
    existing = {sku: tuple(rest) for sku, *rest in rows}
    counts = Counter(created=0, updated=0, archived=0, unchanged=0)

    # Create or update every sellable SKU
    for sku, offer in winners.items():
        desired = (offer.shape, str(offer.carat), offer.color, offer.clarity,
                   str(prices[sku]), offer.supplier, "active")
        current = existing.get(sku)

        if current is None:
            conn.execute("INSERT INTO products (sku, shape, carat, color, clarity, price, supplier, status) "
                         "VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (sku, *desired))
            counts["created"] += 1
        elif current != desired:
            conn.execute("UPDATE products SET shape=?, carat=?, color=?, clarity=?, price=?, supplier=?, status=? "
                         "WHERE sku=?", (*desired, sku))
            counts["updated"] += 1
        else:
            counts["unchanged"] += 1

    # Archive active products that are no longer sellable (never delete)
    for sku, current in existing.items():
        status = current[-1]
        if status == "active" and sku not in winners:
            conn.execute("UPDATE products SET status='archived' WHERE sku=?", (sku,))
            counts["archived"] += 1

    conn.commit()
    return counts