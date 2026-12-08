import csv
import json
from pathlib import Path

EXPECTED_A = {"stock_id", "lab", "cert_no", "shape", "carat",
              "color", "clarity", "price_usd", "status"}
EXPECTED_B = {"Ref", "Certificat", "Forme", "Poids", "Couleur", "Purete", "Prix"}
B_SHAPE_CODES = {"RD": "round", "OV": "oval", "EM": "emerald",
                 "CU": "cushion", "PS": "pear", "PR": "princess"}


def detect_supplier(file_path):
    stem = file_path.stem
    supplier = stem.split("_")[1]
    return supplier

def parse_supplier_a( file_path):
        with open(file_path, newline="", encoding='utf-8') as f:
            reader = csv.DictReader(f)
            missing = EXPECTED_A - set(reader.fieldnames or [])

            if missing:
                raise ValueError(f"{file_path.name}: missing columns {missing}")
            for row in reader:
                yield {
                    "lab": row["lab"],
                    "number": row["cert_no"],
                    "shape": row["shape"],
                    "carat": row["carat"],
                    "color": row["color"],
                    "clarity": row["clarity"],
                    "cost": row["price_usd"],
                    "currency": "USD",                   
                    "available": (row["status"] or "").strip().upper() == "AVAILABLE", 
                }

def parse_supplier_b(file_path):
    with open(file_path, newline="", encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=";")
        missing = EXPECTED_B - set(reader.fieldnames or [])
        if missing:
                raise ValueError(f"{file_path.name}: missing columns {sorted(missing)}")
        for row in reader:
            lab, _, number = (row["Certificat"] or "").strip().partition(" ")
            code = (row["Forme"] or "").strip().upper()
            norm_weight = (row["Poids"] or "").replace(',', '.')
            norm_price = (row["Prix"] or "").replace('.', '').replace(',', '.')
            yield {
                    "lab": lab,
                    "number": number,
                    "shape": B_SHAPE_CODES.get(code, code),
                    "carat": norm_weight,
                    "color": row["Couleur"],
                    "clarity": row["Purete"],
                    "cost": norm_price,
                    "currency": "USD",                   
                    "available": True,             
            }

def parse_supplier_c(file_path):
    with open(file_path, encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                yield {
                        "lab": row["certificate"]["lab"],
                        "number": row["certificate"].get("number"),
                        "shape": row["specs"]["shape"],
                        "carat": row["specs"]["weight_ct"],
                        "color": row["specs"]["color"],
                        "clarity": row["specs"]["clarity"],
                        "cost": row["pricing"]["cost"]["amount"],
                        "currency": row["pricing"]["cost"]["currency"],                   
                        "available": row["available"],     
                }
            except json.JSONDecodeError:
                yield {"malformed": True}
                continue

PARSERS = {
    "a": parse_supplier_a,
    "b": parse_supplier_b,
    "c": parse_supplier_c
}            