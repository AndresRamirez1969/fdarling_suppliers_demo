"""Helper file to identify and purge unusable records. Should be the first step of the pipline, nothing
else works correctly without it.
Basic rules that should raise flags: 'no certificate: each stone should have a valid certificate', 
'invalid carat: weight <= 0', 'invalid cost: cost <= 0', 'malformed record': line is corrupted or unsuported'

Frank Darling specific rules: 'invalid shape: not round, oval, emerald, cushion, pear or princess,
'invalid color: not between D and J', 'invalid clarity: not FL, IF, VVS1, VVS2, VS1, VS2, SI1, SI2',
'unsupported currency: not USD'
"""
from multiprocessing.sharedctypes import Value
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation, ROUND_CEILING
from pathlib import Path
import csv
import json

VALID_SHAPES = ("round", "oval", "emerald", "cushion", "pear", "princess")
VALID_COLORS = frozenset("DEFGHIJ")
VALID_CLARITIES = ("FL", "IF", "VVS1", "VVS2", "VS1", "VS2", "SI1", "SI2")

@dataclass(frozen=True)
class Offer:
    sku: str
    shape: str
    carat: Decimal
    color: str
    clarity: str
    cost: Decimal
    supplier: str
    available: bool

def clean_text(value):
    return (value or "").strip()

def detect_supplier(file_path):
    stem = file_path.stem
    supplier = stem.split("_")[1]
    return supplier

# Parses certificate, return None if missing (missing_certificate rule)
def build_sku(lab, number):
    lab, number = clean_text(lab).upper(), clean_text(number)
    if not lab or not number:
        return None
    return f"{lab}-{number}"

# Turns text into Decimal or None if it isn't a valid number
def parse_decimal(value):
    try:
        value_number = Decimal(clean_text(value))
    except InvalidOperation:
        return None
    if value_number.is_finite():
        return value_number
    return None

def validate(raw, supplier):
    if raw.get("malformed"):
        return None, "malformed_record"

    sku = build_sku(raw.get("lab"), raw.get("number"))
    if sku is None:
        return None, "missing_certificate"
    
    shape = clean_text(raw.get("shape")).lower()
    if shape not in VALID_SHAPES:
        return None, "invalid_shape"

    carat = parse_decimal(raw.get("carat"))
    if carat is None or carat <= 0:
        return None, "invalid_carat"
    carat = carat.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    color = clean_text(raw.get("color")).upper()
    if color not in VALID_COLORS:
        return None, "invalid_color"
    
    clarity = clean_text(raw.get("clarity")).upper()
    if clarity not in VALID_CLARITIES:
        return None, "invalid_clarity"
    
    cost = parse_decimal(raw.get("cost"))
    if cost is None or cost <= 0:
        return None, "invalid_cost"
    
    if clean_text(raw.get("currency")).upper() != "USD":
        return None, "unsupported_currency"

    return Offer(sku, shape, carat, color, clarity, cost, supplier, bool(raw.get("available"))), None

def best_offer(offers: list[Offer]):
    offer_dict = {}
    for offer in offers:
        if not offer.available:
            continue
        if offer.sku not in offer_dict:
            offer_dict[offer.sku] = offer
        
        current = offer_dict[offer.sku]
        if (offer.cost, offer.supplier) < (current.cost, current.supplier):
            offer_dict[offer.sku] = offer
        
    return offer_dict

def sale_price(cost, carat) -> Decimal:
    if carat < 1:
        margin = Decimal("1.35")
    elif carat < 2:
        margin = Decimal("1.30")
    else:
        margin = Decimal("1.25")
    
    price = cost * margin
    tens = (price / 10).to_integral_value(rounding=ROUND_CEILING)
    return tens * 10

