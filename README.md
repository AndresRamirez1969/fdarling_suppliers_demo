# Diamond Inventory Pipeline

<!-- Plantilla: reemplaza cada comentario con tu contenido y bórralos al terminar.
     Escribe corto y concreto. El lector es un ingeniero ocupado. -->

A small pipeline that ingests diamond inventory from three suppliers with different
formats, normalizes and validates it, picks the best offer per stone, prices it, and
publishes changes idempotently to a local store (SQLite standing in for Shopify).

## Quick start

```bash
python -m pipeline data/run1 --db store.db
python -m pipeline data/run2 --db store.db
```

After cloning and running the repo, you should see something like this:
Run: data\run1

Records read:
supplier A: 425
supplier B: 323
supplier C: 303

Rejected: 11
missing_certificate: 3
invalid_carat: 2
invalid_shape: 2
invalid_color: 1
invalid_cost: 1
unsupported_currency: 1
malformed_record: 1

Sellable SKUs: 768

Store changes:
created: 768
updated: 0
archived: 0
unchanged: 0

## How it works

Ingests /data/run\* folders with 3 data sources each. They have different headers and formats to better simulate getting a product catalog from different suppliers.

The pipeline goes like this:
parser.py: reads and parses the data depending on it's contents, each supplier has their own function. --> each line parsed from the files goes through a validation journey that lives in rules.py. Cleans, and normalizes every single record individually to guarantee good data. --> Results get stored in local sqlite database, created in store.py --> report.py formats the resulting data to return a more legible result.

## Design decisions and tradeoffs

     - SKU per certificate rather than per provider ID: this guarantees each SKU is unique and that only the best offer is stored
     - If a record is found to break a rule or be malformed, pipeline continues instead of breaking completely
     - Nothing gets deleted. If a better offer is found, it replaces the previous one. A product gets archived if it is no longer for sale.

## Running this in production

Data feeds would arrive in S3 -> event would start task (Lambda or ECS, depending on the size)
Alerts would be issued in slack in case a file has a suspicious amount of malformed data to review manually

## How I used AI coding agents

     - Claude AI was used to create the fictional catalogs for each supplier, making sure there are plenty of edge cases to be considered.
     - Debugging was mostly delegated to AI agent integrated in IDE
