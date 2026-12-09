import json
import streamlit as st
import pandas as pd
from pathlib import Path
from invoice_reader import read_invoice
from extractor import extract_invoice
from checks import validate_invoice
from database import init_db, find_duplicate, save_invoice, get_history

st.set_page_config(page_title="SmartDocs | Invoice Intelligence", page_icon="🧾", layout="wide")
init_db()

st.title("🧾 SmartDocs — AI Invoice Intelligence")
st.caption("Extract • Validate • Detect duplicates • Human review")

with st.sidebar:
    st.header("Processing settings")
    import os

try:
    gemini_key = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    gemini_key = os.getenv("GEMINI_API_KEY", "")

if gemini_key:
    os.environ["GEMINI_API_KEY"] = gemini_key

use_ai = st.toggle(
    "Use Gemini AI extraction",
    value=bool(gemini_key)
)
st.caption("Without an API key, the app uses a basic rule-based extractor. Review all results.")
st.divider()
st.info("This tool assists clerks. It does not authorize or initiate payments.")

uploaded = st.file_uploader("Upload supplier invoice (PDF, PNG, JPG)", type=["pdf", "png", "jpg", "jpeg"])
if uploaded:
    raw = uploaded.getvalue()
    with st.spinner("Reading invoice..."):
        text, source = read_invoice(raw, uploaded.name)
    with st.expander("Extracted source text", expanded=False):
        st.text_area("Document text", text or "No text could be read.", height=220)
    if not text.strip():
        st.error("No readable text found. Try a clearer scan or an image with higher resolution.")
        st.stop()

    with st.spinner("Extracting structured fields..."):
        data = extract_invoice(text, use_ai=use_ai)

    checks = validate_invoice(data)
    duplicate = find_duplicate(data.get("vendor_name"), data.get("invoice_number"))
    st.subheader("Extraction results")
    c1, c2, c3 = st.columns(3)
    c1.metric("Vendor", data.get("vendor_name") or "Not found")
    c2.metric("Invoice number", data.get("invoice_number") or "Not found")
    c3.metric("Total", f"{data.get('currency') or ''} {data.get('total') if data.get('total') is not None else 'Not found'}")

    left, right = st.columns(2)
    with left:
        st.markdown("#### Invoice details")
        data["vendor_name"] = st.text_input("Vendor name", data.get("vendor_name") or "")
        data["invoice_number"] = st.text_input("Invoice number", data.get("invoice_number") or "")
        data["invoice_date"] = st.text_input("Invoice date", data.get("invoice_date") or "")
        data["due_date"] = st.text_input("Due date", data.get("due_date") or "")
        data["currency"] = st.text_input("Currency", data.get("currency") or "")
    with right:
        st.markdown("#### Financial details")
        data["subtotal"] = st.number_input("Subtotal", value=float(data["subtotal"] or 0), min_value=0.0, step=0.01)
        data["tax"] = st.number_input("Tax", value=float(data["tax"] or 0), min_value=0.0, step=0.01)
        data["total"] = st.number_input("Total", value=float(data["total"] or 0), min_value=0.0, step=0.01)

    st.markdown("#### Line items")
    items = data.get("line_items") or []
    if items:
        edited_items = st.data_editor(pd.DataFrame(items), num_rows="dynamic", use_container_width=True)
        data["line_items"] = edited_items.fillna("").to_dict(orient="records")
    else:
        st.warning("No line items confidently extracted. Add or correct them manually.")
        data["line_items"] = st.data_editor(pd.DataFrame([{"description":"","quantity":0,"unit_price":0,"amount":0}]), num_rows="dynamic").fillna("").to_dict(orient="records")

    # Re-run checks after user edits
    checks = validate_invoice(data)
    st.subheader("Verification")
    if duplicate:
        st.error(f"Possible duplicate: an invoice with this vendor and invoice number already exists (record #{duplicate}).")
    else:
        st.success("No exact vendor + invoice-number match found in this application's history.")
    for check in checks:
        (st.success if check["passed"] else st.warning)(check["message"])

    flags = [c for c in checks if not c["passed"]]
    missing = [k for k in ["vendor_name","invoice_number","invoice_date","total"] if not data.get(k)]
    if duplicate or flags or missing:
        st.error("REQUIRES HUMAN REVIEW — do not approve automatically.")
    else:
        st.info("Checks passed. A clerk must still verify the original document before approval.")

    if st.button("Save reviewed invoice", type="primary"):
        status = "REQUIRES_REVIEW" if duplicate or flags or missing else "CHECKS_PASSED_REVIEW_REQUIRED"
        record_id = save_invoice(uploaded.name, data, status)
        st.success(f"Saved invoice record #{record_id}. Status: {status}")
        st.download_button("Download extracted JSON", json.dumps(data, indent=2), file_name="invoice_extracted.json", mime="application/json")

st.divider()
st.subheader("Invoice history")
history = get_history()
if history:
    st.dataframe(pd.DataFrame(history), use_container_width=True)
else:
    st.caption("No invoices saved yet. Saved records are used for duplicate checks.")
