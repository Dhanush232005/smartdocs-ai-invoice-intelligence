# The Invoice That Almost Got Paid: SmartDocs – AI Invoice Intelligence

## The problem, in my words

A city council's accounts department processes hundreds of supplier invoices every week. Manually entering invoice details creates opportunities for human error, incorrect payments and duplicate payments.

I built SmartDocs, an AI-assisted invoice intelligence application that extracts structured information from PDF invoices and scanned documents.

The application identifies vendor details, invoice numbers, dates, line items and financial totals. It also performs validation checks and identifies potential duplicate invoices.

The main objective is not just to extract invoice information but to help accounts staff identify incorrect or uncertain information before an invoice proceeds for approval.

## Questions I asked (and the answers), and questions I'd still ask

Since I did not have direct access to the council's accounts team, I documented the following questions that would help define the production requirements.

| Questions for the council | Current understanding |
|---|---|
| Which invoice formats should be supported? | PDF and scanned image documents are the initial target. |
| Which fields are mandatory? | Vendor name, invoice number, invoice date and total amount. |
| How should duplicate invoices be identified? | Vendor name and invoice number are used for initial duplicate detection. |
| What happens when extracted information is uncertain? | The invoice should be flagged for human verification. |
| Which currencies should be supported? | Currency extraction is included, but the complete supported-currency requirements need confirmation. |
| What are the data retention requirements? | To be confirmed with the council. |
| Which accounting system should receive the extracted information? | Integration requirements are still unknown. |
| Can external AI services process supplier invoices? | Requires council approval and confirmation of applicable data protection requirements. |

## Assumptions I made

1. The initial prototype supports PDF, PNG and JPG invoice documents.
2. English-language invoices are the initial target.
3. Digital PDFs are processed using PyMuPDF.
4. Scanned documents require Tesseract OCR.
5. Gemini AI is an optional extraction method.
6. Rule-based extraction is available when AI extraction is disabled.
7. Duplicate detection initially compares normalized vendor names and invoice numbers stored in SQLite.
8. Missing mandatory information and financial inconsistencies require human review.
9. The application does not automatically approve or initiate payments.
10. The prototype uses local SQLite storage for invoice history.

## What I built and how to run it

### Project overview

SmartDocs is a Python-based web application built using Streamlit.

### Technology stack

- Python – Core application logic.
- Streamlit – Web application interface.
- PyMuPDF – Digital PDF text extraction.
- Tesseract OCR – Scanned document text recognition.
- Gemini API – Optional AI-powered structured extraction.
- SQLite – Invoice history and duplicate detection.
- Regular Expressions – Rule-based field extraction.
- Pandas – Displaying and editing extracted line items.

### Main features

**1. Invoice Upload**

Users can upload PDF, PNG and JPG supplier invoices.

**2. Document Processing**

The application extracts text from digital PDFs using PyMuPDF and uses OCR for scanned documents.

**3. Structured Information Extraction**

The application extracts:
- Vendor name
- Invoice number
- Invoice date
- Due date
- Currency
- Subtotal
- Tax
- Grand total
- Line items, quantities and amounts

**4. Financial Validation**

The validation engine checks required fields, subtotal and tax calculations, and line-item calculations where the necessary values are available.

**5. Duplicate Detection**

The application checks previously stored invoices using vendor name and invoice number.

**6. Human Verification**

Missing fields, duplicate matches and financial inconsistencies are highlighted for manual review.

### Project structure

```text
invoice_intelligence_starter/
│
├── app.py
├── invoice_reader.py
├── extractor.py
├── checks.py
├── database.py
├── requirements.txt
├── README.md
│
├── QUESTIONS_AND_ASSUMPTIONS.md
├── VERIFICATION_LOG.md
│
└── .streamlit/
    └── secrets.toml.example
```

### Installation and execution

**Step 1: Clone the repository**

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd invoice_intelligence_starter
```

**Step 2: Create a virtual environment**

```bash
python -m venv .venv
```

**Step 3: Activate the environment**

Windows:

```powershell
.venv\Scripts\activate
```

**Step 4: Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 5: Configure optional Gemini API access**

Create `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "YOUR_API_KEY"
```

Keep this file private and never commit it to GitHub.

**Step 6: Run the application**

```bash
streamlit run app.py
```

Open the application at:

```text
http://localhost:8501
```

Tesseract OCR must also be installed separately for scanned-document processing.

## How I checked it works

I tested the application using supplier invoice PDFs and examined the extracted values against the original documents.

The following verification scenarios are included in the test plan:

| Test case | Expected behaviour |
|---|---|
| Normal invoice | Extract vendor details, dates and totals. |
| Scanned invoice | Recognize text using OCR. |
| Low-quality invoice | Identify missing or uncertain fields. |
| Incorrect financial totals | Flag arithmetic inconsistencies. |
| Duplicate invoice | Identify previously stored invoice records. |
| Missing invoice number | Require human verification. |

### Observed test result

During testing with a supplier invoice:

- Vendor name was extracted as ABC TECHNOLOGIES PVT. LTD.
- Invoice number was extracted as INV-2026-001.
- Subtotal was extracted as ₹30,000.
- Total was extracted as ₹35,400.
- Invoice date and due date were not extracted.
- Tax was incorrectly interpreted as ₹0.
- Line items were not extracted successfully.

The validation engine identified the missing invoice date and the ₹5,400 arithmetic discrepancy and flagged the invoice for human review.

This test demonstrated that the validation mechanism can identify inconsistencies even when extraction is incomplete.

Further testing and improvements to date, tax and line-item extraction are ongoing.

See `VERIFICATION_LOG.md` for individual test results and verification evidence.

## How I used AI tools

I used ChatGPT as a development assistant to understand the assignment, plan the application architecture, generate initial code structures, improve extraction logic and troubleshoot implementation issues.

I also integrated the Gemini API as an optional AI-based extraction mechanism for converting unstructured invoice text into structured JSON.

AI assistance was used for code development, identifying edge cases and improving the extraction approach.

I manually reviewed the generated code, executed the application and compared extracted information against the original invoice documents.

AI is used to assist with information extraction, not to make final payment approval decisions.

**Approximate development time:** 5–6 hours (update to reflect actual time spent).

## What I'd do next with more time

1. Improve OCR accuracy for low-quality and rotated invoice scans.
2. Implement more reliable line-item extraction using layout-aware PDF processing.
3. Improve date and tax extraction across different invoice formats.
4. Introduce field-level confidence indicators backed by extraction evidence.
5. Implement stronger duplicate detection using document hashes and supplier information.
6. Add invoice correction history and audit logs.
7. Introduce authentication and role-based access control.
8. Use persistent, secure database storage.
9. Integrate with existing accounting and payment systems.
10. Add support for multiple invoice languages and currencies.

## Demo

**Live application:** ADD_YOUR_DEPLOYED_STREAMLIT_URL

**Demo video:** ADD_YOUR_3_TO_5_MINUTE_VIDEO_LINK

**GitHub repository:** ADD_YOUR_GITHUB_REPOSITORY_URL