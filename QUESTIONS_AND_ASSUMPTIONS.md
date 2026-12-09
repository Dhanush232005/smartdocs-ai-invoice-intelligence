# Questions & Assumptions

## Questions for the council
1. Which invoice formats, languages, currencies and supplier layouts are common?
2. Which fields are mandatory for payment processing?
3. What rounding/tax tolerances are accepted?
4. Is there an existing invoice/payment history or supplier master database?
5. How should credit notes, amended invoices and recurring invoice numbers be treated?
6. What privacy, retention, access-control and audit requirements apply?
7. Which finance system needs the extracted data, and what import format/API does it support?
8. Who can correct extracted fields and who can approve payment?

## Assumptions for this prototype
- English invoices, PDF/JPG/PNG.
- Local SQLite history is used for duplicate checking.
- Exact normalized vendor + invoice number is the first duplicate rule.
- Extraction confidence is indicative, not statistically calibrated.
- Any missing mandatory field, arithmetic mismatch or duplicate requires human review.
- No payment is approved or initiated by this application.
- Real deployment requires council-approved hosting, security, retention and data-processing controls.
