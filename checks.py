def validate_invoice(data):
    results = []
    required = {
        "Vendor name": data.get("vendor_name"),
        "Invoice number": data.get("invoice_number"),
        "Invoice date": data.get("invoice_date"),
        "Total": data.get("total")
    }
    for label, value in required.items():
        results.append({"passed": bool(value), "message": f"{label} detected." if value else f"{label} is missing — manual review required."})

    subtotal, tax, total = data.get("subtotal"), data.get("tax"), data.get("total")
    if subtotal is not None and tax is not None and total is not None:
        difference = abs(float(subtotal) + float(tax) - float(total))
        results.append({"passed": difference <= 0.02,
            "message": "Subtotal + tax matches total." if difference <= 0.02 else
            f"Arithmetic mismatch: subtotal + tax differs from total by {difference:.2f}."})
    else:
        results.append({"passed": False, "message": "Cannot verify arithmetic because subtotal, tax, or total is missing."})

    for item in data.get("line_items") or []:
        try:
            qty, price, amount = float(item.get("quantity") or 0), float(item.get("unit_price") or 0), float(item.get("amount") or 0)
            if qty and price and abs(qty * price - amount) > 0.02:
                results.append({"passed": False, "message": f"Line-item calculation mismatch: {item.get('description','Unnamed item')}."})
        except (TypeError, ValueError):
            results.append({"passed": False, "message": "A line item contains invalid numeric values."})
    return results
