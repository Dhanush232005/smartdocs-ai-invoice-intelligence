
import json
import os
import re
from copy import deepcopy


EMPTY = {
    "vendor_name": None,
    "invoice_number": None,
    "invoice_date": None,
    "due_date": None,
    "currency": None,
    "subtotal": None,
    "tax": None,
    "total": None,
    "line_items": [],
    "extraction_method": "rules",
    "field_confidence": {}
}


def _number(value):
    """Convert extracted monetary values into floats."""
    if value is None:
        return None

    value = str(value).replace(",", "").replace(" ", "")
    value = re.sub(r"(?i)INR|USD|Rs\.?|₹|\$", "", value)

    match = re.search(r"-?\d+(?:\.\d{1,2})?", value)

    try:
        return round(float(match.group()), 2) if match else None
    except (ValueError, AttributeError):
        return None


def _find_first(patterns, text):
    """Return the first matching captured value."""
    for pattern in patterns:
        match = re.search(
            pattern,
            text,
            re.IGNORECASE | re.MULTILINE
        )

        if match:
            return match.group(1).strip()

    return None


def _extract_dates(text):
    """Extract invoice date and due date."""

    date = (
        r"(\d{1,4}[/-]\d{1,2}[/-]\d{2,4}"
        r"|\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}"
        r"|[A-Za-z]{3,9}\s+\d{1,2},?\s+\d{4})"
    )

    invoice_date = _find_first([
        rf"(?:invoice\s*date|bill\s*date|date\s*of\s*invoice)\s*[:\-]?\s*{date}",
        rf"(?m)^date\s*[:\-]?\s*{date}"
    ], text)

    due_date = _find_first([
        rf"(?:due\s*date|payment\s*due|due\s*on|pay\s*by)\s*[:\-]?\s*{date}"
    ], text)

    return invoice_date, due_date


def _extract_line_items(text):
    """Extract line items from text-based invoice tables."""

    items = []

    pattern = re.compile(
        r"^\s*(.*?)\s+"
        r"(\d+(?:\.\d+)?)\s+"
        r"(?:₹|INR|Rs\.?)?\s*([\d,]+(?:\.\d{1,2})?)\s+"
        r"(?:₹|INR|Rs\.?)?\s*([\d,]+(?:\.\d{1,2})?)\s*$",
        re.IGNORECASE
    )

    skip_words = (
        "subtotal", "grand total", "total", "tax",
        "gst", "cgst", "sgst", "igst", "discount",
        "invoice number", "invoice date"
    )

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        if any(word in line.lower() for word in skip_words):
            continue

        match = pattern.match(line)

        if not match:
            continue

        description = match.group(1).strip()

        if not description or len(description) < 2:
            continue

        quantity = _number(match.group(2))
        unit_price = _number(match.group(3))
        amount = _number(match.group(4))

        if None in (quantity, unit_price, amount):
            continue

        items.append({
            "description": description,
            "quantity": quantity,
            "unit_price": unit_price,
            "amount": amount
        })

    return items


def rule_extract(text):
    """Extract invoice information using regex rules."""

    data = deepcopy(EMPTY)

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    # 1. Vendor name
    if lines:
        data["vendor_name"] = lines[0][:100]

    # 2. Invoice number
    data["invoice_number"] = _find_first([
        r"(?:invoice\s*(?:number|no\.?|#)|inv\s*(?:no\.?|#))\s*[:\-]?\s*([A-Z0-9][A-Z0-9/_\-]+)"
    ], text)

    # 3. Invoice date and due date
    invoice_date, due_date = _extract_dates(text)

    data["invoice_date"] = invoice_date
    data["due_date"] = due_date

    # 4. Currency
    if "₹" in text or re.search(
        r"\bINR\b|\bRs\.?", text, re.IGNORECASE
    ):
        data["currency"] = "INR"

    elif "$" in text or re.search(
        r"\bUSD\b", text, re.IGNORECASE
    ):
        data["currency"] = "USD"

    elif "€" in text or re.search(
        r"\bEUR\b", text, re.IGNORECASE
    ):
        data["currency"] = "EUR"

    # 5. Subtotal
    subtotal_match = _find_first([
        r"(?:sub\s*total|subtotal|taxable\s*value)\s*[:\-]?\s*(?:₹|INR|Rs\.?|\$)?\s*([\d,]+(?:\.\d{1,2})?)"
    ], text)

    data["subtotal"] = _number(subtotal_match)

    # 6. Tax extraction
    # Supports CGST, SGST, IGST, GST and VAT.

    tax_rows = re.findall(
        r"(?im)^\s*(CGST|SGST|IGST|GST|VAT|Sales\s*Tax)"
        r"(?:\s*\([^)]*\))?\s*[:@\-]?\s*"
        r"(?:₹|INR|Rs\.?|\$)?\s*([\d,]+(?:\.\d{1,2})?)",
        text
    )

    # Prefer individual tax components to avoid double counting.
    components = [
        _number(value)
        for label, value in tax_rows
        if label.upper() in ("CGST", "SGST", "IGST")
    ]

    components = [
        value for value in components
        if value is not None
    ]

    if components:
        data["tax"] = round(sum(components), 2)

    else:
        tax_values = [
            _number(value)
            for label, value in tax_rows
        ]

        tax_values = [
            value for value in tax_values
            if value is not None
        ]

        if tax_values:
            data["tax"] = round(sum(tax_values), 2)

    # 7. Grand total
    total_match = _find_first([
        r"(?:grand\s*total|invoice\s*total|total\s*amount|amount\s*due|net\s*payable|balance\s*due)\s*[:\-]?\s*(?:₹|INR|Rs\.?|\$)?\s*([\d,]+(?:\.\d{1,2})?)"
    ], text)

    data["total"] = _number(total_match)

    # Generic total fallback
    if data["total"] is None:

        generic_matches = re.findall(
            r"(?im)^\s*total\s*[:\-]?\s*(?:₹|INR|Rs\.?|\$)?\s*([\d,]+(?:\.\d{1,2})?)",
            text
        )

        if generic_matches:
            data["total"] = _number(generic_matches[-1])

    # 8. Line items
    data["line_items"] = _extract_line_items(text)

    # 9. Field confidence indicators
    for field in [
        "vendor_name",
        "invoice_number",
        "invoice_date",
        "due_date",
        "subtotal",
        "tax",
        "total"
    ]:

        data["field_confidence"][field] = (
            "medium"
            if data.get(field) is not None
            else "low"
        )

    return data


def extract_invoice(text, use_ai=False):
    """Use Gemini AI or rule-based extraction."""

    if not use_ai:
        return rule_extract(text)

    api_key = os.getenv("GEMINI_API_KEY")

    try:
        from google import genai
        from google.genai import types

        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is missing")

        client = genai.Client(api_key=api_key)

        prompt = f"""
You are an invoice data extraction assistant.

Extract information from the invoice text.

Return valid JSON with these keys:

vendor_name
invoice_number
invoice_date
due_date
currency
subtotal
tax
total
line_items
field_confidence

Each line item must contain:
description
quantity
unit_price
amount

Rules:
1. Never invent missing information.
2. Use null for missing values.
3. Preserve dates as printed.
4. Extract actual tax values.
5. Add CGST and SGST when both are separate.
6. Do not invent missing tax.
7. Do not confuse subtotal with grand total.
8. Extract all visible line items.
9. Confidence must be low, medium or high.
10. Return numeric values as JSON numbers.

INVOICE TEXT:
{text[:18000]}
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )

        result_data = json.loads(response.text)

        result = deepcopy(EMPTY)

        for key in result:
            if key in result_data:
                result[key] = result_data[key]

        result["extraction_method"] = "Gemini AI"

        if not isinstance(result["line_items"], list):
            result["line_items"] = []

        return result

    except Exception as error:

        print(f"Gemini extraction failed: {error}")

        result = rule_extract(text)

        result["extraction_method"] = (
            "Rules fallback (AI unavailable or failed)"
        )

        return result
