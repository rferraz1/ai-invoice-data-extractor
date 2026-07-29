"""Extracts structured data from an invoice/receipt -- either plain text or
a photo/scan (Claude's vision input) -- into a fixed schema via tool use.
"""
import base64
import os

import anthropic

EXTRACTION_TOOL = {
    "name": "submit_invoice_data",
    "description": "Submit structured data extracted from an invoice or receipt.",
    "input_schema": {
        "type": "object",
        "properties": {
            "vendor": {"type": "string"},
            "invoice_date": {"type": "string", "description": "ISO 8601 date if determinable, else best guess format"},
            "currency": {"type": "string", "description": "e.g. USD, BRL, EUR"},
            "total_amount": {"type": "number"},
            "line_items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "description": {"type": "string"},
                        "amount": {"type": "number"},
                    },
                    "required": ["description", "amount"],
                },
            },
        },
        "required": ["vendor", "total_amount", "line_items"],
    },
}


def _client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])


def _extract(content_blocks: list[dict]) -> dict:
    response = _client().messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=800,
        tools=[EXTRACTION_TOOL],
        tool_choice={"type": "tool", "name": "submit_invoice_data"},
        messages=[{"role": "user", "content": content_blocks}],
    )
    for block in response.content:
        if block.type == "tool_use" and block.name == "submit_invoice_data":
            return block.input
    raise RuntimeError("Model did not return the expected tool call.")


def extract_from_text(invoice_text: str) -> dict:
    return _extract([{"type": "text", "text": f"Extract structured data from this invoice:\n\n{invoice_text}"}])


def extract_from_image(image_bytes: bytes, media_type: str = "image/jpeg") -> dict:
    encoded = base64.standard_b64encode(image_bytes).decode("utf-8")
    return _extract(
        [
            {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": encoded}},
            {"type": "text", "text": "Extract structured data from this invoice/receipt image."},
        ]
    )
