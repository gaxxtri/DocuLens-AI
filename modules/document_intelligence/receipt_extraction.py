from pathlib import Path
import re
import pandas as pd
from modules.document_intelligence.document_text import extract_document_text


DATE_PATTERN = (
    r"(?:\d{4}[-/.]\d{1,2}[-/.]\d{1,2}|"
    r"\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4}|"
    r"\d{1,2}\s+(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|"
    r"Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|"
    r"Nov(?:ember)?|Dec(?:ember)?)\s+\d{4}|"
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|"
    r"Dec(?:ember)?)\s+\d{1,2},?\s+\d{4})"
)
AMOUNT_PATTERN = (
    r"(?:[$€£₹]\s*)?\d[\d,]*(?:[.,]\d{1,2})?"
    r"(?:\s*(?:USD|EUR|GBP|INR|CAD|AUD|[$€£₹]))?"
)


def extract_receipt(pdf_path: str | Path) -> dict:
    text, warnings = extract_document_text(pdf_path)
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not re.fullmatch(r"--- Page \d+ ---", line.strip())
    ]
    date_match = re.search(DATE_PATTERN, text, re.IGNORECASE)
    total_pattern = re.compile(
        rf"(?i)^\s*(?:grand\s+total|total\s+due|total|amount\s+due|balance\s+due)"
        rf"\b.*?({AMOUNT_PATTERN})\s*$"
    )
    tax_pattern = re.compile(
        rf"(?i)^\s*(?:tax|vat|gst|sales\s+tax)\b.*?({AMOUNT_PATTERN})\s*$"
    )
    subtotal_pattern = re.compile(
        rf"(?i)^\s*(?:sub\s*total|net\s*total)\b.*?({AMOUNT_PATTERN})\s*$"
    )
    total_amount = ""
    tax_amount = ""
    subtotal_amount = ""
    for line in lines:
        total_match = total_pattern.match(line)
        tax_match = tax_pattern.match(line)
        subtotal_match = subtotal_pattern.match(line)
        if total_match:
            total_amount = re.sub(r"\s+", "", total_match.group(1))
        if tax_match:
            tax_amount = re.sub(r"\s+", "", tax_match.group(1))
        if subtotal_match:
            subtotal_amount = re.sub(r"\s+", "", subtotal_match.group(1))
    items = []
    item_suffix_pattern = re.compile(
        rf"^\s*(.+?)\s+(?:(\d+(?:\.\d+)?)\s*(?:x|@)\s*)?"
        rf"({AMOUNT_PATTERN})\s*$",
        re.IGNORECASE,
    )
    item_prefix_pattern = re.compile(
        rf"^\s*(\d+(?:\.\d+)?)\s*x\s+(.+?)\s+({AMOUNT_PATTERN})\s*$",
        re.IGNORECASE,
    )
    for line in lines:
        match = item_suffix_pattern.match(line)
        prefix_match = item_prefix_pattern.match(line)
        if prefix_match:
            description, quantity, price = (
                prefix_match.group(2).strip(),
                prefix_match.group(1),
                prefix_match.group(3),
            )
        elif match:
            description, quantity, price = (
                match.group(1).strip(),
                match.group(2) or "1",
                match.group(3),
            )
        else:
            continue
        if not re.match(
            r"(?i)^(tax|vat|gst|sales\s+tax|total|grand\s+total|amount\s+due|"
            r"balance\s+due|subtotal|sub\s*total|net\s*total|change|cash|card|"
            r"payment|date)\b",
            description,
        ):
            items.append({
                "description": description,
                "quantity": quantity,
                "price": re.sub(r"\s+", "", price),
            })
    merchant = next(
        (
            line for line in lines
            if not re.match(r"(?i)^(receipt|date|transaction|tax|vat|gst|total)\b", line)
        ),
        "",
    )
    vendor_match = re.search(r"(?im)^(?:merchant|store|vendor)\s*[:#-]\s*(.+)$", text)
    currency = next(
        (code for code in ("USD", "EUR", "GBP", "INR", "CAD", "AUD")
         if re.search(rf"\b{code}\b", text, re.IGNORECASE)),
        {"$": "USD", "€": "EUR", "£": "GBP", "₹": "INR"}.get(
            next((symbol for symbol in ("$", "€", "£", "₹") if symbol in text), "")
        ),
    )
    merchant_name = vendor_match.group(1).strip() if vendor_match else merchant
    return {
        "merchant_name": merchant_name,
        "transaction_date": date_match.group(0) if date_match else "",
        "items": pd.DataFrame(items, columns=["description", "quantity", "price"]),
        "subtotal": subtotal_amount,
        "tax": tax_amount,
        "total_amount": total_amount,
        "currency": currency or "",
        "raw_text": text,
        "review_required": True,
        "warnings": [
            "Automated receipt extraction is heuristic; review and correct all fields.",
            *warnings,
            *[
                f"{label} was not detected; verify it manually."
                for value, label in (
                    (merchant_name, "Merchant"),
                    (date_match.group(0) if date_match else "", "Transaction date"),
                    (subtotal_amount, "Subtotal"),
                    (tax_amount, "Tax"),
                    (total_amount, "Total"),
                    (currency, "Currency"),
                )
                if not value
            ],
            *(
                ["No receipt line items were detected; enter them manually."]
                if not items else []
            ),
        ],
    }
