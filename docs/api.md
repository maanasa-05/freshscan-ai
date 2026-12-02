# FreshScan AI — API Reference

## Base URL

```
http://localhost:8000
```

All endpoints accept and return `application/json` unless otherwise noted.

---

## Authentication

No authentication is required. The API is intended for local/internal use.

---

## Endpoints

### `GET /health`

Returns the current health status of the API and whether models are loaded.

**Response — 200 OK**

```json
{
  "status": "ok",
  "mode": "live",
  "classifier_loaded": true,
  "ripeness_models_loaded": ["banana", "mango", "tomato"]
}
```

**Fields**

| Field | Type | Description |
|-------|------|-------------|
| `status` | `string` | Always `"ok"` when the server is up |
| `mode` | `string` | `"live"` or `"mock"` — whether real model weights are loaded |
| `classifier_loaded` | `bool` | Whether the classification model is in memory |
| `ripeness_models_loaded` | `string[]` | List of ripeness models currently loaded |

---

### `POST /predict`

Submit an image for fruit/vegetable classification and optional ripeness analysis.

**Request**

- Content-Type: `multipart/form-data`
- Field name: `file`
- Accepted formats: JPEG, PNG, WebP
- Max file size: 10 MB
- Min dimensions: 10×10 px

**Example (curl)**

```bash
curl -X POST http://localhost:8000/predict \
  -F "file=@/path/to/banana.jpg"
```

**Example (JavaScript fetch)**

```js
const formData = new FormData();
formData.append('file', blob, 'capture.jpg');

const response = await fetch('http://localhost:8000/predict', {
  method: 'POST',
  body: formData,
});
const result = await response.json();
```

---

**Response — 200 OK (successful recognition)**

```json
{
  "status": "success",
  "classification": {
    "label": "banana",
    "confidence": 0.9732
  },
  "ripeness": {
    "supported": true,
    "label": "ripe",
    "confidence": 0.8814
  },
  "message": "Analysis complete."
}
```

**Response — 200 OK (low confidence / unknown object)**

```json
{
  "status": "unknown",
  "classification": {
    "label": null,
    "confidence": 0.3421
  },
  "ripeness": {
    "supported": false,
    "label": null,
    "confidence": null
  },
  "message": "Item not recognized with high confidence."
}
```

**Response Fields**

| Field | Type | Description |
|-------|------|-------------|
| `status` | `"success" \| "unknown"` | Whether classification met the confidence threshold |
| `classification.label` | `string \| null` | Detected class name (e.g. `"apple"`, `"tomato"`) |
| `classification.confidence` | `float \| null` | Softmax confidence score (0.0 – 1.0) |
| `ripeness.supported` | `bool` | Whether the detected class has a ripeness model |
| `ripeness.label` | `string \| null` | Ripeness stage (e.g. `"ripe"`, `"unripe"`) |
| `ripeness.confidence` | `float \| null` | Ripeness model confidence (0.0 – 1.0) |
| `message` | `string` | Human-readable status summary |

---

**Response — 400 Bad Request (invalid image)**

```json
{
  "error_code": "INVALID_IMAGE_TYPE",
  "message": "File must be a valid image (JPEG, PNG, WebP)."
}
```

**Common error codes**

| Error Code | Cause |
|------------|-------|
| `INVALID_IMAGE_TYPE` | File is not a recognised image format |
| `FILE_TOO_LARGE` | File exceeds 10 MB |
| `IMAGE_TOO_SMALL` | Image dimensions are smaller than 10×10 px |
| `INFERENCE_ERROR` | Model prediction failed internally |
| `INTERNAL_ERROR` | Unhandled server error |

---

**Response — 500 Internal Server Error**

```json
{
  "error_code": "INTERNAL_ERROR",
  "message": "An unexpected error occurred."
}
```

---

## Ripeness Labels Reference

| Fruit | Supported Stages |
|-------|-----------------|
| `banana` | `green`, `semi_ripe`, `ripe`, `overripe` |
| `mango` | `early_fruit`, `premature`, `mature`, `ripe` |
| `tomato` | `unripe`, `turning`, `ripe` |

---

## Running the Backend

```bash
# Install dependencies
pip install -r backend/requirements.txt

# Start development server
cd backend
uvicorn app.main:app --reload --port 8000
```

**Interactive API docs (Swagger UI):**  
http://localhost:8000/docs

**ReDoc:**  
http://localhost:8000/redoc

---

## CORS Configuration

The backend allows cross-origin requests from `http://localhost:5173` (the default Vite dev server port). To change this, update `allow_origins` in [backend/app/main.py](../backend/app/main.py).

---

## Running Tests

```bash
cd backend
pytest tests/ -v
```

The test suite covers:
- `/health` endpoint response shape
- `/predict` with a valid JPEG blob (mock mode)
- Image validation rejection for invalid MIME types and oversized files
