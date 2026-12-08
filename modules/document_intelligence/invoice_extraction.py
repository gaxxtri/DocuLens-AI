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
AMOUNT_PATTERN = r"(?:[$€£₹]\s*)?\(?-?\d[\d,]*(?:\.\d{1,2})?\)?"


def _clean_lines(text: str) -> list[str]:
    return [
        re.sub(r"\s+", " ", line).strip()
        for line in text.splitlines()
        if line.strip() and not re.fullmatch(r"---\s*Page\s+\d+\s*---", line.strip())
    ]


def _label_value(lines: list[str], labels: str) -> str:
    pattern = re.compile(
        rf"^(?:{labels})(?:\b|(?=\s|#))\s*[:#-]?\s*(.*)$", re.IGNORECASE
    )
    for index, line in enumerate(lines):
        match = pattern.match(line)
        if not match:
            continue
        value = match.group(1).strip()
        if value:
            return value
        if index + 1 < len(lines):
            candidate = lines[index + 1]
            if not re.match(r"(?i)^(invoice|date|total|tax|subtotal)\b", candidate):
                return candidate
    return ""


def _extract_line_items(lines: list[str]) -> list[dict]:
    items = []
    pipe_pattern = re.compile(
        rf"^\s*([^|\n]+?)\s*\|\s*(\d+(?:\.\d+)?)\s*\|\s*"
        rf"([$€£₹]?\s*[\d,]+(?:\.\d{{1,2}})?)\s*\|\s*"
        rf"([$€£₹]?\s*[\d,]+(?:\.\d{{1,2}})?)\s*$"
    )
    spaced_pattern = re.compile(
        rf"^\s*(.+?)\s+(\d+(?:\.\d+)?)\s+([$€£₹]?\s*[\d,]+\.\d{{2}})"
        rf"\s+([$€£₹]?\s*[\d,]+\.\d{{2}})\s*$"
    )
    for line in lines:
        if re.match(r"(?i)^(subtotal|tax|vat|gst|total|grand total|amount due|balance due)\b", line):
            continue
        match = pipe_pattern.match(line) or spaced_pattern.match(line)
        if match:
            items.append({
                "description": match.group(1).strip(),
                "quantity": match.group(2).strip(),
                "unit_price": re.sub(r"\s+", "", match.group(3)),
                "amount": re.sub(r"\s+", "", match.group(4)),
            })
    return items


def extract_invoice(pdf_path: str | Path) -> dict:
    text, warnings = extract_document_text(pdf_path)
    lines = _clean_lines(text)
    number = _label_value(
        lines, r"invoice\s*(?:number|no\.?|#)|invoice\s*id|document\s*number"
    )
    if not number:
        for line in lines:
            match = re.match(
                r"(?i)^invoice\s+([A-Z0-9][A-Z0-9/-]+)\s*$", line
            )
            if match:
                number = match.group(1)
                break

    date_value = ""
    due_date = ""
    for line in lines:
        match = re.search(
            rf"(?i)^(?:(?:invoice|issue)\s+date|date\s+of\s+(?:issue|invoice)|date)"
            rf"\s*[:#-]?\s*({DATE_PATTERN})",
            line,
        )
        due_match = re.search(
            rf"(?i)^(?:payment\s*)?due\s*date\s*[:#-]?\s*({DATE_PATTERN})",
            line,
        )
        if match and not date_value:
            date_value = match.group(1)
        if due_match and not due_date:
            due_date = due_match.group(1)

    def amount_for(labels: str) -> str:
        pattern = re.compile(
            rf"(?i)^(?:{labels})\b.*?({AMOUNT_PATTERN})\s*$"
        )
        for line in lines:
            match = pattern.match(line)
            if match:
                return re.sub(r"\s+", "", match.group(1))
        return ""

    vendor = _label_value(
        lines, r"seller|supplier|vendor|from|sold\s+by|billed\s+by"
    )
    if not vendor:
        skip_line = re.compile(
            r"(?i)^(?:tax\s+invoice|invoice(?:\s+.*)?|bill\s+to\b|buyer\b|date\b|due\b|"
            r"subtotal\b|tax\b|vat\b|gst\b|total\b|amount\s+due\b|balance\s+due\b)"
        )
        vendor = next((line for line in lines if not skip_line.match(line)), "")
    buyer = _label_value(lines, r"bill\s+to|buyer|customer|billed\s+to")
    currency_match = re.search(r"\b(USD|EUR|GBP|INR|JPY|CAD|AUD)\b", text, re.IGNORECASE)
    currency_symbol = next(
        (symbol for symbol in ("$", "€", "£", "₹") if symbol in text), ""
    )
    currency = currency_match.group(1).upper() if currency_match else {
        "$": "USD", "€": "EUR", "£": "GBP", "₹": "INR"
    }.get(currency_symbol, "")
    items = _extract_line_items(lines)
    subtotal = amount_for(r"subtotal|sub\s*total")
    tax = amount_for(r"tax|vat|gst|sales\s+tax")
    total_amount = amount_for(
        r"total|grand\s+total|amount\s+due|balance\s+due|total\s+due|"
        r"amount\s+payable|total\s+payable"
    )
    extracted_fields = {
        "invoice_number": number,
        "invoice_date": date_value,
        "seller_name": vendor,
        "subtotal": subtotal,
        "tax": tax,
        "total_amount": total_amount,
        "currency": currency,
    }

    return {
        "invoice_number": number,
        "invoice_date": date_value,
        "due_date": due_date,
        "seller_name": vendor,
        "buyer_name": buyer,
        "subtotal": subtotal,
        "tax": tax,
        "total_amount": total_amount,
        "line_items": pd.DataFrame(
            items, columns=["description", "quantity", "unit_price", "amount"]
        ),
        "currency": currency,
        "raw_text": text,
        "review_required": True,
        "warnings": [
            "Automated invoice extraction is heuristic; review and correct all fields.",
            *warnings,
            *[
                f"{label} was not detected; verify it manually."
                for key, label in (
                    ("invoice_number", "Invoice number"),
                    ("invoice_date", "Invoice date"),
                    ("seller_name", "Vendor"),
                    ("subtotal", "Subtotal"),
                    ("tax", "Tax"),
                    ("total_amount", "Total"),
                    ("currency", "Currency"),
                )
                if not extracted_fields[key]
            ],
            *(
                ["No invoice line items were detected; enter them manually."]
                if not items else []
            ),
        ],
    }
