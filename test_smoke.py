from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

SAMPLE_INVOICE = """
ACME OFFICE SUPPLIES LTD
Invoice #: INV-2024-0091
Date: 2024-03-14

Description                Qty   Unit Price   Amount
Ergonomic Office Chair      2      150.00      300.00
Standing Desk                1      420.00      420.00
Desk Lamp                    3       25.00       75.00

Subtotal:                                       795.00
Tax (8%):                                        63.60
TOTAL (USD):                                     858.60
"""


def test_extract_from_text():
    r = client.post("/extract/text", data={"invoice_text": SAMPLE_INVOICE})
    assert r.status_code == 200
    body = r.json()
    print("EXTRACTED:", body)

    assert "acme" in body["vendor"].lower()
    assert abs(body["total_amount"] - 858.60) < 0.5
    assert len(body["line_items"]) >= 3


if __name__ == "__main__":
    test_extract_from_text()
    print("OK: ai-invoice-data-extractor smoke test passed.")
