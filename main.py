from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from extractor import extract_from_image, extract_from_text

app = FastAPI(title="AI Invoice Data Extractor", version="1.0.0")


@app.post("/extract/text")
def extract_text(invoice_text: str = Form(...)):
    if not invoice_text.strip():
        raise HTTPException(400, "invoice_text must not be empty")
    return extract_from_text(invoice_text)


@app.post("/extract/image")
async def extract_image(file: UploadFile = File(...)):
    allowed = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed:
        raise HTTPException(400, f"Unsupported content type {file.content_type}; use one of {allowed}")
    image_bytes = await file.read()
    return extract_from_image(image_bytes, media_type=file.content_type)


@app.get("/health")
def health():
    return {"status": "ok"}
