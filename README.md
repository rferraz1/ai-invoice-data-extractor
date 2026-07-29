# AI Invoice Data Extractor

Extracts structured data (vendor, date, currency, total, line items) from
an invoice or receipt — either as plain text **or as a photo/scan**, using
Claude's vision input directly. No OCR library in the pipeline; the model
reads the image itself.

## Endpoints

- `POST /extract/text` — form field `invoice_text`
- `POST /extract/image` — multipart file upload (JPEG/PNG/WebP)
- `GET /health`

## Why it's built this way

Both entry points converge on the same tool-use call (`extractor.py`), so
the output schema is identical whether the input was text or an image —
callers don't need to branch on which path was used. The schema is
enforced via Claude's tool use, not by asking for JSON in a text prompt.

## Run it

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
uvicorn main:app --reload
```

```bash
curl -X POST localhost:8000/extract/text -F "invoice_text=$(cat invoice.txt)"
curl -X POST localhost:8000/extract/image -F "file=@receipt.jpg;type=image/jpeg"
```

## Test

```bash
python test_smoke.py
```

Runs a realistic multi-line-item invoice through `/extract/text` and
checks the vendor, total, and line items all come back correctly.
